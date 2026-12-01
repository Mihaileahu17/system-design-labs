# Personal Investment Dashboard — Modelul datelor și API-ul

Soluție pentru Laboratorul 5, aplicând metoda din Lecția 6:

```text
Data model -> endpoints -> source definitions -> OpenAPI -> client flow
```

| Fișier | Conținut |
| --- | --- |
| `SOLUTION.md` | Modelul datelor, diagrama ER, inventarul endpoint-urilor, exemple JSON, politici, fluxul clientului |
| [`api/app/main.py`](./api/app/main.py) | `create_app()`: leagă handler-ele de erori, routerul `/v1` și generarea OpenAPI |
| [`api/app/api/v1/`](./api/app/api/v1/) | Rutele, câte un fișier per resursă (`market.py`, `watchlists.py`): doar contractul HTTP, lucrul este delegat serviciilor |
| [`api/app/api/`](./api/app/api/) | Parametrii comuni (`params.py`), răspunsurile documentate (`responses.py`), exemplele JSON (`examples.py`), post-procesarea OpenAPI (`openapi.py`) |
| [`api/app/services/`](./api/app/services/) | Operațiile, cu numele componentelor din Lab. 3 (StockCatalogService, PriceService, HistoryService, WatchlistService); **toate sunt stub-uri** |
| [`api/app/schemas/`](./api/app/schemas/) | Modelele cererilor și răspunsurilor (Pydantic), enum-urile, structura unică a erorii |
| [`api/app/core/`](./api/app/core/) | Configurația, autentificarea (`sub` din token), handler-ele de erori (validare → `400`) |
| [`api/tests/test_contract.py`](./api/tests/test_contract.py) | Teste: `401`, coduri `400`, `501`, documentul OpenAPI salvat = cel generat |
| [`api/pyproject.toml`](./api/pyproject.toml), `api/uv.lock` | Dependențele |
| [`api/openapi.yaml`](./api/openapi.yaml), [`api/openapi.json`](./api/openapi.json) | Documentul generat |

## 0. Ce preiau și ce schimb față de laboratoarele 1–4

| Nr. | Decizie anterioară | În Laboratorul 5 | De ce |
| --- | --- | --- | --- |
| S1 | Istoric intraday (5 min) și zilnic (Lab. 3, 4) | API-ul expune **doar istoricul zilnic**: intervalele `3m`, `6m`, `1y`, `5y` | Domeniul de aplicare al laboratorului spune „istoricul zilnic al prețurilor”. Barele intraday rămân în sistem, dar nu fac parte din acest model și API |
| S2 | IdentityService și conturi în Dashboard Database (Lab. 3) | Utilizatorul este o **identitate externă**: proprietarul este `sub` din token | Cerință a enunțului; fără tabel User și fără endpoint-uri de autentificare |
| S3 | Watchlist-ul W, cu ID (Lab. 3) | Un Utilizator poate avea mai multe Watchlist-uri (modelul MarketWatch din Lab. 1); serverul creează „My Watchlist” la prima autentificare | Crearea, redenumirea și ștergerea unui Watchlist nu sunt în domeniul de aplicare |
| S4 | — | Cel mult **50 de Stocks** într-un Watchlist | Lista se returnează întreagă, fără paginare, și rămâne mică pentru citirea din lider (Lab. 4) |
| S5 | Cheile Redis din Lab. 4 | `GET /v1/stocks/{symbol}/price` ↔ `price:v1:{symbol}`; `GET /v1/stocks/{symbol}/history` ↔ `history:v1:{symbol}:{range}` doar pentru intervalele zilnice | Cache-ul nu are endpoint propriu (enunțul); contractul lui rămâne cel din Lab. 4 |
| S6 | — | Acțiunile în tendințe, definite în 1.4 | Cerință nouă a laboratorului |

Rămân neschimbate: regula de vechime din Laboratorul 2 (20/60 min, calculată din
ora furnizorului), un preț lipsă nu este zero, read-your-writes pentru Watchlist
și răspunsul `404` pentru Watchlist-ul altui Utilizator (Laboratorul 3).

## 1. Modelul datelor

### 1.1 Entități

| Entitate | Scop | Identitate | Cine o scrie |
| --- | --- | --- | --- |
| **Stock** | Datele de referință ale unui Stock acceptat (definiția din Lab. 2, 4.1) | `stock_id` | Market Data Collector |
| **LatestPrice** | Ultimul preț acceptat al unui Stock în sesiunea curentă | `stock_id` (cel mult unul per Stock) | Market Data Collector |
| **DailyBar** | Prețurile unei sesiuni încheiate, neajustate | (`stock_id`, `session_date`) | Market Data Collector |
| **Split** | Un split acceptat, folosit la ajustarea istoricului | `split_id` | Market Data Collector |
| **TradingSession** | O zi de tranzacționare a burselor din SUA, cu orele ei | `session_date` | Market Data Collector |
| **SyncRun** | Înregistrare internă a unei rulări de sincronizare (Lab. 3, fluxul A) | `sync_run_id` | Market Data Collector |
| **Watchlist** | O listă privată de Stocks urmărite | `watchlist_id` | Dashboard Application, pentru proprietar |
| **WatchlistItem** | Un Stock dintr-un Watchlist | (`watchlist_id`, `stock_id`) | Dashboard Application, pentru proprietar |
| *Utilizator autentificat* | Identitate externă, nu un tabel local | `sub` din token | Serviciul de identitate |

**De ce `stock_id` și nu simbolul ca identitate:** un simbol se poate schimba
(redenumirea companiei, schimbarea clasei). Watchlist-urile și istoricul rămân
legate de același Stock. API-ul folosește totuși **simbolul** în URL, pentru că
el este ce caută Utilizatorul. Simbolul este unic printre Stocks active.

### 1.2 Câmpurile stocate

Tipurile sunt logice (text, zecimal, dată etc.). Tipurile SQL, constrângerile și
indexurile vin într-un laborator ulterior.

**Stock**

| Câmp | Sens | Exemplu | Dacă lipsește |
| --- | --- | --- | --- |
| `stock_id` | Identitate internă, nu se schimbă | `8d6f1c2e-…` | Obligatoriu |
| `symbol` | Simbolul curent de pe bursă | `AAPL` | Obligatoriu; o înregistrare fără simbol este respinsă de Collector |
| `name` | Numele companiei | `Apple Inc.` | Obligatoriu |
| `exchange` | Bursa: `NASDAQ`, `NYSE`, `NYSE_AMERICAN` | `NASDAQ` | Obligatoriu; altă bursă → Stock neacceptat (Lab. 2) |
| `security_type` | `common_stock` sau `adr` | `common_stock` | Obligatoriu; alt tip → neacceptat |
| `sector` | Sectorul GICS de la furnizor | `information_technology` | `null`; Stock-ul nu apare la filtrarea după sector |
| `currency` | Moneda prețurilor | `USD` | Obligatoriu; în v1 este mereu `USD` |
| `active` | Stock-ul este listat acum | `true` | Obligatoriu |
| `delisted_on` | Data delistării | `null` | `null` cât timp `active = true` |
| `reference_updated_at` | Când Collector-ul a acceptat ultima dată datele de referință | `2026-11-25T07:05:00Z` | Obligatoriu |

**LatestPrice**

| Câmp | Sens | Exemplu | Dacă lipsește |
| --- | --- | --- | --- |
| `stock_id` | Stock-ul | `8d6f1c2e-…` | Obligatoriu |
| `price` | Ultimul preț acceptat | `227.48` | Fără rând → „Preț indisponibil”, `price: null` în API, **niciodată 0** |
| `day_open`, `day_high`, `day_low` | Deschiderea, maximul și minimul sesiunii până la `provider_time` | `225.02`, `228.10`, `224.85` | `null` înainte de primul preț al sesiunii |
| `day_volume` | Număr de acțiuni tranzacționate în sesiune până acum | `48210334` | `null`; Stock-ul nu intră în tendințe |
| `provider_time` | Ora atribuită prețului de furnizor | `2026-11-25T14:47:00Z` | Obligatoriu; un preț fără oră este respins (Lab. 3) |
| `accepted_at` | Când Collector-ul a salvat prețul în lider | `2026-11-25T14:47:31Z` | Obligatoriu |

**DailyBar**

| Câmp | Sens | Exemplu | Dacă lipsește |
| --- | --- | --- | --- |
| `stock_id`, `session_date` | Stock-ul și sesiunea | `8d6f…`, `2026-11-24` | Obligatorii |
| `open`, `high`, `low`, `close` | Prețurile sesiunii, **neajustate** | `223.40`, `225.00`, `222.95`, `224.10` | Bara lipsește complet; nu se inventează o bară. Graficul are un gol |
| `volume` | Acțiuni tranzacționate în sesiune | `51873220` | Obligatoriu în bară |
| `accepted_at` | Când a fost salvată bara | `2026-11-24T21:20:00Z` | Obligatoriu |

**Split**

| Câmp | Sens | Exemplu | Dacă lipsește |
| --- | --- | --- | --- |
| `split_id` | Identitate | `3f1e…` | Obligatoriu |
| `stock_id` | Stock-ul | `8d6f…` | Obligatoriu |
| `effective_date` | Prima sesiune după split | `2024-06-10` | Obligatoriu |
| `ratio_from`, `ratio_to` | Raportul, ex. 1 → 10 pentru un split 10:1 | `1`, `10` | Obligatorii; un split fără raport este respins |
| `accepted_at` | Când a fost acceptat | `2024-06-09T03:10:00Z` | Obligatoriu |

**TradingSession**

| Câmp | Sens | Exemplu | Dacă lipsește |
| --- | --- | --- | --- |
| `session_date` | Ziua de tranzacționare (ora ET) | `2026-11-25` | O dată fără rând **nu** este zi de tranzacționare (weekend, sărbătoare) |
| `opens_at` | Deschiderea sesiunii regulate | `2026-11-25T14:30:00Z` | Obligatoriu |
| `closes_at` | Închiderea; mai devreme în zilele scurtate | `2026-11-25T21:00:00Z` | Obligatoriu |

**SyncRun** (intern, nu apare în API-ul clientului)

| Câmp | Sens | Exemplu | Dacă lipsește |
| --- | --- | --- | --- |
| `sync_run_id` | Identitate | `a90c…` | Obligatoriu |
| `dataset` | `latest_prices`, `daily_bars`, `reference`, `splits`, `calendar` | `latest_prices` | Obligatoriu |
| `started_at`, `finished_at` | Începutul și sfârșitul rulării | `…14:47:30Z`, `…14:47:41Z` | `finished_at = null` cât timp rularea e activă |
| `outcome` | `succeeded`, `partial`, `failed`, `rate_limited`, `timed_out` | `succeeded` | `null` cât timp rularea e activă |
| `records_accepted`, `records_rejected` | Câte înregistrări au trecut validarea | `5609`, `3` | `0` dacă nu s-a primit nimic |
| `error_code` | Motivul eșecului | `provider_429` | `null` la succes |
| `not_before` | Cea mai devreme oră a următoarei încercări (Retry-After + jitter) | `…14:48:15Z` | `null` dacă nu există restricție |

**Watchlist**

| Câmp | Sens | Exemplu | Dacă lipsește |
| --- | --- | --- | --- |
| `watchlist_id` | Identitate, aleasă de server | `5b0c7e1a-…` | Obligatoriu |
| `owner_subject` | `sub` din token-ul proprietarului; **nu vine niciodată din corpul cererii** | `auth0|6630…` | Obligatoriu |
| `name` | Numele afișat | `My Watchlist` | Obligatoriu; implicit „My Watchlist” |
| `created_at` | Momentul creării | `2026-10-02T08:15:00Z` | Obligatoriu |

**WatchlistItem**

| Câmp | Sens | Exemplu | Dacă lipsește |
| --- | --- | --- | --- |
| `watchlist_id`, `stock_id` | Lista și Stock-ul; perechea este unică (Lab. 3) | `5b0c…`, `8d6f…` | Obligatorii |
| `added_at` | Când a fost adăugat prima dată | `2026-11-25T15:03:12Z` | Obligatoriu; o adăugare repetată nu îl schimbă |

### 1.3 Diagrama ER

```mermaid
erDiagram
    AUTHENTICATED_USER ||--o{ WATCHLIST : "owns, via owner_subject"
    WATCHLIST ||--o{ WATCHLIST_ITEM : "contains, max 50"
    STOCK ||--o{ WATCHLIST_ITEM : "is tracked in"
    STOCK ||--o| LATEST_PRICE : "has current"
    STOCK ||--o{ DAILY_BAR : "has"
    STOCK ||--o{ SPLIT : "has"
    TRADING_SESSION ||--o{ DAILY_BAR : "dates"

    AUTHENTICATED_USER {
        text sub "External identity, from the token"
    }
    WATCHLIST {
        id watchlist_id PK
        text owner_subject "= AUTHENTICATED_USER.sub"
        text name
        timestamp created_at
    }
    WATCHLIST_ITEM {
        id watchlist_id PK, FK
        id stock_id PK, FK
        timestamp added_at
    }
    STOCK {
        id stock_id PK
        text symbol "Unique among active Stocks"
        text name
        text exchange
        text security_type
        text sector "Nullable"
        text currency
        bool active
        date delisted_on "Nullable"
        timestamp reference_updated_at
    }
    LATEST_PRICE {
        id stock_id PK, FK
        decimal price
        decimal day_open "Nullable"
        decimal day_high "Nullable"
        decimal day_low "Nullable"
        int day_volume "Nullable"
        timestamp provider_time
        timestamp accepted_at
    }
    DAILY_BAR {
        id stock_id PK, FK
        date session_date PK, FK
        decimal open
        decimal high
        decimal low
        decimal close
        int volume
        timestamp accepted_at
    }
    SPLIT {
        id split_id PK
        id stock_id FK
        date effective_date
        int ratio_from
        int ratio_to
        timestamp accepted_at
    }
    TRADING_SESSION {
        date session_date PK
        timestamp opens_at
        timestamp closes_at
    }
    SYNC_RUN {
        id sync_run_id PK
        text dataset
        timestamp started_at
        timestamp finished_at "Nullable"
        text outcome "Nullable"
        int records_accepted
        int records_rejected
        text error_code "Nullable"
        timestamp not_before "Nullable"
    }
```

**Cardinalitate și apartenență:**

- Un Utilizator are zero sau mai multe Watchlist-uri; fiecare Watchlist are exact
  un proprietar. Un Watchlist conține 0–50 de Stocks; un Stock poate fi în
  oricâte Watchlist-uri.
- Un Stock are cel mult un LatestPrice: niciunul până la primul preț acceptat.
  Are zero sau mai multe DailyBar-uri și Split-uri.
- O DailyBar aparține unei sesiuni din TradingSession. SyncRun nu are relații;
  descrie rulări, nu Stocks.
- **Date publice de piață** (Stock, LatestPrice, DailyBar, Split, TradingSession):
  scrise doar de Collector, citite de oricine e autentificat, pot intra în cache.
- **Date private** (Watchlist, WatchlistItem): aparțin unui `owner_subject`.
  Dashboard Application verifică proprietarul la fiecare citire și modificare.
  Nu intră niciodată în cache-ul comun (Lab. 4).

### 1.4 Valori derivate (nu se stochează)

| Valoare API | Cum se calculează | De ce nu se stochează |
| --- | --- | --- |
| `freshness` | Din `provider_time`, ora curentă și TradingSession: în sesiune ≤ 20 min → `delayed`, 20–60 min → `stale`, > 60 min sau fără preț → `unavailable`; în afara sesiunii → `at_close` | Se schimbă cu trecerea timpului, fără nicio scriere |
| `ageSeconds` | `now - provider_time` | La fel |
| `previousClose` | `close` din DailyBar-ul sesiunii anterioare | Există deja în DailyBar; o copie în LatestPrice s-ar putea desincroniza |
| `change`, `changePercent` | `price - previousClose`, `change / previousClose x 100` (aritmetică zecimală, 2 zecimale) | Derivate din două valori stocate |
| `marketStatus`, `sessionDate` | TradingSession + ora curentă | Depind de ora curentă |
| `stockCount`, `advancers`, `decliners`, `unchanged`, `unavailable` | Numărări peste Stocks active cu `freshness` și `change` | Numărări |
| `lastPriceUpdateAt` | Cel mai nou `provider_time` din LatestPrice | Agregat |
| Istoric ajustat (`splitAdjusted: true`) | Barele neajustate împărțite/înmulțite cu produsul rapoartelor Split-urilor de după fiecare bară | Un split nou ar cere rescrierea tuturor barelor vechi |
| `lastBarDate` | Cea mai nouă `session_date` din bare | Agregat |
| `itemCount` | Numărul de WatchlistItem-uri | O a doua valoare stocată s-ar putea desincroniza |
| `rank` (tendințe) | Ordonarea de mai jos | Depinde de prețurile curente |
| Ultima sincronizare reușită | `max(finished_at)` din SyncRun cu `outcome = succeeded` | Agregat (Lab. 3 o folosea pentru alerte) |

**Ordonarea Acțiunilor în tendințe:**

```text
candidați: Stocks active, cu previousClose, day_volume >= 100,000
           și freshness = delayed (în sesiune) sau at_close (în afara ei)
ordonare:  |changePercent| descrescător
           -> day_volume descrescător
           -> symbol crescător (departajare stabilă)
rezultat:  primele `limit` (implicit 10, maxim 25)
```

Folosesc valoarea absolută ca să apară și scăderile mari, nu doar creșterile.
Pragul de volum exclude Stocks aproape fără tranzacții, unde câțiva cenți
înseamnă procente mari. Un preț `stale` sau `unavailable` nu intră în listă:
o mișcare veche de 40 de minute nu este „în tendințe”. La 09:30–09:45 ET,
prețurile întârziate ~15 min sunt încă cele de la închiderea anterioară, iar
lista poate fi goală. Acesta e un rezultat valid (`200`, `stocks: []`).

## 2. Endpoint-urile clientului

URL de bază: `https://api.dashboard.example`. Toate operațiile cer
`Authorization: Bearer <access-token>`.

| Acțiunea produsului | Metodă și cale cu versiune | Parametri sau corp | Succes | Regulă de acces |
| --- | --- | --- | --- | --- |
| Consultarea generală a pieței | `GET /v1/market/overview` | — | `200` MarketOverview | Utilizator autentificat |
| Acțiuni în tendințe | `GET /v1/stocks/trending` | `limit` 1–25, implicit 10 | `200` TrendingList | Utilizator autentificat |
| Filtrare și căutare | `GET /v1/stocks` | `query`, `exchange`, `sector`, `securityType`, `limit` 1–100 (20), `cursor` | `200` StockList | Utilizator autentificat |
| Detaliile unei Acțiuni | `GET /v1/stocks/{symbol}` | `symbol` în cale | `200` StockDetail | Utilizator autentificat |
| Cel mai recent preț acceptat | `GET /v1/stocks/{symbol}/price` | `symbol` | `200` PriceQuote | Utilizator autentificat |
| Istoricul zilnic | `GET /v1/stocks/{symbol}/history` | `symbol`, `range` = `3m`/`6m`/`1y`/`5y`, implicit `1y` | `200` PriceHistory | Utilizator autentificat |
| Găsirea Watchlist-urilor mele | `GET /v1/watchlists` | `limit` 1–50 (20), `cursor` | `200` WatchlistList | Doar Watchlist-urile cu `owner_subject = sub` |
| Citirea unui Watchlist | `GET /v1/watchlists/{watchlistId}` | `watchlistId` (UUID) | `200` Watchlist | Proprietar; altfel `404` |
| Adăugarea unei Acțiuni | `POST /v1/watchlists/{watchlistId}/items` | corp `{"symbol": "MSFT"}` | `201` adăugat / `200` deja prezent | Proprietar; altfel `404` |
| Eliminarea unei Acțiuni | `DELETE /v1/watchlists/{watchlistId}/items/{symbol}` | `watchlistId`, `symbol` | `204` | Proprietar; altfel `404` |

`/price` este separat de `/v1/stocks/{symbol}` pentru că pagina Stock îl cere o
dată pe secundă (Lab. 2). Răspunsul este mic și corespunde exact cheii Redis
`price:v1:{symbol}` din Lab. 4. Datele de referință nu se schimbă în timpul zilei
și nu trebuie retrimise în fiecare secundă.

### 2.1 Reguli comune pentru date de intrare

| Intrare | Regulă | Eroare |
| --- | --- | --- |
| Token | Obligatoriu, semnătură și expirare valide | `401 authentication_required` |
| `symbol` | `^[A-Z]{1,5}(\.[A-Z]{1,2})?$`, majuscule, ex. `AAPL`, `BRK.B` | `400 invalid_symbol` |
| `watchlistId` | UUID | `400 invalid_watchlist_id` |
| `query` | 1–40 caractere: litere, cifre, spațiu, `.&'-`; nu ține cont de majuscule | `400 invalid_query` |
| `exchange`, `sector`, `securityType` | Una din valorile enum din OpenAPI | `400 invalid_exchange` / `invalid_sector` / `invalid_security_type` |
| `range` | `3m`, `6m`, `1y`, `5y` | `400 invalid_range` |
| `limit` | Întreg în intervalul operației | `400 invalid_limit` |
| `cursor` | Opac, emis de server pentru **aceleași** filtre | `400 invalid_cursor` |
| Corp JSON | JSON valid, doar câmpurile documentate | `400 invalid_json` / `unknown_field` |

Câmpurile controlate de server (`watchlistId`, `ownerSubject`, `addedAt`,
`freshness`, `change`…) nu există în niciun model de intrare. Dacă un client le
trimite în corp, primește `400 unknown_field`.

### 2.2 Structura erorilor și codurile de stare

O singură structură pentru toate erorile:

```json
{
  "error": {
    "code": "invalid_symbol",
    "message": "path.symbol: String should match pattern '^[A-Z]{1,5}(\\.[A-Z]{1,2})?$'"
  }
}
```

Clientul decide după `code`; `message` este pentru oameni și se poate schimba.

| Stare | Când | `code` (exemple) |
| --- | --- | --- |
| `200 OK` | Citire reușită; adăugare a unui Stock deja prezent | — |
| `201 Created` | Stock adăugat în Watchlist; antet `Location: /v1/watchlists/{id}` | — |
| `204 No Content` | Stock eliminat sau deja absent | — |
| `400 Bad Request` | Date de intrare invalide (2.1) | `invalid_symbol`, `invalid_limit`, `invalid_cursor`, `unknown_field` |
| `401 Unauthorized` | Token lipsă, invalid sau expirat | `authentication_required` |
| `404 Not Found` | Simbol necunoscut; Watchlist inexistent **sau al altcuiva** | `stock_not_found`, `watchlist_not_found` |
| `422 Unprocessable Content` | Cererea e corectă ca formă, dar regula produsului o refuză: Stock inactiv/neacceptat sau Watchlist plin (50) | `stock_not_supported`, `watchlist_full` |
| `429 Too Many Requests` | Limita de frecvență depășită; antet `Retry-After` | `rate_limited` |
| `503 Service Unavailable` | Stocarea nu răspunde; scrierea nu a fost confirmată | `service_unavailable`, `price_temporarily_unavailable`, `change_not_confirmed` |

Un preț vechi sau lipsă **nu este o eroare**: `/price` întoarce `200` cu
`freshness: "unavailable"` și `price: null`. `503` înseamnă că nu am putut citi
stocarea, nu că furnizorul a întârziat. Este aceeași separare ca în Lab. 3.

### 2.3 Operațiile, cu exemple

Toate exemplele sunt pentru 25.11.2026, 10:02 ET (15:02 UTC), sesiune deschisă.
Sunt aceleași valori ca în [`api/app/api/examples.py`](./api/app/api/examples.py) și în
OpenAPI.

#### `GET /v1/market/overview` — `getMarketOverview`

```json
{
  "marketStatus": "open",
  "sessionDate": "2026-11-25",
  "opensAt": "2026-11-25T14:30:00Z",
  "closesAt": "2026-11-25T21:00:00Z",
  "stockCount": 5612,
  "advancers": 3120,
  "decliners": 2204,
  "unchanged": 251,
  "unavailable": 37,
  "lastPriceUpdateAt": "2026-11-25T14:47:00Z"
}
```

Erori: `401`, `429`, `503`.

#### `GET /v1/stocks/trending?limit=3` — `listTrendingStocks`

Listă de tip „top N”, fără paginare. Ordonarea este cea din 1.4.

```json
{
  "sessionDate": "2026-11-25",
  "stocks": [
    {
      "rank": 1,
      "symbol": "NVDA",
      "name": "NVIDIA Corporation",
      "exchange": "NASDAQ",
      "securityType": "common_stock",
      "sector": "information_technology",
      "quote": {
        "price": "141.06",
        "currency": "USD",
        "providerTime": "2026-11-25T14:47:00Z",
        "freshness": "delayed",
        "ageSeconds": 900,
        "previousClose": "135.20",
        "change": "5.86",
        "changePercent": "4.33"
      },
      "dayVolume": 96310442
    },
    { "rank": 2, "symbol": "AMD", "...": "...", "quote": { "changePercent": "-4.13", "...": "..." }, "dayVolume": 41877015 },
    { "rank": 3, "symbol": "AAPL", "...": "...", "quote": { "changePercent": "1.51", "...": "..." }, "dayVolume": 48210334 }
  ]
}
```

Rezultat gol (de ex. la 09:35 ET, înainte de primele prețuri întârziate ale sesiunii):

```json
{ "sessionDate": "2026-11-25", "stocks": [] }
```

Erori: `400 invalid_limit`, `401`, `429`, `503`.

#### `GET /v1/stocks` — `listStocks`

- **Filtre:** `exchange`, `sector`, `securityType` (egalitate), `query` (simbol
  sau nume). Se aplică **înainte** de limită. Lista conține doar Stocks active.
- **Ordonare:** fără `query`, după `symbol` crescător. Cu `query`: simbol exact,
  apoi simboluri care încep cu textul, apoi potriviri în nume; în fiecare grup,
  `symbol` crescător.
- **Paginare:** `limit` implicit 20, maxim 100; `nextCursor` opac sau `null` la final.

Pagină filtrată: `GET /v1/stocks?sector=information_technology&exchange=NASDAQ&limit=2`

```json
{
  "stocks": [
    {
      "symbol": "AAPL",
      "name": "Apple Inc.",
      "exchange": "NASDAQ",
      "securityType": "common_stock",
      "sector": "information_technology",
      "quote": {
        "price": "227.48",
        "currency": "USD",
        "providerTime": "2026-11-25T14:47:00Z",
        "freshness": "delayed",
        "ageSeconds": 900,
        "previousClose": "224.10",
        "change": "3.38",
        "changePercent": "1.51"
      }
    },
    {
      "symbol": "AMD",
      "name": "Advanced Micro Devices, Inc.",
      "exchange": "NASDAQ",
      "securityType": "common_stock",
      "sector": "information_technology",
      "quote": {
        "price": "131.77",
        "currency": "USD",
        "providerTime": "2026-11-25T14:47:00Z",
        "freshness": "delayed",
        "ageSeconds": 900,
        "previousClose": "137.45",
        "change": "-5.68",
        "changePercent": "-4.13"
      }
    }
  ],
  "nextCursor": "eyJhZnRlciI6IkFNRCIsImYiOiJlNGQ5In0"
}
```

Pagina următoare: aceleași filtre + `&cursor=eyJhZnRlciI6IkFNRCIsImYiOiJlNGQ5In0`.
Același cursor cu alt `sector` → `400 invalid_cursor`.

Căutare: `GET /v1/stocks?query=micro` → `{"stocks": [{"symbol": "MSFT", …}], "nextCursor": null}`.

Rezultat gol: `GET /v1/stocks?sector=utilities&exchange=NYSE_AMERICAN&query=zzz`

```json
{ "stocks": [], "nextCursor": null }
```

Eroare: `GET /v1/stocks?limit=500` → `400`

```json
{ "error": { "code": "invalid_limit", "message": "query.limit: Input should be less than or equal to 100" } }
```

#### `GET /v1/stocks/{symbol}` — `getStock`

Răspunsul include și Stock-urile delistate (`active: false`), ca un Watchlist să
le poată explica.

```json
{
  "symbol": "AAPL",
  "name": "Apple Inc.",
  "exchange": "NASDAQ",
  "securityType": "common_stock",
  "sector": "information_technology",
  "currency": "USD",
  "active": true,
  "delistedOn": null,
  "quote": {
    "price": "227.48",
    "currency": "USD",
    "providerTime": "2026-11-25T14:47:00Z",
    "freshness": "delayed",
    "ageSeconds": 900,
    "previousClose": "224.10",
    "change": "3.38",
    "changePercent": "1.51"
  },
  "dayOpen": "225.02",
  "dayHigh": "228.10",
  "dayLow": "224.85",
  "dayVolume": 48210334
}
```

Erori: `400 invalid_symbol` (ex. `aapl`), `401`, `404 stock_not_found`, `429`, `503`.

#### `GET /v1/stocks/{symbol}/price` — `getStockPrice`

Întârziere normală: `quote` ca mai sus (`freshness: "delayed"`). Vechi de 42 min
(TSLA): `"freshness": "stale"`, `"ageSeconds": 2520`; UI-ul arată
„Date întârziate — ultima actualizare 09:20 ET”. Peste 60 min:

```json
{
  "price": null,
  "currency": "USD",
  "providerTime": "2026-11-25T13:40:00Z",
  "freshness": "unavailable",
  "ageSeconds": 4920,
  "previousClose": "224.10",
  "change": null,
  "changePercent": null
}
```

Erori: `400`, `401`, `404 stock_not_found`, `429`, `503 price_temporarily_unavailable`.

#### `GET /v1/stocks/{symbol}/history?range=1y` — `getStockHistory`

Barele sunt de la cea mai veche la cea mai nouă, ajustate pentru split-uri. Seria
are cel mult 1,260 de bare (5 ani), deci nu este paginată.

```json
{
  "symbol": "AAPL",
  "range": "1y",
  "interval": "1d",
  "splitAdjusted": true,
  "lastBarDate": "2026-11-24",
  "bars": [
    { "sessionDate": "2025-11-25", "open": "176.20", "high": "178.05", "low": "175.60", "close": "177.84", "volume": 54210911 },
    { "sessionDate": "2025-11-26", "open": "177.90", "high": "179.30", "low": "177.10", "close": "178.65", "volume": 47120530 },
    { "sessionDate": "2026-11-24", "open": "223.40", "high": "225.00", "low": "222.95", "close": "224.10", "volume": 51873220 }
  ]
}
```

(Exemplul este scurtat la 3 bare din ~252.) Un Stock listat azi întoarce
`"bars": []` și `"lastBarDate": null`. Erori: `400 invalid_range`, `401`, `404`, `429`, `503`.

#### `GET /v1/watchlists` — `listMyWatchlists`

Doar Watchlist-urile cu `owner_subject` = `sub` din token, ordonate după
`createdAt` crescător; `limit` 1–50.

```json
{
  "watchlists": [
    { "watchlistId": "5b0c7e1a-8f2d-4c55-9a61-2f0d4b9e7c31", "name": "My Watchlist", "itemCount": 2, "createdAt": "2026-10-02T08:15:00Z" }
  ],
  "nextCursor": null
}
```

Gol: `{"watchlists": [], "nextCursor": null}`.

#### `GET /v1/watchlists/{watchlistId}` — `getWatchlist`

Se citește din liderul de scriere (read-your-writes, Lab. 4). Elementele sunt
ordonate după `addedAt` descrescător; maxim 50, fără paginare.

```json
{
  "watchlistId": "5b0c7e1a-8f2d-4c55-9a61-2f0d4b9e7c31",
  "name": "My Watchlist",
  "itemCount": 2,
  "createdAt": "2026-10-02T08:15:00Z",
  "items": [
    {
      "symbol": "TSLA",
      "name": "Tesla, Inc.",
      "active": true,
      "delistedOn": null,
      "addedAt": "2026-11-20T16:40:05Z",
      "quote": { "price": "338.12", "currency": "USD", "providerTime": "2026-11-25T14:20:00Z", "freshness": "stale", "ageSeconds": 2520, "previousClose": "344.80", "change": "-6.68", "changePercent": "-1.94" }
    },
    {
      "symbol": "AAPL",
      "name": "Apple Inc.",
      "active": true,
      "delistedOn": null,
      "addedAt": "2026-10-02T08:16:44Z",
      "quote": { "price": "227.48", "currency": "USD", "providerTime": "2026-11-25T14:47:00Z", "freshness": "delayed", "ageSeconds": 900, "previousClose": "224.10", "change": "3.38", "changePercent": "1.51" }
    }
  ]
}
```

Gol: `"itemCount": 0, "items": []`. Watchlist-ul altui Utilizator →
`404 watchlist_not_found`, la fel ca un ID inexistent.

#### `POST /v1/watchlists/{watchlistId}/items` — `addWatchlistItem`

```http
POST /v1/watchlists/5b0c7e1a-8f2d-4c55-9a61-2f0d4b9e7c31/items
Authorization: Bearer <access-token>
Content-Type: application/json

{ "symbol": "MSFT" }
```

`201 Created`, `Location: /v1/watchlists/5b0c7e1a-8f2d-4c55-9a61-2f0d4b9e7c31`:

```json
{
  "symbol": "MSFT",
  "name": "Microsoft Corporation",
  "active": true,
  "delistedOn": null,
  "addedAt": "2026-11-25T15:03:12Z",
  "quote": { "price": "418.92", "currency": "USD", "providerTime": "2026-11-25T14:47:00Z", "freshness": "delayed", "ageSeconds": 900, "previousClose": "421.30", "change": "-2.38", "changePercent": "-0.56" }
}
```

**Idempotență:** dacă MSFT era deja în listă, răspunsul este `200` cu același
corp și `addedAt` inițial. Perechea (Watchlist, Stock) este unică (Lab. 3), deci
o reîncercare după un răspuns pierdut nu creează un dublu. Succesul se trimite
doar după scrierea confirmată în lider.

Ordinea verificărilor (Lab. 3): token → format → proprietar → Stock activ și loc
în listă → scriere.

| Caz | Răspuns |
| --- | --- |
| Corp cu `addedAt` sau alt câmp necunoscut | `400 unknown_field` |
| `symbol: "msft"` | `400 invalid_symbol` |
| Watchlist inexistent sau al altcuiva | `404 watchlist_not_found` |
| Stock delistat sau necunoscut | `422 stock_not_supported` |
| Deja 50 de Stocks | `422 watchlist_full` |
| Scriere neconfirmată | `503 change_not_confirmed`; reîncercarea este sigură |

#### `DELETE /v1/watchlists/{watchlistId}/items/{symbol}` — `removeWatchlistItem`

`204 No Content`, și atunci când Stock-ul nu era în listă: rezultatul dorit
(„nu este în listă”) e deja adevărat, deci reîncercarea e sigură. `404` apare
doar pentru un Watchlist care nu e vizibil acestui Utilizator.

### 2.4 Politici API comune

**Versiuni.** Versiunea majoră stă în cale: `/v1/…`.

- *Compatibilă (rămâne în v1):* adăugarea câmpului opțional `marketCap` în
  StockSummary, sau a unei valori noi pentru `freshness`. Clienții ignoră
  câmpurile necunoscute și tratează o valoare `freshness` necunoscută ca
  `unavailable`, ceea ce e documentat în OpenAPI.
- *Incompatibilă (cere `/v2`):* schimbarea `price` din șir zecimal în număr,
  redenumirea `providerTime` sau schimbarea sensului lui `delayed`. `/v1` rămâne
  activ până când utilizarea lui măsurată scade, iar data retragerii e anunțată.

**Autentificare.** Token Bearer semnat, cu expirare, în antetul `Authorization`,
verificat local la fiecare cerere (Lab. 3). Proprietarul este `sub` din token.
API-ul nu acceptă niciodată un ID de Utilizator în cale, interogare sau corp.
Pentru fiecare operație pe Watchlist, serverul verifică `owner_subject = sub`.
Același `404` pentru „nu există” și „nu este al tău” nu dezvăluie existența
listei (OWASP BOLA). Datele de piață cer și ele autentificare (Lab. 3), dar nu
verifică proprietarul, fiind publice.

**Paginare.** Cursor opac pentru listele care pot crește (`/v1/stocks`,
`/v1/watchlists`): `limit` cu valoare implicită și maximă, ordine stabilă cu
departajare după `symbol` sau `watchlistId`, `nextCursor: null` la final, iar o
listă goală întoarce tot `200`. Cursorul codifică poziția și o amprentă a
filtrelor. Cu alte filtre este respins cu `400 invalid_cursor`. Fiecare pagină
verifică din nou autentificarea și proprietarul. Listele mărginite prin regula
produsului nu au cursor: tendințe ≤ 25, elementele unui Watchlist ≤ 50,
istoric ≤ 1,260 de bare.

**Limite de frecvență (per `sub`):**

| Operații | Limită | Motiv |
| --- | --- | --- |
| `GET …/price` | 120 / minut | Cererea normală e 60/min (o dată pe secundă); permite 2 file deschise |
| Alte citiri | 300 / minut | Overview, Filter, Search, History (Lab. 2) sunt cu mult sub această valoare |
| `POST` / `DELETE` pe Watchlist | 30 / minut | Modificările sunt rare |

Peste limită: `429 rate_limited` cu `Retry-After: <secunde>`. Clientul:

1. oprește interogarea periodică pentru acel endpoint și **nu** reîncearcă
   înainte de `Retry-After`, la care adaugă un jitter aleator de 0–1 s;
2. păstrează pe ecran ultima valoare, cu ora furnizorului și mesajul
   „Actualizare întârziată”, nu un preț prezentat ca actual;
3. pentru o modificare de Watchlist, arată „Prea multe modificări, încearcă din
   nou în N s” și nu raportează succes.

### 2.5 Integrările Collector-ului (server, nu client)

Market Data Collector nu expune endpoint-uri pentru Web App. Apelurile lui sunt
integrări server-la-server, cu cheia API a serverului (Lab. 3):

| Integrare | Când | Ce scrie |
| --- | --- | --- |
| Collector → Provider: ultimele prețuri, loturi de 100 de simboluri | La 30 s în sesiune | LatestPrice (scriere condiționată pe `provider_time`), SyncRun |
| Collector → Provider: bare zilnice + închidere | O dată după 16:15 ET | DailyBar, SyncRun |
| Collector → Provider: date de referință + split-uri | Noaptea | Stock, Split, SyncRun |
| Collector → Provider: calendar bursier | Lunar | TradingSession, SyncRun |
| Collector → Redis: încărcare în avans (Lab. 4, 3.3) | 09:20–09:31 ET, după recuperare | Chei `price:v1:*`, `history:v1:*` |

Răspunsurile `429`/timeout ale furnizorului devin `outcome = rate_limited` /
`timed_out` și `not_before` în SyncRun. Clientul nu le vede direct, ci doar prin
`freshness`.

## 3. OpenAPI generat din cod

Framework: **FastAPI 0.121 + Pydantic 2.12**, Python ≥ 3.12, dependențe gestionate cu `uv`.

```sh
cd SD/lab-5/api
uv sync                              # instalează dependențele din uv.lock
uv run python generate_openapi.py    # scrie openapi.json și openapi.yaml
uv run pytest                        # testele contractului
uv run uvicorn app.main:app          # Swagger UI la http://127.0.0.1:8000/docs
```

Ieșirea comenzii de generare:

```text
OpenAPI 3.1.0: 10 paths, 10 operations -> openapi.json, openapi.yaml
```

**Ce definește sursa:**

- rutele cu `operationId`, `tags`, `summary` și ordonarea în `description`;
- modelele de răspuns (camelCase prin `alias_generator=to_camel`) și modelul de
  intrare `AddWatchlistItem` cu `extra="forbid"`;
- validarea: `pattern` pentru simbol și zecimale, `ge`/`le` pentru `limit`, enum
  pentru filtre și `range`, UUID pentru `watchlistId`;
- erorile: `Error` comun, declarat pe fiecare operație cu un exemplu, și handler-e
  care transformă orice eroare de validare în `400` cu `code` stabil;
- autentificarea: schema `bearerAuth` (HTTP Bearer), cerută global;
- exemplele: pagină filtrată, căutare, listă goală, preț `stale` și
  `unavailable`, Watchlist gol, adăugare.

**Straturile codului:** `api/` (HTTP) → `services/` (operații) → `schemas/` (mesaje JSON);
`core/` este folosit de toate. Rutele nu conțin reguli de produs. Regula de
proprietar stă în `WatchlistService`, care este construit pentru `sub`-ul din
token, ca în Lab. 3. Autentificarea se aplică o singură dată, pe routerul `/v1`.

**Stub-urile sunt marcate:** fiecare metodă de serviciu aruncă
`NotImplementedError("<operationId> is a Lab 5 stub")`, servit ca
`501 not_implemented`. Verificarea token-ului este și ea un stub care întoarce
un subiect fix (comentariu `STUB (Lab 5)` în `current_subject`).

**Nepotriviri găsite și corectate în sursă (apoi am regenerat):**

| Nepotrivire | Cauză | Corectare |
| --- | --- | --- |
| Fiecare operație avea un răspuns `422 HTTPValidationError` | Implicit în FastAPI | Handler pentru `RequestValidationError` → `400`; `422` și schemele lui eliminate din document în `install_openapi()` (rămâne doar `422 stock_not_supported` la adăugare) |
| `nextCursor: null` și `price: null` dispăreau din exemple | `get_openapi()` elimină toate valorile `null` | `install_openapi()` repune exemplele exact cum sunt declarate în sursă |
| Validarea nu putea fi verificată | Stub-ul de token arunca `501` înaintea validării | Stub-ul întoarce un subiect fix, marcat clar |
| Schema de securitate se numea `HTTPBearer` | Numele implicit | `scheme_name="bearerAuth"` |

**Verificare la rulare** (`uv run pytest`, 29 de teste cu `TestClient`, fără server). Cazurile principale:

```text
401 GET  /v1/stocks                          authentication_required
400 GET  /v1/stocks?limit=500                invalid_limit
400 GET  /v1/stocks/aapl                     invalid_symbol
400 GET  /v1/stocks/AAPL/history?range=2w    invalid_range
400 GET  /v1/watchlists/not-a-uuid           invalid_watchlist_id
400 POST /v1/watchlists/{id}/items  {"symbol":"MSFT","addedAt":"x"}   unknown_field
400 POST /v1/watchlists/{id}/items  {bad                              invalid_json
400 GET  /v1/stocks?sector=crypto            invalid_sector
501 GET  /v1/stocks/AAPL/price               not_implemented (stub)
```

**Verificare în vizualizator (Swagger UI):** am comparat lista de operații cu
inventarul din secțiunea 2 (10 din 10) și am deschis exemplele `filtered`,
`empty` și eroarea `400` pentru `listStocks`. Swagger UI (servit de aplicație
la `/docs`) a încărcat documentul fără erori de schemă.

![Swagger UI — lista operațiilor](assets/swagger-overview.jpg)

![listStocks — pagină filtrată și eroarea 400](assets/swagger-liststocks-filtered-and-400.jpg)

![listStocks — rezultat gol](assets/swagger-liststocks-empty.jpg)

## 4. Fluxul clientului

```text
Open trending Stocks -> open one Stock for more market data -> add it to Watchlist
```

Toate cererile merg la `https://api.dashboard.example`, cu
`Authorization: Bearer <access-token>`.

| Pas | Ecran | Endpoint | Când |
| --- | --- | --- | --- |
| 1 | Tendințe | `GET /v1/stocks/trending?limit=10` | La deschiderea ecranului; reîmprospătare la 30 s |
| 2 | Detalii Stock | `GET /v1/stocks/NVDA` | La deschidere |
| 3 | Detalii Stock | `GET /v1/stocks/NVDA/history?range=1y` | La deschidere, în paralel cu 2 |
| 4 | Detalii Stock | `GET /v1/watchlists` | La deschidere, în paralel cu 2; o singură dată pe sesiune |
| 5 | Detalii Stock | `GET /v1/watchlists/{watchlistId}` | După 4, ca butonul să știe dacă NVDA e deja în listă |
| 6 | Detalii Stock | `GET /v1/stocks/NVDA/price` | La fiecare 1 s cât timp ecranul e deschis |
| 7 | Detalii Stock | `POST /v1/watchlists/{watchlistId}/items` `{"symbol":"NVDA"}` | La apăsarea „Adaugă în Watchlist” |

```mermaid
sequenceDiagram
    actor User as Utilizator
    participant Web as Web App
    participant API as Dashboard API

    User->>Web: Deschide Tendințe
    Web->>API: GET /v1/stocks/trending?limit=10
    API-->>Web: 200, NVDA rank 1, AMD, AAPL
    User->>Web: Alege NVDA
    par Datele ecranului de detalii
        Web->>API: GET /v1/stocks/NVDA
        API-->>Web: 200 StockDetail
    and
        Web->>API: GET /v1/stocks/NVDA/history?range=1y
        API-->>Web: 200 PriceHistory
    and
        Web->>API: GET /v1/watchlists
        API-->>Web: 200, My Watchlist 5b0c7e1a
        Web->>API: GET /v1/watchlists/5b0c7e1a
        API-->>Web: 200, NVDA nu este în listă
    end
    loop La fiecare 1 s cât ecranul e deschis
        Web->>API: GET /v1/stocks/NVDA/price
        API-->>Web: 200 PriceQuote cu freshness
    end
    User->>Web: Adaugă în Watchlist
    Web->>API: POST /v1/watchlists/5b0c7e1a/items, symbol NVDA
    alt Adăugat
        API-->>Web: 201 WatchlistItem
        Web-->>User: Butonul devine În Watchlist
    else Deja în listă
        API-->>Web: 200 WatchlistItem
        Web-->>User: Butonul devine În Watchlist
    else Scriere neconfirmată
        API-->>Web: 503 change_not_confirmed
        Web-->>User: Modificarea nu a putut fi confirmată, reîncearcă
    end
```

**Cererile și răspunsurile principale:**

```http
GET https://api.dashboard.example/v1/stocks/trending?limit=10
Authorization: Bearer <access-token>
Accept: application/json
```

→ `200` cu TrendingList (exemplul din 2.3). Utilizatorul alege NVDA:

```http
GET https://api.dashboard.example/v1/stocks/NVDA
GET https://api.dashboard.example/v1/stocks/NVDA/history?range=1y
GET https://api.dashboard.example/v1/watchlists
GET https://api.dashboard.example/v1/watchlists/5b0c7e1a-8f2d-4c55-9a61-2f0d4b9e7c31
GET https://api.dashboard.example/v1/stocks/NVDA/price
```

→ StockDetail, PriceHistory, WatchlistList și Watchlist (fără NVDA), ca în 2.3,
apoi PriceQuote în fiecare secundă:

```json
{ "price": "141.06", "currency": "USD", "providerTime": "2026-11-25T14:47:00Z", "freshness": "delayed", "ageSeconds": 900, "previousClose": "135.20", "change": "5.86", "changePercent": "4.33" }
```

Adăugarea:

```http
POST https://api.dashboard.example/v1/watchlists/5b0c7e1a-8f2d-4c55-9a61-2f0d4b9e7c31/items
Authorization: Bearer <access-token>
Content-Type: application/json

{ "symbol": "NVDA" }
```

```json
{
  "symbol": "NVDA",
  "name": "NVIDIA Corporation",
  "active": true,
  "delistedOn": null,
  "addedAt": "2026-11-25T15:04:40Z",
  "quote": { "price": "141.06", "currency": "USD", "providerTime": "2026-11-25T14:47:00Z", "freshness": "delayed", "ageSeconds": 900, "previousClose": "135.20", "change": "5.86", "changePercent": "4.33" }
}
```

Dacă Utilizatorul deschide apoi Watchlist-ul, `GET /v1/watchlists/{id}` include
NVDA (read-your-writes, citire din lider).

**Ce afișează UI-ul:**

| Situație | Tendințe | Detalii Stock | Adaugă în Watchlist |
| --- | --- | --- | --- |
| Încărcare | Rânduri schelet (skeleton) | Schelet pentru antet și grafic | Butonul arată „Se adaugă…” și e dezactivat |
| Succes | Lista ordonată, cu preț, `changePercent` și eticheta de vechime | Preț cu „Întârziat ~15 min, 09:47 ET”; graficul pe 1 an; butonul „Adaugă” sau „În Watchlist” | `201`/`200`: butonul devine „În Watchlist”; succesul apare **după** răspuns, nu optimist |
| Listă goală | „Nicio Acțiune în tendințe încă, datele apar după primele tranzacții ale sesiunii” | `bars: []` → „Istoric indisponibil pentru acest Stock” | — |
| Preț vechi | Rând cu avertisment, dar fără excludere | `stale` → „Date întârziate, ultima actualizare HH:MM ET”; `unavailable` → „Preț indisponibil”, nu 0.00 | — |
| `401` | Trimite la autentificare | La fel | La fel; după autentificare, Utilizatorul repetă acțiunea |
| `404` | — | „Stock necunoscut” | `watchlist_not_found` → reîncarcă lista de Watchlist-uri |
| `422` | — | — | `stock_not_supported` → „Acest Stock nu poate fi adăugat”; `watchlist_full` → „Watchlist-ul are deja 50 de Stocks” |
| `429` | Ultima listă, „Actualizare întârziată”; reia după `Retry-After` | Ultimul preț cu ora furnizorului; interogarea se oprește până la `Retry-After` | „Prea multe modificări, încearcă din nou în N s” |
| `503` sau rețea | „Tendințele nu pot fi încărcate acum” + „Reîncearcă” | Prețul: „Preț indisponibil momentan, reîncearcă”; graficul și antetul eșuează independent | „Modificarea nu a putut fi confirmată, reîncearcă”; reîncercarea e sigură (idempotent) |

Surse: [Lecția 6](../../lectures/lecture-06-api-design-and-data-modeling-ro.md),
[FastAPI — OpenAPI](https://fastapi.tiangolo.com/tutorial/first-steps/),
[OpenAPI 3.1](https://spec.openapis.org/oas/v3.1.0.html),
[RFC 9110 — 422](https://www.rfc-editor.org/rfc/rfc9110.html#name-422-unprocessable-content),
[RFC 6585 — 429](https://www.rfc-editor.org/rfc/rfc6585.html#section-4),
[Google AIP-158 — Pagination](https://google.aip.dev/158),
[OWASP API1:2023 — BOLA](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/),
[Mermaid — ER diagrams](https://mermaid.js.org/syntax/entityRelationshipDiagram.html).

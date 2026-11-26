# Personal Investment Dashboard — Traseul de citire scalat

Soluție pentru Laboratorul 4, aplicând metoda din Lecția 5:

```text
încărcarea și capacitatea date
  -> numărul de instanțe ale serviciului și de replici de citire
  -> rutarea cererilor
  -> unde stă starea necesară
  -> două citiri publice cu L1 + Redis
  -> ce vede Utilizatorul la date vechi, lipsă sau la defectare
```

## 0. Ce preiau și ce schimb față de laboratoarele 2 și 3

Cerințele de calitate din Laboratorul 2 rămân aceleași: Stock price p95 ≤ 500 ms,
vechime ≤ 20 min fără avertisment, citiri monotone, read-your-writes pentru
Watchlist, furnizor → citibil p99 ≤ 60 s. Limita sistemului din Laboratorul 3
rămâne aceeași: citirile nu cheamă niciodată Market Data Provider, doar Market Data
Collector vorbește cu el.

| Nr. | Decizie din Laboratorul 3 | Ce schimb aici | De ce |
| --- | --- | --- | --- |
| S1 | Marjă de capacitate 10% (Laboratorul 2) | 20% pentru acest laborator | Valoarea este dată în enunț |
| S2 | „Fără cache separat în acest laborator” | Adaug **L1 în memoria fiecărei instanțe + Redis** pentru Stock price și History | Aceleași date publice sunt citite de mulți Utilizatori; enunțul cere cache |
| S3 | O singură copie a Dashboard Database | **O bază de date logică**: un lider de scriere + 3 replici de citire asincrone | Un nod servește doar 400 RPS de citiri publice, iar ținta este 720 RPS |
| S4 | Read-your-writes pentru Watchlist garantat de copia unică | Citirile și scrierile Watchlist și ale conturilor merg **numai la lider** | Replicile pot rămâne în urmă; regula din Laboratorul 2 rămâne neschimbată |
| S5 | Citiri monotone garantate de copia unică | Garanție nouă în Web App (secțiunea 3.3) | Replicile și copiile L1 pot avea, pentru scurt timp, versiuni diferite ale aceluiași preț |
| S6 | Market Data Collector scrie în Dashboard Database | Scrie **numai în lider**; tot el face încărcarea în avans a cache-ului | Este deja o singură instanță cu program propriu, deci încărcarea nu se dublează |

**Denumire.** Enunțul numește „Market Data Store” stocarea datelor de piață. În
proiectarea mea, aceasta este partea de date de piață din **Dashboard Database**:
o singură stocare logică, ca în Laboratorul 3. Replicile copiază toată baza de
date, dar aplicația le trimite numai citiri publice de date de piață.

## 1. Scalează serviciul și rutează cererile

### 1.1 Numărul de instanțe Dashboard Application

```text
ținta cu marjă      = 600 RPS x 1.20 = 720 RPS

pentru încărcare    = ceil(720 / 250) = ceil(2.88) = 3 instanțe   (3 x 250 = 750 RPS)

cu 3 și pierderea uneia: 2 x 250 = 500 RPS < 720   -> nu ajunge
cu 4 și pierderea uneia: 3 x 250 = 750 RPS >= 720  -> ajunge

minim = 4 instanțe pregătite
```

Trei instanțe acoperă ținta, iar a patra există ca ținta să fie atinsă și după
oprirea uneia.

- Cele 250 RPS sunt valabile numai cu resursele din testul de încărcare (exemplul
  HPA din Lecția 5): `requests: cpu 500m, memory 512Mi`, `limits: cpu 1,
  memory 1Gi`. Dacă schimb resursele, trebuie să repet testul.
- HPA: `minReplicas: 4` (vine din calculul de mai sus, nu din ținta CPU),
  `maxReplicas: 8`, ținta CPU 60%. HPA poate adăuga instanțe, dar nu sub 4.
- Calculul nu presupune nicio valoare găsită în cache (enunțul).
- Cele 600 RPS sunt doar citirile Stock price. La 3,000 de Utilizatori,
  Laboratorul 2 dă în total 1,030 RPS la deschiderea pieței, inclusiv Overview,
  Filter, Search, History și Watchlist. Aceste cereri au alt cost, care trebuie
  măsurat separat (secțiunea 5).

### 1.2 Distribuirea traficului: L7, round robin

**Nivelul: L7 (HTTP).**

- Web App cere prețul **o dată pe secundă** pe aceeași conexiune HTTPS, care
  rămâne deschisă (keep-alive / HTTP/2). Un distribuitor L4 alege instanța o
  singură dată, la deschiderea conexiunii. Toate cererile acelui Utilizator ar
  ajunge apoi la aceeași instanță, chiar dacă alta e mai liberă sau a fost
  adăugată de HPA. L7 alege **pentru fiecare cerere HTTP**.
- L7 termină TLS și poate verifica `GET /ready` prin HTTP. O instanță care
  pornește sau nu ajunge la nicio replică nu primește cereri noi.

**Metoda: round robin.** Enunțul spune că cererile Stock price au costuri
similare, iar ele sunt 75.8% din trafic. Instanțele sunt identice (aceleași
resurse) și fără stare locală necesară (1.3). De aceea nu am nevoie de afinitate
(hash după IP), iar numărul de conexiuni (least connections) nu spune mare lucru
când conexiunile sunt lungi și refolosite.

**Limita principală.** Round robin numără cereri, nu muncă. O instanță care încă
trece de `/ready`, dar a devenit lentă (pauză GC, vecin zgomotos pe nod), primește
în continuare 1/4 din cereri, iar p95 crește pentru acea pătrime de trafic. La fel,
o cerere History sau Overview, care e mai scumpă, contează cât o cerere de preț.
Ce urmăresc: p95 per instanță. Dacă una rămâne în urmă constant, o scot din rutare
și analizez cauza.

**Ce rulează distribuitorul.** Un container nou, **Load Balancer** (de exemplu
NGINX sau Ingress-ul gestionat al clusterului). El însuși trebuie să nu fie un
singur punct de defectare, deci presupun un serviciu gestionat cu redundanță
proprie sau două instanțe în spatele unei adrese comune.

`/ready` verifică doar că procesul a pornit, că are calendarul bursier încărcat și
că ajunge la cel puțin o replică de citire. **Nu verifică Redis.** Dacă Redis cade,
toate instanțele ar deveni nepregătite simultan, deși pot servi din replici
(Lecția 5, secțiunea 4).

### 1.3 Ce stare trebuie să rămână după pierderea unei instanțe

Fiecare instanță Dashboard Application procesează cererile fără stare locală
necesară între cereri. Orice cerere poate ajunge la orice instanță pregătită.

| Stare | Unde stă | Dacă o instanță se oprește |
| --- | --- | --- |
| Conturi, Watchlist-uri | Dashboard Database, lider (replicat) | Altă instanță le citește din lider |
| Prețuri acceptate, ora furnizorului, istoric, starea sincronizării | Dashboard Database, scrise de Collector în lider, citite din replici | Neafectate |
| Token-ul de sesiune | În browser (Web App) | Orice instanță îl verifică local (Laboratorul 3) |
| Cheia de semnare a token-ului | Secret de configurare, același pentru toate instanțele | Neafectată; nu există „sesiune” în memoria unei instanțe |
| **Poate rămâne doar în memorie:** | | |
| Copii L1 (prețuri, History) | Memoria instanței | Se pierd; următoarea cerere citește Redis sau replica |
| Câmpurile și identitatea verificată pentru cererea curentă | Memoria instanței | Cererea în curs eșuează; Web App reîncearcă citirea la altă instanță |
| Calendarul bursier încărcat | Memoria instanței | Se reîncarcă din bază la pornire |
| Conexiuni către replici, lider și Redis | Memoria instanței | Se redeschid |

O modificare de Watchlist întreruptă de oprirea instanței are rezultat
necunoscut. Se aplică regula din Laboratorul 3: nu se afișează succes. Perechea
(W, Stock) este unică, deci reîncercarea Utilizatorului nu creează un dublu.

**Redis nu este stare durabilă.** Poate fi gol oricând, iar Dashboard Database
poate reconstrui tot ce conține.

## 2. Scalează Market Data Store

### 2.1 Numărul de replici de citire

Liderul nu intră în capacitatea pentru citirile publice (enunțul). Calculez ca
pentru instanțe, fără cache:

```text
pentru încărcare    = ceil(720 / 400) = ceil(1.8) = 2 replici   (800 RPS)

cu 2 și pierderea uneia: 1 x 400 = 400 RPS < 720   -> nu ajunge
cu 3 și pierderea uneia: 2 x 400 = 800 RPS >= 720  -> ajunge

aleg 3 replici de citire + 1 lider = 4 noduri ale bazei de date
```

Enunțul cere toleranța la pierdere doar pentru instanțele Dashboard. Am aplicat
aceeași regulă și replicilor: o replică oprită este un eveniment obișnuit, iar
bugetul de ~8 min 30 s din orele de tranzacționare (Laboratorul 2) nu suportă o
jumătate din citirile de preț respinse până la înlocuirea ei. Minimul strict
este 2 replici.

### 2.2 Cum ajung datele la lider și la replici

- **Un singur lider, replicare asincronă din jurnal** (de exemplu PostgreSQL
  WAL streaming). Collector-ul scrie loturile de prețuri numai în lider, cu
  scrierea condiționată din Laboratorul 3 („numai dacă ora furnizorului este mai
  nouă”). Liderul confirmă, apoi replicile aplică schimbarea.
- **Întârzierea replicilor:** o replică cu întârziere peste 5 s iese din grupul
  de citire al aplicației până recuperează.
- **Bugetul furnizor → citibil (p99 ≤ 60 s, Laboratorul 2):** sincronizare la
  30 s + întârzierea replicii ≤ 5 s + cache ≤ 10 s (3.1) = **≤ 45 s**. Rămâne
  în limită.
- **Watchlist (S4):** citiri și scrieri numai la lider. Pentru o modificare de
  Watchlist, liderul așteaptă confirmarea unei replici înainte de succes
  (`synchronous_commit` per tranzacție). Astfel, după preluarea rolului de lider
  de către o replică, o modificare confirmată nu se pierde. Scrierile de prețuri
  rămân asincrone: un lot pierdut este refăcut la următoarea rulare de 30 s.
- **Liderul se oprește:** o replică preia rolul (failover gestionat). Între timp,
  Collector-ul nu poate scrie, iar loturile se reiau la rularea următoare.
  Modificările de Watchlist întorc 503. Citirile publice continuă din replici și
  din cache, iar prețurile îmbătrânesc vizibil, cu etichetele din Laboratorul 2.
- **Toate replicile se opresc:** citirile publice **nu** se mută pe lider. Ele
  ar consuma capacitatea rezervată scrierilor și Watchlist-ului. Rezultatul e
  definit în secțiunea 3.

### 2.3 Diagrama Container actualizată

```mermaid
flowchart LR
    user["Utilizator autentificat<br/>Persoană"]
    provider["Market Data Provider<br/>Sistem extern"]

    subgraph dashboard["Personal Investment Dashboard"]
        web["Web App<br/>Aplicație în browser"]
        lb["Load Balancer<br/>L7, termină TLS, round robin<br/>între instanțele pregătite"]

        subgraph apps["Dashboard Application — 4 instanțe pregătite, min HPA 4, max 8"]
            app1["Instanța 1<br/>L1 în memorie"]
            app2["Instanța 2<br/>L1 în memorie"]
            app3["Instanța 3<br/>L1 în memorie"]
            app4["Instanța 4<br/>L1 în memorie"]
        end

        redis[("Redis<br/>Cache comun L2, fără persistență<br/>price:v1:*, history:v1:*")]
        collector["Market Data Collector<br/>O singură instanță<br/>Sincronizare + încărcare în avans a cache-ului"]

        subgraph db["Dashboard Database — Market Data Store, o bază logică"]
            leader[("Lider de scriere<br/>Date de piață acceptate,<br/>conturi, Watchlist-uri")]
            r1[("Replică de citire 1")]
            r2[("Replică de citire 2")]
            r3[("Replică de citire 3")]
            leader -->|"Replicare asincronă din jurnal"| r1
            leader -->|"Replicare asincronă din jurnal"| r2
            leader -->|"Replicare asincronă din jurnal"| r3
        end

        web -->|"HTTPS, JSON, token de sesiune"| lb
        lb -->|"Fiecare cerere la o instanță pregătită"| app1
        lb --> app2
        lb --> app3
        lb --> app4

        app1 -->|"GET / SET cu EX pentru prețuri și History"| redis
        app2 --> redis
        app3 --> redis
        app4 --> redis

        app1 -->|"Citiri publice: preț, History, catalog"| r1
        app2 --> r2
        app3 --> r3
        app4 -->|"Fiecare instanță folosește oricare replică sănătoasă"| r1

        app1 -->|"Conturi, citiri și scrieri Watchlist"| leader
        app2 --> leader
        app3 --> leader
        app4 --> leader

        collector -->|"Scrie loturi validate, scriere condiționată"| leader
        collector -->|"Citește pentru încărcarea în avans"| r1
        collector -->|"SET cu EX înainte de deschidere și după recuperare"| redis
    end

    user -->|"Folosește Dashboard-ul în browser"| web
    collector -->|"Cere date cu cheia API a serverului"| provider
```

Săgețile către replici sunt simplificate: fiecare instanță are un grup de
conexiuni către **toate** replicile sănătoase și scoate din el o replică
oprită sau cu întârziere peste 5 s.

| Container nou sau schimbat | Responsabilitate |
| --- | --- |
| **Load Balancer** | Termină HTTPS, verifică `/ready`, trimite fiecare cerere la o instanță pregătită prin round robin |
| **Dashboard Application** (4+ instanțe) | Aceeași aplicație din Laboratorul 3; are acum L1 și folosește Redis; citiri publice din replici, Watchlist din lider |
| **Redis** | Cache comun L2 pentru două citiri publice; poate fi gol sau oprit fără pierdere de date |
| **Dashboard Database** | Lider pentru scrieri și citiri care cer ultima valoare (Watchlist, conturi); 3 replici pentru citirile publice |
| **Market Data Collector** | Neschimbat ca rol; scrie numai în lider; are în plus sarcina de încărcare în avans a cache-ului (3.3) |

## 3. Pune în cache două citiri publice

Am ales **Stock price** (obligatoriu) și **History**. Ambele returnează același
rezultat pentru orice Utilizator, iar cheia și valoarea nu conțin identitatea,
token-ul sau conținutul unui Watchlist. Verificarea token-ului se face înainte de
cache, la fiecare cerere, ca în Laboratorul 3.

Am folosit două reguli de actualitate diferite: **TTL simplu** pentru preț și
**stale-while-revalidate** pentru History.

### 3.1 Cazul 1 — Stock price (TTL simplu)

**Munca repetată eliminată.** 600 RPS de citiri de preț înseamnă cereri pentru
același set mic de ~6,000 de valori (sub 0.5 MiB, Laboratorul 2). Un Stock popular
precum AAPL este cerut de sute de Utilizatori în fiecare secundă și primește
același rând din bază. Overview și Watchlist cer prețurile prin același
PriceService, deci folosesc același cache. O valoare nouă apare cel mult o dată
la 30 s (sincronizarea).

| Decizie | Contract |
| --- | --- |
| Cheie și valoare | Cheie `price:v1:{symbol}`, ex. `price:v1:AAPL`. Valoare JSON: `symbol`, `price`, `currency`, `provider_time` (ora furnizorului), `accepted_at` (ora salvării de către Collector), `cached_at`. **Fără** ID de Utilizator, token sau Watchlist. Eticheta („Întârziat ~15 min”, avertisment, „Preț indisponibil”, „La închidere”) **nu** se stochează: PriceService o calculează la fiecare răspuns din `provider_time` și ora curentă |
| Sursă | Tabelul celor mai recente prețuri acceptate din Dashboard Database, citit dintr-o replică |
| Durată de viață L1 | **2 s** pe instanță. Copia L1 se folosește numai dacă și `now - cached_at ≤ 10 s` |
| Actualitate | **TTL simplu, fără date învechite din cache.** Copia e actuală cât timp `now - cached_at ≤ 10 s`. Redis `EX 10`. După 10 s, copia nu mai e folosită deloc; se citește sursa |
| Rezultat la defectare | Vezi tabelul de mai jos |

**De ce TTL simplu și nu stale-while-revalidate:** prețul e citit în fiecare
secundă, are cea mai strictă țintă de latență și consumă din bugetul de 60 s
furnizor → citibil. O citire din replică e ieftină (un rând), iar replicile sunt
dimensionate pentru 0% valori găsite în cache. Nu câștig nimic servind o copie
mai veche de 10 s.

**Vechimea copiei nu este vechimea prețului.** O copie cu `cached_at` acum o
secundă poate conține un `provider_time` vechi de 40 de minute, dacă Collector-ul
s-a oprit. Regula de 20/60 min din Laboratorul 2 se aplică pe `provider_time`, deci
cache-ul nu poate face ca un preț vechi să pară actual.

| Ce se defectează | Ce vede Utilizatorul |
| --- | --- |
| L1 pierde intrarea (repornire, evacuare) | Nimic vizibil; se citește Redis |
| Redis gol | Nimic vizibil; se citește replica, apoi se completează Redis și L1 |
| Redis indisponibil (timeout 50 ms) | Nimic vizibil; instanța nu mai încearcă Redis 5 s și citește replica direct, în limita accesului de rezervă (3.3) |
| O replică oprită | Nimic vizibil; grupul de conexiuni folosește celelalte două |
| Toate replicile oprite sau limita de rezervă epuizată, fără copie validă în cache | 503 → „Preț indisponibil momentan, reîncearcă”, nu 0.00 USD și nu „Stock necunoscut” (ca în Laboratorul 3). Dacă pagina avea deja un preț, îl păstrează cu „Neactualizat, ultima oră a furnizorului 09:47 ET” |
| Market Data Provider sau Collector oprit | Cache-ul și replicile funcționează, dar `provider_time` nu mai avansează: „Întârziat”, apoi avertisment după 20 min, „Preț indisponibil” după 60 min |

**Stock necunoscut.** Simbolul e verificat întâi ca format. Un simbol valid ca
format, dar inexistent, se pune în cache ca `{"status":"unknown","cached_at":...}`
cu `EX 60`. Astfel, cereri repetate pentru simboluri inventate nu ajung de fiecare
dată la replici.

```mermaid
sequenceDiagram
    actor User as Utilizator
    participant Web as Web App
    participant App as PriceService, instanța 2
    participant L1 as L1, memoria instanței 2
    participant Redis
    participant Replica as Replică de citire

    User->>Web: Pagina Stock AAPL este deschisă
    Web->>App: Cere prețul AAPL cu token-ul, prin Load Balancer
    Note over App: Token și format simbol verificate ca în Laboratorul 3

    alt A. Găsit în L1
        App->>L1: Caută price:v1:AAPL
        L1-->>App: Copie salvată acum 1 s, cached_at acum 4 s
        Note over App: Copie L1 sub 2 s și now - cached_at sub 10 s, deci actuală
    else B. Lipsă din L1, găsit în Redis
        App->>L1: Caută price:v1:AAPL
        L1-->>App: Lipsă
        App->>Redis: GET price:v1:AAPL
        Redis-->>App: JSON cu provider_time 14:47:00Z, cached_at acum 6 s
        App->>L1: Păstrează copia cel mult 2 s
    else C. Lipsă din L1 și din Redis, sursa răspunde
        App->>L1: Caută price:v1:AAPL
        L1-->>App: Lipsă
        App->>Redis: GET price:v1:AAPL
        Redis-->>App: nil
        App->>Replica: Citește ultimul preț acceptat AAPL, în limita de rezervă
        Replica-->>App: 227.48 USD, provider_time 14:47:00Z
        App->>Redis: SET price:v1:AAPL JSON EX 10
        App->>L1: Păstrează copia cel mult 2 s
    else D. Lipsă din L1 și Redis indisponibil, sursa răspunde
        App->>L1: Caută price:v1:AAPL
        L1-->>App: Lipsă
        App->>Redis: GET price:v1:AAPL
        Redis--xApp: Timeout după 50 ms
        Note over App: Nu mai încearcă Redis 5 s
        App->>Replica: Citește ultimul preț acceptat AAPL, în limita de rezervă
        Replica-->>App: 227.48 USD, provider_time 14:47:00Z
        App->>L1: Păstrează copia cel mult 2 s
    else E. Lipsă peste tot, sursa indisponibilă
        App->>L1: Caută price:v1:AAPL
        L1-->>App: Lipsă
        App->>Redis: GET price:v1:AAPL
        Redis-->>App: nil
        App->>Replica: Citește ultimul preț acceptat AAPL
        Replica--xApp: Eroare, timeout 300 ms sau limita de rezervă epuizată
        App-->>Web: 503 Preț indisponibil momentan, Retry-After 1
        Web-->>User: Preț indisponibil momentan, reîncearcă. Nu 0.00 USD
    end

    Note over App: A-D. Eticheta se calculează acum din provider_time, nu din cached_at
    App-->>Web: A-D. 227.48 USD, provider_time 14:47:00Z, Întârziat ~15 min
    Web-->>User: A-D. 227.48 USD, Întârziat ~15 min, ultima actualizare 09:47 ET
```

### 3.2 Cazul 2 — History (stale-while-revalidate)

**Munca repetată eliminată.** O citire History aduce multe rânduri: până la
1,638 de bare de 5 minute pentru 1 lună sau 1,260 de bare zilnice pentru 5 ani,
ajustate apoi pentru split-uri. Pentru un Stock popular, toți Utilizatorii care
deschid același interval primesc același grafic. Datele se schimbă doar la o
bară nouă de 5 minute (în sesiune) sau o dată pe zi (bare zilnice, split-uri).

| Decizie | Contract |
| --- | --- |
| Cheie și valoare | Cheie `history:v1:{symbol}:{range}`, `range` ∈ {`1d`, `5d`, `1m`, `3m`, `6m`, `1y`, `5y`} (aceleași intervale ca în Laboratorul 3). Valoare JSON: `symbol`, `range`, `interval` (`5m` sau `1d`), `split_adjusted`, `bars` [ora, deschidere, maxim, minim, închidere, volum], `last_bar_provider_time`, `cached_at`. **Fără** date ale Utilizatorului |
| Sursă | Barele intraday, barele zilnice și split-urile din Dashboard Database, citite dintr-o replică |
| Durată de viață L1 | **15 s** pe instanță, cel mult 500 de intrări (cele mai puțin folosite sunt evacuate). Limitele de actualitate se verifică pe `cached_at` și la L1 |
| Actualitate | **Stale-while-revalidate.** Intraday (`1d`–`1m`): actuală ≤ 60 s, învechită permisă 60 s – 5 min, expirare Redis `EX 300`. Zilnic (`3m`–`5y`): actuală ≤ 15 min, învechită permisă 15 – 60 min, `EX 3600`. Peste limita pentru date învechite, copia nu se folosește |
| Rezultat la defectare | Vezi tabelul de mai jos |

**De ce stale-while-revalidate aici:** o copie cu 1–5 minute mai veche ratează
cel mult o bară de 5 minute la capătul unui grafic de o zi sau o lună. Graficul
afișează ora ultimei bare, deci Utilizatorul vede vechimea. Citirea din sursă e
mai scumpă decât la preț, deci merită să nu aștepte Utilizatorul după ea.

**Actualizarea în fundal este limitată.** Pentru o cheie învechită, o singură
instanță face actualizarea: ia un drept temporar cu
`SET refresh:history:AAPL:1d <instanța> NX EX 10`. Celelalte instanțe servesc
copia învechită fără să citească sursa. O actualizare eșuată **nu** prelungește
limita pentru date învechite.

**Split-uri.** Job-ul de noapte pentru split-uri și barele zilnice de după
16:15 ET rescriu, prin încărcarea în avans (3.3), cheile `3m`–`5y` ale Stock-urilor
afectate. `SET` înlocuiește valoarea și TTL-ul, deci un grafic neajustat nu
rămâne în cache până la expirare.

| Ce se defectează | Ce vede Utilizatorul |
| --- | --- |
| L1 pierde intrarea | Nimic vizibil; se citește Redis |
| Redis gol sau indisponibil | Graficul apare după citirea din replică, puțin mai lent, în limita de rezervă |
| Actualizarea din fundal eșuează | Graficul vechi rămâne, cu „Se actualizează, date până la 09:45 ET”, cel mult până la limita pentru date învechite |
| Copia trece de limita pentru date învechite și sursa e indisponibilă | „Istoric indisponibil momentan, reîncearcă”. Nu se arată un grafic parțial ca fiind complet |
| Replicile oprite sau limita de rezervă epuizată, fără copie | La fel: „Istoric indisponibil momentan, reîncearcă” |

```mermaid
sequenceDiagram
    actor User as Utilizator
    participant Web as Web App
    participant App as HistoryService, instanța 3
    participant L1 as L1, memoria instanței 3
    participant Redis
    participant Replica as Replică de citire

    User->>Web: Deschide History AAPL, interval 1 zi
    Web->>App: Cere history AAPL 1d cu token-ul, prin Load Balancer

    alt A. Actuală în L1
        App->>L1: Caută history:v1:AAPL:1d
        L1-->>App: Copie cu cached_at acum 20 s
        App-->>Web: Bare până la 09:45 ET
        Web-->>User: Graficul zilei
    else B. Lipsă din L1, actuală în Redis
        App->>L1: Caută history:v1:AAPL:1d
        L1-->>App: Lipsă
        App->>Redis: GET history:v1:AAPL:1d
        Redis-->>App: JSON cu cached_at acum 40 s
        App->>L1: Păstrează copia cel mult 15 s
        App-->>Web: Bare până la 09:45 ET
        Web-->>User: Graficul zilei
    else C. Copie învechită permisă, actualizare în fundal
        App->>L1: Caută history:v1:AAPL:1d
        L1-->>App: Lipsă
        App->>Redis: GET history:v1:AAPL:1d
        Redis-->>App: JSON cu cached_at acum 3 min
        App-->>Web: Bare până la 09:45 ET, stare refreshing
        Web-->>User: Graficul cu Se actualizează, date până la 09:45 ET
        App->>Redis: SET refresh:history:AAPL:1d instanța-3 NX EX 10
        Redis-->>App: OK, această instanță actualizează
        App->>Replica: Citește barele AAPL de azi și split-urile
        alt Actualizarea reușește
            Replica-->>App: Bare până la 09:55 ET
            App->>Redis: SET history:v1:AAPL:1d JSON nou EX 300
            App->>L1: Păstrează copia nouă cel mult 15 s
        else Actualizarea eșuează
            Replica--xApp: Eroare sau timeout
            Note over App: Copia veche rămâne folosibilă doar până la 5 min de la cached_at. Dreptul de actualizare expiră în 10 s, apoi altă cerere reîncearcă
        end
    else D. Lipsă peste tot, sursa răspunde
        App->>L1: Caută history:v1:AAPL:1d
        L1-->>App: Lipsă
        App->>Redis: GET history:v1:AAPL:1d
        Redis-->>App: nil
        App->>Replica: Citește barele AAPL de azi, în limita de rezervă
        Replica-->>App: Bare până la 09:45 ET
        App->>Redis: SET history:v1:AAPL:1d JSON EX 300
        App->>L1: Păstrează copia cel mult 15 s
        App-->>Web: Bare până la 09:45 ET
        Web-->>User: Graficul zilei
    else E. Lipsă peste tot, sursa indisponibilă
        App->>L1: Caută history:v1:AAPL:1d
        L1-->>App: Lipsă sau mai veche de 5 min
        App->>Redis: GET history:v1:AAPL:1d
        Redis-->>App: nil, cheia a expirat după EX 300
        App->>Replica: Citește barele AAPL de azi
        Replica--xApp: Eroare, timeout sau limita de rezervă epuizată
        App-->>Web: 503 Istoric indisponibil momentan
        Web-->>User: Istoric indisponibil momentan, reîncearcă
    end
```

### 3.3 Încărcarea în avans și accesul de rezervă la sursă

Încărcarea în avans **nu** este necesară pentru capacitate: replicile sunt
dimensionate pentru 0% valori găsite în cache. Ea păstrează rezervă pe replici și
latență mică exact în primele 10 s după 09:30 ET, vârful din Laboratorul 2, când
Overview și Watchlist cer prețuri pentru multe Stocks. O face **Market Data
Collector**, care e o singură instanță, deci încărcarea nu se repetă de 4 ori.

| Când | Ce chei | Limită |
| --- | --- | --- |
| 09:29:50 – 09:31:00 ET, zile de tranzacționare | Toate `price:v1:*` pentru Stocks active (~6,000 de chei, ~1.2 MB) | Citire în 12 loturi de 500 de rânduri dintr-o replică, cel mult 2 loturi în paralel; repetat la 5 s cât ține fereastra, cu `EX 10` |
| 09:20 – 09:28 ET | `history:v1:*` pentru primele 200 de Stocks după numărul de Watchlist-uri care le conțin, intervalele `5d` și `1y` (400 de chei) | Cel mult 4 citiri în paralel; ce nu s-a terminat la 09:28 ET se oprește |
| După job-ul de noapte (split-uri, bare zilnice) | Cheile `3m`–`5y` ale Stocks afectate | Aceleași 4 citiri în paralel |
| După recuperare (Redis repornit gol, failover, replici readuse) | Aceleași seturi: toate cheile de preț o dată, apoi cele 400 de chei History | Aceleași limite; încărcarea nu poate folosi mai mult de o replică |

Clasamentul „primele 200” folosește doar un număr agregat per Stock, fără ID-uri
de Utilizator. Este o valoare publică, deci nu încalcă regula de confidențialitate.

**Accesul de rezervă la sursă** (cereri care nu găsesc nimic în cache) este
limitat pe fiecare instanță Dashboard Application:

```text
Stock price: 240 citiri din sursă / s per instanță
  4 instanțe x 240 = 960 <= 1,200  (3 replici x 400)
  3 instanțe x 240 = 720 = ținta    (după pierderea unei instanțe)
History:     5 citiri din sursă / s per instanță  (History = 2 RPS la 3,000 de Utilizatori)
Fiecare citire din replică are timeout de 300 ms (Laboratorul 3).
```

Limita nu reduce traficul normal (720 RPS); ea oprește un val anormal, de exemplu
reîncercări în masă după o defectare, să supraîncarce replicile.

**Ce vede Utilizatorul:**

- **Încărcare în avans incompletă:** nimic special. Cheile lipsă urmează traseul
  normal pentru valori lipsă (C/D din diagrame) și sunt citite din replici, care
  au capacitate pentru ele.
- **Capacitatea de rezervă epuizată:** cererea nu așteaptă după limita de 2 s.
  Stock price → „Preț indisponibil momentan, reîncearcă” (503, `Retry-After: 1`).
  Overview și Watchlist afișează lista, dar Stock-urile fără preț primesc
  „Preț indisponibil momentan” în loc de 0.00. History → „Istoric indisponibil
  momentan, reîncearcă”. Nu se afișează nimic parțial ca fiind complet.

**Citiri monotone (S5).** Cu 3 replici și 4 copii L1, două cereri consecutive ale
aceluiași Utilizator pot ajunge la copii diferite: una cu `provider_time` 09:47,
cealaltă încă cu 09:46:30. Regula din Laboratorul 2 cere ca Utilizatorul să nu
vadă un preț și apoi unul mai vechi. Web App păstrează, pentru sesiunea din
browser, cel mai nou `provider_time` afișat pentru fiecare Stock. Dacă un
răspuns are un `provider_time` mai vechi, Web App nu înlocuiește prețul de pe
ecran. Eticheta de vechime se calculează în continuare din `provider_time`-ul
afișat, deci rămâne corectă. Garanția este per sesiune din browser. Între două
dispozitive, diferența este de cel mult ~15 s (întârzierea replicii + cache).

## 4. Traseul cache-ului Redis prin comenzi

Redis 7 local, în Docker, fără persistență:

```sh
docker run -d --rm --name lab4-redis -p 6379:6379 redis:7 redis-server --save "" --appendonly no
```

Valorile corespund momentului 10:02 ET (15:02 UTC) pe 25.11.2026. Prețul vine
de la furnizor cu ~15 min întârziere (`provider_time` 09:47 ET = 14:47 UTC).

### 4.1 Stock price

```text
$ redis-cli PING
PONG

# 1. Cheia lipsește
$ redis-cli GET price:v1:AAPL
(nil)
$ redis-cli TTL price:v1:AAPL
(integer) -2

# 2. PriceService a citit replica (diagrama 3.1, ramura C) și completează Redis
$ redis-cli SET price:v1:AAPL '{"symbol":"AAPL","price":"227.48","currency":"USD","provider_time":"2026-11-25T14:47:00Z","accepted_at":"2026-11-25T14:47:31Z","cached_at":"2026-11-25T15:02:05Z"}' EX 10
OK

# 3. Valoarea este găsită și are TTL
$ redis-cli GET price:v1:AAPL
"{\"symbol\":\"AAPL\",\"price\":\"227.48\",\"currency\":\"USD\",\"provider_time\":\"2026-11-25T14:47:00Z\",\"accepted_at\":\"2026-11-25T14:47:31Z\",\"cached_at\":\"2026-11-25T15:02:05Z\"}"
$ redis-cli TTL price:v1:AAPL
(integer) 10

# 11 s mai târziu: cheia a expirat, următoarea cerere citește din nou sursa
$ redis-cli GET price:v1:AAPL
(nil)
$ redis-cli TTL price:v1:AAPL
(integer) -2
```

Valoarea JSON stocată:

```json
{
  "symbol": "AAPL",
  "price": "227.48",
  "currency": "USD",
  "provider_time": "2026-11-25T14:47:00Z",
  "accepted_at": "2026-11-25T14:47:31Z",
  "cached_at": "2026-11-25T15:02:05Z"
}
```

Trei momente distincte: `provider_time` (prețul e valabil la 09:47 ET, conform
furnizorului), `accepted_at` (Collector-ul l-a salvat în lider), `cached_at`
(copia a fost făcută în Redis). Prețul este scris ca text, ca să nu apară erori de
rotunjire la numere zecimale.

### 4.2 History

```text
# 1. Cheia lipsește
$ redis-cli GET history:v1:AAPL:1d
(nil)

# 2. HistoryService a citit replica (diagrama 3.2, ramura D) și completează Redis
$ redis-cli SET history:v1:AAPL:1d '{"symbol":"AAPL","range":"1d","interval":"5m","split_adjusted":true,"bars":[["2026-11-25T14:30:00Z","226.10","226.95","225.80","226.70",1843210],["2026-11-25T14:35:00Z","226.70","227.30","226.40","227.05",1210455],["2026-11-25T14:40:00Z","227.05","227.60","226.90","227.48",998120]],"last_bar_provider_time":"2026-11-25T14:40:00Z","cached_at":"2026-11-25T15:02:06Z"}' EX 300
OK

# 3. Valoarea este găsită și are TTL
$ redis-cli GET history:v1:AAPL:1d
"{\"symbol\":\"AAPL\",\"range\":\"1d\",\"interval\":\"5m\",\"split_adjusted\":true,\"bars\":[[\"2026-11-25T14:30:00Z\",\"226.10\",\"226.95\",\"225.80\",\"226.70\",1843210],[\"2026-11-25T14:35:00Z\",\"226.70\",\"227.30\",\"226.40\",\"227.05\",1210455],[\"2026-11-25T14:40:00Z\",\"227.05\",\"227.60\",\"226.90\",\"227.48\",998120]],\"last_bar_provider_time\":\"2026-11-25T14:40:00Z\",\"cached_at\":\"2026-11-25T15:02:06Z\"}"
$ redis-cli TTL history:v1:AAPL:1d
(integer) 300
```

Valoarea JSON stocată (3 bare de 5 minute, 09:30–09:45 ET; fiecare bară este
[ora de început, deschidere, maxim, minim, închidere, volum]):

```json
{
  "symbol": "AAPL",
  "range": "1d",
  "interval": "5m",
  "split_adjusted": true,
  "bars": [
    ["2026-11-25T14:30:00Z", "226.10", "226.95", "225.80", "226.70", 1843210],
    ["2026-11-25T14:35:00Z", "226.70", "227.30", "226.40", "227.05", 1210455],
    ["2026-11-25T14:40:00Z", "227.05", "227.60", "226.90", "227.48", 998120]
  ],
  "last_bar_provider_time": "2026-11-25T14:40:00Z",
  "cached_at": "2026-11-25T15:02:06Z"
}
```

`EX 300` este limita pentru date învechite (5 min), nu limita pentru date
actuale. Între 60 s și 300 s de la `cached_at`, HistoryService servește copia cu
starea `refreshing` și o actualizează în fundal (3.2, ramura C).

### 4.3 De ce TTL-ul Redis nu dovedește actualitatea datelor sursă

`TTL` arată doar câte secunde mai rămân până când Redis șterge **copia**.
Numărătoarea începe la `SET` și nu știe nimic despre furnizor. Dacă Market Data
Collector se oprește la 09:47 ET, Redis primește la fiecare 10 s o copie nouă
din replică, cu `cached_at` nou, dar cu același `provider_time` de 09:47. La
10:30 ET, `TTL` ar arăta tot 10 secunde, iar prețul ar fi totuși vechi de 43 de
minute și trebuie afișat cu avertisment. De aceea PriceService decide eticheta
numai din `provider_time`, iar `cached_at` și TTL-ul spun doar cât de veche e copia.

### 4.4 Persistența Redis

```text
$ redis-cli CONFIG GET save
1) "save"
2) ""
$ redis-cli CONFIG GET appendonly
1) "appendonly"
2) "no"
```

**Alegere: fără persistență** (nici RDB, nici AOF), cu `maxmemory 1gb` și
`maxmemory-policy allkeys-lru`.

- Toate datele din Redis pot fi reconstruite din Dashboard Database.
- O copie restaurată din RDB/AOF după repornire ar fi oricum respinsă: cheile de
  preț au `cached_at` mai vechi de 10 s, iar cele History ar fi aproape toate peste
  limita pentru date învechite. Persistența ar adăuga scrieri pe disc fără să
  aducă date utilizabile.
- **După o repornire, Redis este gol.** Toate citirile ajung la valori lipsă și
  merg la replici, care sunt dimensionate pentru asta (2.1), în limita accesului
  de rezervă (3.3). Collector-ul pornește încărcarea după recuperare. Utilizatorul
  nu vede o diferență, cel mult o latență puțin mai mare câteva secunde.
- Memoria: prețurile ocupă ~1.2 MB; o cheie History are până la ~80 KB (1 lună
  intraday). Cu 1 GB, Redis păstrează cheile folosite des și evacuează restul.
- Redis rulează ca o singură instanță, fără replică: căderea lui e tratată ca un
  cache gol, nu ca o defectare a produsului.

## 5. Verificarea proiectării față de cerințe

| Cerință | Unde este acoperită |
| --- | --- |
| 720 RPS și după pierderea unei instanțe | 4 instanțe x 250, rămân 3 x 250 = 750 (1.1) |
| Rutare și limita ei | L7 per cerere, round robin; limita: o instanță lentă primește aceeași pondere (1.2) |
| Stare după pierderea unei instanțe | Totul durabil în Dashboard Database; token în browser; în memorie doar L1 și cererea curentă (1.3) |
| Citiri publice fără lider | 3 replici x 400; după pierderea uneia, 800 ≥ 720 (2.1) |
| Read-your-writes Watchlist | Citiri și scrieri numai la lider, confirmare de la o replică înainte de succes (2.2) |
| Citiri monotone Stock price | `provider_time` maxim păstrat în Web App (3.3) |
| Vechimea prețului ≤ 20/60 min | Calculată din `provider_time`, niciodată din `cached_at` sau TTL (3.1, 4.3) |
| Furnizor → citibil p99 ≤ 60 s | 30 s + 5 s + 10 s = 45 s (2.2) |
| Fără date private în cache | Cheile și valorile conțin doar date de piață; token verificat înainte de cache (3) |
| Cache gol sau Redis oprit | Valoare lipsă → replici, limită de rezervă, încărcare în avans (3.3, 4.4) |

**Ce rămâne de verificat (nu e dovedit de proiectare):**

- testul de încărcare cu trafic mixt la 1,030 RPS (deschiderea pieței, 3,000 de
  Utilizatori): cele 250 RPS per instanță sunt măsurate doar pentru Stock price;
- testul de defectare: opresc o instanță, o replică, Redis și liderul pe rând,
  la 720 RPS, și măsor p95 Stock price și procentul de 503;
- întârzierea reală a replicilor la 2 scrieri de lot/s ale Collector-ului;
- dacă limita de 240 de citiri din sursă / s per instanță este corectă când HPA
  adaugă instanțe (8 x 240 > 1,200 de citiri pe replici);
- la 30,000 de Utilizatori, aceeași regulă (0% valori găsite în cache) ar cere
  ceil(7,200 / 250) + 1 = 30 de instanțe și ceil(7,200 / 400) + 1 = 19 replici.
  Acolo trebuie măsurată rata reală de găsire în cache înainte de a decide.

Surse: [Lecția 5](../../lectures/lecture-05-horizontal-scaling-caching-and-availability-ro.md),
[NGINX — HTTP load balancing](https://nginx.org/en/docs/http/load_balancing.html),
[Kubernetes — probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/),
[PostgreSQL — synchronous_commit](https://www.postgresql.org/docs/current/runtime-config-wal.html#GUC-SYNCHRONOUS-COMMIT),
[Redis — SET](https://redis.io/docs/latest/commands/set/),
[Redis — persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/),
[Redis — eviction](https://redis.io/docs/latest/develop/reference/eviction/),
[RFC 5861 — stale-while-revalidate](https://datatracker.ietf.org/doc/html/rfc5861).

## Listă de verificare

- [x] Calculul meu pentru instanțele Dashboard include marja și pierderea unei instanțe.
- [x] Am ales un nivel și o metodă de distribuire a traficului și am explicat
      motivul și o limită.
- [x] Container View actualizat arată distribuitorul de trafic, instanțele
      serviciului și instanțele bazei de date. Starea necesară se păstrează după
      pierderea unei instanțe a serviciului.
- [x] Am cel puțin două cazuri de utilizare a cache-ului, cu un contract și o
      diagramă de secvență pentru fiecare, care arată L1, Redis și sursa durabilă.
- [x] Cheile și valorile mele din cache nu conțin date private ale Utilizatorilor.
- [x] Secvențele mele arată valori găsite în cache, valori lipsă, defectarea sursei
      și orice comportament stale-while-revalidate ales.
- [x] Încărcarea mea în avans este limitată, iar încărcarea incompletă sau
      capacitatea de rezervă epuizată are un rezultat explicit vizibil pentru Utilizator.
- [x] Fiecare transcriere Redis arată o valoare lipsă la `GET`, `SET ... EX`, o
      valoare găsită la `GET` și `TTL`, cu o valoare JSON și o alegere de persistență.
- [x] Explic de ce TTL-ul Redis nu dovedește actualitatea datelor sursă.
- [x] Diagramele mele Mermaid se randează fără erori.

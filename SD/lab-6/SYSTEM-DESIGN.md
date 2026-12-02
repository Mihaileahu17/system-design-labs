# Personal Investment Dashboard — Proiectarea întregului sistem

| Câmp | Valoare |
| --- | --- |
| Stare | Propus, pentru verificare |
| Cititori | Responsabilul de produs, echipa de inginerie |
| Nivel | Ridicat: System View, Container View de ansamblu, un parcurs la limita sistemului |
| Surse | [Lab. 1](../lab-1/README.md), [Lab. 2](../lab-2/README.md), [Lab. 3](../lab-3/README.md), [Lab. 4](../lab-4/README.md), [Lab. 5](../lab-5/SOLUTION.md) |
| Funcționalitate detaliată | [FEATURE-PRICE-SYNC.md](./FEATURE-PRICE-SYNC.md) |

Documentul adună deciziile din laboratoarele 1–5. Calculele complete rămân în
laboratoarele respective; aici apar doar rezultatele de care are nevoie decizia.

## 1. Problema și domeniul de aplicare

Un Utilizator care urmărește acțiuni din SUA are nevoie de o singură pagină cu
starea pieței, prețul și istoricul unui Stock și lista lui de Stocks urmărite.
**Dashboard-ul trebuie să arate fiecare preț împreună cu ora furnizorului și să
nu prezinte niciodată un preț vechi sau lipsă ca fiind actual.** Prețurile vin
de la un singur furnizor, cu o întârziere normală de ~15 minute.

**Actori și sisteme externe**

| Nume | Tip | Ce face |
| --- | --- | --- |
| Utilizator autentificat | Actor uman | Citește piața, caută, filtrează, își gestionează Watchlist-urile |
| Market Data Provider | Sistem extern | Furnizează date de referință, prețuri întârziate, bare zilnice, split-uri, calendarul bursier |
| Identity Provider | Sistem extern | Autentifică Utilizatorul și emite token-ul cu `sub` (Lab. 5, S2) |

**Obiective**

1. Overview-ul pieței și Stocks în tendințe, în timpul sesiunii și după ea.
2. Filtrarea și căutarea Stocks acceptate.
3. Detaliile unui Stock: ultimul preț acceptat, eticheta de vechime, istoricul zilnic.
4. Watchlist-uri private: citire, adăugare, eliminare.

**Obiective excluse**

- Execuția ordinelor, conectarea la un broker, copierea pozițiilor (Lab. 1).
- Portofoliul introdus manual din Lab. 1: laboratoarele 2–5 au definit doar Watchlist-ul.
- Recomandări, alerte de preț, știri, partajarea listelor.
- Prețuri în timp real (fără întârziere), istoric intraday în API, burse din afara SUA, ETF-uri.

**Constrângeri**

- Stocks acceptate: acțiuni ordinare și ADR-uri de pe NASDAQ, NYSE, NYSE American (~5,600 active; Lab. 2, 4.1).
- Sesiunea regulată 09:30–16:00 ET. Pentru Dashboard, orele de tranzacționare sunt 09:30–16:15 ET (Lab. 2, 1.2).
- Furnizorul: loturi de cel mult 100 de simboluri, cel puțin 5 cereri/s, `429` cu `Retry-After` (ipoteză, Lab. 3).
- Cheia API a furnizorului rămâne pe server, într-o singură aplicație.

## 2. Cerințe funcționale

### MUST

- **FR-1** Arată starea pieței (deschisă/închisă), numărul de Stocks în creștere, în scădere, neschimbate și fără preț, și Stocks în tendințe (Lab. 5, 1.4).
- **FR-2** Filtrează după bursă, sector și tip; caută după simbol sau nume; paginează cu cursor legat de filtre.
- **FR-3** Arată ultimul preț acceptat cu `provider_time` și eticheta derivată: întârziat (≤ 20 min), învechit (20–60 min), indisponibil (> 60 min sau fără preț), la închidere (în afara sesiunii).
- **FR-4** Arată istoricul zilnic pe 3 luni – 5 ani, ajustat pentru split-uri.
- **FR-5** Permite proprietarului să citească Watchlist-urile, să adauge un Stock activ (cel mult 50) și să elimine un Stock. O adăugare repetată nu creează un dublu.
- **FR-6** Arată și modifică un Watchlist numai pentru Utilizatorul al cărui `sub` este proprietar; pentru altul răspunde ca și cum lista nu există (`404`).
- **FR-7** Sincronizează datele de piață în fundal, validează fiecare înregistrare și salvează numai datele acceptate.
- **FR-8** După o modificare confirmată, următoarea citire a aceluiași Utilizator include modificarea.

### SHOULD

- **FR-9** Încarcă prețurile în cache înainte de 09:30 ET (Lab. 4, 3.3). Dacă încărcarea eșuează, citirile merg la replici, care sunt dimensionate fără cache.
- **FR-10** Exclude din tendințe Stocks cu volum sub 100,000 de acțiuni sau cu preț învechit.

### MUST NOT

- **FR-11** O citire a Utilizatorului nu cheamă Market Data Provider.
- **FR-12** Nu afișează `0.00` în locul unui preț lipsă.
- **FR-13** Într-o sesiune de browser, nu înlocuiește un preț afișat cu unul cu `provider_time` mai vechi.
- **FR-14** Nu afișează succes pentru o modificare de Watchlist care nu a fost salvată.

## 3. Calitate și volum de lucru

Nivelul de proiectare este **3,000 de Utilizatori concurenți** (Lab. 4).
Dependențele funcționează corect, dacă rândul nu spune altfel.

| ID | Măsură | Țintă | Condiție |
| --- | --- | --- | --- |
| QR-1 | Latența Stock price, de la trimiterea cererii din browser până la prețul vizibil | p50 ≤ 200 ms, p95 ≤ 500 ms | 720 RPS pe Stock price (600 + 20% marjă), deschiderea pieței |
| QR-2 | Latența celorlalte citiri, aceeași măsurare | p95: Search ≤ 1 s; Overview, Filter, Watchlist ≤ 1.5 s; History ≤ 2 s | 1,030 RPS în total la deschidere |
| QR-3 | Minute utilizabile (Lab. 2, 1.2) pe 30 de zile | 99.9% în orele de tranzacționare (buget ~8 min 30 s); 99% în rest | Măsurate separat; trafic real + test sintetic la fiecare minut |
| QR-4 | Întârzierea de la livrarea prețului de către furnizor până când poate fi citit | p99 ≤ 60 s | Orele de tranzacționare, furnizorul răspunde |
| QR-5 | Stocks active cu vechimea prețului ≤ 20 min | ≥ 95% | Orele de tranzacționare, furnizorul răspunde |
| QR-6 | Latența unei modificări de Watchlist până la confirmarea vizibilă | p95 ≤ 1 s | Deschiderea pieței |

**Volumul de lucru** (Lab. 2, secțiunile 2–4)

| Mărime | Valoare |
| --- | --- |
| Citiri în regim stabil | 792 RPS; Stock price = 600 RPS (75.8%) |
| Citiri la deschiderea pieței | 1,030 RPS, cu 10% marjă |
| Cereri către furnizor pentru ultimele prețuri | 60 de loturi la 30 s = 2 cereri/s, indiferent de numărul de Utilizatori |
| Date stocate | ~1 GiB după primul an; ultimele prețuri < 0.5 MiB |

**Ipoteze care trebuie confirmate**

- A1. Comportamentul Utilizatorilor din enunțul Lab. 2 (20% cer prețul o dată pe secundă etc.).
- A2. O instanță Dashboard Application servește 250 RPS, o replică 400 RPS (date de test, Lab. 4).
- A3. Cota și dimensiunea lotului la furnizor (vezi Q2).
- A4. Nivelul de 3,000 de Utilizatori la lansare (vezi Q3). Pentru 30,000 (10,296 RPS), calculul din Lab. 4 trebuie refăcut.

## 4. Arhitectura

### 4.1 System View

```mermaid
flowchart LR
    user["Utilizator autentificat<br/>Persoană"]
    dash["Personal Investment Dashboard<br/>Sistemul proiectat"]
    idp["Identity Provider<br/>Sistem extern"]
    provider["Market Data Provider<br/>Sistem extern"]

    user -->|"Citește piața, caută, gestionează Watchlist-urile"| dash
    user -->|"Se autentifică, primește token-ul"| idp
    dash -->|"Verifică semnătura token-ului cu cheile publice"| idp
    dash -->|"Sincronizează în fundal referința, prețurile, barele zilnice, calendarul"| provider
```

### 4.2 Container View de ansamblu

```mermaid
flowchart LR
    user["Utilizator autentificat"]
    idp["Identity Provider<br/>Sistem extern"]
    provider["Market Data Provider<br/>Sistem extern"]

    subgraph dash["Personal Investment Dashboard"]
        web["Web App<br/>Browser"]
        lb["Load Balancer<br/>L7, round robin"]
        app["Dashboard Application<br/>4–8 instanțe fără stare, L1 în memorie"]
        redis[("Redis<br/>Cache comun, fără persistență")]
        collector["Market Data Collector<br/>O singură instanță activă"]
        leader[("Dashboard Database — lider<br/>Date de piață acceptate, Watchlist-uri, SyncRun")]
        replicas[("Dashboard Database — 3 replici<br/>Citiri publice")]
    end

    user -->|"HTTPS"| web
    web -->|"API /v1, token Bearer"| lb
    lb -->|"Fiecare cerere la o instanță pregătită"| app
    app -->|"Prețuri și History, TTL"| redis
    app -->|"Citiri publice"| replicas
    app -->|"Citiri și scrieri Watchlist"| leader
    app -->|"Cheile publice ale token-ului, păstrate în memorie"| idp
    collector -->|"Cereri în lot, cheia API a serverului"| provider
    collector -->|"Loturi validate, scriere condiționată"| leader
    collector -->|"Încărcarea cache-ului înainte de 09:30 ET"| redis
    leader -->|"Replicare asincronă"| replicas
```

| Container | Responsabilitate |
| --- | --- |
| Web App | Afișează rezultatele și etichetele; păstrează cel mai nou `provider_time` afișat per Stock (FR-13) |
| Load Balancer | Termină TLS, verifică `/ready`, distribuie fiecare cerere |
| Dashboard Application | Verifică token-ul și datele de intrare, aplică regula de proprietar și regula de vechime, servește API-ul din Lab. 5 |
| Redis | Copie comună, de unică folosință, pentru prețuri (10 s) și History (300 s); nu decide nicio stare |
| Market Data Collector | Singura aplicație care vorbește cu furnizorul și ține cheia API; validează și scrie datele acceptate |
| Dashboard Database | Lider pentru scrieri și pentru Watchlist; replici pentru citirile publice |

### 4.3 Ce înregistrări decid starea

| Stare | Înregistrarea care decide | Regula |
| --- | --- | --- |
| Prețul curent al unui Stock | `LatestPrice` în lider | Se înlocuiește numai cu un `provider_time` mai nou; Redis, L1 și replicile sunt copii |
| Vechimea afișată | `provider_time` + `TradingSession` | Se calculează la răspuns; nu se stochează |
| Conținutul unui Watchlist | `WatchlistItem` în lider | Perechea (`watchlist_id`, `stock_id`) este unică; succes numai după commit confirmat de o replică |
| Proprietarul unui Watchlist | `Watchlist.owner_subject` | Vine din `sub`, niciodată din cerere |
| Progresul sincronizării | `SyncRun` și starea per Stock (documentul funcționalității) | Cel mult o rulare activă per set de date |

## 5. Fluxul principal și defecțiunile

Parcursul: Utilizatorul deschide Overview, alege un Stock din tendințe, îi
urmărește prețul și îl adaugă în Watchlist.

```mermaid
sequenceDiagram
    actor User as Utilizator
    participant IdP as Identity Provider
    participant Dash as Personal Investment Dashboard
    participant Provider as Market Data Provider

    loop La fiecare 30 s în orele de tranzacționare, independent de Utilizatori
        Dash->>Provider: Cere ultimele prețuri, 60 de loturi
        Provider-->>Dash: Prețuri cu ora furnizorului
        Note over Dash: Salvează numai prețurile valide și mai noi
    end
    User->>IdP: Se autentifică
    IdP-->>User: Token cu sub
    User->>Dash: Overview și Stocks în tendințe
    Dash-->>User: Starea pieței, clasamentul, prețuri cu etichete
    User->>Dash: Detaliile NVDA, apoi prețul o dată pe secundă
    Dash-->>User: Preț, ora furnizorului, „Întârziat ~15 min”
    User->>Dash: Adaugă NVDA în My Watchlist
    Note over Dash: Commit în lider, confirmat de o replică
    Dash-->>User: 201, NVDA apare în listă
```

**Punctul de succes** al parcursului este commit-ul `WatchlistItem` în lider,
confirmat de o replică, urmat de răspunsul `201` (sau `200` dacă Stock-ul era
deja în listă). Citirile reușesc când prețul este afișat cu ora furnizorului și
eticheta corectă.

| Dependență defectă | Ce vede Utilizatorul |
| --- | --- |
| Market Data Provider sau Collector | Paginile funcționează. Prețurile îmbătrânesc vizibil: „Întârziat ~15 min”, după 20 min avertisment cu ora, după 60 min „Preț indisponibil”. Overview numără Stocks fără preț |
| Identity Provider | Cine are deja token valid continuă până la expirare (verificare locală). Autentificarea nouă afișează „Autentificare indisponibilă momentan” |
| Liderul bazei de date | Citirile publice continuă. Watchlist-ul afișează „Watchlist indisponibil momentan” (`503`), fără succes fals |
| Toate replicile | Prețurile rămân din cache cel mult 10 s, apoi „Preț indisponibil momentan, reîncearcă” (`503`). Watchlist-ul funcționează |
| Redis | Nicio diferență vizibilă în afară de latență; citirile merg la L1 și la replici, în limitele de rezervă (Lab. 4, 3.3) |

## 6. Soluții și decizie

Ambele variante folosesc aceeași bază de date (lider + 3 replici), același
Redis și același API. Diferă locul în care rulează sincronizarea.

**A. Aplicații separate.** Dashboard Application servește numai cererile
Utilizatorilor. Market Data Collector este o aplicație separată, cu o singură
instanță activă, care ține cheia API și scrie în lider.

**B. O singură aplicație.** Fiecare instanță Dashboard Application conține și
modulul de sincronizare. O blocare cu termen (lease) în baza de date alege
instanța care rulează sincronizarea; celelalte doar servesc cereri.

| Criteriu | A. Aplicații separate | B. O singură aplicație |
| --- | --- | --- |
| FR-7, FR-11 | Da | Da |
| Cereri către furnizor | 2 cereri/s, o singură sursă | La fel, cât timp lease-ul funcționează |
| QR-1 la 09:30 | Sincronizarea și încărcarea cache-ului nu folosesc CPU-ul instanțelor care servesc vârful | Instanța cu lease face sincronizarea și încărcarea exact în vârf; p95 al ei crește |
| QR-4, QR-5 | Un deploy sau o scalare HPA a citirilor nu oprește sincronizarea | Fiecare deploy sau oprire a instanței cu lease mută sincronizarea; pauză de până la durata lease-ului |
| Cheia API a furnizorului | Într-o singură aplicație, fără trafic din internet | În toate cele 4–8 instanțe expuse Utilizatorilor |
| Operare | Două aplicații de construit, configurat și monitorizat | O singură aplicație |

**ADR-1: sincronizarea rulează într-o aplicație separată**

| Câmp | Înregistrare |
| --- | --- |
| Stare | Propus |
| Context | Instanțele de citire se scalează și se redeployează des. Prospețimea prețurilor (QR-4, QR-5) consumă deja 15 din cele 20 de minute. Cheia API nu trebuie să fie în procese expuse Utilizatorilor |
| Decizie | A: Market Data Collector separat, o singură instanță activă |
| Alternativă | B: modul de sincronizare în Dashboard Application, ales prin lease |
| Motivul decisiv | Sincronizarea nu depinde de deploy-urile și vârfurile traseului de citire, iar cheia API rămâne într-un singur proces neexpus |
| Consecință negativă | O aplicație în plus. Collector-ul este o singură instanță activă: cât timp este oprit, nimic nu reîmprospătează prețurile. Are nevoie de alertă și de reluare automată, descrise în documentul funcționalității |

## 7. Riscuri și întrebări deschise

| Risc | Efect | Răspuns | Responsabil |
| --- | --- | --- | --- |
| Collector-ul se oprește fără să observe nimeni | După 20 min avertismente, după 60 min toate prețurile sunt indisponibile; QR-5 eșuează | Alertă dacă nu există o rulare reușită în ultimele 2 min ale sesiunii; reluare prin lease | Inginerul Collector |
| Un preț corect ca format, dar greșit ca valoare (de ex. ×100) | Overview, tendințele și Watchlist-urile arată o variație falsă | Verificare de plauzibilitate față de închiderea anterioară (documentul funcționalității) | Inginerul Collector |
| Toate replicile depășesc 5 s întârziere | Sunt scoase din rutare; citirile publice primesc `503` | Alertă pe întârziere; test de încărcare cu scrierile Collector-ului active | Inginerul de platformă |
| Watchlist-urile la 09:30 cer prețuri pentru multe Stocks deodată | QR-2 pentru Watchlist eșuează în primele secunde | Măsoară dimensiunea reală a listelor; test cu salt de trafic în 10 s | Inginerul backend |
| Identity Provider schimbă cheile de semnare | Token-uri valide primesc `401` | Reîncarcă cheile publice când apare un `kid` necunoscut | Inginerul backend |

| Întrebare deschisă | Acțiune următoare | Responsabil | Când este necesar răspunsul |
| --- | --- | --- | --- |
| Q1. O întrerupere a furnizorului de 20 de minute în sesiune face neutilizabile ~15 minute (prețurile trec de 20 min vechime după ~5 min; condiția 2 din Lab. 2), adică ~1.8 × bugetul de 8 min 30 s. Rămâne condiția în QR-3, se separă disponibilitatea Dashboard-ului de prospețimea datelor sau se adaugă un al doilea furnizor? | Alege varianta și rescrie QR-3 | Responsabilul de produs, cu inginerul backend | Înainte de acceptarea proiectării |
| Q2. Care sunt cota reală și dimensiunea lotului la furnizorul ales? | Confirmă contractul; test cu 60 de loturi la 30 s | Inginerul Collector | Înainte de implementarea Collector-ului |
| Q3. Lansarea este la 3,000 sau la 30,000 de Utilizatori? | Confirmă nivelul; pentru 30,000 refă dimensionarea din Lab. 4 | Responsabilul de produs | Înainte de alocarea infrastructurii |
| Q4. Cât trăiește token-ul și ce Identity Provider se folosește? | Alege furnizorul; stabilește expirarea | Inginerul backend | Înainte de implementarea autentificării |

Q1 și Q3 blochează acceptarea proiectării. Q2 și Q4 pot fi rezolvate în
implementare, înainte de componenta pe care o afectează.

**Ordinea implementării**

1. Modelul datelor și API-ul din Lab. 5, cu citiri din lider.
2. Market Data Collector pentru ultimele prețuri (documentul funcționalității), apoi barele zilnice și datele de referință.
3. Replicile, L1 și Redis (Lab. 4); testul de încărcare la 720 RPS pe Stock price și 1,030 RPS în total.
4. Alertele pentru rularea reușită, vechimea prețurilor și întârzierea replicilor.

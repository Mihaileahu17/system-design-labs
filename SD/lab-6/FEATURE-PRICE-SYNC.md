# Sincronizarea ultimelor prețuri — validare, progres salvat, reluare după repornire

| Câmp | Valoare |
| --- | --- |
| Stare | Propus, pentru verificare |
| Cititori | Inginerii Market Data Collector și ai bazei de date |
| Nivel | Mediu: interacțiuni între containere, componentele Collector-ului, date și reguli, secvențe |
| Document părinte | [SYSTEM-DESIGN.md](./SYSTEM-DESIGN.md), ADR-1 |
| Surse | [Lab. 3, fluxul A](../lab-3/README.md), [Lab. 4, 2.2](../lab-4/README.md), [Lab. 5, SyncRun și LatestPrice](../lab-5/SOLUTION.md) |

## 1. Problema

Toate citirile de preț din Dashboard depind de `LatestPrice`, iar pe acesta îl
scrie un singur proces: Market Data Collector. Întârzierea normală a
furnizorului consumă deja 15 din cele 20 de minute permise fără avertisment.
Dacă o rulare se oprește la jumătate, iar următoarea o ia mereu de la început,
aceleași Stocks de la sfârșitul listei pot rămâne nereîmprospătate. Sincronizarea
trebuie să continue corect după repornire, după un răspuns pierdut sau când
două procese Collector există simultan, de exemplu în timpul unui deploy.

**De ce are nevoie de o proiectare de nivel mediu:** funcționalitatea leagă un
sistem extern cu cotă limitată, o aplicație cu o singură instanță activă și
liderul bazei de date. Are trei reguli de corectitudine: o singură rulare
activă, nicio suprascriere cu un preț mai vechi, progres salvat odată cu datele.
Are și o cale de defectare care trebuie dovedită: oprirea în mijlocul rulării.

**În domeniul de aplicare:** setul de date `latest_prices`, în orele de
tranzacționare (09:30–16:15 ET).

**În afara lui:** barele zilnice, datele de referință și calendarul folosesc
același mecanism mai târziu. Încărcarea cache-ului (Lab. 4, 3.3) și traseul de
citire nu se schimbă.

## 2. Cerințe funcționale

### MUST

- **F-1** Pornește o rulare la fiecare 30 s, numai când `TradingSession` arată orele de tranzacționare.
- **F-2** Cel mult o rulare `latest_prices` activă, chiar dacă rulează două procese Collector.
- **F-3** Validează fiecare înregistrare. Respinge doar înregistrarea greșită; restul lotului continuă (Lab. 3).
- **F-4** Scrie un preț numai dacă `provider_time` este mai nou decât cel stocat.
- **F-5** Salvează progresul fiecărui Stock în aceeași tranzacție cu prețul lui.
- **F-6** După o rulare întreruptă, rularea următoare începe cu Stocks încercate cel mai demult.
- **F-7** Respectă cota furnizorului (≤ 5 cereri/s) și `Retry-After` la `429`.

### SHOULD

- **F-8** Înregistrează rezultatul fiecărei rulări în `SyncRun`, pentru alerte.

### MUST NOT

- **F-9** Să șteargă un preț, să-l înlocuiască cu zero sau să-i dea o oră nouă când sincronizarea eșuează.
- **F-10** Să facă commit pentru un lot după ce procesul și-a pierdut dreptul de a rula.
- **F-11** Să trimită o cerere către furnizor înainte de `not_before`.

## 3. Calitate și volum de lucru

Condiție comună: orele de tranzacționare, furnizorul răspunde, liderul funcționează.

| ID | Măsură | Țintă |
| --- | --- | --- |
| QF-1 | De la livrarea prețului de către furnizor până când poate fi citit (QR-4) | p99 ≤ 60 s |
| QF-2 | De la oprirea Collector-ului până la primul lot salvat de procesul nou | ≤ 45 s |
| QF-3 | Interval maxim între două încercări pentru același Stock activ | ≤ 60 s |
| QF-4 | Stocks active cu vechimea prețului ≤ 20 min (QR-5) | ≥ 95% |

**Bugetul QF-1** (cazul cel mai rău):

```text
așteptarea următoarei rulări                 ≤ 30 s
poziția lotului în rulare (60 x 0.2 s)       ≤ 12 s
întârzierea replicii (Lab. 4, 2.2)           ≤  5 s
TTL Redis pentru preț (Lab. 4, 3.1)          ≤ 10 s
                                             ------
                                             ≤ 57 s  <= 60 s
```

Lab. 4 a calculat 45 s fără durata rulării. Cu ea, marja rămasă este de doar 3 s
(vezi riscurile).

**Volumul de lucru**

```text
Stocks active          ~5,612 (Lab. 5); calculez cu 6,000
loturi pe rulare       6,000 / 100 = 60
durata rulării         60 cereri / 5 cereri/s = 12 s  (< 25 s, limita unei rulări)
cereri la furnizor     60 / 30 s = 2 cereri/s în medie
scrieri în lider       60 tranzacții / 30 s = 2 tranzacții/s
                       2 x 6,000 rânduri / 30 s = 400 rânduri/s (LatestPrice + PriceSyncState)
```

Dacă cota scade la 1 cerere/s, o rulare acoperă 25 de loturi până la limita de
25 s. Toate Stocks sunt încercate în 3 rulări, adică în 90 s. QF-3 nu mai este
îndeplinită, dar QF-4 rămâne departe de limita de 20 min.

## 4. Arhitectură și contracte

### 4.1 Containerele implicate

```mermaid
flowchart LR
    provider["Market Data Provider<br/>Sistem extern"]
    subgraph dash["Personal Investment Dashboard"]
        collector["Market Data Collector<br/>O singură instanță activă, prin lease"]
        leader[("Dashboard Database — lider<br/>LatestPrice, PriceSyncState, SyncRun")]
        replicas[("Replici de citire")]
        app["Dashboard Application<br/>Citește prețuri acceptate"]
        redis[("Redis<br/>price:v1:*, EX 10")]
    end
    collector -->|"Loturi de 100 de simboluri, cheia API, timeout 5 s"| provider
    provider -->|"Prețuri cu ora furnizorului, 429 sau eroare"| collector
    collector -->|"O tranzacție per lot: prețuri, progres, lease"| leader
    leader -->|"Replicare asincronă, ≤ 5 s"| replicas
    app -->|"Citește la cache miss"| replicas
    app -->|"Completează cheia"| redis
```

În afara ferestrei de încărcare 09:29:50–09:31 ET (Lab. 4, 3.3), Collector-ul nu scrie chei de preț în Redis. Prețul nou
ajunge la Utilizator când cheia veche expiră (≤ 10 s) și citirea următoare
merge la replică.

### 4.2 Componentele Collector-ului

```mermaid
flowchart LR
    provider["Market Data Provider"]
    leader[("Dashboard Database — lider")]
    subgraph collector["Market Data Collector"]
        scheduler["Scheduler<br/>Tick la 30 s în sesiune"]
        lease["RunLease<br/>Deschide și închide SyncRun"]
        planner["BatchPlanner<br/>Ordonează Stocks după ultima încercare"]
        client["ProviderClient<br/>5 cereri/s, timeout 5 s, Retry-After"]
        validator["RecordValidator<br/>Format și plauzibilitate"]
        writer["BatchWriter<br/>O tranzacție per lot"]
        scheduler -->|"Pornește rularea"| lease
        lease -->|"Rulare deschisă"| planner
        planner -->|"Lot de 100"| client
        client -->|"Răspuns"| validator
        validator -->|"Înregistrări acceptate și respinse"| writer
    end
    lease -->|"Inserează SyncRun sau preia unul expirat"| leader
    planner -->|"Citește Stocks active și PriceSyncState"| leader
    client -->|"Cere ultimele prețuri"| provider
    validator -->|"Citește închiderea anterioară și split-urile"| leader
    writer -->|"Prețuri, progres, prelungirea lease-ului"| leader
```

### 4.3 Date și reguli

**SyncRun** (Lab. 5), cu câmpuri noi:

| Câmp nou | Sens | Exemplu |
| --- | --- | --- |
| `lease_owner` | Identitatea procesului care rulează | `collector-7f9c-2` |
| `lease_until` | Până când procesul are dreptul să scrie; ora bazei de date | `2026-11-25T14:47:58Z` |
| `batches_planned`, `batches_committed` | Progresul rulării | `60`, `23` |

`outcome` primește valoarea nouă `abandoned`: rularea al cărei lease a expirat
fără `finished_at`.

**PriceSyncState** (nou, unul per Stock):

| Câmp | Sens | Exemplu | Dacă lipsește |
| --- | --- | --- | --- |
| `stock_id` | Stock-ul | `8d6f…` | Obligatoriu |
| `last_attempted_at` | Când a fost salvat ultimul lot care îl conținea | `2026-11-25T14:47:36Z` | Fără rând: Stock-ul nu a fost încercat niciodată, deci este primul |
| `last_result` | `accepted`, `unchanged`, `rejected`, `missing` | `accepted` | Obligatoriu |
| `reject_reason` | Motivul respingerii | `implausible_price` | `null` dacă nu a fost respins |
| `sync_run_id` | Rularea care l-a scris | `a90c…` | Obligatoriu |

**Reguli**

| Nr. | Regulă | Cum se aplică |
| --- | --- | --- |
| R1 | O singură rulare activă per set de date | Index unic parțial: un singur `SyncRun` cu `finished_at IS NULL` per `dataset`. Un proces preia o rulare numai dacă `lease_until < now()` și o închide ca `abandoned` în aceeași tranzacție |
| R2 | Numai deținătorul lease-ului scrie | Fiecare tranzacție de lot începe cu `UPDATE sync_run SET lease_until = now() + 30 s WHERE sync_run_id = :id AND lease_owner = :me AND finished_at IS NULL`. 0 rânduri → rollback și oprire (F-10) |
| R3 | Niciun preț mai vechi peste unul mai nou | `INSERT … ON CONFLICT (stock_id) DO UPDATE … WHERE latest_price.provider_time < excluded.provider_time`. Aceeași oră → rândul rămâne, rezultatul este `unchanged` |
| R4 | Progresul este salvat odată cu datele | Prețurile, `PriceSyncState` și `batches_committed` ale unui lot sunt într-o singură tranzacție. Nu există progres fără date sau date fără progres |
| R5 | Ordinea încercărilor | Stocks active ordonate după `last_attempted_at` crescător (fără rând = primele), apoi după simbol; împărțite în loturi de 100 |
| R6 | Validarea unei înregistrări | Simbolul este în lotul cerut; prețul este zecimal > 0 cu ≤ 4 zecimale; `provider_time` există și nu este după `now() + 60 s`; `day_volume` ≥ 0 |
| R7 | Plauzibilitatea | Dacă există închiderea anterioară și nu există un Split efectiv azi, prețul trebuie să fie între 0.5× și 2× închiderea anterioară. Altfel: `rejected`, `implausible_price` |

Lease-ul folosește ora bazei de date (`now()` în lider), nu ora procesului. Două
procese cu ceasuri diferite nu pot fi amândouă deținători valizi.

**Contractul așteptat de la furnizor** (ipoteză, Q2 din documentul sistemului):
cerere cu până la 100 de simboluri; răspuns cu `symbol`, `price`, `day_open`,
`day_high`, `day_low`, `day_volume`, `provider_time` per simbol; `429` cu
`Retry-After` în secunde. Un simbol cerut care lipsește din răspuns devine
`missing` și își păstrează prețul.

Client API-ul (Lab. 5) nu se schimbă. Utilizatorul vede efectul doar prin
`freshness` și `providerTime`.

## 5. Fluxuri

### 5.1 Rularea normală

```mermaid
sequenceDiagram
    participant C as Market Data Collector
    participant DB as Dashboard Database (lider)
    participant P as Market Data Provider

    Note over C: Tick la 30 s, sesiune deschisă, now() ≥ not_before
    C->>DB: Inserează SyncRun cu lease_until = now() + 30 s
    DB-->>C: Rulare deschisă (nu există alta activă)
    C->>DB: Citește Stocks active ordonate după last_attempted_at
    DB-->>C: 6,000 de Stocks, 60 de loturi
    loop Pentru fiecare lot, cel mult 5 cereri/s
        C->>P: Ultimele prețuri pentru 100 de simboluri
        P-->>C: Prețuri cu provider_time
        C->>C: Validează fiecare înregistrare (R6, R7)
        C->>DB: Tranzacție: prelungește lease-ul, scriere condiționată, PriceSyncState, batches_committed
        DB-->>C: Commit
    end
    C->>DB: SyncRun: finished_at, outcome = succeeded
```

**Punctul de succes** al unui lot este commit-ul tranzacției lui. Din acel moment
prețurile lui pot fi citite din lider, iar după ≤ 5 s din replici. Rularea
reușește când ultimul lot are commit și `SyncRun` este închis.

Dacă rularea atinge 25 s înainte de ultimul lot, se oprește cu `outcome = partial`.
Loturile rămase sunt primele la rularea următoare (R5).

### 5.2 Oprire în mijlocul rulării și reluare

```mermaid
sequenceDiagram
    participant C1 as Collector, procesul 1
    participant DB as Dashboard Database (lider)
    participant C2 as Collector, procesul 2
    participant P as Market Data Provider

    C1->>DB: Commit lotul 23, lease_until = T + 30 s
    Note over C1: Procesul se oprește înainte de lotul 24
    Note over C2: Pornit de orchestrator după ~10 s
    C2->>DB: Inserează SyncRun nou
    DB-->>C2: Refuzat: rularea lui C1 este activă și lease-ul nu a expirat
    Note over C2: Reîncearcă la fiecare 5 s
    C2->>DB: Inserează SyncRun nou, după T + 30 s
    DB-->>C2: Rularea lui C1 închisă ca abandoned, rularea nouă deschisă
    C2->>DB: Citește Stocks după last_attempted_at
    DB-->>C2: Întâi Stocks din loturile 24–60, apoi cele din 1–23
    C2->>P: Primul lot din Stocks neîncercate
    P-->>C2: Prețuri
    C2->>DB: Tranzacție de lot
    DB-->>C2: Commit
```

Ce se întâmplă cu fiecare parte a lucrului:

| Lucru | Starea după oprire | Rezultatul la reluare |
| --- | --- | --- |
| Loturile 1–23, cu commit | Prețuri și progres salvate | Ajung la sfârșitul ordinii; o eventuală repetare este `unchanged` (R3) |
| Lotul 24, cerut dar fără commit | Nimic salvat | Primul la reluare |
| Loturile 25–60 | Nimic salvat | Imediat după lotul 24 |

Timpul până la primul lot salvat: oprire la T, lease-ul expiră la T + 30 s, tick
următor ≤ 30 s mai târziu în cel mai rău caz. Ca să rămân în QF-2 (≤ 45 s),
procesul care așteaptă un lease verifică din nou la 5 s, nu la următorul tick
de 30 s: T + 30 s + 5 s + un lot (≤ 5 s) = **≤ 40 s**.

### 5.3 Alte defecțiuni

| Defecțiune | Ce face Collector-ul | Ce rămâne corect |
| --- | --- | --- |
| Răspunsul de commit se pierde | Consideră lotul eșuat și continuă cu următorul; nu reîncearcă în aceeași rulare | Dacă commit-ul a avut loc, Stock-ul are `last_attempted_at` nou. Dacă nu, Stock-ul este primul data viitoare. Repetarea este sigură (R3) |
| Procesul se blochează (pauză GC, rețea) și revine după ce altul a preluat rularea | Prima tranzacție de lot găsește 0 rânduri la prelungirea lease-ului, face rollback și se oprește | Doar noul deținător scrie (R2) |
| Două procese în timpul unui deploy | Al doilea nu poate deschide o rulare (R1) | O singură rulare și o singură cotă consumată |
| `429` cu `Retry-After: 20` | Oprește rularea: `outcome = rate_limited`, `not_before = now() + 20 s + jitter 0–2 s` | Stocks neîncercate sunt primele data viitoare (R5) |
| Timeout 5 s | Oprește rularea: `outcome = timed_out`; pauza crește la 10, 20, apoi 30 s, cu jitter | Prețurile existente îmbătrânesc vizibil (F-9) |
| Preț ×100 | `rejected`, `implausible_price` | Prețul anterior rămâne |
| Liderul nu răspunde (failover) | Rularea se oprește cu `failed`; reia după failover | Nimic parțial: fiecare lot este o tranzacție |

## 6. Soluții și decizie

**A. Un singur proces Collector, lease și progres în Dashboard Database.**
Descris în secțiunile 4–5. Ordinea după `last_attempted_at` face recuperarea
automată: nu există o listă separată de lucru neterminat.

**B. Coadă de lucru durabilă și mai mulți workeri.** Scheduler-ul publică la
fiecare 30 s câte un mesaj per lot (60 de mesaje) într-un broker (de exemplu
RabbitMQ, coadă durabilă). Trei workeri consumă loturile, scriu condiționat în
lider și confirmă mesajul după commit. Un worker oprit lasă mesajul
neconfirmat, iar brokerul îl livrează altui worker. Cota de 5 cereri/s este
împărțită printr-un limitator comun în Redis. Mesajele mai vechi de 30 s sunt
aruncate, ca să nu se adune după o întrerupere.

| Criteriu | A. Proces unic + lease | B. Coadă + workeri |
| --- | --- | --- |
| F-2 (o singură rulare) | Index unic + lease | Un singur scheduler activ, tot printr-un lease; workerii pot fi oricâți |
| F-4 (fără preț mai vechi) | Scriere condiționată | La fel; livrările repetate sunt mai frecvente |
| F-5, F-6 (progres, reluare) | Progres per Stock, în tranzacția lotului | Mesajul neconfirmat este relivrat; ordinea după vechime se pierde |
| Durata unei rulări | 12 s, limitată de cotă | Tot 12 s: cota, nu procesorul, este limita |
| QF-2 (reluare) | ≤ 40 s (lease 30 s) | Relivrare după timeout-ul de confirmare (~30 s); scheduler-ul are același lease |
| Componente noi | Două tabele / câmpuri | Broker, workeri, limitator comun în Redis |
| Dependențe noi pentru prospețime | Niciuna | Brokerul și Redis devin necesare pentru sincronizare |

**ADR-2: sincronizarea ultimelor prețuri rulează într-un singur proces cu lease în baza de date**

| Câmp | Înregistrare |
| --- | --- |
| Stare | Propus |
| Context | 60 de loturi la 30 s, cota de 5 cereri/s, o rulare de 12 s; reluarea după oprire trebuie să înceapă cu Stocks neîncercate |
| Decizie | A: un proces Collector activ, `SyncRun` cu lease și `PriceSyncState` în Dashboard Database |
| Alternativă | B: coadă durabilă, trei workeri, limitator comun |
| Motivul decisiv | Limita este cota furnizorului, nu procesorul. Un proces termină rularea în 12 s din 30 s, deci workerii în paralel nu aduc prețuri mai noi, dar adaugă un broker și fac Redis necesar pentru sincronizare |
| Consecință negativă | Cât timp procesul activ este oprit, nimic nu se sincronizează, până la ~40 s. O rulare nu poate deveni mai rapidă decât un proces. Dacă domeniul crește (ETF-uri, +4,000 de instrumente) sau cota crește mult, decizia trebuie revăzută |

## 7. Implementare și verificări

1. Migrare: câmpurile noi din `SyncRun`, indexul unic parțial, tabelul `PriceSyncState`.
2. RunLease și BatchWriter, cu tranzacția din R2–R4.
3. ProviderClient: limitator 5 cereri/s, timeout 5 s, `Retry-After`, `not_before`.
4. RecordValidator cu R6 și R7.
5. Metrici: secunde de la ultima rulare `succeeded`/`partial`, procentul de Stocks cu vechime > 20 min, numărul de `implausible_price`, preluări de lease.

| Verificare | Rezultat așteptat |
| --- | --- |
| `kill -9` după commit-ul lotului 23 | Primul lot salvat de procesul nou în ≤ 40 s; conține Stocks din lotul 24; niciun Stock omis |
| Două procese pornite simultan | Un singur `SyncRun` activ; furnizorul primește 60 de cereri, nu 120 |
| `SIGSTOP` 40 s pe procesul activ, apoi `SIGCONT` | Lotul lui următor face rollback; procesul se oprește |
| Același răspuns al furnizorului trimis de două ori | `LatestPrice` neschimbat; rezultatele sunt `unchanged` |
| `429` cu `Retry-After: 20` | Nicio cerere înainte de `not_before` |
| Un preț ×100 într-un lot | Respins; celelalte 99 salvate; prețul anterior rămâne |
| Rulare de o oră cu furnizorul real | QF-1: de la primul răspuns al furnizorului care conține un preț până la prima citire `GET /v1/stocks/{symbol}/price` care îl arată, p99 ≤ 60 s |

**Alerte:** nicio rulare `succeeded`/`partial` în ultimele 2 min ale sesiunii;
peste 3% din Stocks cu vechime > 20 min; mai mult de 10 respingeri
`implausible_price` într-o rulare.

## 8. Riscuri și întrebări deschise

| Risc | Efect | Răspuns | Responsabil |
| --- | --- | --- | --- |
| Marja QF-1 este de doar 3 s | O replică lentă sau o rulare mai lungă depășește 60 s | Măsoară în testul de o oră; dacă p99 > 60 s, reduce TTL-ul Redis pentru preț la 5 s | Inginerul backend |
| R7 respinge o mișcare reală de peste 50% | Stock-ul primește avertisment, apoi „Preț indisponibil”, deși prețul real există | Alertă pe `implausible_price`; regula finală depinde de Q5 | Inginerul Collector |
| Ceasul furnizorului este înaintea bazei de date | Prețuri corecte respinse ca „din viitor” | Toleranță de 60 s; metrică pentru diferența de ceas | Inginerul Collector |
| Failover-ul liderului în sesiune | Nicio scriere până la noul lider | Rularea se oprește curat; reia după failover (Lab. 4, 2.2) | Inginerul de platformă |

| Întrebare deschisă | Acțiune următoare | Responsabil | Când este necesar răspunsul |
| --- | --- | --- | --- |
| Q2. Cota reală și dimensiunea lotului | Confirmă cu furnizorul; refă calculul din secțiunea 3 | Inginerul Collector | Înainte de implementarea ProviderClient |
| Q5. Cum se acceptă o mișcare reală de peste 50%? (de ex. același preț în afara benzii în 3 rulări consecutive) | Propune regula; verifică pe istoricul ultimului an | Responsabilul de produs, cu inginerul Collector | Înainte de lansare |
| Q6. Furnizorul corectează un preț păstrând același `provider_time`? | Întreabă furnizorul. Dacă da, R3 trebuie să compare și un număr de versiune | Inginerul Collector | Înainte de implementarea BatchWriter |

# Proiectul de curs

| Câmp | Valoare |
| --- | --- |
| Student | Mihai Leahu, TI-241 |
| Limba | Română |
| Etapa | 6. Documentele de proiectare |
| Cerințe | [course-project/README-ro.md](../../course-project/README-ro.md) |

Documentul este cumulativ: fiecare punct de verificare adaugă o secțiune, fără
să le rescrie pe cele anterioare. Până la secțiunea de arhitectură nu aleg
componente și nici tehnologii.

| Secțiune | Metoda | Stare |
| --- | --- | --- |
| [0. Propunerea](#0-propunerea-două-variante) | Cerințele proiectului | Gata; **aleasă varianta B** |
| [1. Definirea produsului](#1-definirea-produsului) | Lab. 1, Lecția 2 | Gata |
| [2. Calitate și estimări](#2-calitate-și-estimări) | Lab. 2, Lecția 3 | Gata |
| [3. Limita sistemului, containere, componente](#3-limita-sistemului-containere-și-componente) | Lab. 3, Lecția 4 | Gata |
| [4. Traseul cererilor](#4-traseul-cererilor-instanțe-bază-de-date-cache) | Lab. 4, Lecția 5 | Gata |
| [5. Modelul datelor și API-ul](#5-modelul-datelor-și-api-ul) | Lab. 5, Lecția 6 | Gata |
| [6. Documentele de proiectare](#6-documentele-de-proiectare) | Lab. 6, Lecția 10 | Gata |

## 0. Propunerea: două variante

### Varianta A — Programări la medicul de familie

**Problema.** Pacientul sună la registratura centrului de sănătate ca să afle
când îl poate primi medicul de familie. Linia e ocupată dimineața, iar
intervalele libere se află doar de la registratură. Sistemul îi arată
Pacientului intervalele libere ale medicului său și îl lasă să rezerve unul,
fără telefon.

| Criteriu | Răspuns |
| --- | --- |
| Partea interesată principală | Pacientul înscris la un medic de familie |
| Rezultat util | O programare confirmată, la o oră cunoscută, fără apel la registratură |
| Actori și sisteme externe (4) | **Pacient**; **Medic de familie / Registratură** (publică programul, vede programările, anulează); **Registrul pacienților înscriși** (sistem extern: confirmă la ce medic e înscris Pacientul); **Furnizor SMS** (sistem extern: confirmări și mementouri) |
| Citirea importantă | Intervalele libere ale medicului, pe următoarele 14 zile |
| Fluxul care modifică starea | Rezervarea unui interval: liber → rezervat. Un interval nu poate fi rezervat de doi Pacienți |
| Date persistente | Medici și programul lor de lucru, intervale, programări cu starea lor (rezervată, anulată, prezentat, neprezentat), legătura Pacient–medic |
| Defectare realistă | Furnizorul SMS dă timeout după ce programarea a fost salvată. Sau registrul pacienților nu răspunde când Pacientul încearcă să rezerve |

**Cinci cerințe funcționale**

1. Pacientul vede intervalele libere ale medicului la care este înscris, pe 14 zile.
2. Pacientul rezervă un interval liber și primește confirmarea pe ecran și prin SMS.
3. Pacientul își anulează programarea cu cel puțin 2 ore înainte; intervalul redevine liber.
4. Medicul sau registratura își publică programul și vede programările zilei.
5. Medicul marchează Pacientul ca prezentat sau neprezentat.

**În afara domeniului:** fișa medicală, rețetele, trimiterile la specialiști,
plata serviciilor, consultațiile video.

**Ce presiune creează asupra proiectării**

- **Vârf la publicarea programului.** Dacă intervalele pentru săptămâna următoare
  apar într-un anumit moment, mulți Pacienți le cer în aceleași minute.
- **Conflict pe aceeași resursă.** Doi Pacienți apasă pe același interval;
  numai unul primește succes.
- **Confirmare externă lentă.** SMS-ul poate întârzia sau se poate pierde, dar
  programarea salvată rămâne valabilă.

### Varianta B — Ședințe cu bone, îngrijitori și meditatori

**Problema.** O familie caută o persoană de încredere pentru o ședință: o bonă
pentru un copil, un îngrijitor pentru un părinte în vârstă sau un meditator
pentru un elev ori student. Astăzi caută prin grupuri și recomandări, fără să
vadă disponibilitatea și fără un răspuns clar dacă persoana acceptă. Sistemul
pune în legătură **furnizorii de servicii** cu **clienții** și urmărește o
cerere de ședință până la un rezultat clar.

Clientul nu este mereu și beneficiarul: părintele rezervă pentru copil, fiul
sau fiica pentru un părinte în vârstă. Beneficiarul este o persoană descrisă în
cerere, nu un utilizator al sistemului.

| Criteriu | Răspuns |
| --- | --- |
| Partea interesată principală | Clientul care are nevoie de o ședință (familia) |
| Rezultat util | O ședință acceptată de un furnizor verificat, la o oră cunoscută |
| Actori și sisteme externe (4) | **Client**; **Furnizor de servicii** (bonă, îngrijitor, meditator: își publică profilul și disponibilitatea, acceptă sau refuză cereri); **Administrator** (verifică documentele furnizorului înainte de publicare); **Serviciu de notificări** (sistem extern: SMS, e-mail sau push) |
| Citirea importantă | Căutarea furnizorilor verificați după categorie, zonă și disponibilitate |
| Fluxul care modifică starea | Cererea de ședință: trimisă → acceptată, refuzată sau expirată, dacă furnizorul nu răspunde în termen |
| Date persistente | Furnizori și stare de verificare, categorii, disponibilitate, cereri de ședință cu istoricul stărilor, beneficiar (vârstă, nevoi descrise) |
| Defectare realistă | Serviciul de notificări dă timeout: furnizorul nu află de cerere, iar ea expiră. Sau procesul care expiră cererile se oprește |

**Cinci cerințe funcționale**

1. Clientul caută furnizori verificați după categorie (bonă, îngrijitor, meditator), zonă și interval.
2. Clientul trimite o cerere de ședință pentru un beneficiar, la un interval în care furnizorul e disponibil.
3. Furnizorul acceptă sau refuză cererea într-un termen fix (de ex. 2 ore); fără răspuns, cererea expiră.
4. Clientul vede starea fiecărei cereri și primește o notificare la fiecare schimbare.
5. Administratorul aprobă sau respinge profilul unui furnizor; numai profilurile aprobate apar în căutare.

**În afara domeniului:** plata ședinței (se face direct, în afara sistemului),
recenziile, chatul, contractele de lungă durată, potrivirea automată.

**Ce presiune creează asupra proiectării**

- **Termen pentru răspuns.** O cerere nu poate rămâne fără rezultat: expirarea
  trebuie să se producă și după oprirea unui proces.
- **Disponibilitate dublu folosită.** Două familii cer același interval de la
  același furnizor; acceptarea uneia trebuie să o blocheze pe cealaltă.
- **Încredere și acces.** Datele despre copii și persoane în vârstă sunt
  sensibile; un furnizor vede beneficiarul doar după ce acceptă cererea.

### Comparație

| Criteriu | A. Programări la medic | B. Bone, îngrijitori, meditatori |
| --- | --- | --- |
| Citirea importantă | Intervale libere, multe citiri la publicarea programului | Căutare cu filtre, citiri distribuite în zi |
| Scrierea importantă | Rezervare imediată; conflict pe interval | Cerere cu stare și termen; acceptare de către o persoană |
| Defectare principală | SMS lent după o programare salvată | Notificare pierdută, deci cerere expirată; procesul de expirare oprit |
| Date sensibile | Pacient–medic | Copii, persoane în vârstă |
| Dependență externă critică | Registrul pacienților | Serviciul de notificări |
| Risc de domeniu prea larg | Mic: un centru de sănătate, un flux | Mediu: trei categorii de servicii; se restrânge la un oraș și la ședințe unice |

### Întrebări deschise la propunere

| Întrebare | De ce contează | Cine răspunde | Când |
| --- | --- | --- | --- |
| ~~Care variantă se alege?~~ | **Rezolvat: B** | Studentul | 2026-12-02 |
| ~~A: există un registru național al Pacienților înscriși?~~ | Nu mai este necesar: varianta A nu a fost aleasă | — | — |
| ~~B: cine verifică furnizorii și pe baza căror documente?~~ | **Rezolvat în 1.1 și 1.5** | Studentul, prin cercetare | 2026-12-02 |
| Care sunt punctele de verificare ale proiectului? | Cerințele le menționează, dar nu le listează. Până la răspuns, secțiunile urmează ordinea laboratoarelor | Profesorul | Înainte de secțiunea 2 |

## 1. Definirea produsului

Nume de lucru: **Sprijin Acasă**. Domeniul de aplicare: municipiul Chișinău.
Regulile de produs din această secțiune au fost **confirmate de Student la
2026-12-02**.

### 1.1 Cercetarea

**Întrebarea de cercetare:** cum găsesc astăzi familiile o bonă, un îngrijitor
sau un meditator, cum verifică produsele existente acești furnizori și ce
reguli locale se aplică?

| Produs sau sursă | Ce am aflat | Decizie pentru Sprijin Acasă |
| --- | --- | --- |
| **Care.com** (bone, îngrijitori, SUA) | Îngrijitorul trece o verificare a antecedentelor înainte să poată contacta familiile. Profilul primește o insignă, iar familia vede doar insigna, nu raportul. Verificarea se repetă anual. *Site-ul refuză accesul din Moldova („Access Denied”), deci nu am captură; faptele vin din paginile citate* | **Confirmat:** niciun furnizor nu apare în căutare fără verificare. Clientul vede „Verificat până la <data>”, nu documentele |
| **Sittercity**, monitorizare continuă | Partenerul de verificare (Checkr) repetă căutările **la fiecare 30 de zile** și generează un raport nou la o schimbare | **Schimbat:** în Moldova nu există un serviciu automat echivalent (1.1, contextul legal). Reverificarea este manuală, cu cazier nou, **la 12 luni**. Diferența este un risc acceptat |
| **Sittercity** (bone, SUA) | Cererea de rezervare conține data, ora și locul. Acceptarea înseamnă că bona se angajează pentru acel interval. Plata nu trece prin platformă | **Confirmat:** cererea are interval și adresă; plata se face direct între părți |
| **Superprof** (meditații) | Elevul propune **până la 3 intervale** unui meditator, care e anunțat imediat și alege unul. Lecția se plătește doar dacă meditatorul acceptă. Dacă nu e disponibil, propune alte date. Datele de contact apar după acceptare; la refuz, platforma propune meditatori asemănători | **Preluat, cu o diferență:** limita de 3 se aplică la **Furnizori** pentru același interval, nu la intervale pentru un Furnizor. Contactul și adresa apar numai după acceptare. La refuz sau expirare, Clientul primește alternative |
| **Rover, SitterTree** | Fiecare îngrijitor își alege politica de anulare (flexibilă, moderată, strictă), cu taxe după cât de aproape de început se anulează | **Schimbat:** fără taxe, pentru că plata nu trece prin sistem. O singură regulă de anulare pentru toți; anulările târzii sunt numărate |
| **Babysits** (prezent în Chișinău) | Pagina pentru Chișinău arată **157 de anunțuri active** de la familii și verificarea obligatorie a actului de identitate înainte de mesaje | **Confirmat:** cererea există local. Cifra este folosită în estimările din secțiunea 2 |
| **La Rând** (Moldova) | Aplicație locală de programări la saloane, cu aplicații separate pentru clienți și specialiști | Arată că modelul client ↔ specialist este familiar local; nu am găsit o platformă locală dedicată bonelor sau îngrijitorilor |

**Contextul legal din Moldova**

| Fapt | Sursă | Efect asupra produsului |
| --- | --- | --- |
| Cazierul se cere online (portalul EVO, fost servicii.gov.md) și se descarcă semnat electronic din Cabinetul personal. Cazierul **detaliat** costă 60 lei (10 zile calendaristice) sau 120 lei (o zi lucrătoare). Autenticitatea se verifică pe versiunea digitală | EVO, EGA, Monitorul Fiscal | Furnizorul încarcă cazierul electronic; Administratorul verifică semnătura. **Nu există integrare automată.** Înscrierea unui Furnizor durează cel puțin o zi lucrătoare, din cauza cazierului |
| Proiectul de lege 337/MMPS/2026 ar interzice angajarea în funcții cu contact regulat cu copiii a persoanelor condamnate pentru infracțiuni contra copiilor și ar cere cazierul detaliat. Avocatul Poporului pentru drepturile copilului recomandă extinderea la sectorul privat și la voluntari | gov.md, ombudsman.md | Încă nu este lege și nu se aplică direct unei platforme. Îl adopt ca **politică proprie**, pentru toate cele trei categorii |
| Legea 195/2024 privind protecția datelor cu caracter personal, aliniată la GDPR, este în vigoare din 23.08.2026 | moldpres.md, euneighbourseast.eu | Datele despre copii și persoane în vârstă se colectează minim și se arată furnizorului doar după acceptare (1.5). Legea 133/2011 cerea consimțământul scris al reprezentantului legal pentru persoanele fără capacitate deplină; regula exactă pentru minori în Legea 195/2024 rămâne de verificat (Q3) |

Pagina oficială spune doar că documentul „este valabil pe întreg teritoriul
Republicii Moldova și în străinătate”; nu indică o durată. Regula „cazier emis cu cel mult 90 de zile înainte” este o **politică a
produsului**, nu o cerință legală.

Surse:
[Care.com — Background Check](https://www.care.com/about/safety/background-checks/care-com-background-check),
[Care.com — Background checks](https://www.care.com/about/safety/background-checks/),
[Sittercity — Booking request](https://support.sittercity.com/hc/en-us/articles/27811787948571),
[Superprof — Book a lesson](https://www.superprof.com.au/help/students/lesson-management/book-a-lesson/14),
[Superprof — răspunsuri publice pe Trustpilot](https://ca.trustpilot.com/review/superprof.fr),
[SitterTree — Booking and cancellation policies](https://www.sittertree.com/help/parents/5103),
[Rover — Sitter cancels](https://support.rover.com/hc/en-us/articles/206197183-What-if-my-sitter-cancels-a-booking),
[Logos Press — La Rând](https://logos-pres.md/en/news/two-moldovans-from-the-diaspora-have-launched-an-app-for-online-bookings-at-salons-across-moldova/),
[EVO — Cazier](https://evo.gov.md/acasa/servicii/justitie-si-aplicarea-legii/certificat-de-cazier),
[Sittercity — Continuous Criminal Monitoring](https://support.sittercity.com/hc/en-us/articles/56944661980315-What-is-Continuous-Criminal-Monitoring),
[Babysits — Chișinău](https://en.babysits.pt/babysitting/chi%C8%99in%C4%83u--Moldova/),
[EGA — e-Cazier](https://www.ega.gov.md/en/node/38848),
[Monitorul Fiscal — cazier online](https://monitorul.fisc.md/cazierul-judiciar-poate-fi-solicitate-online-in-orice-limba-oficiala-a-ue/),
[Guvern — proiectul 337/MMPS/2026](https://gov.md/sites/default/files/media/documents/sedinte-de-guvern/2026-06/NU-337-MMPS-2026.pdf),
[Avocatul Poporului — opinie la proiectul 337](https://ombudsman.md/wp-content/uploads/2026/04/04-3-25-986-opinie-la-proiectul-de-lege-nr.-337-mmps.signed.pdf),
[Moldpres — Legea 195/2024 în vigoare](https://moldpres.md/eng/society/new-rules-on-personal-data-protection-enter-into-force-in-moldova-as-of-august-23),
[EU Neighbours East — Legea 195/2024](https://euneighbourseast.eu/ro/news/latest-news/ce-inseamna-pentru-cetateni-noua-lege-privind-protectia-datelor-cu-caracter-personal-din-moldova/),
[Legea 133/2011](https://www.legis.md/cautare/downloadpdf/10607).

**Capturi de ecran** (2026-12-02):

| Sursă | Captură |
| --- | --- |
| Superprof: până la 3 intervale, meditatorul alege, plata doar la acceptare | ![Superprof — Book a lesson](assets/superprof-book-a-lesson.jpg) |
| Sittercity: cererea de rezervare nu implică plata prin site | ![Sittercity — Booking request](assets/sittercity-booking-request.jpg) |
| Sittercity: verificare repetată la 30 de zile | ![Sittercity — Continuous monitoring](assets/sittercity-continuous-monitoring.jpg) |
| Babysits: 157 de anunțuri în Chișinău, verificarea actului de identitate | ![Babysits — Chișinău](assets/babysits-chisinau.png) |
| EVO: cazierul, emis digital | ![EVO — Cazier, descriere](assets/evo-cazier-descriere.jpg) |
| EVO: tarifele și termenele cazierului detaliat | ![EVO — Cazier, tarife](assets/evo-cazier-tarife.jpg) |
| Proiectul de lege 337/MMPS/2026 (statut: proiect) | ![Proiect 337/MMPS/2026](assets/proiect-lege-337-mmps-2026.jpg) |
| Moldpres: Legea 195/2024 aplicată din 23.08.2026 | ![Moldpres — Legea 195/2024](assets/moldpres-legea-195-2024.jpg) |

### 1.2 Termeni

Folosesc aceste nume în tot documentul.

| Termen | Sens |
| --- | --- |
| **Client** | Adultul care are cont și cere ședințe (părinte, fiu sau fiică, studentul însuși) |
| **Beneficiar** | Persoana care primește îngrijirea sau meditația. Este descrisă de Client; nu are cont. Poate fi chiar Clientul (un student adult) |
| **Furnizor** | Persoana care oferă serviciul: bonă, îngrijitor sau meditator. Lucrează în nume propriu, nu printr-o agenție |
| **Categorie** | `bonă` (copii 0–12 ani), `îngrijitor` (adulți în vârstă, fără acte medicale), `meditator` (elevi și studenți, pe materie) |
| **Verificare** | Aprobarea profilului de către Administrator, pe baza actelor; valabilă 12 luni |
| **Cerere de ședință** | Propunerea Clientului către un Furnizor: Beneficiar, interval, adresă, note |
| **Ședință** | O cerere acceptată: un interval rezervat în calendarul Furnizorului |
| **Serie** | Ședințe săptămânale în același interval, acceptate împreună (de obicei meditații) |

### 1.3 Părți interesate și actori

| Parte interesată | Motivație | Influență | Motiv |
| --- | --- | --- | --- |
| Clientul (familia) | Ridicată | Ridicată | Beneficiarul direct al rezultatului; decide dacă folosește produsul |
| Furnizorul | Ridicată | Ridicată | Fără furnizori verificați nu există ofertă; decide dacă acceptă cereri |
| Beneficiarul (copil, vârstnic, elev) | Ridicată | Scăzută | Persoana a cărei siguranță e în joc, dar nu folosește produsul |
| Administratorul platformei | Ridicată | Ridicată | Aprobă furnizorii, tratează incidentele |
| Proprietarul produsului | Ridicată | Ridicată | Decide domeniul de aplicare și regulile de încredere |
| Serviciul push (Firebase Cloud Messaging, Apple Push Notification service) | Scăzută | Ridicată | Singurul canal către o aplicație mobilă închisă; fără el Furnizorul nu află la timp de cereri |
| Furnizorul SMS | Scăzută | Ridicată | Trimite codurile de autentificare și SMS-urile de rezervă |
| Centrul Național pentru Protecția Datelor cu Caracter Personal | Scăzută | Ridicată | Poate impune reguli și sancțiuni pentru datele despre copii și vârstnici |
| MAI / emitentul cazierului | Scăzută | Scăzută | Emite documentul, dar nu este conectat la produs |

| Motivație | Influență scăzută | Influență ridicată |
| --- | --- | --- |
| **Ridicată** | Beneficiarul | Clientul, Furnizorul, Administratorul, Proprietarul produsului |
| **Scăzută** | MAI / emitentul cazierului | Serviciul push, Furnizorul SMS, CNPDCP |

- **Actori umani direcți:** Client, Furnizor, Administrator.
- **Sisteme externe conectate direct:** Serviciul push și Furnizorul SMS. Sunt separate pentru că au alt rol (SMS-ul servește și autentificarea) și se defectează independent.
- **Nu apar în System Context:** Beneficiarul (nu are cont), MSign și emitentul
  cazierului (folosite manual de Administrator și de Furnizor), CNPDCP, Proprietarul produsului.

### 1.4 Promisiunea și domeniul de aplicare

> **Sprijin Acasă** ajută **Clientul** să găsească în Chișinău o **bonă, un
> îngrijitor sau un meditator verificat** și să obțină pentru un interval ales
> un **răspuns clar: acceptat, refuzat sau expirat**, într-un termen cunoscut,
> fără ca datele Beneficiarului să ajungă la cineva care nu a acceptat ședința.

**Obiective**

1. Clientul găsește furnizori verificați și liberi în intervalul de care are nevoie.
2. O cerere de ședință ajunge mereu la un rezultat, într-un termen cunoscut dinainte.
3. Furnizorul își controlează disponibilitatea și nu primește două ședințe suprapuse.
4. Numai furnizorii verificați, cu verificarea valabilă, întâlnesc Beneficiari.
5. După ședință, Clientul lasă o recenzie, iar recenziile provin doar din ședințe care au avut loc.

**Constrângeri**

- **Client mobil + API.** Clientul și Furnizorul folosesc o aplicație mobilă
  (Android, iOS). **Toată logica de produs stă pe backend**, în spatele unui API:
  termenele, „prima acceptare câștigă”, vizibilitatea datelor, expirarea.
  Aplicația doar afișează și trimite acțiuni, deci aceleași reguli se aplică
  oricărei versiuni a aplicației, inclusiv uneia vechi sau modificate.
- **Administratorul** lucrează dintr-o consolă web, pentru că verifică acte PDF
  pe un ecran mare. Folosește același API, cu drepturi de administrator
  (confirmat de Student, 2026-12-02).
- **Conexiune mobilă instabilă.** Un răspuns se poate pierde după ce acțiunea a
  avut loc. Repetarea acțiunii nu are voie să producă un al doilea efect.
- Limba interfeței: română și rusă.

**Obiective excluse**

1. Plata ședințelor, avansuri, comisioane, facturi (se plătește direct; Sittercity).
2. Chat între Client și Furnizor înainte de acceptare; contactul apare după acceptare.
3. Agenții de personal, contracte de muncă, îngrijire medicală (injecții, tratamente).
4. Potrivire automată sau recomandări calculate; ordonarea rezultatelor este simplă și explicată.
5. Alte orașe decât Chișinău, alte categorii (menaj, animale de companie).
6. Verificarea automată a cazierului: nu există o integrare publică (1.1).

### 1.5 Cerințe funcționale

Termenii `MUST`, `SHOULD` și `MUST NOT` au sensul din RFC 2119. Coloana „Gata
când” este definiția de Făcut, cu rezultatul vizibil la succes și la eșec.

#### Conturi, Beneficiari și verificare

| ID | Nivel | Cerință | Gata când |
| --- | --- | --- | --- |
| FR-1 | MUST | Clientul își creează contul cu numărul de telefon, confirmat printr-un cod SMS, și profiluri de Beneficiar: prenume, vârstă în ani, categorie, nevoi (text scurt) | Beneficiarul apare în lista Clientului. Câmpurile lipsă sau o vârstă în afara categoriei (bonă: 0–12) dau o eroare clară și nimic nu se salvează |
| FR-2 | MUST | Furnizorul își creează contul la fel (telefon + cod SMS) și profilul: categorii, materii (meditator), sectoare deservite, tarif orar informativ, experiență. Încarcă buletinul și **cazierul judiciar detaliat electronic, emis cu cel mult 90 de zile înainte** | Profilul are starea „În verificare” și nu apare în căutare. Un cazier mai vechi de 90 de zile este refuzat la încărcare, cu motivul afișat |
| FR-3 | MUST | Administratorul aprobă sau respinge profilul, cu motiv. Verifică semnătura cazierului prin MSign | La aprobare, profilul apare în căutare cu „Verificat până la <data + 12 luni>”. La respingere, Furnizorul vede motivul și poate retrimite actele |
| FR-4 | MUST | Verificarea expiră după 12 luni | Furnizorul este anunțat cu 30 și 7 zile înainte. La expirare, profilul iese din căutare, cererile în așteptare sunt refuzate, iar ședințele viitoare sunt anulate și Clienții anunțați |
| FR-5 | SHOULD | Administratorul decide în cel mult 3 zile lucrătoare | Furnizorul vede data-limită a deciziei. Excepție: un vârf de înscrieri, comunicat Furnizorilor |

#### Disponibilitate și căutare

| ID | Nivel | Cerință | Gata când |
| --- | --- | --- | --- |
| FR-6 | MUST | Furnizorul publică programul săptămânal (de ex. „Lu–Vi 15:00–20:00”) și excepții (zile blocate) | Intervalele noi apar în căutare. O excepție peste o ședință deja acceptată este refuzată: ședința trebuie anulată explicit (FR-12) |
| FR-7 | MUST | Clientul caută după categorie, materie, sector și interval (dată, ora de început, durata) | Rezultatele conțin numai Furnizori verificați, cu verificarea valabilă la data ședinței, și liberi în tot intervalul. Fiecare rezultat arată tariful, nota medie, numărul de ședințe finalizate. Fără rezultat: „Niciun furnizor liber; încearcă alt interval” |

#### Cererea de ședință

| ID | Nivel | Cerință | Gata când |
| --- | --- | --- | --- |
| FR-8 | MUST | Clientul trimite o cerere: Furnizor, Beneficiar, interval de 1–8 ore, adresă, note. Aceeași cerere poate fi trimisă la **cel mult 3 Furnizori** | Clientul vede fiecare cerere „Trimisă” și termenul de răspuns. Interval prea apropiat, în afara programului Furnizorului sau al patrulea Furnizor: eroare clară, nimic trimis |
| FR-9 | MUST | Termenul de răspuns se calculează în **ore de zi** (se numără doar 08:00–22:00): `termen = min(trimiterea + 4 ore de zi, începutul − 2 h)`. Începutul trebuie să fie la cel puțin 3 ore de zi după trimitere | Termenul apare la Client și la Furnizor. Furnizorul are mereu între 1 și 4 ore de zi pentru răspuns, iar ședința este confirmată cu cel puțin 2 h înainte de început |
| FR-10 | MUST | Furnizorul acceptă sau refuză până la termen. Fără răspuns, cererea devine „Expirată” | La acceptare: ședința apare la ambii; Clientul vede telefonul Furnizorului; Furnizorul vede adresa, telefonul Clientului și datele Beneficiarului. La refuz sau expirare: Clientul primește motivul și până la 5 Furnizori liberi în același interval |
| FR-11 | MUST | **Prima acceptare câștigă.** Când un Furnizor acceptă, celelalte cereri ale Clientului pentru același Beneficiar și interval devin „Retrase”, iar cererile suprapuse primite de același Furnizor devin „Refuzate (ocupat)” | Al doilea Furnizor care apasă „Acceptă” vede „Clientul a ales deja alt furnizor”, nu un succes. Nu există două ședințe suprapuse pentru același Furnizor sau Beneficiar |
| FR-12 | MUST | Clientul sau Furnizorul anulează o ședință înainte de început, cu motiv | Celălalt este anunțat; intervalul se eliberează. Anularea cu mai puțin de 24 h înainte este marcată „târzie” și numărată în profil (vizibilă Administratorului) |
| FR-13 | SHOULD | Clientul cere o **serie**: același interval, săptămânal, 2–12 săptămâni. Furnizorul acceptă seria întreagă sau o refuză | Seria se acceptă numai dacă toate datele sunt libere. Fiecare ședință din serie se poate anula separat. Excepție: un Furnizor care nu face serii o refuză |

#### După ședință și siguranță

| ID | Nivel | Cerință | Gata când |
| --- | --- | --- | --- |
| FR-14 | MUST | După sfârșitul intervalului, fiecare parte poate declara că ședința **nu a avut loc**. Fără declarație în 48 h, ședința devine „Finalizată” | O declarație „nu a avut loc” trimite ședința la Administrator („Contestată”), care decide „Finalizată” sau „Anulată (neprezentare)” |
| FR-15 | MUST | Clientul lasă o singură recenzie (nota 1–5 și text) pentru o ședință finalizată, în cel mult 14 zile. Furnizorul răspunde o singură dată | Recenzia apare în profil, cu prenumele Clientului și luna ședinței. Pentru o ședință nefinalizată, butonul nu există |
| FR-16 | MUST | Orice parte raportează un incident. Administratorul poate suspenda Furnizorul | La suspendare: profilul iese din căutare; cererile în așteptare sunt refuzate; ședințele viitoare sunt anulate, iar Clienții sunt anunțați. Furnizorul vede motivul și poate contesta |
| FR-17 | MUST | Fiecare schimbare de stare a cererii sau a ședinței este anunțată prin **notificare push** și apare în istoricul din aplicație; memento cu 2 h înainte de ședință. Pentru o **cerere nouă**, dacă Furnizorul nu a deschis-o în 30 de minute și până la termen rămân peste 30 de minute, primește și un **SMS** | Dacă notificarea eșuează, starea rămâne cea corectă și se vede în aplicație. Nicio notificare nu se trimite între 22:00 și 08:00, în afară de anulări pentru ședințe din următoarele 10 ore |
| FR-18 | SHOULD | Clientul șterge un Beneficiar | Beneficiarul dispare din formulare. Ședințele trecute păstrează doar prenumele și vârsta din momentul cererii |

#### MUST NOT

- **FR-19** Afișarea adresei, telefonului sau datelor Beneficiarului unui Furnizor care nu a acceptat cererea.
- **FR-20** Două ședințe acceptate suprapuse pentru același Furnizor sau pentru același Beneficiar.
- **FR-21** Acceptarea unei cereri după termen. Dacă acceptarea și expirarea au loc în același moment, rezultatul este unul singur, același pentru ambele părți.
- **FR-22** Afișarea în căutare a unui Furnizor neverificat, suspendat sau cu verificarea expirată la data ședinței.
- **FR-23** O recenzie fără o ședință finalizată.
- **FR-24** Încasarea sau păstrarea de bani.
- **FR-25** Un al doilea efect când aplicația repetă o acțiune după un răspuns pierdut (a doua cerere, a doua acceptare, a doua recenzie).

### 1.6 Ciclul de viață al cererii de ședință

```mermaid
stateDiagram-v2
    [*] --> Trimisa: Clientul trimite (FR-8)
    Trimisa --> Acceptata: Furnizorul acceptă până la termen
    Trimisa --> Refuzata: Furnizorul refuză sau este deja ocupat
    Trimisa --> Expirata: Termenul trece fără răspuns
    Trimisa --> Retrasa: Clientul retrage sau alt Furnizor a acceptat primul
    Acceptata --> Anulata: Clientul sau Furnizorul anulează înainte de început
    Acceptata --> Anulata: Furnizor suspendat sau verificare expirată
    Acceptata --> Finalizata: 48 h după sfârșit, fără declarație
    Acceptata --> Contestata: O parte declară că nu a avut loc
    Contestata --> Finalizata: Decizia Administratorului
    Contestata --> Anulata: Neprezentare confirmată
    Refuzata --> [*]
    Expirata --> [*]
    Retrasa --> [*]
    Anulata --> [*]
    Finalizata --> [*]
```

Reguli care rezultă din diagramă:

- O cerere are **un singur rezultat**. „Acceptă”, „Retrage” și expirarea pot
  avea loc în aceeași secundă; câștigă primul înregistrat, iar ceilalți văd
  starea finală, nu o eroare tehnică.
- Stările finale nu se mai schimbă. O nouă încercare înseamnă o cerere nouă.
- „Expirată” trebuie să se producă și dacă nimeni nu deschide aplicația. Este
  o tranziție declanșată de timp, nu de un utilizator.

**Exemplu.** Luni la 23:10, Clientul cere o bonă pentru marți 12:00–16:00, de
la Ana și Ion. Orele de zi încep să se numere marți la 08:00, deci
trimiterea + 4 ore de zi = 12:00, iar termenul = min(12:00, 12:00 − 2 h) = **10:00**. Ana
acceptă la 08:40: ședința ei devine „Acceptată”, cererea către Ion devine
„Retrasă”. Ion deschide cererea la 08:45 și vede „Clientul a ales deja alt
furnizor”.

### 1.7 System Context

```mermaid
flowchart LR
    client["Client<br/>Persoană, aplicația mobilă"]
    provider["Furnizor<br/>Bonă, îngrijitor, meditator; aplicația mobilă"]
    admin["Administrator<br/>Persoană, consola web"]
    system["Sprijin Acasă<br/>Sistemul proiectat"]
    push["Serviciu push<br/>Sistem extern: FCM, APNs"]
    sms["Furnizor SMS<br/>Sistem extern"]

    client -->|"Caută furnizori, trimite cereri, anulează, lasă recenzii"| system
    provider -->|"Publică profilul și programul, acceptă sau refuză cereri"| system
    admin -->|"Aprobă furnizori, tratează incidente și contestații"| system
    system -->|"Schimbări de stare și mementouri"| push
    system -->|"Coduri de autentificare, SMS de rezervă pentru cereri noi"| sms
    push -->|"Notificare pe telefon"| client
    push -->|"Notificare pe telefon"| provider
    sms -->|"SMS"| client
    sms -->|"SMS"| provider
```

**Verificarea sistemelor externe**

| | Serviciul push | Furnizorul SMS |
| --- | --- | --- |
| Responsabilitatea care are nevoie de el | Furnizorul află de o cerere înainte de termen (FR-9, FR-10); Clientul află de un rezultat sau o anulare (FR-17) | Autentificarea cu cod (FR-1, FR-2); SMS-ul de rezervă pentru o cerere nouă nedeschisă (FR-17) |
| Rezultatul furnizat | Mesaj acceptat pentru livrare sau un eșec (de ex. token de dispozitiv invalid) | Mesaj acceptat pentru livrare sau un eșec |
| Ce se vede la eșec | Starea din aplicație rămâne corectă; la deschidere, aplicația arată starea curentă. O cerere nevăzută expiră la termen, iar Clientul primește alternative | Cine are deja o sesiune continuă să folosească aplicația. O autentificare nouă arată „Codul nu poate fi trimis acum, reîncearcă”. Fără SMS de rezervă, cererea se bazează doar pe push |

### 1.8 Ipoteze și întrebări deschise

| Tip | Element | Acțiune următoare | Responsabil | Când |
| --- | --- | --- | --- | --- |
| Ipoteză | Furnizorii acceptă să plătească 60–120 lei pentru cazierul detaliat și să-l reînnoiască anual (1.1) | Întreabă 3–5 bone sau meditatori | Studentul | Înainte de lansare |
| Ipoteză | O fereastră de răspuns de 1–4 ore de zi este suficientă pentru Furnizori | Măsoară timpul de răspuns în lansarea pilot | Proprietarul produsului | În primele 4 săptămâni după lansare |
| Q1 | Cât de departe în viitor se poate cere o ședință? (propun 30 de zile) | Decide cu Proprietarul produsului | Studentul | Secțiunea 2 |
| Q2 | Cât timp se păstrează cererile, ședințele și actele Furnizorului? | Verifică cerințele Legii 195/2024 | Studentul | Înainte de modelul datelor (secțiunea 5) |
| Q3 | Cine consimte pentru datele unui minor și cum se înregistrează consimțământul? | Citește Legea 195/2024 și ghidurile CNPDCP | Studentul | Înainte de modelul datelor (secțiunea 5) |
| Q4 | Ce face Administratorul dacă un incident privește un Beneficiar minor (anunță autoritățile)? | Caută procedura legală de sesizare | Studentul | Înainte de documentele de proiectare (secțiunea 6) |

## 2. Calitate și estimări

Metoda din Lab. 2: țintă măsurabilă → defectare importantă → rezultat vizibil →
volum de lucru → presiune asupra proiectării. Toate cifrele de comportament sunt
**ipoteze propuse** (marcate B1–B8), de confirmat în lansarea pilot.

### 2.1 Volumul de lucru

**Populația din care vin Clienții** (recensământul 2024, municipiul Chișinău):

```text
copii 0-14 ani     143,951   -> copii 0-12 ≈ 143,951 x 13/15 ≈ 124,758   (distribuție uniformă pe vârste, ipoteză)
persoane 65+       102,692
total Beneficiari posibili (fără elevi 13-18 și studenți) ≈ 227,449
```

Babysits arată 157 de anunțuri active în Chișinău (1.1): cererea online de azi
este mică. De aceea propun trei niveluri și proiectez pentru cel mai mare.

| Nivel | Clienți înregistrați | Furnizori verificați | Justificare |
| --- | --- | --- | --- |
| Lansare (primele 3 luni) | 1,000 | 150 | De câteva ori peste piața online vizibilă azi |
| Anul 1 | 5,000 | 600 | Creștere prin recomandări |
| **Țintă de proiectare** | **20,000** | **2,000** | 20,000 de Clienți × 1.4 Beneficiari (B1) = 28,000 ≈ 12% din 227,449 |

**Ipoteze de comportament**

| ID | Ipoteză | Valoare |
| --- | --- | --- |
| B1 | Beneficiari per Client | 1.4 |
| B2 | Clienți activi lunar | 25% → 5,000 |
| B3 | Ședințe acceptate per Client activ pe lună (meditații săptămânale, bone de câteva ori) | 4 → 20,000 ședințe/lună |
| B4 | Cereri trimise per ședință acceptată (cereri paralele, refuzuri, expirări) | 1.6 → 32,000 cereri/lună ≈ 1,067/zi |
| B5 | Căutări per cerere trimisă; fiecare căutare deschide 2 profiluri | 5 → 5,333 căutări/zi |
| B6 | Utilizatori activi zilnic | Clienți: 30% din activii lunari = 1,500; Furnizori: 50% = 1,000 |
| B7 | Deschideri ale aplicației pe zi; fiecare face 3 apeluri API (acasă, notificări, cererile mele) | Client 3, Furnizor 5 |
| B8 | Vârful | 40% din apelurile zilei între 19:00 și 22:00; duminica seara ×1.5 (planificarea săptămânii); în minutul cel mai aglomerat ×2 |

**Apeluri API pe zi (nivelul țintă)**

```text
deschideri:   Clienți   1,500 x 3 x 3 = 13,500
              Furnizori 1,000 x 5 x 3 = 15,000
căutare:      5,333 căutări x (1 căutare + 2 profiluri) = 16,000
scrieri:      cereri 1,067 + răspunsuri 800 + anulări 67 + recenzii 200 + program 200 = 2,334
                                                                       ------
total                                                                = 46,833 ≈ 47,000 apeluri/zi
```

```text
medie            47,000 / 86,400 s                       ≈ 0.54 RPS
seară obișnuită  47,000 x 0.40 / 10,800 s                ≈ 1.74 RPS
duminică seara   1.74 x 1.5                              ≈ 2.61 RPS
minutul de vârf  2.61 x 2                                ≈ 5.22 RPS
cu marjă 20%     5.22 x 1.2                              ≈ 6.26 RPS  -> țintă de proiectare: 10 RPS
scrieri la vârf  2,334 x 0.40 / 10,800 x 1.5 x 2 x 1.2   ≈ 0.31 scrieri/s
```

**Concluzie:** chiar la 10 ori nivelul țintă (200,000 de Clienți, peste toată
piața Chișinăului), traficul este ~100 RPS. **Debitul nu creează presiune**;
o singură aplicație backend și o singură bază de date sunt suficiente. Presiunea
vine din corectitudinea stărilor, termene, notificări și documentele sensibile
(2.4). Acesta este un rezultat al estimării, nu o presupunere.

**Lucru declanșat de timp**

```text
cereri în așteptare simultan ≈ 1,067 cereri/zi x (3 h fereastră medie / 14 ore de zi) ≈ 229
expirări                     ≤ 1,067/zi; la vârf ~150/oră
mementouri                   2 per ședință (Client, Furnizor) x 667 ședințe/zi ≈ 1,334/zi
```

**Notificări pe zi**

```text
cerere nouă -> Furnizor                 1,067
rezultat (acceptată, refuzată, expirată) -> Client   1,067
retrageri către alți Furnizori          ~300
mementouri                              1,334
                                        -----
push                                    ≈ 3,768/zi
SMS de rezervă (20% din cererile noi nedeschise în 30 min, ipoteză) ≈ 213/zi ≈ 6,400/lună
```

### 2.2 Estimarea stocării

| Date | Calcul | Anul 1 |
| --- | --- | --- |
| Clienți | 20,000 × 1 KB | 20 MB |
| Beneficiari | 28,000 × 0.5 KB | 14 MB |
| Furnizori (profil, program) | 2,000 × 4 KB | 8 MB |
| Cereri cu istoricul stărilor | 32,000/lună × 12 × 1.5 KB | 576 MB |
| Recenzii | 30% din 20,000 ședințe/lună × 12 × 0.5 KB | 36 MB |
| Jurnalul notificărilor, păstrat 90 de zile | 3,768/zi × 90 × 0.3 KB | 102 MB |
| **Total înregistrări** | | **≈ 0.75 GB** |
| **Acte ale Furnizorilor** | 2,600 de candidați (2,000 + 30% respinși) × 5.2 MB (buletin 2 × 1.5 MB, cazier 0.2 MB, diplomă 1.5 MB, fotografie 0.5 MB) | **≈ 13.5 GB** |

Actele sunt de ~18 ori mai mari decât toate înregistrările și sunt cele mai
sensibile date din sistem. Ele, nu baza de date, decid stocarea și accesul.

### 2.3 Cerințe de calitate

Ora de referință este ora Chișinăului. „Ziua” este 08:00–22:00, aceeași cu
orele de zi din FR-9.

| ID | Măsură | Țintă | Condiție |
| --- | --- | --- | --- |
| QR-1 | Latența, de la acțiunea din aplicație până la rezultatul afișat | p95: căutare ≤ 1.5 s; detalii cerere sau ședință ≤ 1 s; trimitere, acceptare, refuz ≤ 1 s | 10 RPS, rețea 4G, dependențele funcționează |
| QR-2 | Punctualitatea expirării | 99.9% dintre expirări aplicate în ≤ 60 s după termen | Orice încărcare până la 10 RPS |
| QR-3 | Acceptarea după termen | **0** acceptări reușite după termen; o acceptare, o retragere și o expirare simultane au un singur rezultat | Inclusiv după oprirea unui proces |
| QR-4 | Predarea notificării către Serviciul push | p95 ≤ 10 s de la schimbarea stării; SMS-ul de rezervă la 30 min ± 1 min | Serviciul push și Furnizorul SMS funcționează |
| QR-5 | Minute utilizabile pe 30 de zile | Ziua: **99.9%** (buget 25.2 min); noaptea: 99% (buget 180 min) | Măsurate separat |
| QR-6 | Pierderea unei schimbări de stare confirmate | 0 (RPO = 0 pentru cereri și ședințe); acte: RPO ≤ 24 h, Furnizorul le reîncarcă | Defectarea unui disc sau a unui proces |
| QR-7 | Acces la datele Beneficiarului și la acte | Date Beneficiar: numai Furnizorul care a acceptat și Administratorul. Acte: numai Administratorul; fiecare deschidere este jurnalizată | Mereu |

**Minut utilizabil:** cel puțin 99% dintre apelurile valide pentru trimitere,
acceptare, refuz și citirea propriilor cereri reușesc în ≤ 2 s. Căutarea nu
intră în definiție: fără ea, un Client nu poate cere ceva nou, dar nicio cerere
existentă nu pierde termenul.

```text
ziua   = 30 x 14 h x 60 = 25,200 min;  25,200 x 0.001 = 25.2 min
noaptea = 30 x 10 h x 60 = 18,000 min;  18,000 x 0.01  = 180 min
```

De ce ținte diferite: ziua curg termenele de răspuns (FR-9). Noaptea nu curge
niciun termen și nu se trimit notificări, deci o întrerupere nu schimbă niciun
rezultat.

**Termenul nu se pierde din cauza sistemului.** Dacă API-ul nu a fost utilizabil
mai mult de 5 minute în timpul ferestrei unei cereri, termenul acelei cereri se
prelungește cu durata întreruperii, fără să depășească `începutul − 2 h`. Altfel
Furnizorul ar pierde cererea din vina sistemului (confirmat de Student, 2026-12-02).

**Consistență**

| Date | Model | Rezultat vizibil |
| --- | --- | --- |
| Starea unei cereri sau ședințe | Un singur rezultat, aceeași valoare pentru ambele părți (QR-3) | „Clientul a ales deja alt furnizor”, nu o eroare tehnică |
| Propriile cereri, ședințe, Beneficiari | Read-your-writes: după confirmare, următoarea citire arată schimbarea | Dacă nu se poate garanta: „Indisponibil momentan, reîncearcă”, nu lista veche |
| Disponibilitatea afișată în căutare | Poate rămâne în urmă cu cel mult 60 s | Trimiterea verifică din nou: „Furnizorul nu mai este liber în acest interval” |
| Nota medie și numărul de ședințe | Poate rămâne în urmă cu cel mult 10 min | Nimic special |

**O acțiune repetată după un răspuns pierdut** (FR-25) întoarce rezultatul
primei încercări: aceeași cerere, aceeași acceptare. Aplicația poate repeta fără
risc.

### 2.4 Ce presiune creează asupra proiectării

| Calitate | Posibilă problemă | Dovezi din această secțiune | Ce trebuie măsurat |
| --- | --- | --- | --- |
| Corectitudine | Acceptare, retragere și expirare în aceeași secundă; două acceptări pentru același Client | Până la 3 cereri paralele (FR-8, FR-11); ~229 de cereri în așteptare simultan | Test cu acceptări simultane: exact un rezultat în 100% din cazuri |
| Corectitudine, disponibilitate | Expirarea și mementourile depind de un proces care poate cădea | Lucru declanșat de timp: ≤ 1,067 expirări/zi, 1,334 mementouri/zi (2.1) | Oprește procesul în timpul unei ferestre; expirarea se aplică la repornire și nicio acceptare nu trece după termen |
| Disponibilitate | Serviciul push nu livrează sau întârzie | Furnizorul are 1–4 ore de zi pentru răspuns (FR-9); 3,768 push și ~213 SMS pe zi | Procentul de cereri expirate fără să fi fost deschise; timpul push → deschidere |
| Securitate și confidențialitate | Actele și datele Beneficiarilor ajung la cine nu trebuie | 13.5 GB de acte, de ~18 ori mai mult decât restul datelor (2.2); date despre copii | Jurnalul accesului la acte; test că un Furnizor fără acceptare nu primește adresa sau datele Beneficiarului |
| Latență | Căutarea, singura citire cu filtre pe mai multe criterii | 16,000 de apeluri de căutare pe zi, ~34% din total | p95 al căutării cu 2,000 de Furnizori și programul lor pe 30 de zile |

**Debitul nu apare în tabel**, pentru că 10 RPS nu pun presiune pe nicio
componentă (2.1).

### 2.5 Ipoteze și întrebări deschise

| Element | Acțiune următoare | Responsabil | Când |
| --- | --- | --- | --- |
| B2–B8 sunt estimate fără date reale | Măsoară în lansarea pilot; refă 2.1 | Proprietarul produsului | După primele 4 săptămâni |
| Q5. Cât costă un SMS în Moldova și cine plătește ~6,400 SMS/lună? | Cere oferte de la doi furnizori de SMS | Proprietarul produsului | Înainte de lansare |
| Q6. Cât timp se păstrează actele după respingere sau închiderea contului? (propun 30 de zile) | Verifică Legea 195/2024 (Q2) | Studentul | Înainte de modelul datelor |
| Distribuția uniformă a vârstelor 0–14 | Caută tabelul BNS pe ani de vârstă | Studentul | Înainte de prezentare |

Surse:
[BNS — Recensământul 2024, rezultate finale](https://statistica.gov.md/en/final-results-of-the-2024-population-and-housing-census-demographic-characterist-10121_61953.html),
[City Population — Chișinău, grupe de vârstă 2024](https://citypopulation.de/en/moldova/mun/admin/01__chișinău).

## 3. Limita sistemului, containere și componente

Metoda din Lab. 3: System Context → Container View → Component View pentru
containerul cu cea mai multă logică → secvențe pentru fluxurile cu defectări →
verificare față de cerințe. Numesc **tipul** fiecărui container, nu încă
produsul concret; alegerea produselor vine cu modelul datelor (secțiunea 5).

### 3.1 Ce preiau din secțiunile 1–2

| Din | Ce impune aici |
| --- | --- |
| 1.4, constrângeri | Aplicație mobilă + consolă web, **toată logica în backend** |
| 1.6, FR-11, QR-3 | Un singur rezultat per cerere, chiar la acțiuni simultane |
| FR-9, QR-2 | Expirarea are loc fără utilizator, în ≤ 60 s după termen |
| FR-17, QR-4 | Notificările nu schimbă starea; SMS de rezervă după 30 min |
| FR-19, QR-7 | Datele Beneficiarului și actele au acces restrâns, jurnalizat |
| 2.1 | 10 RPS: nicio componentă nu există pentru debit |
| QR-5, QR-6 | 99.9% ziua; nicio schimbare de stare confirmată nu se pierde |

System Context rămâne cel din 1.7.

### 3.2 Container View

```mermaid
flowchart LR
    client["Client<br/>Persoană"]
    provider["Furnizor<br/>Persoană"]
    admin["Administrator<br/>Persoană"]
    push["Serviciu push<br/>Sistem extern: FCM, APNs"]
    sms["Furnizor SMS<br/>Sistem extern"]

    subgraph system["Sprijin Acasă"]
        mobile["Aplicația mobilă<br/>Android, iOS; rolurile Client și Furnizor<br/>Afișează, trimite acțiuni; fără reguli de produs"]
        console["Consola de administrare<br/>Aplicație web"]
        lb["Load Balancer<br/>Termină TLS, verifică /ready"]
        api["API Application<br/>2 instanțe fără stare<br/>Toată logica: identitate, acces, stări, termene, căutare"]
        worker["Worker<br/>2 instanțe<br/>Expirări, mementouri, finalizări, trimiterea notificărilor"]
        db[("Baza de date relațională<br/>Primar + standby sincron<br/>Conturi, Beneficiari, Furnizori, program,<br/>cereri, ședințe, recenzii, outbox, jurnal de acces")]
        docs[("Stocarea actelor<br/>Stocare de obiecte privată, criptată<br/>Buletin, cazier, diplome, fotografii")]
    end

    client -->|"Folosește"| mobile
    provider -->|"Folosește"| mobile
    admin -->|"Folosește"| console
    mobile -->|"HTTPS, JSON, token de acces"| lb
    console -->|"HTTPS, JSON, token de administrator"| lb
    lb -->|"Fiecare cerere la o instanță pregătită"| api
    api -->|"Citește și scrie; o tranzacție per acțiune"| db
    api -->|"Încarcă acte; le citește numai pentru Administrator"| docs
    api -->|"Cod de autentificare, timeout 5 s"| sms
    worker -->|"Ia lucrul scadent, aplică tranziții de timp, marchează notificările trimise"| db
    worker -->|"Notificări din outbox"| push
    worker -->|"SMS de rezervă din outbox"| sms
    worker -->|"Verifică /ready la 30 s"| lb
```

| Container | Responsabilitate | De ce există |
| --- | --- | --- |
| **Aplicația mobilă** | Ecranele Clientului și ale Furnizorului; trimite acțiuni cu o cheie de idempotență; afișează starea primită de la API; înregistrează token-ul push al dispozitivului | Constrângerea din 1.4. Nu ține reguli: o aplicație veche sau modificată nu poate ocoli o regulă |
| **Consola de administrare** | Verificarea Furnizorilor, vizualizarea actelor, incidente, contestații | Administratorul lucrează pe ecran mare cu PDF-uri (confirmat) |
| **Load Balancer** | TLS, rutare la instanțele pregătite | Două instanțe API pentru deploy fără întrerupere și pentru pierderea uneia (QR-5), nu pentru debit |
| **API Application** | Identitate și roluri; verificarea datelor de intrare; politica de acces (FR-19); toate tranzițiile cerute de utilizatori; calculul termenului; căutarea; scrie notificările în outbox în aceeași tranzacție cu schimbarea de stare | Singurul loc al logicii (1.4). Fără stare locală, deci orice instanță servește orice cerere |
| **Worker** | Tranzițiile declanșate de timp (expirare, finalizare la 48 h, expirarea verificării); mementouri; SMS de rezervă; trimiterea outbox-ului cu reîncercări; prelungirea termenelor după o întrerupere a API-ului | Lucrul declanșat de timp nu are un utilizator care să-l pornească (1.6). Separat de API ca să nu concureze cu cererile și să nu se oprească la un deploy al API-ului |
| **Baza de date** | Singura sursă a stărilor; aplică regulile de unicitate și de nesuprapunere; outbox-ul și jurnalul de acces | O singură înregistrare de referință pentru fiecare fapt (cerințele proiectului). Standby sincron: o schimbare confirmată nu se pierde (QR-6) |
| **Stocarea actelor** | Fișierele actelor și fotografiile, criptate, fără adrese publice | 13.5 GB, de ~18 ori mai mult decât restul datelor (2.2); alt model de acces și de copii de siguranță decât baza de date |

**Ce înregistrare decide fiecare fapt**

| Fapt | Înregistrarea de referință | Nu decide |
| --- | --- | --- |
| Starea unei cereri | Rândul cererii în baza de date (stare, termen) | Notificarea, ecranul aplicației |
| Ocuparea unui interval al Furnizorului | Ședințele acceptate ale Furnizorului | Rezultatul căutării (poate rămâne în urmă 60 s) |
| Dacă un Furnizor poate fi căutat | Verificarea aprobată, nesuspendată, neexpirată la data ședinței | Insigna afișată în aplicație |
| Dacă o notificare a fost trimisă | Rândul din outbox, marcat de Worker | Starea cererii |
| Cine a văzut un act | Jurnalul de acces | — |

**De ce acesta este cel mai mic set**

- **Fără broker de mesaje:** ~3,800 de notificări pe zi (2.1). Outbox-ul din
  baza de date, scris în aceeași tranzacție cu starea, garantează că nicio
  notificare nu se pierde și nu e trimisă pentru o stare anulată.
- **Fără cache și fără replici de citire:** 10 RPS (2.1).
- **Fără motor de căutare:** 2,000 de Furnizori cu programul lor pe 30 de zile
  încap într-o interogare a bazei de date. Se verifică la QR-1.
- **Fără servicii separate pentru cereri, conturi, recenzii:** aceeași bază de
  date și aceleași tranzacții. Acceptarea trebuie să schimbe cererea, să creeze
  ședința și să retragă celelalte cereri **împreună** (FR-11).
- **Fără integrare cu MSign sau cu emitentul cazierului:** nu există o
  interfață publică (1.1); Administratorul verifică manual.

**Două instanțe Worker, fără lease.** Fiecare job ia rândurile scadente blocându-le
(o instanță sare peste rândurile deja luate de cealaltă) și aplică tranziția
condiționat (3.5). Două instanțe nu pot aplica aceeași tranziție de două ori și
nu trimit aceeași notificare de două ori. Spre deosebire de Collector-ul din
Lab. 6, aici nu există o cotă externă care să ceară o singură instanță activă.

### 3.3 Component View — API Application

```mermaid
flowchart LR
    lb["Load Balancer"]
    db[("Baza de date")]
    docs[("Stocarea actelor")]
    sms["Furnizor SMS"]

    subgraph api["API Application"]
        router["Router<br/>Autentificare, rol, idempotență"]
        identity["IdentityService<br/>Cod SMS, token-uri, roluri"]
        access["AccessPolicy<br/>Cine vede ce (FR-19)"]
        accounts["AccountService<br/>Client, Beneficiari"]
        providers["ProviderService<br/>Profil, acte, verificare"]
        availability["AvailabilityService<br/>Program, excepții, intervale libere"]
        search["SearchService<br/>Filtre și ordonare"]
        requests["RequestService<br/>Trimitere, termen, acceptare, refuz, retragere"]
        sessions["SessionService<br/>Anulare, contestare, finalizare"]
        reviews["ReviewService"]
        safety["SafetyService<br/>Incidente, suspendare"]
        outbox["Outbox<br/>Notificări în aceeași tranzacție"]
        audit["AuditLog<br/>Accesul la acte"]

        router --> identity
        router --> accounts
        router --> providers
        router --> search
        router --> requests
        router --> sessions
        router --> reviews
        router --> safety
        search --> availability
        requests --> availability
        requests --> access
        sessions --> access
        requests --> outbox
        sessions --> outbox
        safety --> sessions
        safety --> requests
        providers --> audit
    end

    lb --> router
    identity -->|"Trimite codul"| sms
    providers -->|"Scrie și citește acte"| docs
    accounts --> db
    providers --> db
    availability --> db
    requests --> db
    sessions --> db
    reviews --> db
    outbox --> db
    audit --> db
```

| Componentă | Responsabilitate | Verificări |
| --- | --- | --- |
| **Router** | Verifică token-ul, rolul (Client, Furnizor, Administrator) și cheia de idempotență; trimite cererea componentei | 401 fără token valid; 403 pentru rol greșit (de ex. un Client pe o rută de Furnizor). O cheie de idempotență deja folosită întoarce răspunsul salvat (FR-25) |
| **IdentityService** | Trimite codul SMS, emite token de acces (15 min) și token de reîmprospătare (30 de zile, revocabil) | Cel mult 3 coduri pe oră per telefon. Un cont suspendat nu primește token nou |
| **AccessPolicy** | Singurul loc care decide dacă o adresă, un telefon sau datele unui Beneficiar pot fi incluse într-un răspuns | Pentru Furnizor: numai pe cererile pe care le-a acceptat |
| **AccountService** | Contul Clientului și Beneficiarii lui | Vârsta potrivită categoriei; Clientul vede doar Beneficiarii proprii |
| **ProviderService** | Profilul, încărcarea actelor, decizia Administratorului, expirarea verificării | Cazier ≤ 90 de zile; fișier ≤ 10 MB, PDF sau imagine. Fiecare citire a unui act scrie în AuditLog |
| **AvailabilityService** | Programul săptămânal, excepțiile, intervalele libere = program − excepții − ședințe acceptate | O excepție peste o ședință acceptată este refuzată (FR-6) |
| **SearchService** | Căutarea după categorie, materie, sector, interval | Numai Furnizori care pot fi căutați la data ședinței (FR-22) |
| **RequestService** | Calculează termenul (FR-9), verifică din nou disponibilitatea la trimitere, aplică tranzițiile cerute de utilizatori (1.6) | Tranziții condiționate de starea curentă și de termen (3.5) |
| **SessionService** | Anulare, declarația „nu a avut loc”, decizia Administratorului | Anularea doar înainte de început; marcajul „târzie” sub 24 h |
| **ReviewService** | Recenzia și răspunsul | O singură recenzie per ședință finalizată, în 14 zile |
| **SafetyService** | Raportarea incidentelor, suspendarea | Suspendarea refuză cererile în așteptare și anulează ședințele viitoare în aceeași tranzacție |
| **Outbox** | Scrie notificările de trimis, cu canalul și ora cea mai devreme | Nu trimite nimic direct; Worker-ul trimite după commit |
| **AuditLog** | Jurnalul acțiunilor Administratorului și al accesului la acte | Nu poate fi modificat din API |

**Componentele Worker-ului**

| Job | Când | Ce face |
| --- | --- | --- |
| ExpiryJob | La 15 s | Cererile `Trimisă` cu termenul trecut → `Expirată`; outbox: rezultat + alternative pentru Client |
| SmsFallbackJob | La 1 min | Cereri noi nedeschise de Furnizor după 30 min, cu > 30 min până la termen → SMS (FR-17) |
| ReminderJob | La 1 min | Mementouri cu 2 h înainte de ședință |
| FinalizeJob | La 10 min | Ședințe terminate de 48 h, fără declarație → `Finalizată` |
| VerificationJob | Zilnic, 03:00 | Avertizări la 30 și 7 zile; la expirare: profil ascuns, cereri refuzate, ședințe viitoare anulate (FR-4) |
| OutboxSender | Continuu | Trimite rândurile scadente la Serviciul push sau la Furnizorul SMS; reîncearcă la 1, 5, 15 min, apoi la 1 h, cel mult 24 h; nu trimite între 22:00 și 08:00 (FR-17). Un mesaj pentru o cerere care a devenit finală între timp este anulat |
| OutageMonitor | La 30 s | Verifică `/ready` prin Load Balancer; după > 5 min fără răspuns înregistrează întreruperea și, la revenire, prelungește termenele cererilor afectate (2.3) |

Fiecare job lucrează pe rânduri din baza de date, nu pe temporizatoare în
memorie. **După o repornire, Worker-ul continuă de unde a rămas**: orice rând
scadent este încă în baza de date.

### 3.4 Trimiterea unei cereri

Clientul trimite aceeași cerere la Ana și la Ion (FR-8).

```mermaid
sequenceDiagram
    participant App as Aplicația mobilă (Client)
    participant API as API Application
    participant DB as Baza de date
    participant W as Worker
    participant Push as Serviciu push

    App->>API: POST cerere: Beneficiar, interval, adresă, Furnizori [Ana, Ion], cheie de idempotență K
    API->>API: Validează datele, calculează termenul în ore de zi (FR-9)
    API->>DB: Tranzacție: verifică din nou programul Anei și al lui Ion, inserează 2 cereri Trimise în același grup, 2 rânduri outbox, salvează K
    alt Commit
        DB-->>API: Salvat
        API-->>App: 201: 2 cereri Trimise, termenul 10:00
    else Un Furnizor nu mai este liber
        DB-->>API: Interval ocupat pentru Ion
        API-->>App: 409 „Ion nu mai este liber în acest interval”, nimic salvat
    else Răspunsul se pierde pe rețeaua mobilă
        Note over App: Fără răspuns, utilizatorul apasă din nou
        App->>API: Aceeași cerere cu aceeași cheie K
        API->>DB: Caută K
        DB-->>API: Rezultatul primei încercări
        API-->>App: Același 201, nicio cerere nouă (FR-25)
    end
    W->>DB: Ia rândurile outbox scadente
    W->>Push: Notificare „Cerere nouă, răspunde până la 10:00” către Ana și Ion
    alt Acceptat de Serviciul push
        Push-->>W: OK
        W->>DB: Marchează rândurile trimise
    else Eroare sau timeout 5 s
        Note over W,DB: Rândul rămâne netrimis, reîncercare la 1, 5, 15 min. Cererea nu se schimbă
    end
```

**Punctul de succes:** commit-ul tranzacției. Înainte de el nu există nicio
cerere; după el, cererea există chiar dacă nicio notificare nu ajunge.

### 3.5 Acceptare, a doua acceptare și expirare

Aceasta este secvența care dovedește FR-11, FR-21 și QR-3.

```mermaid
sequenceDiagram
    participant Ana as Aplicația (Ana)
    participant Ion as Aplicația (Ion)
    participant API as API Application
    participant DB as Baza de date
    participant W as Worker

    Ana->>API: Acceptă cererea A
    API->>DB: Tranzacție: Trimisă → Acceptată numai dacă starea e Trimisă și now() < termen, creează ședința, retrage cererile din grup, refuză cererile Anei suprapuse, outbox
    DB-->>API: Commit
    API-->>Ana: 200: ședință acceptată, adresa și datele Beneficiarului
    Ion->>API: Acceptă cererea B (din același grup)
    API->>DB: Aceeași tranziție condiționată pentru B
    DB-->>API: 0 rânduri: B este deja Retrasă
    API-->>Ion: 409 „Clientul a ales deja alt furnizor”, fără adresă
    Note over W,DB: La 10:00 ExpiryJob aplică Trimisă → Expirată numai pe cererile încă Trimise. A și B nu mai sunt Trimise, deci nu se schimbă
    alt Răspunsul către Ana se pierde
        Ana->>API: Acceptă A din nou
        API->>DB: Tranziția condiționată
        DB-->>API: 0 rânduri, A este Acceptată de Ana
        API-->>Ana: Același 200 (FR-25)
    end
```

Regulile care fac secvența corectă:

- **Tranziții condiționate.** Acceptarea, refuzul, retragerea și expirarea
  schimbă o cerere numai din starea `Trimisă`. Prima care face commit câștigă;
  celelalte găsesc 0 rânduri și citesc rezultatul final.
- **Termenul se verifică în baza de date** (`now() < termen`), nu în aplicație și
  nu în Worker. O acceptare după termen eșuează chiar dacă Worker-ul este oprit.
  Worker-ul decide doar *când* se anunță expirarea (QR-2), nu *dacă* o
  acceptare întârziată trece (QR-3).
- **Constrângeri de nesuprapunere în baza de date** pentru ședințele unui
  Furnizor și ale unui Beneficiar (FR-20). Dacă două cereri din grupuri diferite
  sunt acceptate de același Furnizor în aceeași secundă, a doua tranzacție
  eșuează și primește „Ocupat”.
- **Ce vede fiecare:** Ana primește datele Beneficiarului numai în răspunsul la
  acceptarea reușită; Ion nu le primește niciodată (FR-19).

### 3.6 Notificare pierdută, SMS de rezervă și expirare

```mermaid
sequenceDiagram
    participant API as API Application
    participant DB as Baza de date
    participant W as Worker
    participant Push as Serviciu push
    participant SMS as Furnizor SMS
    participant App as Aplicația mobilă (Client)

    Note over API,DB: 08:10 cererea pentru Ana este salvată, termenul 10:00
    W->>Push: Notificare către Ana
    Push-->>W: Eroare: token de dispozitiv invalid
    W->>DB: Rând marcat eșuat definitiv, Ana nu va primi push până nu redeschide aplicația
    Note over W: 08:40 SmsFallbackJob: cererea nu a fost deschisă, termenul e peste 80 min
    W->>SMS: „Ai o cerere nouă în Sprijin Acasă, răspunde până la 10:00”
    alt SMS acceptat
        SMS-->>W: OK
        Note over API: Ana deschide aplicația și acceptă (3.5)
    else Furnizorul SMS nu răspunde 5 s
        Note over W,DB: Reîncercare la 1, 5, 15 min. Cererea rămâne Trimisă
        Note over W: 10:00 ExpiryJob: Trimisă → Expirată, outbox către Client cu 5 alternative
        W->>Push: „Ana nu a răspuns, iată Furnizori liberi în același interval”
        App->>API: Clientul deschide cererea
        API-->>App: Expirată, cu alternative
    end
```

**Ce rămâne corect:** cererea are mereu un singur rezultat, la termen. Pierderea
notificării afectează doar dacă Furnizorul răspunde, nu starea. Cererile
expirate fără să fi fost deschise sunt măsurate (2.4).

### 3.7 Verificarea unui Furnizor

```mermaid
sequenceDiagram
    participant FApp as Aplicația mobilă (Furnizor)
    participant API as API Application
    participant Docs as Stocarea actelor
    participant DB as Baza de date
    participant Console as Consola de administrare

    FApp->>API: Încarcă cazierul PDF, emis acum 12 zile
    API->>API: Verifică tipul, mărimea ≤ 10 MB, data emiterii ≤ 90 de zile
    API->>Docs: Salvează fișierul criptat
    Docs-->>API: Salvat
    API->>DB: Act atașat profilului, profil În verificare
    API-->>FApp: „În verificare, decizie până la <data + 3 zile lucrătoare>”
    Console->>API: Deschide cazierul
    API->>DB: Scrie în jurnalul de acces: Administrator, act, ora
    API->>Docs: Citește fișierul
    Docs-->>API: Fișierul
    API-->>Console: PDF-ul, fără adresă publică
    Note over Console: Administratorul verifică semnătura electronică în afara sistemului
    Console->>API: Aprobă
    API->>DB: Verificat până la azi + 12 luni, outbox către Furnizor
    API-->>Console: Aprobat
```

Dacă stocarea actelor nu răspunde la încărcare, API-ul întoarce „Încărcarea nu
a reușit, reîncearcă” și profilul nu trece în verificare cu un act lipsă. Dacă
scrierea în jurnalul de acces eșuează, actul **nu** este afișat (QR-7).

### 3.8 Verificarea proiectării față de cerințe

| Cerință | Cum o îndeplinește proiectarea | Unde |
| --- | --- | --- |
| FR-8, FR-25 | O tranzacție pentru tot grupul de cereri; cheie de idempotență | 3.4 |
| FR-9 | Termenul calculat de RequestService, salvat pe cerere | 3.3, 3.4 |
| FR-10, FR-11, FR-20, FR-21, QR-3 | Tranziții condiționate, termen verificat în baza de date, constrângeri de nesuprapunere | 3.5 |
| FR-19, QR-7 | AccessPolicy; actele numai prin API, cu jurnal de acces | 3.3, 3.5, 3.7 |
| FR-17, QR-4 | Outbox în aceeași tranzacție; OutboxSender cu reîncercări; SmsFallbackJob | 3.4, 3.6 |
| QR-2 | ExpiryJob la 15 s, două instanțe Worker; lucrul stă în baza de date | 3.3, 3.6 |
| FR-4, FR-16, FR-22 | VerificationJob și SafetyService anulează în aceeași tranzacție | 3.3 |
| QR-5 | Două instanțe API în spatele Load Balancer-ului; prelungirea termenelor după întrerupere | 3.2, 3.3 |
| QR-6 | Standby sincron; outbox și stări în aceeași bază de date | 3.2 |
| FR-2, FR-3 | Încărcarea verificată, decizia Administratorului | 3.7 |
| QR-1 | Căutarea direct în baza de date; de verificat prin măsurare | 2.4, 3.2 |

### 3.9 Ipoteze și întrebări deschise

| Element | Acțiune următoare | Responsabil | Când |
| --- | --- | --- | --- |
| Căutarea fără motor separat ține p95 ≤ 1.5 s | Test cu 2,000 de Furnizori și programul pe 30 de zile | Studentul | Secțiunea 4 |
| Q7. Datele pot fi găzduite în afara Moldovei (Legea 195/2024, transfer transfrontalier)? | Verifică regulile de transfer și lista țărilor cu protecție adecvată | Studentul | Înainte de alegerea găzduirii |
| Q8. Un cod SMS pentru autentificare adaugă SMS-uri peste cele ~6,400/lună (Q5) | Estimează autentificările: token-ul de reîmprospătare durează 30 de zile | Studentul | Secțiunea 4 |
| Risc: dacă Furnizorul SMS cade, nu se pot face autentificări noi | Cine are sesiune continuă; mesaj clar la autentificare. Al doilea Furnizor SMS dacă incidentele sunt frecvente | Proprietarul produsului | După lansarea pilot |

## 4. Traseul cererilor: instanțe, bază de date, cache

Metoda din Lab. 4: ținta cu marjă → numărul de instanțe, cu pierderea uneia →
rutare → starea care trebuie să rămână → baza de date → cache. Cerințele
proiectului spun că proiectul nu repetă fiecare sarcină din laboratoare: aici
estimarea (2.1) arată că debitul nu creează presiune, deci secțiunea
**justifică o proiectare simplă și o măsoară**, în loc să adauge replici și cache.

### 4.1 Ce preiau și ce schimb

| Nr. | Decizie anterioară | Aici | De ce |
| --- | --- | --- | --- |
| S1 | 2 instanțe API, 2 Worker (3.2) | Confirmat prin calcul (4.2) | Pierderea unei instanțe nu oprește serviciul |
| S2 | Căutarea direct în baza de date (3.2) | **Măsurată**: p95 = 6.82 ms la 10 căutări/s (4.4) | QR-1 cere p95 ≤ 1.5 s în aplicație |
| S3 | Bază de date: primar + standby sincron | Fără replici de citire (4.4) | Din măsurare: cel mult ~2% dintr-un CPU la ținta de proiectare |
| S4 | — | Fără cache comun; numai cache pe dispozitiv pentru fotografii și ultima stare văzută (4.5) | Nicio citire repetată costisitoare; datele de siguranță trebuie să fie actuale |

### 4.2 Instanțele API și rutarea

```text
ținta cu marjă (2.1)             = 10 RPS   (6.26 RPS calculat, rotunjit în sus)
o instanță API (ipoteză A1)       ≥ 50 RPS  (1 vCPU, 1 GiB; de măsurat cu tot API-ul)

pentru încărcare                  = ceil(10 / 50) = 1 instanță
cu pierderea uneia: 1 instanță    -> 0 RPS   < 10   -> nu ajunge
cu 2 și pierderea uneia           -> 50 RPS  >= 10  -> ajunge

minim = 2 instanțe API pregătite
```

A doua instanță există pentru disponibilitate (QR-5: 25.2 min pe lună ziua),
nu pentru capacitate. Un deploy înlocuiește instanțele pe rând, fără întrerupere.
Ipoteza A1 este prudentă: baza de date singură a servit ~453 de căutări/s pe un
CPU (4.4), deci API-ul, nu baza de date, va fi prima limită.

**Rutarea: L7, round robin.**

- Aplicația mobilă păstrează o conexiune HTTP/2 deschisă. Un distribuitor L4
  ar trimite toate cererile unui telefon la aceeași instanță; L7 alege pentru
  fiecare cerere și oprește rutarea către o instanță care pică `/ready`.
- Instanțele sunt identice și fără stare locală (4.3), deci nu este nevoie de
  afinitate.
- **Limita:** round robin numără cereri, nu muncă. O încărcare de act de 10 MB
  pe 4G ține o conexiune câteva secunde, iar o căutare durează ~10 ms. Răspuns:
  limita de 10 MB, timeout separat pentru încărcări (60 s) și p95 urmărit per
  instanță.

`/ready` verifică că procesul a pornit și că ajunge la baza de date. **Nu
verifică Furnizorul SMS sau Serviciul push**: căderea lor nu trebuie să scoată
din rutare instanțe care pot servi tot restul.

### 4.3 Starea după pierderea unei instanțe

| Stare | Unde stă | Dacă o instanță API se oprește |
| --- | --- | --- |
| Conturi, Beneficiari, Furnizori, program, cereri, ședințe, recenzii | Baza de date | Neafectate |
| Notificările de trimis | Outbox, în baza de date | Neafectate; Worker-ul le trimite |
| Cheile de idempotență și răspunsurile salvate (FR-25) | Baza de date, 24 h | Repetarea merge la altă instanță și primește același răspuns |
| Token-uri de reîmprospătare | Baza de date (hash), revocabile | Neafectate |
| Actele | Stocarea actelor | Neafectate |
| **Poate rămâne doar în memorie:** | | |
| Cererea HTTP în curs | Instanța | Eșuează fără răspuns; aplicația repetă cu aceeași cheie (3.4) |
| Încărcarea unui act în curs | Instanța | Se pierde; aplicația o reia. Profilul nu trece în verificare cu act lipsă (3.7) |
| Conexiunile la baza de date | Instanța | Se redeschid |

**Worker:** un job întrerupt nu a făcut commit, deci rândurile lui rămân
scadente și le ia cealaltă instanță (3.2). O notificare predată Serviciului
push, dar nemarcată înainte de oprire, poate fi trimisă de două ori; mesajul
poartă ID-ul cererii, iar aplicația afișează o singură dată aceeași notificare.

### 4.4 Baza de date și măsurarea căutării

**Fără replici de citire.** Am măsurat interogarea de căutare (FR-7) pe
PostgreSQL 17, într-un container limitat la **1 CPU și 1 GiB**. Schema este cea
reală: modelele SQLAlchemy și migrarea Alembic din 5.2, cu toate constrângerile
(inclusiv cele de excludere). Datele au volumul țintei de proiectare și sunt
generate determinist (`random.Random(42)`, nume din Faker `ro_RO`):

| Date generate | Valoare |
| --- | --- |
| Furnizori (5% în așteptarea verificării, 1% suspendați) | 2,000 |
| Clienți / Beneficiari | 20,000 / 26,071 |
| Ferestre de program săptămânal | 7,993 |
| Ședințe: 12 luni de istoric + următoarele 30 de zile, fiecare cu grupul și cererea ei | 246,418 (18,616 programate în viitor) |
| Candidați respinși pentru că s-ar fi suprapus (Furnizor sau Beneficiar) | 13,582 |
| Mărimea bazei | 214 MB |

Interogarea filtrează după categorie, sector și verificare valabilă la data
ședinței, cere o fereastră de program care acoperă tot intervalul și exclude
zilele blocate și ședințele programate suprapuse. Parametrii sunt aleși aleatoriu
la fiecare execuție. O căutare tipică (meditator, Centru, peste 5 zile, ora 16:00,
2 ore) găsește **82 de Furnizori**; pagina întoarce primii 20.

| Test | Căutări | p50 | p95 | p99 | Debit |
| --- | --- | --- | --- | --- | --- |
| La ținta de 10 căutări/s, 60 s | 571 | 3.09 ms | **6.82 ms** | 7.72 ms | 9.5/s |
| Cât de repede se poate, 4 clienți, 30 s | 13,602 | 1.88 ms | 76.77 ms | 79.86 ms | **453/s** |

```text
EXPLAIN (ANALYZE, BUFFERS) (meditator, Centru, peste 5 zile, 16:00, 2 ore):
  Buffers: shared hit=527        toate paginile citite din memorie
  Planning Time: 2.338 ms
  Execution Time: 4.916 ms
```

Concluzii:

- **QR-1 nu este în pericol din cauza bazei de date:** 6.82 ms din bugetul de
  1.5 s. Restul bugetului rămâne pentru rețeaua mobilă și API.
- **Capacitate:** 453 de căutări/s pe un CPU ≈ 45 × ținta de 10 RPS (care include
  toate apelurile, nu doar căutările). Chiar dacă fiecare apel ar costa cât o
  căutare, baza de date ar folosi `10 / 453 ≈ 2%` dintr-un CPU; căutările sunt
  doar ~34% din apeluri (2.4), deci încărcarea reală este mai mică.
- p95 de ~77 ms din testul de capacitate este așteptarea la coadă: 4 clienți
  împart un singur CPU. La ținta de proiectare coada nu apare.
- Testul nu include scrierile concurente. Ele sunt ~0.31/s la vârf (2.1) și nu
  schimbă concluzia.

**Primar + standby sincron.**

- Fiecare commit așteaptă confirmarea standby-ului: o cerere acceptată nu se
  pierde la căderea primarului (QR-6). Costul este o latență de scriere puțin
  mai mare, neglijabilă la 0.31 scrieri/s.
- **Standby-ul cade:** cu un singur standby sincron, scrierile s-ar bloca. După
  10 s fără standby, primarul trece la replicare asincronă și se declanșează o
  alertă. Până la readucerea standby-ului, QR-6 nu este garantat; risc acceptat
  și înregistrat (4.7).
- **Primarul cade:** standby-ul preia rolul (~30–60 s, de verificat cu produsul
  ales). Între timp API-ul întoarce `503` cu `Retry-After`, aplicația arată
  „Indisponibil momentan, reîncearcă”, iar o acțiune repetată este sigură
  (FR-25). Dacă întreruperea depășește 5 minute, termenele se prelungesc (2.3).
- **Limite de conexiuni:** 20 per instanță API, 5 per instanță Worker, în total
  50, sub limita implicită de 100. Timeout pentru o interogare: 1 s la căutare,
  3 s la scrieri; la depășire, `503`, nu o așteptare fără sfârșit.

**Reproducere:** `sh SD/course-project/bench/run.sh` (Docker și uv). Scriptul
pornește PostgreSQL, aplică migrarea din [`api/migrations/`](api/migrations/),
încarcă datele cu [`bench/seed.py`](bench/seed.py) (prin `COPY`, ~25 s) și
rulează [`bench/search.sql`](bench/search.sql) cu `pgbench`.

### 4.5 Container View cu instanțele

```mermaid
flowchart LR
    mobile["Aplicația mobilă"]
    console["Consola de administrare"]
    push["Serviciu push<br/>Sistem extern"]
    sms["Furnizor SMS<br/>Sistem extern"]

    subgraph system["Sprijin Acasă"]
        lb["Load Balancer<br/>L7, round robin, /ready"]
        subgraph apis["API Application — 2 instanțe, 1 vCPU, 1 GiB"]
            api1["API 1"]
            api2["API 2"]
        end
        subgraph workers["Worker — 2 instanțe"]
            w1["Worker 1"]
            w2["Worker 2"]
        end
        subgraph db["Baza de date"]
            primary[("Primar<br/>Toate citirile și scrierile")]
            standby[("Standby sincron<br/>Preia rolul la căderea primarului")]
            primary -->|"Replicare sincronă; asincronă după 10 s fără standby"| standby
        end
        docs[("Stocarea actelor<br/>Privată, criptată, copie zilnică")]
    end

    mobile -->|"HTTPS"| lb
    console -->|"HTTPS"| lb
    lb --> api1
    lb --> api2
    api1 -->|"Pool de 20 de conexiuni"| primary
    api2 -->|"Pool de 20 de conexiuni"| primary
    api1 --> docs
    api2 --> docs
    w1 -->|"Rânduri scadente, blocate per instanță"| primary
    w2 -->|"Rânduri scadente, blocate per instanță"| primary
    w1 --> push
    w2 --> push
    w1 --> sms
    w2 --> sms
    api1 -->|"Cod de autentificare"| sms
    api2 -->|"Cod de autentificare"| sms
```

### 4.6 Cache: ce am analizat și de ce nu adaug unul comun

Un cache comun trebuie să elimine o muncă repetată și scumpă, fără să conțină
date private (Lab. 4). Am analizat candidații:

| Candidat | Muncă repetată | Problema | Decizie |
| --- | --- | --- | --- |
| Rezultatele căutării | Puțină: cheia include data, ora, durata, sectorul și categoria; rar se repetă exact | Disponibilitatea se schimbă la fiecare acceptare; un rezultat vechi trimite Clientul la un Furnizor ocupat | **Nu.** Interogarea durează ~10 ms (4.4) |
| Profilul public al unui Furnizor | ~2 citiri per căutare, ~0.12/s în medie | O suspendare sau o verificare expirată trebuie să scoată profilul imediat (FR-16, FR-22); un TTL ar lăsa un Furnizor suspendat vizibil | **Nu.** Siguranța cere date actuale |
| Nota medie și numărul de ședințe | Calculate din recenzii la fiecare citire | Se schimbă rar | **Nu cache:** se păstrează ca valori derivate pe profil, actualizate la fiecare recenzie (consistență ≤ 10 min, 2.3). Modelul datelor (secțiunea 5) |
| Fotografiile Furnizorilor | Cel mai mare volum transferat; se schimbă rar | Nu sunt publice: numai utilizatorii autentificați le văd | **Da, pe dispozitiv:** adresă cu versiune (`/photos/{id}?v=3`), `Cache-Control: private, max-age=86400`. Fără CDN public |
| Cererile și ședințele proprii | Recitite la fiecare deschidere | Date private | **Da, pe dispozitiv, doar pentru afișare fără rețea**, cu eticheta „Actualizat la HH:MM”. Orice acțiune cere rețea și starea curentă de la API |

**Când revin asupra deciziei:** dacă p95 al căutării în API depășește 300 ms,
sau baza de date depășește 50% CPU la vârf. Primul candidat ar fi atunci
profilul public, cu invalidare la suspendare, nu cu TTL.

Fără cache comun nu există încărcare în avans și nici acces de rezervă la
sursă: fiecare citire merge la sursă, iar sursa are de ~20 de ori capacitatea
necesară.

### 4.7 Verificare și întrebări deschise

| Cerință | Cum este îndeplinită | Dovadă |
| --- | --- | --- |
| QR-1 (căutare p95 ≤ 1.5 s) | Interogare de ~5 ms (p95 6.82 ms), fără cache | Măsurare 4.4 |
| QR-5 (99.9% ziua) | 2 instanțe API, 2 Worker, failover al bazei de date, prelungirea termenelor | 4.2, 4.3, 4.4 |
| QR-6 (RPO = 0) | Standby sincron | 4.4, cu excepția ferestrei fără standby |
| FR-16, FR-22 (suspendarea, imediat) | Fără cache pentru profiluri | 4.6 |
| FR-25 (repetare sigură) | Cheile de idempotență în baza de date, nu în instanță | 4.3 |

| Element | Acțiune următoare | Responsabil | Când |
| --- | --- | --- | --- |
| A1: o instanță API ≥ 50 RPS | Test de încărcare cu tot API-ul, după implementare | Studentul | Înainte de lansare |
| Risc: fereastra fără standby sincron | Alertă la trecerea în modul asincron; ținta de readucere 1 h | Inginerul de platformă | Înainte de lansare |
| Durata reală a failover-ului bazei de date | Măsoară cu produsul ales; dacă > 5 min, termenele se prelungesc automat (2.3) | Studentul | Secțiunea 5 |
| Q7 (găzduirea datelor) rămâne deschisă | Vezi 3.9 | Studentul | Înainte de alegerea găzduirii |

## 5. Modelul datelor și API-ul

Metoda din Lab. 5: produse → modelul datelor → endpoint-uri → definiții în cod →
OpenAPI generat → fluxul clientului. Contractul este în
[`api/`](api/): cod FastAPI din care se generează
[`api/openapi.yaml`](api/openapi.yaml) și [`api/openapi.json`](api/openapi.json).
**Toate serviciile sunt stub-uri** (`501 not_implemented`); rutele, modelele,
validarea, rolurile, erorile și exemplele sunt reale.

### 5.1 Alegerea produselor

| Nevoie (secțiunea) | Produs ales | De ce | Alternativă respinsă |
| --- | --- | --- | --- |
| Baza de date (3.2, 3.5, 4.4) | **PostgreSQL 17** | Constrângeri de excludere pe intervale (FR-20: nicio suprapunere, verificată de bază, nu de cod); `SELECT … FOR UPDATE SKIP LOCKED` pentru cei doi Worker (3.2); replicare sincronă (QR-6); măsurat în 4.4 | O bază fără constrângeri de excludere: suprapunerea s-ar verifica în cod, cu blocări explicite, ușor de greșit |
| API și Worker (3.2) | **Python 3.12, FastAPI, Pydantic; SQLAlchemy 2.0 + Alembic** | Contractul OpenAPI se generează din cod (ca în Lab. 5), iar migrarea bazei din modelele SQLAlchemy; API-ul și Worker-ul împart modelele și regulile, într-un singur cod sursă cu două procese | Două limbaje pentru API și Worker: regulile de stare ar fi scrise de două ori |
| Stocarea actelor (3.2) | **Stocare de obiecte compatibilă S3**, cu criptare pe server | Fișiere mari, private, cu copii zilnice (2.2, QR-6). Produsul concret (găzduit în Moldova sau în cloud) depinde de Q7 | Fișierele în baza de date: copiile de siguranță ar crește de ~18 ori |
| Notificări push (1.7) | **Firebase Cloud Messaging** | Un singur serviciu pentru Android și iOS (trimite prin APNs cu cheia aplicației) | Integrare separată cu APNs: două căi de trimitere și de eroare |
| SMS (1.7) | **Un agregator SMS local** | Coduri și SMS de rezervă către numere `+373`; furnizorul se alege după oferte (Q5) | — |
| Aplicația mobilă (1.4) | **Flutter** (confirmat de Student, 2026-12-07) | Un singur cod pentru Android și iOS, interfață ro/ru. Nu schimbă contractul API | Două aplicații native: dublu de lucru pentru același ecran |
| Consola de administrare | Aplicație web, același API | Rolul `admin` (3.2) | — |

### 5.2 Modelul datelor

Modelul există și în cod: modele SQLAlchemy 2.0 în
[`api/app/db/models.py`](api/app/db/models.py) și migrarea Alembic generată din
ele, [`api/migrations/versions/0001_initial_schema.py`](api/migrations/versions/0001_initial_schema.py).
Valorile închise (stări, categorii, sectoare) sunt aceleași enum-uri ca în API,
stocate ca text cu `CHECK`. Numele stocate sunt `snake_case`, în API `camelCase`.

| Entitate | Scop | Identitate | Cine o scrie |
| --- | --- | --- | --- |
| **Account** | Un utilizator: Client, Furnizor sau Administrator | `account_id`; `phone` unic | IdentityService |
| **Device** | Instalarea aplicației și token-ul push | `device_id` | Aplicația, prin API |
| **RefreshToken** | Sesiunea de 30 de zile, revocabilă | hash-ul token-ului | IdentityService |
| **SignInCode** | Codul SMS, 5 minute, cel mult 5 încercări | (`phone`, `created_at`) | IdentityService |
| **Beneficiary** | Persoana îngrijită, descrisă de Client | `beneficiary_id` | Clientul |
| **ProviderProfile** | Profilul public, verificarea și contoarele Furnizorului | `provider_id` = `account_id` | Furnizorul; Administratorul pentru verificare |
| **ProviderDocument** | Un act încărcat; fișierul stă în stocarea actelor | `document_id` | Furnizorul |
| **WeeklySlot**, **BlockedDay** | Programul săptămânal și zilele blocate | (`provider_id`, `weekday`, `starts`); (`provider_id`, `day`) | Furnizorul |
| **RequestGroup** | Aceeași cerere trimisă la 1–3 Furnizori: Beneficiar, interval, adresă | `group_id` | RequestService |
| **SessionRequest** | Cererea către un Furnizor și starea ei | `request_id` | RequestService, ExpiryJob |
| **Session** | O cerere acceptată: intervalul rezervat | `session_id` | RequestService, SessionService, FinalizeJob |
| **Review** | Recenzia unei ședințe finalizate și răspunsul | `review_id`; `session_id` unic | ReviewService |
| **Incident** | O raportare către Administrator | `incident_id` | SafetyService |
| **OutboxMessage** | O notificare de trimis (3.2) | `message_id` | API, în tranzacția schimbării; OutboxSender |
| **IdempotencyRecord** | Răspunsul salvat pentru o cheie (FR-25), 24 h | (`account_id`, `key`) | Router |
| **AuditLog** | Acțiunile Administratorului și accesul la acte | `entry_id` | AdminService; doar adăugare |
| **Outage** | O întrerupere a API-ului > 5 min (2.3) | `outage_id` | OutageMonitor |

**Câmpurile entităților centrale**

**SessionRequest**

| Câmp | Sens | Exemplu | Dacă lipsește |
| --- | --- | --- | --- |
| `request_id`, `group_id`, `provider_id` | Cererea, grupul, Furnizorul | `7a1c…51` | Obligatorii |
| `state` | `sent`, `accepted`, `declined`, `expired`, `withdrawn` | `sent` | Obligatoriu |
| `closed_reason` | De ce a ieșit din `sent` (`chose_other_provider`, `deadline_passed`…) | `null` | `null` cât timp e `sent` |
| `deadline_at` | Termenul calculat (FR-9), posibil prelungit (2.3) | `2026-12-08T08:00:00Z` | Obligatoriu |
| `opened_at` | Prima deschidere de către Furnizor; oprește SMS-ul de rezervă | `null` | `null` până la deschidere |
| `decided_at` | Momentul ieșirii din `sent`, ora bazei de date | `null` | `null` cât timp e `sent` |
| `decline_reason`, `decline_note` | Motivul refuzului | `busy` | Numai pentru `declined` |

**Session**

| Câmp | Sens | Exemplu | Dacă lipsește |
| --- | --- | --- | --- |
| `session_id`, `request_id` | Ședința și cererea acceptată (unică) | `5e6f…60` | Obligatorii |
| `provider_id`, `beneficiary_id`, `client_id` | Copiate din cerere, pentru constrângeri | — | Obligatorii |
| `during` | Intervalul `[start, sfârșit)` | `[2026-12-08 10:00Z, 14:00Z)` | Obligatoriu |
| `state` | `scheduled`, `cancelled`, `completed`, `disputed` | `scheduled` | Obligatoriu |
| `cancelled_by`, `cancel_reason`, `late_cancellation` | Anularea (FR-12) | `null`, `null`, `false` | Numai pentru `cancelled` |
| `not_held_by`, `dispute_outcome` | Contestarea și decizia (FR-14) | `null` | Numai pentru `disputed` / după decizie |
| `beneficiary_snapshot` | Prenumele și vârsta la momentul cererii (FR-18) | `{"firstName":"Matei","ageYears":6}` | Obligatoriu |

**ProviderProfile**

| Câmp | Sens | Exemplu | Dacă lipsește |
| --- | --- | --- | --- |
| `display_name`, `categories`, `subjects`, `sectors`, `hourly_rate_mdl`, `bio`, `experience_years` | Profilul public | `Ana M.`, `[babysitter]` | Obligatorii, în afară de `subjects` și `bio` |
| `verification_state` | `draft`, `pending`, `approved`, `rejected`, `expired` | `approved` | Obligatoriu; implicit `draft` |
| `verified_until` | Valabilitatea verificării (FR-4) | `2027-09-14` | `null` până la prima aprobare |
| `decision_due_at`, `rejection_reason` | Termenul deciziei (FR-5), motivul respingerii | `null` | `null` în afara stărilor respective |
| `suspended`, `suspended_reason` | Suspendarea (FR-16) | `false` | Obligatoriu |
| `rating_sum`, `rating_count`, `sessions_done`, `late_cancellations` | Contoare actualizate în tranzacția care le schimbă | `131`, `27`, `64`, `0` | `0` |
| `photo_version` | Versiunea fotografiei din adresă (4.6) | `3` | `null` fără fotografie |

**OutboxMessage**

| Câmp | Sens | Exemplu |
| --- | --- | --- |
| `recipient_id`, `channel` (`push`, `sms`), `template`, `payload` | Ce se trimite și cui | `push`, `request_new`, `{"requestId":"7a1c…51"}` |
| `not_before` | Cel mai devreme; `+30 min` pentru SMS-ul de rezervă, `08:00` pentru orele de noapte | `2026-12-08T06:40:00Z` |
| `state`, `attempts`, `last_error` | `pending`, `sent`, `failed`, `cancelled` | `pending`, `0`, `null` |
| `related_request_id` | Pentru anularea mesajului când cererea devine finală | `7a1c…51` |

Celelalte entități au câmpurile din tabelul de entități plus `created_at`.
Exemple: `Beneficiary(first_name, age_years, category, needs, deleted_at)`,
`ProviderDocument(kind, storage_key, issued_on, sha256, uploaded_at)`,
`AuditLog(admin_id, action, target_type, target_id, at)`.

```mermaid
erDiagram
    ACCOUNT ||--o{ DEVICE : "are"
    ACCOUNT ||--o{ REFRESH_TOKEN : "are"
    ACCOUNT ||--o{ BENEFICIARY : "Client descrie"
    ACCOUNT ||--o| PROVIDER_PROFILE : "Furnizor are"
    PROVIDER_PROFILE ||--o{ PROVIDER_DOCUMENT : "încarcă"
    PROVIDER_PROFILE ||--o{ WEEKLY_SLOT : "program"
    PROVIDER_PROFILE ||--o{ BLOCKED_DAY : "blochează"
    ACCOUNT ||--o{ REQUEST_GROUP : "Client trimite"
    BENEFICIARY ||--o{ REQUEST_GROUP : "pentru"
    REQUEST_GROUP ||--|{ SESSION_REQUEST : "1-3 cereri"
    PROVIDER_PROFILE ||--o{ SESSION_REQUEST : "primește"
    SESSION_REQUEST ||--o| SESSION : "acceptată devine"
    SESSION ||--o| REVIEW : "recenzie"
    SESSION_REQUEST ||--o{ OUTBOX_MESSAGE : "notificări"
    ACCOUNT ||--o{ INCIDENT : "raportează"
    PROVIDER_DOCUMENT ||--o{ AUDIT_LOG : "acces jurnalizat"

    SESSION_REQUEST {
        uuid request_id PK
        uuid group_id FK
        uuid provider_id FK
        text state
        timestamptz deadline_at
        timestamptz opened_at
    }
    SESSION {
        uuid session_id PK
        uuid request_id FK "unic"
        uuid provider_id FK
        uuid beneficiary_id FK
        tstzrange during
        text state
    }
    REQUEST_GROUP {
        uuid group_id PK
        uuid client_id FK
        uuid beneficiary_id FK
        tstzrange during
        int repeat_weeks
    }
    PROVIDER_PROFILE {
        uuid provider_id PK
        text verification_state
        date verified_until
        bool suspended
    }
```

**Reguli impuse de baza de date**

| Regulă | Constrângere | Cerință |
| --- | --- | --- |
| Două ședințe programate ale aceluiași Furnizor nu se suprapun | `EXCLUDE USING gist (provider_id WITH =, during WITH &&) WHERE (state = 'scheduled')` | FR-20 |
| La fel pentru același Beneficiar | `EXCLUDE … (beneficiary_id WITH =, during WITH &&) WHERE (state = 'scheduled')` | FR-20 |
| O cerere devine cel mult o ședință | `UNIQUE (session.request_id)` | FR-11 |
| Un grup are cel mult o cerere acceptată | Index unic parțial `(group_id) WHERE state = 'accepted'` | FR-11 |
| O recenzie per ședință | `UNIQUE (review.session_id)` | FR-15, FR-23 |
| Un telefon, un cont | `UNIQUE (account.phone)` | FR-1 |
| O cheie de idempotență per cont | `PRIMARY KEY (account_id, key)` | FR-25 |
| Tranziție numai din `sent`, înainte de termen | `UPDATE … WHERE state = 'sent' AND now() < deadline_at` (3.5) | FR-21, QR-3 |

Ultima regulă nu este o constrângere declarativă, ci forma obligatorie a
fiecărei tranziții; testele din implementare o verifică pentru fiecare cale.
Celelalte reguli sunt în migrare și sunt verificate de teste (5.4). Datele de
test din 4.4 le respectă: 13,582 de ședințe generate care s-ar fi suprapus au
fost eliminate înainte de încărcare, altfel `COPY` ar fi eșuat.

**Starea din 1.6 în model.** Diagrama din 1.6 arată ciclul complet. În model el
este împărțit: `SessionRequest.state` acoperă `Trimisă → Acceptată / Refuzată /
Expirată / Retrasă`; după acceptare, `Session.state` acoperă `scheduled →
cancelled / completed / disputed`. Astfel, o cerere finală nu se mai schimbă,
iar ședința are propriile reguli.

**Valori derivate (nu se cer de la client)**

| Valoare | Calcul | Unde apare |
| --- | --- | --- |
| `deadlineAt` | `min(trimitere + 4 ore de zi, start − 2 h)`, plus prelungiri după `Outage` | Cerere |
| `ratingAvg` | `rating_sum / rating_count`, 2 zecimale; `null` fără recenzii | Card, profil |
| `finalizesAt` | `sfârșit + 48 h` | Ședință |
| `lateCancellation` | Anulare cu < 24 h înainte de start | Ședință |
| `canReview` | Ședință `completed`, fără recenzie, cel mult 14 zile de la sfârșit | Ședință (Client) |
| Căutabil | `approved` ∧ ¬`suspended` ∧ `verified_until ≥ data ședinței` | Căutare (FR-22) |

### 5.3 Endpoint-urile

41 de operații, grupate pe resurse. `C` = Client, `F` = Furnizor, `A` = Administrator.

| Grup | Operații | Rol |
| --- | --- | --- |
| Autentificare | `POST /v1/auth/code` `sendSignInCode`, `POST /v1/auth/token` `createTokens`, `POST /v1/auth/refresh` `refreshTokens` | public |
| Cont | `GET`/`PATCH /v1/me`, `PUT /v1/me/device` `registerDevice` | toți / C, F |
| Beneficiari | `GET`/`POST /v1/me/beneficiaries`, `DELETE /v1/me/beneficiaries/{beneficiaryId}` | C |
| Căutare | `GET /v1/providers` `searchProviders`; `GET /v1/providers/{providerId}`, `/reviews`, `/photo` | C (căutare); C, F |
| Profilul Furnizorului | `GET`/`PUT /v1/provider-profile`, `POST …/documents` `uploadDocument`, `POST …/submit` | F |
| Disponibilitate | `GET …/availability`, `PUT …/availability/weekly`, `POST`/`DELETE …/availability/blocked-days` | F |
| Cereri | `POST /v1/session-requests` `createSessionRequests`, `GET /v1/session-requests?as=…`, `GET /{requestId}`, `POST /{requestId}/accept`, `/decline`, `/withdraw`, `GET /{requestId}/alternatives` | C creează, retrage, vede alternative; F acceptă, refuză |
| Ședințe | `GET /v1/sessions`, `GET /{sessionId}`, `POST /{sessionId}/cancel`, `/not-held` | C, F |
| Recenzii | `POST /v1/sessions/{sessionId}/review`, `POST /v1/reviews/{reviewId}/reply` | C; F |
| Siguranță | `POST /v1/incidents` | C, F |
| Administrare | `GET /v1/admin/verifications`, `GET /v1/admin/providers/{providerId}/documents/{documentId}`, `POST …/approve`, `/reject`, `/suspend`, `POST /v1/admin/sessions/{sessionId}/resolve` | A |

**Reguli comune**

- **Identitatea vine din token.** Niciun corp de cerere nu conține `clientId`,
  `providerId` al autorului, `state` sau `deadlineAt`; un câmp necunoscut dă
  `400 unknown_field`.
- **Idempotență:** fiecare `POST` care creează sau schimbă starea (în afară de
  `/auth`) cere header-ul `Idempotency-Key` (UUID). Lipsa lui:
  `400 idempotency_key_required`. Aceeași cheie folosită de același cont pentru
  o altă cerere (altă rută sau alt corp): `422 idempotency_key_reused`, fără
  niciun efect. Codul este adăugat automat la toate cele 17 operații cu cheie
  (`app/api/openapi.py`), deci o rută nouă nu îl poate omite.
- **Resursa altcuiva:** `404`, nu `403` (nu dezvăluie existența).
  `403 role_not_allowed` numai pentru o rută a altui rol.
- **Paginare cu cursor** pentru liste care cresc (`nextCursor: null` la sfârșit);
  Beneficiarii (≤ 10) și grupul de cereri (≤ 3) se întorc întregi.
- **Timp:** ISO 8601 cu offset; `startsAt` fără offset dă `400 invalid_starts_at`.

**Coduri de stare**

| Cod | Când | Exemplu de `code` |
| --- | --- | --- |
| `400` | Date de intrare invalide | `invalid_provider_ids`, `idempotency_key_required`, `unknown_field` |
| `401` | Token lipsă, invalid sau expirat | `authentication_required` |
| `403` | Ruta este pentru alt rol | `role_not_allowed` |
| `404` | Resursa nu există sau nu este a acestui cont | `request_not_found`, `provider_not_found` |
| `409` | Starea s-a schimbat între timp | `client_chose_other_provider`, `provider_not_free`, `request_not_pending` |
| `422` | Regulă de produs; cheie de idempotență refolosită | `start_too_soon`, `criminal_record_too_old`, `day_has_sessions`, `idempotency_key_reused` |
| `429` | Prea multe cereri; `Retry-After` | `rate_limited` |
| `501` | Stub (secțiunea 5) | `not_implemented` |
| `503` | Nu s-a putut finaliza; repetarea cu aceeași cheie este sigură | `service_unavailable`, `sms_unavailable` |

**Diferența 409 / 422.** `409` spune „ai acționat pe o stare veche” (altcineva
a acceptat primul); aplicația reîncarcă cererea și arată starea nouă. `422`
spune „regula nu permite”; aplicația arată mesajul și nu reîncearcă.

**Limite:** 3 coduri SMS pe oră per telefon și 10 pe oră per adresă IP;
120 de citiri și 30 de scrieri pe minut per cont.

**Exemple** (complete în [`api/app/api/examples.py`](api/app/api/examples.py)):

`POST /v1/session-requests`, cu `Idempotency-Key`:

```json
{
  "beneficiaryId": "2b3c4d5e-6f70-4182-9394-a5b6c7d8e9f0",
  "providerIds": ["1f2e3d4c-0000-4000-8000-000000000a01", "1f2e3d4c-0000-4000-8000-000000000a02"],
  "startsAt": "2026-12-08T12:00:00+02:00",
  "durationHours": 4,
  "address": {"sector": "botanica", "street": "str. Dacia 23", "details": "bl. 2, ap. 41, interfon 41"},
  "notes": "Matei doarme la 13:00."
}
```

`GET /v1/session-requests/{requestId}`, văzută de Ana **înainte** de acceptare
(FR-19: fără nume, nevoi, adresă, telefon):

```json
{
  "requestId": "7a1c9e20-3b4d-4e5f-8a9b-0c1d2e3f4a51",
  "state": "sent",
  "closedReason": null,
  "deadlineAt": "2026-12-08T10:00:00+02:00",
  "startsAt": "2026-12-08T12:00:00+02:00",
  "endsAt": "2026-12-08T16:00:00+02:00",
  "clientFirstName": "Elena",
  "beneficiary": {"category": "babysitter", "ageYears": 6},
  "beneficiaryDetails": null,
  "address": null,
  "sector": "botanica",
  "counterpartPhone": null,
  "sessionId": null
}
```

După `POST …/accept`, același GET întoarce `beneficiaryDetails`, `address`,
`counterpartPhone` și `sessionId`. Ion, la `POST …/accept` după Ana:

```json
{"error": {"code": "client_chose_other_provider", "message": "The client has already chosen another provider"}}
```

### 5.4 OpenAPI generat din cod

```sh
cd SD/course-project/api
uv sync
uv run python generate_openapi.py    # OpenAPI 3.1.0: 37 paths, 41 operations -> openapi.json, openapi.yaml
uv run pytest                        # 117 passed
DATABASE_URL=postgresql+psycopg://… uv run alembic upgrade head   # creează schema
DATABASE_URL=postgresql+psycopg://… uv run alembic check          # modelele = migrarea
uv run python -m app                 # Swagger UI la http://127.0.0.1:8001/docs
```

Structura urmează straturile din Lab. 5 (refactorizat):

| Folder | Conținut |
| --- | --- |
| `app/api/v1/` | Câte un fișier per resursă: `auth`, `me`, `providers`, `provider_profile`, `requests`, `sessions`, `admin`; doar contractul HTTP |
| `app/services/` | Serviciile din Component View (3.3): `IdentityService`, `AccountService`, `BeneficiaryService`, `SearchService`, `ProviderService`, `RequestService`, `SessionService`, `ReviewService`, `SafetyService`, `AdminService`; toate stub-uri |
| `app/schemas/` | Mesajele JSON, enum-urile, eroarea unică |
| `app/db/` | Modelele SQLAlchemy ale tabelelor din 5.2 |
| `migrations/` | Migrarea Alembic generată din modele (`0001_initial_schema`) |
| `app/core/` | Configurație, erori, autentificare și roluri (`require_role`) |
| `tests/` | Testele contractului și ale modelului datelor |

**Ce verifică testele (117):** fiecare rută protejată dă `401` fără token;
fiecare operație ajunge la stub (`501`) cu rolul corect; 5 cazuri de rol greșit
dau `403`; rutele `/auth` sunt publice; 12 date invalide dau `400` cu codul
lor; lipsa sau forma greșită a `Idempotency-Key`; fiecare operație cu cheie
documentează `422 idempotency_key_reused`; exemplul „înainte de
acceptare” nu expune Beneficiarul; documentul salvat este identic cu cel
generat din cod. Pentru model (fără bază de date): fiecare regulă din 5.2 apare
în DDL (excluderile, indexul unic parțial, unicitățile, `CHECK`-urile), numele
constrângerilor sunt unice, valorile enum din tabele sunt cele din API, iar
migrarea creează toate cele 18 tabele.

**Nepotriviri găsite și corectate:**

| Nepotrivire | Cauză | Corectare |
| --- | --- | --- |
| Codul pentru header-ul lipsă era `invalid_idempotency__key` | Conversia `Idempotency-Key` → snake_case insera un `_` în plus | Funcția de conversie separă doar o literă mică urmată de una mare; test dedicat |
| `422 HTTPValidationError` pe fiecare operație | Implicit în FastAPI | Validarea dă `400`; 422-ul implicit e scos din document, cele declarate (reguli de produs) rămân |
| `null` dispărea din exemple | `get_openapi()` elimină valorile `null` | Exemplele sunt repuse exact (aceeași corectare ca în Lab. 5) |
| Rutele `/auth` apăreau cu securitate | Securitatea globală `bearerAuth` | `security: []` pe cele trei rute publice |
| Două constrângeri `ck_session_cancelled_by` (la fel `not_held_by`) | `CHECK`-ul generat pentru enum și regula de stare primeau același nume | Regula redenumită (`cancelled_iff_by`); test pentru nume unice |
| Datele de măsurare din 4.4 favorizau unele sectoare | Generatorul SQL vechi rotunjea `random() * 4`, deci primul și ultimul sector apăreau de două ori mai rar | Generator în Python (`rng.sample`, `rng.choices`), pe schema reală; măsurarea refăcută |

**Verificare în Swagger UI** (`/docs`): documentul se încarcă fără erori de
schemă; rutele `/auth` apar fără lacăt, celelalte cu lacăt; exemplul
„înainte de acceptare” arată câmpurile private `null`.

![Swagger UI — lista operațiilor](assets/swagger-overview.jpg)

![getSessionRequest — Ana înainte de acceptare](assets/swagger-request-before-acceptance.jpg)

### 5.5 Fluxul aplicației mobile

```mermaid
sequenceDiagram
    actor Elena as Elena (Client)
    participant CApp as Aplicația (Client)
    participant API as API Application
    participant Push as Serviciu push
    participant FApp as Aplicația (Ana)
    actor Ana as Ana (Furnizor)

    Elena->>CApp: Deschide aplicația
    CApp->>API: PUT /v1/me/device (token push)
    CApp->>API: GET /v1/me/beneficiaries
    API-->>CApp: Matei, 6 ani
    Elena->>CApp: Bonă, Botanica, marți 12:00, 4 h
    CApp->>API: GET /v1/providers?category=babysitter&sector=botanica&date=2026-12-08&starts=12:00&durationHours=4
    API-->>CApp: Ana, Ion
    Elena->>CApp: Trimite la Ana și Ion
    CApp->>API: POST /v1/session-requests + Idempotency-Key
    API-->>CApp: 201, termen 10:00
    API-)Push: (prin Worker) Cerere nouă către Ana și Ion
    Push-)FApp: Notificare
    Ana->>FApp: Deschide cererea
    FApp->>API: GET /v1/session-requests/{requestId}
    API-->>FApp: Fără nume, adresă, telefon
    Ana->>FApp: Acceptă
    FApp->>API: POST /v1/session-requests/{requestId}/accept + Idempotency-Key
    API-->>FApp: 200 ședință: adresa, Matei, telefonul Elenei
    API-)Push: (prin Worker) Acceptată către Elena, retrasă către Ion
    Push-)CApp: „Ana a acceptat”
    CApp->>API: GET /v1/sessions/{sessionId}
    API-->>CApp: Ședință programată, telefonul Anei
```

**Stările ecranelor**

| Ecran | Încărcare | Gol | Eroare | Fără rețea |
| --- | --- | --- | --- | --- |
| Căutare | Schelet de carduri | „Niciun furnizor liber; încearcă alt interval” | `400` → câmpul marcat; `503` → „Reîncearcă” | „Ai nevoie de internet pentru căutare” |
| Cererile mele | Ultima listă salvată, cu „Actualizat la HH:MM” | „Nu ai cereri” | `503` → lista salvată, etichetată | Lista salvată, etichetată; butoanele dezactivate |
| Detaliu cerere (Furnizor) | — | — | `409` → reîncarcă și arată starea nouă | Butoanele dezactivate |
| Acceptare | Buton blocat până la răspuns | — | Fără răspuns → repetă cu aceeași cheie; `409` → „Clientul a ales deja alt furnizor” | Nu se trimite |
| Încărcare act | Progres | — | `422` → motivul (de ex. cazier vechi); `503` → „Reîncearcă” | Nu se trimite |

Aplicația nu calculează termene și nu decide vizibilitatea: afișează câmpurile
primite. O versiune veche sau modificată a aplicației primește aceleași câmpuri
`null` (1.4).

### 5.6 Ipoteze și întrebări deschise

| Element | Acțiune următoare | Responsabil | Când |
| --- | --- | --- | --- |
| Q2, Q3, Q6: păstrarea datelor și consimțământul pentru minori | Se reflectă în `deleted_at` și în joburi de ștergere; regulile exacte după Legea 195/2024 | Studentul | Înainte de implementare |
| Q7: găzduirea, deci produsul de stocare a actelor | Alege după regulile de transfer | Studentul | Înainte de implementare |
| Seria de ședințe (FR-13, SHOULD) are doar câmpul `repeatWeeks` | Propunerea este în 6.2.8 | Studentul | Înainte de implementarea FR-13 |

## 6. Documentele de proiectare

Metoda din Lab. 6: două documente legate, pe care un alt inginer le poate
revizui și implementa. **6.1** descrie tot sistemul la nivel ridicat; **6.2**
descrie la nivel mediu funcționalitatea cu cele mai multe interacțiuni și
defectări: cererea de ședință, cu „prima acceptare câștigă” și expirarea.
Calculele complete rămân în secțiunile 1–5; aici apar doar rezultatele de care
are nevoie o decizie.

### 6.1 Documentul întregului sistem

| Câmp | Valoare |
| --- | --- |
| Stare | Propus, pentru verificare |
| Cititori | Proprietarul produsului, echipa backend și mobilă |
| Nivel | Ridicat: System View, Container View de ansamblu, un parcurs la limita sistemului |
| Surse | Secțiunile 1–5 ale acestui document |
| Funcționalitate detaliată | [6.2 Cererea de ședință](#62-documentul-funcționalității-cererea-de-ședință) |

#### 6.1.1 Problema și domeniul de aplicare

O familie din Chișinău care are nevoie de o bonă, un îngrijitor sau un
meditator pentru câteva ore nu are azi un loc unde să găsească pe cineva
**verificat** și să afle **sigur și la timp** dacă acesta vine. Anunțurile
existente (1.1) nu verifică cazierul și nu dau un răspuns într-un termen.
**Promisiunea (1.4):** Clientul primește pentru intervalul ales un răspuns
clar — acceptat, refuzat sau expirat — într-un termen cunoscut, fără ca datele
Beneficiarului să ajungă la cineva care nu a acceptat ședința.

| Nume | Tip | Ce face |
| --- | --- | --- |
| Client | Actor uman, aplicația mobilă | Își descrie Beneficiarii, caută, trimite cereri la 1–3 Furnizori, anulează, lasă recenzii |
| Furnizor | Actor uman, aplicația mobilă | Își publică profilul, actele și programul; acceptă sau refuză cereri |
| Administrator | Actor uman, consola web | Verifică actele, aprobă sau respinge Furnizori, tratează incidente și contestații |
| Serviciul push (FCM) | Sistem extern | Livrează notificările pe Android și iOS |
| Furnizorul SMS | Sistem extern | Codurile de autentificare și SMS-ul de rezervă pentru o cerere nedeschisă |

**Obiective:** găsirea unui Furnizor verificat și liber; un rezultat pentru
fiecare cerere, la termen; nicio ședință suprapusă; numai Furnizori cu
verificarea valabilă; recenzii numai după ședințe care au avut loc.

**Obiective excluse:** plăți, chat înainte de acceptare, îngrijire medicală,
recomandări calculate, alte orașe, verificarea automată a cazierului (1.4).

**Constrângeri**

- Aplicație mobilă **Flutter** (Android, iOS) + API; **toată logica pe backend**.
  Consola de administrare folosește același API.
- Rețea mobilă instabilă: orice acțiune poate fi repetată după un răspuns pierdut.
- Ora de referință: ora Chișinăului; termenele se numără în ore de zi (08:00–22:00).
- Date despre minori și acte de identitate: Legea 195/2024 (în vigoare din
  23.08.2026); locul găzduirii este încă deschis (Q7).
- Nicio interfață publică pentru cazier sau MSign: verificarea este manuală (1.1).

#### 6.1.2 Cerințe funcționale

Lista completă, cu „Gata când”, este în 1.5. Aici sunt grupate pe niveluri.

**MUST**

- **FR-1, FR-2** Cont cu telefon + cod SMS; Beneficiari ai Clientului; profilul
  Furnizorului cu buletin și cazier emis cu ≤ 90 de zile înainte.
- **FR-3, FR-4** Administratorul aprobă sau respinge; verificarea expiră după 12 luni.
- **FR-6, FR-7** Program săptămânal și zile blocate; căutare numai printre
  Furnizori verificați și liberi în tot intervalul.
- **FR-8 – FR-11** Cerere la cel mult 3 Furnizori, termen în ore de zi,
  acceptare sau refuz până la termen, **prima acceptare câștigă**.
- **FR-12, FR-14** Anulare înainte de început; „nu a avut loc” în 48 h, altfel finalizată.
- **FR-15, FR-16, FR-17** Recenzie după ședință finalizată; incidente și
  suspendare; notificare push la fiecare schimbare, SMS de rezervă.

**SHOULD**

- **FR-5** Decizia Administratorului în ≤ 3 zile lucrătoare.
- **FR-13** Serii săptămânale de ședințe.
- **FR-18** Ștergerea unui Beneficiar, cu instantaneul păstrat în ședințele trecute.

**MUST NOT**

- **FR-19** Adresa, telefonul sau datele Beneficiarului la un Furnizor care nu a acceptat.
- **FR-20** Două ședințe programate suprapuse pentru același Furnizor sau Beneficiar.
- **FR-21** O acceptare după termen; mai multe rezultate pentru aceeași cerere.
- **FR-22, FR-23, FR-24** Furnizor neverificat în căutare; recenzie fără ședință; bani prin sistem.
- **FR-25** Un al doilea efect la repetarea unei acțiuni.

#### 6.1.3 Calitate și volum de lucru

| ID | Măsură | Țintă | Condiție |
| --- | --- | --- | --- |
| QR-1 | Latența până la rezultatul afișat, p95 | Căutare ≤ 1.5 s; trimitere, acceptare, refuz ≤ 1 s | 10 RPS, 4G |
| QR-2 | Expirare aplicată după termen | 99.9% în ≤ 60 s | Orice încărcare ≤ 10 RPS |
| QR-3 | Acceptări reușite după termen | 0; un singur rezultat la acțiuni simultane | Inclusiv după oprirea unui proces |
| QR-4 | Notificarea predată Serviciului push | p95 ≤ 10 s | Dependențele funcționează |
| QR-5 | Minute utilizabile pe 30 de zile | Ziua 99.9% (25.2 min), noaptea 99% | Măsurate separat |
| QR-6 | Schimbări de stare confirmate pierdute | 0 (RPO = 0) | Defectarea unui disc sau proces |
| QR-7 | Acces la datele Beneficiarului și la acte | Numai cine are dreptul; fiecare deschidere a unui act jurnalizată | Mereu |

**Volumul (2.1, 4.4), la ținta de 20,000 de Clienți și 2,000 de Furnizori**

```text
apeluri API             ~47,000/zi; vârf 6.26 RPS -> țintă 10 RPS
scrieri                 ~0.31/s la vârf
cereri în așteptare     ~229 simultan; ≤ 1,067 expirări/zi
notificări              ~3,768 push/zi; ~213 SMS de rezervă/zi
stocare                 ~0.75 GB înregistrări/an; ~13.5 GB acte
căutare măsurată        p95 6.82 ms la 10/s; 453/s pe un CPU
```

**Debitul nu creează presiune** (2.1). Presiunea vine din corectitudinea
stărilor la acțiuni simultane, din lucrul declanșat de timp, din notificări
care se pot pierde și din actele sensibile (2.4). Ipotezele B1–B8 se confirmă
în lansarea pilot.

#### 6.1.4 Arhitectura

**System View**

```mermaid
flowchart LR
    client["Client<br/>Persoană, aplicația mobilă"]
    provider["Furnizor<br/>Persoană, aplicația mobilă"]
    admin["Administrator<br/>Persoană, consola web"]
    system["Sprijin Acasă<br/>Sistemul proiectat"]
    push["Serviciu push<br/>Sistem extern: FCM"]
    sms["Furnizor SMS<br/>Sistem extern"]

    client -->|"Caută, trimite cereri, anulează, recenzii"| system
    provider -->|"Profil, program, acceptă sau refuză"| system
    admin -->|"Verificări, incidente, contestații"| system
    system -->|"Schimbări de stare, mementouri"| push
    system -->|"Coduri, SMS de rezervă"| sms
    push -->|"Notificare"| client
    push -->|"Notificare"| provider
    sms -->|"SMS"| client
    sms -->|"SMS"| provider
```

**Container View de ansamblu**

```mermaid
flowchart LR
    users["Client, Furnizor<br/>Persoane"]
    admin["Administrator<br/>Persoană"]
    push["Serviciu push<br/>FCM"]
    sms["Furnizor SMS"]

    subgraph system["Sprijin Acasă"]
        mobile["Aplicația mobilă<br/>Flutter, Android și iOS<br/>Fără reguli de produs"]
        console["Consola de administrare<br/>Aplicație web"]
        lb["Load Balancer<br/>TLS, /ready"]
        api["API Application<br/>FastAPI, 2 instanțe fără stare<br/>Toate regulile și tranzițiile cerute de utilizatori"]
        worker["Worker<br/>2 instanțe<br/>Tranziții de timp, outbox"]
        db[("PostgreSQL 17<br/>Primar + standby sincron<br/>Toate stările, outbox, jurnal")]
        docs[("Stocarea actelor<br/>Compatibilă S3, criptată, privată")]
    end

    users --> mobile
    admin --> console
    mobile -->|"HTTPS, JSON, Idempotency-Key"| lb
    console -->|"HTTPS, JSON"| lb
    lb --> api
    api -->|"O tranzacție per acțiune"| db
    api -->|"Acte, numai pentru Administrator"| docs
    api -->|"Cod de autentificare"| sms
    worker -->|"Rânduri scadente, SKIP LOCKED"| db
    worker -->|"Notificări"| push
    worker -->|"SMS de rezervă"| sms
```

| Container | Responsabilitate |
| --- | --- |
| Aplicația mobilă (Flutter) | Ecranele Clientului și ale Furnizorului; cheia de idempotență per acțiune; afișează starea primită; token-ul push |
| Consola de administrare | Coada de verificare, actele, incidentele, contestațiile |
| Load Balancer | TLS; trimite cererile numai la instanțele pregătite |
| API Application | Identitate și roluri; politica de acces (FR-19); termenul; căutarea; toate tranzițiile cerute de utilizatori; scrie notificările în outbox în aceeași tranzacție |
| Worker | Expirări, finalizări, expirarea verificării, mementouri, SMS de rezervă, trimiterea outbox-ului, prelungirea termenelor după o întrerupere |
| PostgreSQL | Singura sursă a stărilor; constrângerile de nesuprapunere și de unicitate (5.2) |
| Stocarea actelor | Fișierele actelor, criptate, fără adrese publice |

**Ce înregistrări decid starea**

| Stare | Înregistrarea care decide | Regula |
| --- | --- | --- |
| Rezultatul unei cereri | `session_request.state` | Se schimbă o singură dată, numai din `sent` și înainte de `deadline_at` (ora bazei de date) |
| Ocuparea unui interval | `session` cu `state = 'scheduled'` | Constrângerile de excludere pe Furnizor și pe Beneficiar |
| Dacă un Furnizor poate fi căutat | `provider_profile`: `approved`, nesuspendat, `verified_until` ≥ data ședinței | Fără cache (4.6) |
| Dacă o notificare a plecat | `outbox_message.state` | Nu influențează starea cererii |
| Rezultatul unei acțiuni repetate | `idempotency_record` (24 h) | Același răspuns pentru aceeași cheie |
| Cine a deschis un act | `audit_log` | Fără jurnal, actul nu este afișat |

#### 6.1.5 Fluxul principal și defecțiunile

Parcursul: Elena caută o bonă pentru Matei, trimite cererea la Ana și la Ion,
Ana acceptă, ședința are loc, Elena lasă o recenzie.

```mermaid
sequenceDiagram
    actor Elena as Elena (Client)
    actor Ana as Ana (Furnizor)
    actor Ion as Ion (Furnizor)
    participant S as Sprijin Acasă
    participant Push as Serviciu push

    Elena->>S: Caută: bonă, Botanica, marți 12:00, 4 ore
    S-->>Elena: Furnizori verificați și liberi, cu tarif și notă
    Elena->>S: Trimite cererea la Ana și Ion
    S-->>Elena: 2 cereri Trimise, termen 10:00
    S->>Push: „Cerere nouă, răspunde până la 10:00”
    Push-->>Ana: Notificare
    Push-->>Ion: Notificare
    Ana->>S: Acceptă
    Note over S: Commit: ședință creată, cererea lui Ion retrasă
    S-->>Ana: Adresa, telefonul Elenei, datele lui Matei
    S->>Push: „Ana a acceptat”
    Push-->>Elena: Notificare cu telefonul Anei
    Ion->>S: Acceptă
    S-->>Ion: „Clientul a ales deja alt furnizor”
    Note over S: Memento cu 2 h înainte, 48 h după sfârșit ședința devine Finalizată
    Elena->>S: Recenzie: 5, „Punctuală și atentă”
    S-->>Elena: Recenzia apare în profilul Anei
```

**Punctul de succes** al parcursului este commit-ul acceptării Anei: din acel
moment ședința există, intervalul este ocupat, iar cererea lui Ion este
retrasă, chiar dacă nicio notificare nu ajunge.

| Dependență defectă | Ce vede utilizatorul |
| --- | --- |
| Serviciul push | Stările sunt corecte în aplicație. După 30 min fără deschidere, Furnizorul primește SMS de rezervă; o cerere nevăzută expiră la termen, iar Clientul primește alternative |
| Furnizorul SMS | Cine are sesiune continuă. Autentificarea nouă: „Codul nu poate fi trimis acum, reîncearcă” |
| O instanță API | Cel mult o cerere eșuată: Load Balancer-ul nu mai rutează la instanța care pică `/ready` (4.2); repetarea cu aceeași cheie este sigură |
| Primarul bazei de date | 30–60 s „Indisponibil momentan, reîncearcă” (`503`), nicio stare pierdută; după > 5 min termenele se prelungesc |
| Ambele instanțe Worker | Acțiunile utilizatorilor merg. Expirările și notificările întârzie până la repornire; nicio acceptare nu trece după termen (6.2) |
| Stocarea actelor | Încărcarea și vizualizarea actelor: „Reîncearcă”. Restul aplicației funcționează |

#### 6.1.6 Soluții și decizie

Ambele variante păstrează aceeași aplicație Flutter, aceleași reguli și același
model al datelor. Diferă cine rulează backend-ul și unde stau regulile.

**A. Backend propriu.** API FastAPI și Worker, PostgreSQL cu standby sincron,
stocare compatibilă S3 (secțiunile 3–5).

**B. Firebase ca backend.** Firestore pentru date, Firebase Authentication cu
telefon, Cloud Functions pentru reguli, Cloud Tasks pentru termene, Cloud
Storage pentru acte. Aplicația citește direct din Firestore, protejată de
reguli de securitate; acțiunile trec prin funcții.

| Criteriu | A. Backend propriu | B. Firebase |
| --- | --- | --- |
| FR-20 (nicio suprapunere) | Constrângere de excludere în baza de date | Firestore nu are constrângeri pe intervale; trebuie un document per Furnizor și oră, modificat în tranzacție. Corect doar dacă **fiecare** scriere urmează regula |
| FR-11, QR-3 (un singur rezultat) | `UPDATE … WHERE state = 'sent' AND now() < deadline_at`, ordine de blocare (6.2) | Tranzacții optimiste cu reîncercare; posibil, dar fiecare funcție reimplementează verificarea |
| QR-2 (expirarea) | Worker care ia rândurile scadente la 15 s | O sarcină Cloud Tasks per cerere, programabilă cel mult 30 de zile înainte |
| FR-19, QR-7 (acces) | O singură politică în API (AccessPolicy) | Reguli de securitate Firestore **și** funcții: două locuri pentru aceeași regulă |
| Căutarea (FR-7) | O interogare SQL, măsurată (4.4) | Filtre compuse limitate; disponibilitatea calculată în funcții sau denormalizată |
| Q7 (găzduirea datelor) | Oriunde: inclusiv în Moldova | Numai regiunile Google; cea mai apropiată este Varșovia (`europe-central2`) |
| Operare | Noi operăm baza, standby-ul, copiile, actualizările | Gestionate de Google; nimic de operat |
| Dependența de furnizor | Produse standard, portabile | Model de date și reguli legate de Firebase |

**ADR-1: backend propriu cu PostgreSQL**

| Câmp | Înregistrare |
| --- | --- |
| Stare | Propus |
| Context | Volum mic (10 RPS), dar reguli stricte de corectitudine: un singur rezultat, nicio suprapunere, termene în baza de date; date despre minori, cu găzduirea încă deschisă (Q7) |
| Decizie | A: API FastAPI + Worker + PostgreSQL 17 cu standby sincron |
| Alternativă | B: Firebase (Firestore, Cloud Functions, Cloud Tasks) |
| Motivul decisiv | Regulile FR-11, FR-20 și FR-21 sunt impuse de baza de date, nu de disciplina fiecărei funcții. A lasă Q7 deschisă: poate fi găzduită oriunde, B numai în regiunile Google |
| Consecință negativă | Operăm noi baza de date: standby, failover, copii de siguranță, actualizări. Fără un inginer de platformă, QR-5 și QR-6 sunt în pericol |

Surse: [Firestore — locații](https://firebase.google.com/docs/firestore/locations),
[Firestore — tranzacții](https://firebase.google.com/docs/firestore/manage-data/transactions),
[Cloud Tasks — limite](https://docs.cloud.google.com/tasks/docs/quotas).

#### 6.1.7 Riscuri și întrebări deschise

| Risc | Efect | Răspuns | Responsabil |
| --- | --- | --- | --- |
| Furnizorii nu răspund în 1–4 ore de zi | Multe cereri expirate; Clienții pleacă | Măsoară timpul de răspuns în pilot; ajustează fereastra | Proprietarul produsului |
| Push-ul nu ajunge (Android cu economisire de energie) | Cereri nevăzute | SMS de rezervă; metrică „expirate fără deschidere” | Inginerul mobil |
| Fereastra fără standby sincron | QR-6 nu este garantat | Alertă la trecerea în modul asincron; readucere în ≤ 1 h | Inginerul de platformă |
| Un act ajunge la cine nu trebuie | Încălcarea Legii 195/2024 | Acces numai prin API, jurnal obligatoriu, test dedicat | Inginerul backend |
| Un Furnizor verificat face rău unui Beneficiar | Prejudiciu real, încrederea în produs | Incident → suspendare imediată; procedura de sesizare (Q4) | Administratorul, Proprietarul produsului |

| Întrebare deschisă | Acțiune următoare | Responsabil | Când este necesar răspunsul |
| --- | --- | --- | --- |
| Q2, Q6. Cât se păstrează cererile, ședințele și actele? | Verifică Legea 195/2024; joburi de ștergere | Studentul | Înainte de implementarea ștergerii |
| Q3. Cine consimte pentru datele unui minor? | Ghidurile CNPDCP; ecranul de consimțământ | Studentul | Înainte de lansare |
| Q4. Procedura la un incident cu un minor | Caută obligația legală de sesizare | Proprietarul produsului | Înainte de lansare |
| Q5. Costul celor ~6,400 SMS/lună | Oferte de la doi furnizori | Proprietarul produsului | Înainte de lansare |
| Q7. Datele pot fi găzduite în afara Moldovei? | Regulile de transfer din Legea 195/2024 | Studentul | Înainte de alegerea găzduirii |
| A1. O instanță API ≥ 50 RPS | Test de încărcare cu tot API-ul | Inginerul backend | Înainte de lansare |

Q3 și Q7 blochează lansarea; celelalte pot fi rezolvate în implementare,
înainte de componenta pe care o afectează.

**Ordinea implementării**

1. Schema (migrarea 0001), autentificarea, Beneficiarii, profilul Furnizorului cu actele și verificarea.
2. Programul și căutarea (4.4).
3. Cererea de ședință, acceptarea și expirarea (6.2), cu outbox și notificări.
4. Ședințele după acceptare: anulare, „nu a avut loc”, finalizare, recenzii.
5. Incidente, suspendare, expirarea verificării; alertele și testul de încărcare.

### 6.2 Documentul funcționalității: cererea de ședință

**Prima acceptare câștigă, termenul și expirarea**

| Câmp | Valoare |
| --- | --- |
| Stare | Propus, pentru verificare |
| Cititori | Inginerii API și Worker, inginerul mobil |
| Nivel | Mediu: containerele implicate, componente, date și reguli, secvențe |
| Document părinte | [6.1](#61-documentul-întregului-sistem), ADR-1 |
| Surse | 1.5 (FR-8 – FR-11, FR-17, FR-19 – FR-21, FR-25), 1.6, 2.3, 3.4–3.6, 5.2, 5.3 |

#### 6.2.1 Problema

Cererea de ședință este promisiunea produsului: **un singur rezultat, la un
termen cunoscut**. Aceeași cerere ajunge la până la 3 Furnizori, iar fiecare
poate apăsa „Acceptă” în aceeași secundă în care alt Furnizor acceptă, Clientul
retrage sau termenul trece. Un Furnizor poate avea în același timp cereri
suprapuse din grupuri diferite. Expirarea trebuie să se producă fără ca cineva
să deschidă aplicația, iar răspunsurile se pierd pe rețeaua mobilă.

**De ce are nevoie de o proiectare de nivel mediu:** funcționalitatea leagă
aplicația mobilă, API-ul, baza de date, Worker-ul și două sisteme externe
(push, SMS). Are trei reguli de corectitudine care se pot încălca la acțiuni
simultane: un singur rezultat per cerere, o singură acceptare per grup,
nicio suprapunere per Furnizor și per Beneficiar. Are o cale de defectare care
trebuie dovedită: Worker-ul oprit în timp ce termenele trec.

**În domeniul de aplicare:** trimiterea grupului de cereri, acceptarea,
refuzul, retragerea, expirarea, notificările lor și prelungirea termenelor după
o întrerupere.

**În afara lui:** căutarea (4.4), ședința după acceptare (anulare, finalizare,
recenzie), seriile de ședințe (FR-13, vezi 6.2.8), suspendarea Furnizorului
(folosește aceleași tranziții).

#### 6.2.2 Cerințe funcționale

**MUST**

- **F-1** Un grup de 1–3 cereri se creează într-o singură tranzacție, cu termenul calculat de server (FR-8, FR-9).
- **F-2** Acceptarea, refuzul și retragerea schimbă o cerere numai din `sent` și numai înainte de `deadline_at`, după ora bazei de date (FR-21).
- **F-3** Prima acceptare dintr-un grup retrage celelalte cereri ale grupului și ale aceluiași Beneficiar suprapuse; Furnizorul care acceptă refuză automat („ocupat”) cererile lui suprapuse (FR-11).
- **F-4** O cerere `sent` cu termenul trecut devine `expired` în ≤ 60 s, fără acțiunea vreunui utilizator (QR-2).
- **F-5** Fiecare tranziție scrie notificările în outbox în aceeași tranzacție; mesajele încă netrimise pentru o cerere închisă sunt anulate (FR-17).
- **F-6** O acțiune repetată cu aceeași `Idempotency-Key` întoarce primul rezultat (FR-25).
- **F-7** După o întrerupere a API-ului mai lungă de 5 minute, termenele cererilor afectate se prelungesc cu durata întreruperii, fără să depășească `începutul − 2 h` (2.3).

**SHOULD**

- **F-8** SMS de rezervă dacă cererea nu a fost deschisă în 30 min și până la termen rămân peste 30 min (FR-17).

**MUST NOT**

- **F-9** O acceptare reușită după termen sau două rezultate pentru aceeași cerere (QR-3).
- **F-10** Adresa, telefonul sau datele Beneficiarului în orice răspuns către un Furnizor fără acceptare (FR-19).
- **F-11** O tranziție calculată după ceasul unei instanțe API sau Worker.

#### 6.2.3 Calitate și volum de lucru

| ID | Măsură | Țintă | Condiție |
| --- | --- | --- | --- |
| QF-1 | Răspunsul la acceptare, de la API, p95 (QR-1) | ≤ 300 ms din bugetul de 1 s | 3 acceptări simultane în același grup |
| QF-2 | De la termen până la `expired` scris (QR-2) | 99.9% ≤ 60 s | Cel puțin o instanță Worker pornită |
| QF-3 | Acceptări reușite după termen; grupuri cu > 1 acceptare | 0 și 0 (QR-3) | Orice concurență, orice oprire de proces |
| QF-4 | De la commit până la predarea notificării, p95 (QR-4) | ≤ 10 s | Serviciul push funcționează |

**Bugetul QF-2** (cazul cel mai rău):

```text
așteptarea următoarei rulări ExpiryJob             ≤ 15 s
un lot de 100 de cereri expirate + outbox          < 1 s
o instanță Worker oprită: cealaltă continuă         0 s
ambele oprite: repornire de orchestrator           ≤ 30 s (ipoteză, de măsurat)
                                                    -----
                                                   ≤ 46 s  <= 60 s
```

**Volumul** (2.1): 1,067 de cereri pe zi, ~229 în așteptare simultan,
~800 de acceptări și refuzuri pe zi, ≤ 1,067 expirări pe zi (vârf ~150/oră),
0.31 scrieri/s la vârf. Un lot ExpiryJob de 100 de rânduri acoperă de
~40 de ori vârful de expirări pe 15 s. Presiunea nu este volumul, ci
**simultaneitatea pe aceleași rânduri**.

#### 6.2.4 Arhitectură și contracte

**Containerele implicate**

```mermaid
flowchart LR
    capp["Aplicația mobilă<br/>Client"]
    papp["Aplicația mobilă<br/>Furnizor"]
    push["Serviciu push<br/>FCM"]
    sms["Furnizor SMS"]
    subgraph system["Sprijin Acasă"]
        lb["Load Balancer"]
        api["API Application<br/>Tranzițiile cerute de utilizatori"]
        worker["Worker<br/>ExpiryJob, OutboxSender, OutageMonitor"]
        db[("PostgreSQL<br/>request_group, session_request, session,<br/>outbox_message, idempotency_record, outage")]
    end
    capp -->|"Creează, retrage; Idempotency-Key"| lb
    papp -->|"Deschide, acceptă, refuză; Idempotency-Key"| lb
    lb --> api
    api -->|"O tranzacție per acțiune, blocări în ordine fixă"| db
    worker -->|"Rânduri scadente, FOR UPDATE SKIP LOCKED"| db
    worker -->|"Notificări din outbox, timeout 5 s"| push
    worker -->|"SMS de rezervă, timeout 5 s"| sms
    worker -->|"/ready la 30 s"| lb
```

**Componentele**

```mermaid
flowchart LR
    db[("PostgreSQL")]
    push["Serviciu push"]
    sms["Furnizor SMS"]
    subgraph api["API Application"]
        router["Router<br/>Token, rol, Idempotency-Key"]
        rs["RequestService<br/>Creare, acceptare, refuz, retragere"]
        dl["DeadlineCalculator<br/>Ore de zi 08–22"]
        av["AvailabilityService<br/>Program, zile blocate"]
        ap["AccessPolicy<br/>Ce vede Furnizorul"]
        ob["Outbox"]
        router --> rs
        rs --> dl
        rs --> av
        rs --> ap
        rs --> ob
    end
    subgraph worker["Worker"]
        ex["ExpiryJob<br/>La 15 s"]
        os["OutboxSender<br/>Continuu"]
        om["OutageMonitor<br/>La 30 s"]
    end
    router -->|"Cheia și răspunsul salvat"| db
    rs -->|"Tranzacția acțiunii"| db
    ex -->|"sent și termen trecut → expired"| db
    om -->|"Întreruperi, prelungiri"| db
    os -->|"Rânduri pending scadente"| db
    os --> push
    os --> sms
```

| Componentă | Responsabilitate |
| --- | --- |
| **Router** | Caută `(account_id, key)` în `idempotency_record`; dacă există cu același hash, întoarce răspunsul salvat fără să cheme serviciul, altfel `422 idempotency_key_reused` (R6) |
| **RequestService** | Singurul loc al tranzițiilor cerute de utilizatori; aplică R1–R6 |
| **DeadlineCalculator** | `min(trimitere + 4 ore de zi, început − 2 h)`; refuză un început la mai puțin de 3 ore de zi (`422 start_too_soon`) |
| **AccessPolicy** | Completează `beneficiaryDetails`, `address`, `counterpartPhone` numai pentru Furnizorul cererii acceptate |
| **ExpiryJob** | Expiră cererile scadente în loturi (R7) |
| **OutboxSender** | Trimite rândurile scadente; verifică din nou condiția SMS-ului de rezervă înainte de trimitere (R8) |
| **OutageMonitor** | Înregistrează întreruperile și prelungește termenele (R9) |

**Date.** Tabelele sunt cele din 5.2 și din migrarea `0001`; funcționalitatea
nu adaugă câmpuri. Câmpurile folosite aici:

| Tabel | Câmpuri | Rol în funcționalitate |
| --- | --- | --- |
| `request_group` | `beneficiary_id`, `during`, adresa | Ce au în comun cererile; adresa, privată până la acceptare |
| `session_request` | `state`, `closed_reason`, `deadline_at`, `opened_at`, `decided_at` | Rezultatul; `closed_iff_decided`: o cerere închisă are mereu motiv și moment |
| `session` | `request_id` unic, `during`, `state` | Intervalul ocupat; constrângerile de excludere |
| `outbox_message` | `not_before`, `state`, `related_request_id` | Notificările; anularea celor rămase pentru o cerere închisă |
| `idempotency_record` | `(account_id, key)`, `request_hash`, răspunsul | Repetarea sigură, 24 h |
| `outage` | `started_at`, `ended_at` | Un rând deschis oprește expirările |

**Reguli**

| Nr. | Regulă | Cum se aplică |
| --- | --- | --- |
| R1 | Grupul se creează întreg sau deloc | O tranzacție: verifică din nou programul, zilele blocate și ședințele fiecărui Furnizor; inserează grupul, 1–3 cereri, rândurile outbox (push acum, SMS la `+30 min`) și cheia. Un Furnizor ocupat → rollback, `409 provider_not_free` |
| R2 | Tranziție numai din `sent`, înainte de termen | `UPDATE session_request SET state = …, decided_at = now() WHERE request_id = :id AND state = 'sent' AND now() < deadline_at`. `now()` este ora de început a tranzacției în baza de date, deci și `decided_at` este înainte de termen |
| R3 | Ordinea de blocare la acceptare | Înainte de R2, în această ordine: (1) rândul `beneficiary`; (2) rândul `provider_profile` al Furnizorului; (3) toate cererile pe care tranzacția le va schimba — propria cerere, cererile `sent` suprapuse ale Beneficiarului și ale Furnizorului — `ORDER BY request_id FOR NO KEY UPDATE`. (1) și (2) serializează acceptările care pot crea aceeași ședință; (3) împiedică două acceptări diferite să ia aceleași cereri în ordine inversă. Fără (3) deadlock-urile rămân (6.2.7). `NO KEY UPDATE` nu blochează inserările care doar referă rândul |
| R4 | Ce face acceptarea, în aceeași tranzacție | R3; R2 → `accepted`; inserează `session` (excluderile din 5.2); retrage cererile `sent` ale grupurilor aceluiași Beneficiar care se suprapun (`chose_other_provider`); refuză cererile `sent` suprapuse ale Furnizorului (`provider_busy`); anulează rândurile outbox `pending` ale cererilor închise; inserează notificările; salvează cheia |
| R5 | Rezultatul unei tranziții pierdute | R2 a găsit 0 rânduri → se citește starea. Același Furnizor a acceptat deja → `200` cu ședința (repetare). Altfel `409` cu motivul: `client_chose_other_provider`, `request_not_pending`. Excluderea încălcată (`23P01`) → `409 provider_not_free`. Un deadlock (`40P01`) nu ar trebui să apară (R3); dacă apare, tranzacția se repetă o dată, apoi `503` |
| R6 | Cheia de idempotență | Salvată cu hash-ul metodei, rutei și corpului. Aceeași cheie cu alt hash → `422 idempotency_key_reused`, fără efect (5.3) |
| R7 | Expirarea | `WITH due AS (SELECT request_id FROM session_request WHERE state = 'sent' AND deadline_at <= now() ORDER BY deadline_at LIMIT 100 FOR UPDATE SKIP LOCKED) UPDATE … SET state = 'expired', closed_reason = 'deadline_passed'`, plus outbox către Client cu alternative. Nu rulează cât există un `outage` deschis. Rândurile blocate de o acceptare în curs sunt sărite și reverificate la rularea următoare |
| R8 | SMS-ul de rezervă | Rândul SMS are `not_before = creare + 30 min`. OutboxSender îl trimite numai dacă cererea este `sent`, `opened_at IS NULL` și `deadline_at − now() > 30 min`; altfel îl marchează `cancelled`. (SmsFallbackJob din 3.3 este această verificare) |
| R9 | Prelungirea după o întrerupere | OutageMonitor deschide un rând `outage` la primul `/ready` eșuat și îl închide la primul reușit. Dacă a durat > 5 min: `deadline_at = LEAST(deadline_at + durata, lower(during) − 2 h)` pentru cererile `sent` cu `deadline_at > started_at`. Altfel rândul se închide fără prelungire |

**Contractul** (5.3): `POST /v1/session-requests`,
`POST /v1/session-requests/{requestId}/accept`, `/decline`, `/withdraw`,
`GET /v1/session-requests/{requestId}`, `GET …/alternatives`. Toate `POST`-urile
cer `Idempotency-Key`. Aplicația tratează `409` prin reîncărcarea cererii și
afișarea stării noi, iar `503` prin repetarea cu aceeași cheie.

#### 6.2.5 Fluxuri

**Calea normală: trimitere, acceptare, retragere**

```mermaid
sequenceDiagram
    participant C as Aplicația (Elena)
    participant API as API Application
    participant DB as PostgreSQL
    participant W as Worker
    participant P as Serviciu push

    C->>API: POST /session-requests, Ana și Ion, cheia K1
    API->>DB: Tranzacție R1: grup, 2 cereri sent, outbox push + SMS la +30 min, K1
    DB-->>API: Commit
    API-->>C: 201, termen 10:00
    W->>DB: OutboxSender ia rândurile push scadente
    W->>P: „Cerere nouă” către Ana și Ion
    P-->>W: Acceptat
    W->>DB: Rânduri sent
    Note over API: 08:40 Ana deschide cererea: opened_at scris, fără adresă (AccessPolicy)
    API->>DB: Acceptarea Anei, R3 + R4 într-o tranzacție
    DB-->>API: Commit: ședință, cererea lui Ion withdrawn, SMS-ul lui Ion cancelled
    Note over API: 200 către Ana, cu adresa și datele lui Matei
    W->>P: „Ana a acceptat” către Elena, „Cererea a fost retrasă” către Ion
```

**Punctul de succes** al acceptării este commit-ul tranzacției R4. Înainte de el
nimic nu s-a schimbat; după el ședința există și celelalte cereri sunt închise,
chiar dacă nicio notificare nu pleacă.

**Acceptări simultane în același grup**

```mermaid
sequenceDiagram
    participant Ana as API (acceptarea Anei)
    participant DB as PostgreSQL
    participant Ion as API (acceptarea lui Ion)

    Ana->>DB: BEGIN, blochează Beneficiarul Matei
    Ion->>DB: BEGIN, blochează Beneficiarul Matei
    Note over Ion,DB: Așteaptă: rândul este blocat de Ana
    Ana->>DB: R2 pe cererea Anei: 1 rând, ședința, retrage cererea lui Ion
    Ana->>DB: COMMIT
    DB-->>Ion: Blocarea obținută
    Ion->>DB: R2 pe cererea lui Ion: 0 rânduri (withdrawn)
    Ion->>DB: ROLLBACK, citește closed_reason
    Note over Ion: 409 client_chose_other_provider, fără adresă
```

Fără R3, cele două tranzacții se blochează reciproc: fiecare a schimbat propria
cerere și încearcă să o retragă pe a celeilalte. PostgreSQL detectează
deadlock-ul abia după `deadlock_timeout` (1 s) și anulează una. Rezultatul
rămâne corect, dar acceptarea durează peste 1 s (QF-1) și un Furnizor primește
`503` în loc de răspunsul real — vezi măsurarea din 6.2.7.

**Worker-ul oprit în timp ce termenul trece**

```mermaid
sequenceDiagram
    participant Ana as Aplicația (Ana)
    participant API as API Application
    participant DB as PostgreSQL
    participant W as Worker (repornit)
    participant P as Serviciu push

    Note over W: 09:58 ambele instanțe Worker se opresc
    Note over DB: 10:00 termenul cererii trece, starea rămâne sent
    Ana->>API: 10:01 Acceptă
    API->>DB: R2: now() < deadline_at este fals, 0 rânduri
    API-->>Ana: 409 request_not_pending, „Termenul a expirat”
    Note over W: 10:02 Worker-ul repornește
    W->>DB: ExpiryJob R7: cererea devine expired, outbox către Elena
    W->>P: „Ana nu a răspuns, iată Furnizori liberi”
```

Ce rămâne corect: **nicio acceptare nu trece după termen**, pentru că termenul
este verificat de baza de date la fiecare tranziție (F-9). Worker-ul decide doar
*când* se scrie `expired` și când pleacă notificarea. Până atunci, aplicația
arată cererea `sent` cu termenul trecut ca „Termen depășit, se închide”.

**Alte defecțiuni**

| Defecțiune | Ce se întâmplă | Ce rămâne corect |
| --- | --- | --- |
| Răspunsul la acceptare se pierde | Aplicația repetă cu aceeași cheie: răspunsul salvat. Cu cheie nouă: R5 găsește cererea acceptată de același Furnizor → același `200` | O singură ședință (F-6) |
| Acceptare și retragere în aceeași secundă | Ambele blochează întâi Beneficiarul; prima câștigă, a doua găsește 0 rânduri | Un rezultat, același pentru ambii (F-9) |
| Acceptare chiar la termen, în timp ce ExpiryJob rulează | ExpiryJob sare rândul blocat (`SKIP LOCKED`); acceptarea a început înainte de termen și face commit | `decided_at < deadline_at`; ExpiryJob nu mai găsește rândul `sent` |
| Ana acceptă două cereri suprapuse din grupuri diferite | Blocarea pe Furnizor le serializează; a doua găsește cererea `declined (provider_busy)` | Nicio suprapunere (FR-20) |
| Serviciul push nu răspunde 5 s | Rândul rămâne `pending`, reîncercare la 1, 5, 15 min | Starea cererii nu se schimbă |
| Primarul bazei cade în mijlocul tranzacției | Rollback; API-ul dă `503`, aplicația repetă cu aceeași cheie după failover | Nimic parțial |
| API-ul indisponibil 12 min, 09:50–10:02 | Rândul `outage` deschis oprește ExpiryJob; la închidere termenul de 10:00 devine 10:12 | Furnizorul nu pierde cererea din vina sistemului (F-7) |

#### 6.2.6 Soluții și decizie

**A. Tranziții condiționate în baza de date, Worker care citește rândurile
scadente.** Descrisă în 6.2.4–6.2.5. Corectitudinea vine din constrângeri și
din tranzacții; Worker-ul doar anunță.

**B. Coadă de comenzi partiționată după grup.** API-ul publică fiecare acțiune
(„acceptă”, „retrage”) într-o coadă durabilă (de exemplu Kafka), cu cheia
`group_id`. Un singur consumator per partiție aplică acțiunile unui grup în
ordine, deci două acceptări din același grup nu pot fi simultane. Expirarea
este un mesaj întârziat publicat la creare pentru ora termenului. API-ul
răspunde `202`, iar aplicația află rezultatul prin push sau prin citire repetată.

| Criteriu | A. Tranziții condiționate | B. Coadă per grup |
| --- | --- | --- |
| F-3 în același grup | Blocarea Beneficiarului (R3) | Ordinea din partiție |
| F-3 între grupuri (același Furnizor sau Beneficiar) | Blocarea Furnizorului și excluderile | Partiția este după grup: două grupuri ale aceluiași Furnizor sunt pe partiții diferite. Tot e nevoie de excluderile din baza de date |
| F-9 (nicio acceptare după termen) | `now() < deadline_at` în aceeași instrucțiune | Consumatorul trebuie să compare ora acțiunii cu termenul; un mesaj întârziat în coadă cere o regulă despre ce oră contează |
| QF-1 (rezultatul acceptării) | Sincron, în răspunsul `200` | Asincron: `202`, apoi push sau citire repetată; pe 4G, mai lent și mai complicat în aplicație |
| F-4 (expirarea) | ExpiryJob la 15 s | Mesaj întârziat; prelungirea după întrerupere (F-7) cere republicarea mesajelor |
| Componente noi | Niciuna | Broker, consumatori, mesaje întârziate, monitorizarea lor |
| Debit | 0.31 scrieri/s; nicio presiune | Același debit, deci partiționarea nu câștigă nimic |

**ADR-2: cererea de ședință folosește tranziții condiționate în baza de date**

| Câmp | Înregistrare |
| --- | --- |
| Stare | Propus |
| Context | Coliziunile apar pe trei chei (grup, Furnizor, Beneficiar), la 0.31 scrieri/s; Clientul și Furnizorul așteaptă rezultatul imediat, pe 4G |
| Decizie | A: o tranzacție per acțiune, blocări în ordinea Beneficiar → Furnizor → cereri sortate, termenul verificat de baza de date, ExpiryJob cu `SKIP LOCKED` |
| Alternativă | B: coadă durabilă partiționată după `group_id`, mesaje întârziate pentru termene |
| Motivul decisiv | O coadă serializează o singură cheie, dar regulile au trei. B ar avea nevoie oricum de constrângerile din baza de date pentru Furnizor și Beneficiar, plus un broker, și ar face acceptarea asincronă |
| Consecință negativă | Corectitudinea depinde de o ordine de blocare pe care fiecare tranziție nouă trebuie să o respecte (anularea, suspendarea, expirarea verificării). O greșeală nu strică datele, dar produce deadlock-uri și acceptări de peste 1 s; are nevoie de un test de concurență în CI |

#### 6.2.7 Implementare și verificări

1. `DeadlineCalculator` cu teste pe cazurile din 1.6 (noapte, început apropiat).
2. Tranzacția de creare (R1) și de acceptare (R3, R4, R5), cu `idempotency_record`.
3. Refuzul și retragerea, cu aceeași ordine de blocare.
4. ExpiryJob (R7), OutboxSender cu verificarea SMS-ului (R8), OutageMonitor (R9).
5. Metrici: întârzierea expirării față de termen, acceptări respinse după termen,
   deadlock-uri (`40P01`), cereri expirate fără deschidere.

**Măsurat: acceptări simultane pe schema reală.** Scriptul
[`bench/accept_race.py`](bench/accept_race.py) rulează tranzacția R4 pe
PostgreSQL 17 (1 CPU, migrarea `0001`), cu fereastra dintre primul `UPDATE` și
restul tranzacției lărgită la 20 ms, ca întrepătrunderea să apară în fiecare
rundă. 50 de runde per scenariu.

| Ordinea de blocare înainte de R2 | Scenariu | Rezultat per rundă | Deadlock-uri (`40P01`) | p95 al rundei |
| --- | --- | --- | --- | --- |
| Niciuna | S1: Ana, Ion, Maria acceptă cele 3 cereri ale aceluiași grup | 1 ședință în toate cele 50 | **100** din 150 de acceptări | 2,052 ms |
| Niciuna | S2: Ana acceptă în 2 grupuri suprapuse, Ion în al doilea | 1–2 ședințe, valide | **88** din 150 | 2,077 ms |
| Beneficiar → Furnizor | S1 | 1 ședință; ceilalți `409 chose_other_provider` | 0 | 84 ms |
| Beneficiar → Furnizor | S2 | 1–2 ședințe, valide | **18** din 150 | 1,070 ms |
| **Beneficiar → Furnizor → cereri sortate (R3)** | S1 | 1 ședință; ceilalți `409 chose_other_provider` | **0** | 108 ms |
| **Beneficiar → Furnizor → cereri sortate (R3)** | S2 | 1–2 ședințe, valide | **0** | 139 ms |

După toate cele 300 de runde: **0 grupuri cu mai mult de o acceptare și 0
ședințe suprapuse**. Corectitudinea vine din constrângeri și nu depinde de
ordinea de blocare; ordinea decide dacă răspunsul vine în ~0.1 s sau după un
deadlock de 1 s. Două ședințe într-o rundă S2 sunt corecte: Ana în primul grup,
Ion în al doilea. Timpul rundei include deschiderea a 3 conexiuni și fereastra
de 20 ms.

**Ce a schimbat măsurarea.** Prima variantă a R3 bloca doar Beneficiarul și
Furnizorul și am presupus că ajunge. S2 a arătat 18 deadlock-uri: acceptarea
Anei refuză („ocupat”) cererea ei din grupul 2 și retrage cererea lui Ion din
grupul 1, iar acceptarea lui Ion face exact invers. Cele două tranzacții iau
aceleași două rânduri în ordine opusă. Blocarea tuturor cererilor afectate,
sortate după `request_id`, a eliminat deadlock-urile.

| Verificare | Rezultat așteptat |
| --- | --- |
| 3 acceptări simultane în același grup, 50 de runde | Exact o ședință per grup; ceilalți `409 client_chose_other_provider`; 0 deadlock-uri (măsurat mai sus) |
| Acceptare la `deadline_at − 1 ms` și ExpiryJob simultan | Un singur rezultat; dacă `accepted`, `decided_at < deadline_at` |
| ExpiryJob oprit 5 min peste un termen | Acceptarea după termen dă `409`; la repornire cererea devine `expired` în ≤ 15 s |
| Aceeași acceptare repetată după un răspuns pierdut, cu cheie veche și cu cheie nouă | Același `200`, o singură ședință |
| API oprit 6 min peste un termen | Termenul prelungit cu 6 min; nicio expirare în timpul întreruperii |
| Răspunsul unui Furnizor fără acceptare | `beneficiaryDetails`, `address`, `counterpartPhone` sunt `null` |

#### 6.2.8 Riscuri și întrebări deschise

| Risc | Efect | Răspuns | Responsabil |
| --- | --- | --- | --- |
| O tranziție nouă nu respectă ordinea Beneficiar → Furnizor → cereri sortate | Deadlock-uri, acceptări de peste 1 s | Funcție comună de blocare folosită de toate tranzițiile; testul de concurență în CI; alertă pe `40P01` | Inginerul backend |
| Între termen și ExpiryJob cererea apare `sent` | Până la ~15 s (46 s în cel mai rău caz) aplicația arată o cerere care nu mai poate fi acceptată | Aplicația afișează „Termen depășit, se închide” când `deadlineAt` a trecut | Inginerul mobil |
| OutageMonitor vede `/ready` eșuat din cauza propriei rețele | Expirările se opresc fără o întrerupere reală | Două instanțe Worker trebuie să fie de acord; alertă pe un `outage` deschis > 2 min | Inginerul de platformă |
| Repornirea Worker-ului durează peste 30 s | QF-2 depășit | Măsoară în mediul real; două instanțe pe noduri diferite | Inginerul de platformă |

| Întrebare deschisă | Acțiune următoare | Responsabil | Când este necesar răspunsul |
| --- | --- | --- | --- |
| Seria de ședințe (FR-13): la acceptare se creează toate ședințele odată, iar o singură dată ocupată refuză seria? | Propune: da, în aceeași tranzacție R4, cu excluderile verificând toate intervalele | Studentul | Înainte de implementarea FR-13 |
| Clientul primește o notificare per cerere expirată sau una per grup? | Propune: una per grup, când toate cererile sunt închise fără acceptare | Proprietarul produsului | Înainte de implementarea outbox-ului |

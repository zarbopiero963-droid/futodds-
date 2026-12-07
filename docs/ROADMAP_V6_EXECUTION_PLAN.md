# FUTODDS V6 · Piano esecutivo di chiusura della Issue #35

**Ambiente di rilascio V6 (decisione del 7 dicembre 2026): Linux**, su cloud o VPS. Windows è fuori dal perimetro di qualifica e non blocca merge, certificazione o release. Restano obbligatori su Linux FAST, HARD, REGRESSION, REAL DATA/FULL STRICT_DATA, integrazione e revisione indipendente, secondo applicabilità. La decisione riguarda V6 e Training Center, non lo scompattatore Parquet, MASTER o altri progetti.

## Decisioni operative del 7 dicembre 2026

1. **Fornitore FUTODDS:** [decisione del proprietario](https://github.com/zarbopiero963-droid/futodds-/issues/35#issuecomment-7483939689). Il confronto con le probabilità del fornitore è facoltativo e informativo; né il confronto né il suo esito costituiscono gate di merge, certificazione, release o chiusura. Se non svolto si registra `OPTIONAL_NOT_RUN`, senza eccezione o waiver. Se svolto, confronto solo con partite, mercati e cutoff allineati e fonte verificata. Restano obbligatori baseline scientifiche appropriate, validazione indipendente, dati reali applicabili, backtest temporale, calibrazione e riproducibilità.
2. **44 slot di RM-PR-18:** [decisione del proprietario](https://github.com/zarbopiero963-droid/futodds-/issues/35#issuecomment-7483998627). Cercare prima le definizioni originali nella Issue #1 e in MatchPilot #94 (sola lettura). Per ogni ID: definizione verificata → `ORIGINAL_RECOVERED`; quando irrecuperabile dopo ricerca documentata → `REPLACEMENT_APPROVED`, un nuovo calcolo della stessa categoria, senza duplicati e mai attribuito al fornitore. Conservare ID, origine, storico, fonti, dati, applicabilità PRE-MATCH/LIVE e test indipendenti. L'autorizzazione non promuove nessuno slot: oggi gli ID ancora privi di evidenza restano `UNRESOLVED`.

**21 PR nel piano esecutivo: 3 aperte (#30, #36, #38) e 18 da aprire con modifiche concrete.** E21 è la riconciliazione documentale finale e non aggiunge una nuova unità V6. Le **43 unità residue** sono assegnate esattamente una volta come responsabilità di chiusura. I primi tre pacchetti e il pacchetto backend sono abilitanti: non duplicano unità. È un conteggio del perimetro riconciliato, non un tetto: ulteriori PR solo se necessarie, con motivo, impatto e dipendenze registrati.

Baseline: [riconciliazione delle 50 unità](ROADMAP_PREMATCH_V6.md#riconciliazione-operativa--7-dicembre-2026), [matrice originale](PR_MATRIX.json), [registro dei 511](v6-prematch-evidence/SCIENCE_FIVE_STAGES.csv). Restano 34 parziali, 1 in esecuzione (scompattatore separato) e 8 da avviare. Master/worker Parquet restano indipendenti; RM-PR-07 è una dipendenza documentale in questo piano, non un'autorizzazione a fermare o modificare la produzione. Non toccare la PR #16. PRE-MATCH prima, LIVE dopo; nessun costo/deploy o cambiamenti di accesso impliciti.

**266 ≠ 144.** La comparazione per ID del registro storico con la matrice evidenze separa 144 marcature concordanti, 89 che compaiono solo nel registro storico e attendono verifica di metodo/evidenza, 33 marcate nel registro ma con metodo non eseguito. 89+33 = **122 casi da risolvere** per quella discrepanza. E01 non somma le 23 proposte di #30 a uno dei due totali senza controlli exact-SHA e riconciliazione ID; E08 riclassifica le evidenze una per una, conservando lo storico. Le fonti o le formule proprietarie mancanti non si sostituiscono con ipotesi.

**Gate comuni.** Ogni PR deve fissare SHA del candidato e SHA degli input applicabili, dipendenze, test, criteri di assenza di regressioni, prova di integrazione e revisione. Superamento Linux nell’ambiente cloud o VPS target, richiesta di evidenza autentica per dati/operatività, test sintetici solo per software. Componenti e unità chiusi solo dopo evidenza applicabile. Verifica preliminare e integrazione su ramo candidato; main/MASTER non si modificano per il solo fatto che un lotto è verde. Il rilascio richiede E20 (audit del candidato tecnico), E21 (riconciliazione documentale) e revisione indipendente sullo SHA definitivo. Ogni blocco di dati, specifica o autorizzazione è distinto da un difetto software.

| Pacchetto | GitHub | Intervento | Unità in chiusura | Prerequisiti (riferimenti esecutivi) |
|---|---|---|---|---|
| [V6-E01](#v6-e01) | [#30](https://github.com/zarbopiero963-droid/futodds-/pull/30) | Oracoli Batch 3 | Abilitante | — |
| [V6-E02](#v6-e02) | [#36](https://github.com/zarbopiero963-droid/futodds-/pull/36) | Laboratorio PRE-MATCH e matrice delle evidenze | Abilitante | 01 prima di integrazione comune; prove in parallelo |
| [V6-E03](#v6-e03) | [#38](https://github.com/zarbopiero963-droid/futodds-/pull/38) | Training Center: qualificazione CPU e interfaccia unica | Abilitante | 02 |
| [V6-E04](#v6-e04) | Da aprire | Fondazioni, runtime e CI permanente | RM-PR-01, RM-PR-02, RM-PR-05 | 02 |
| [V6-E05](#v6-e05) | Da aprire | Drive, checkpoint e raccordo LOSSLESS | RM-PR-03, RM-PR-04, RM-PR-07 | 04; #31 per input ufficiali |
| [V6-E06](#v6-e06) | Da aprire | Fonti, API, dizionario e recupero storico | RM-PR-08, RM-PR-09, RM-PR-11, RM-PR-15, RM-PR-48 | 04; 05 per equivalenza con Parquet |
| [V6-E07](#v6-e07) | Da aprire | Specifiche originali e 44 implementazioni mancanti | RM-PR-18 | 01,02; ricerca documentata per i 44 |
| [V6-E08](#v6-e08) | Da aprire | Riferimenti matematici, stabilità e test permanenti | RM-PR-19, RM-PR-20, RM-PR-21, RM-PR-22, RM-PR-23 | 01,02,04; 07 solo per gli slot che ne dipendono |
| [V6-E09](#v6-e09) | Da aprire | 97 indicatori: integrazione e dati reali | RM-PR-24, RM-PR-25, RM-PR-26, RM-PR-27 | 06,08 |
| [V6-E10](#v6-e10) | Da aprire | Motori 1X2, handicap, gol e scoreline | RM-PR-28, RM-PR-29, RM-PR-30, RM-PR-33 | 08,09; 11 per coerenza completa di RM-PR-33 |
| [V6-E11](#v6-e11) | Da aprire | Timing, primo gol, corner e cartellini | RM-PR-31, RM-PR-32 | 06,08,09 |
| [V6-E12](#v6-e12) | Da aprire | Profili squadra/campionato e feature PIT | RM-PR-34, RM-PR-35, RM-PR-36 | 06,09 |
| [V6-E13](#v6-e13) | Da aprire | Training per campionato e checkpoint su Drive | RM-PR-37 | 03,12 |
| [V6-E14](#v6-e14) | Da aprire | Backend Training Center e qualificazione comparabile | Abilitante | 13 |
| [V6-E15](#v6-e15) | Da aprire | Ensemble, walk-forward e calibrazione | RM-PR-38, RM-PR-39, RM-PR-40 | 10,11,12,13 |
| [V6-E16](#v6-e16) | Da aprire | Baseline e validazione confermativa | RM-PR-41, RM-PR-42, RM-PR-43 | 15; fonti con stessa disponibilità temporale |
| [V6-E17](#v6-e17) | Da aprire | Generatore PRE-MATCH, backend e MCP sola lettura | RM-PR-44, RM-PR-45 | 10,11,12,15 |
| [V6-E18](#v6-e18) | Da aprire | Dashboard e consultazione | RM-PR-46, RM-PR-47 | 17 |
| [V6-E19](#v6-e19) | Da aprire | Automazione PRE-MATCH H24 e riaddestramento | RM-PR-49 | 06,13,14,16,17 |
| [V6-E20](#v6-e20) | Da aprire | Audit indipendente e candidato PRE-MATCH 1.0 | RM-PR-50 | 04,05,06,07,08,09,10,11,12,13,14,15,16,17,18,19 |
| [V6-E21](#v6-e21) | Da aprire | Riconciliazione finale del README e manuale scientifico | Gate di RM-PR-50, senza unità aggiuntiva | E20 e chiusura delle PR funzionali |

## Schede esecutive

Le tre sezioni operative **Integrare**, **Testare** e **Certificare** esplicitano rispettivamente implementazione e collegamento, collaudi ed evidenze verificabili. Sono obiettivi, non PASS già conseguiti; restano validi tutti i gate, prerequisiti e limiti originali. Implementato non significa testato, testato non significa certificato, e certificato matematicamente non significa validato dal punto di vista predittivo.

### V6-E01

**Oracoli Batch 3** · [#30](https://github.com/zarbopiero963-droid/futodds-/pull/30)

- **Unità da chiudere:** Nessuna in esclusiva; PR abilitante. **Unità supportate:** RM-PR-18, RM-PR-19, RM-PR-21, RM-PR-22, RM-PR-23, RM-PR-24, RM-PR-25, RM-PR-26, RM-PR-27, RM-PR-36, RM-PR-37, RM-PR-38, RM-PR-39.
- **Componenti:** SP01, SP03, SP07, QR12, SD01, SD04, SD09, 164, 175, 178, 180, 301, 304, 317, 319, I01, I07, I10, I27, I28, I34, 104, 120. IDs diretti della PR, non 23 nuove certificazioni.
- **Già presente:** 23 oracoli indipendenti proposti, non integrati.
- **Da implementare/verificare:** Rieseguire gli oracoli sul candidato esatto, confrontarli col registro, risolvere sovrapposizioni con #36 senza doppio conteggio.
- **Prerequisiti:** —. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** FAST/HARD/REGRESSION, oracle separato, validità numerica e test dei mutanti applicabili.
- **Accettazione ed evidenze di merge:** Verbale per tutti i 23 ID (fonte, test, esito e SHA Linux); nessuna promozione da sola etichetta.

#### Integrare

- 23 oracoli matematici indipendenti.
- Correzioni delle formule e dei difetti individuati.
- Collegamento al registro scientifico dei 511 componenti.

#### Testare

- FAST, HARD e REGRESSION.
- Precisione numerica.
- Mutazione intenzionale delle formule.
- Confronto con riferimenti matematici indipendenti.

#### Certificare

- Correttezza matematica dei singoli componenti esaminati.
- Assenza di doppio conteggio delle certificazioni.
- Riproducibilità delle evidenze.

**Nota operativa:** PR #30 integrata.

### V6-E02

**Laboratorio PRE-MATCH e matrice delle evidenze** · [#36](https://github.com/zarbopiero963-droid/futodds-/pull/36)

- **Unità da chiudere:** Nessuna in esclusiva; PR abilitante. **Unità supportate:** RM-PR-05, RM-PR-18, RM-PR-19, RM-PR-20, RM-PR-21, RM-PR-22, RM-PR-23, RM-PR-27, RM-PR-28, RM-PR-29, RM-PR-30, RM-PR-33, RM-PR-36, RM-PR-38, RM-PR-39, RM-PR-40.
- **Componenti:** `107`, `108`, `109`, `110`, `111`, `112`, `113`, `114`, `115`, `116`, `117`, `118`, `119`, `120`, `121`, `122`, `123`, `124`, `125`, `126`, `127`, `128`, `129`, `130`, `131`, `132`, `133`, `134`, `135`, `136`, `137`, `138`, `139`, `140`, `141`, `142`, `143`, `144`, `145`, `146`, `147`, `148`, `149`, `150`, `176`, `192`, `193`, `233`, `234`, `235`, `236`, `237`, `238`, `239`, `240`, `241`, `242`, `243`, `244`, `245`, `246`, `247`, `248`, `249`, `250`, `1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9`, `10`, `18`, `19`, `20`, `21`, `22`, `23`, `24`, `25`, `26`, `27`, `28`, `29`, `30`, `31`, `32`, `33`, `34`, `35`, `68`, `65`, `66`, `67`, `70`, `71`, `72`, `73`, `74`, `75`, `76`, `77`, `11`, `12`, `13`, `14`, `15`, `16`, `17`, `36`, `37`, `38`, `39`, `40`, `41`, `42`, `43`, `44`, `45`, `46`, `47`, `48`, `49`, `50`, `51`, `52`, `53`, `54`, `55`, `56`, `57`, `58`, `59`, `60`, `61`, `62`, `63`, `64`, `181`, `182`, `183`, `184`, `185`, `186`, `187`, `188`, `189`, `190`, `191`, `251`, `252`, `253`, `254`, `255`, `256`, `257`, `258`, `259`, `260`, `261`, `262`, `AN04`, `QR01`, `QR02`, `QR03`, `QR04`, `QR05`, `QR06`, `QR07`, `QR08`, `QR09`, `QR10`, `QR11`, `QR12`, `QR13`, `QR14`, `QR15`, `SP01`, `SP02`, `SP03`, `SP04`, `SP05`, `SP06`, `SP07`, `SP08`, `SP09`, `SP10`, `SD01`, `SD02`, `SD03`, `SD04`, `SD05`, `SD06`, `SD07`, `SD08`, `SD09`, `SD10`, `I01`, `I03`, `I04`, `I05`, `I11`, `I12`, `I13`, `I14`, `I16`, `I17`, `I18`, `I19`, `I20`, `I21`, `I22`, `I27`, `I30`, `I31`, `I32`, `I33`, `I34`, `I37`, `I48`, `I49`, `I50`, `I51`, `I52`, `194`, `195`, `199`, `201`, `202`, `203`, `204`, `PB08`, `PB12`, `196`, `197`, `198`, `200`, `205`, `206`, `PB01`, `PB03`, `PB11`, `207`, `208`, `209`, `213`, `214`, `215`, `216`, `PB02`, `PB13`, `PB15`, `PB16`, `219`, `220`, `221`, `222`, `223`, `224`, `225`, `226`, `227`, `228`, `229`, `230`, `231`, `232`, `320`, `321`, `322`, `323`, `324`, `325`, `326`, `327`, `PB14`, `PB17`, `AN12`, `OP01`, `OP02`, `OP03`, `OP04`, `OP05`, `OP06`, `OP07`, `OP08`, `OP09`, `OP10`, `OP11`, `OP12`, `69`, `78`, `79`, `80`, `81`, `82`, `83`, `84`, `85`, `86`, `88`, `92`, `94`, `95`, `96`, `97`, `98`, `101`, `102`, `103`, `105`, `106`, `210`, `211`, `212`, `217`, `218`, `271`, `I68`, `I69`, `I70`, `I71`, `I72`, `I73`, `I74`, `I75`, `I76`, `I77`, `I78`, `I79`, `I80`, `I81`, `I82`, `I83`, `I84`, `I85`, `I86`, `I87`, `I88`, `I89`, `I90`, `I91`, `I92`, `I93`, `I94`, `I95`, `I96`, `I97`, `AN03`, `AN05`, `AN07`, `167`, `168`, `169`, `170`, `171`, `172`, `173`, `174`, `175`, `177`, `178`, `179`, `180`, `273`, `274`, `275`, `276`, `277`, `278`, `279`, `280`, `PB18`, `AN11`, `281`, `282`, `283`, `284`, `285`, `286`, `287`, `288`, `289`, `290`, `291`, `292`, `293`, `294`, `295`, `296`, `297`, `298`, `299`, `300`, `301`, `302`, `303`, `304`, `305`, `306`, `307`, `308`, `309`, `310`, `311`, `312`, `313`, `314`, `315`, `316`, `317`, `318`, `319`, `AN06`, `AN09`, `263`, `264`, `265`, `266`, `267`, `268`, `269`, `270`, `272`, `AN10`. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** CSV, formule campione, benchmark e cutoff esplicito; CI software presente.
- **Da implementare/verificare:** Riconciliare la matrice coi risultati #30, cristallizzare i pilot e separare prove matematiche, real-data e OOS.
- **Prerequisiti:** 01 prima di integrazione comune; prove in parallelo. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** Linux, FAST/HARD/REGRESSION, rigenerazione byte-identica, anti-leakage.
- **Accettazione ed evidenze di merge:** Run sullo SHA esatto e manifest del pilot. Matrice coerente; nessun PASS OOS generale.

#### Integrare

- Matrice scientifica dei 511 componenti.
- Laboratorio PRE-MATCH.
- Dataset CSV e benchmark.
- Separazione tra evidenze matematiche, dati reali e validazione predittiva.

#### Testare

- Riproduzione dei pronostici storici.
- Assenza di contaminazione da risultati futuri.
- Rigenerazione identica degli artefatti.
- FAST, HARD e REGRESSION.

#### Certificare

- Tracciabilità dei 511 componenti.
- Riproducibilità dei pilot.
- Coerenza della matrice scientifica.
- Rispetto del cutoff temporale nel perimetro collaudato.

**Nota operativa:** PR #36 integrata.

### V6-E03

**Training Center: qualificazione CPU e interfaccia unica** · [#38](https://github.com/zarbopiero963-droid/futodds-/pull/38)

- **Unità da chiudere:** Nessuna in esclusiva; PR abilitante. **Unità supportate:** RM-PR-37, RM-PR-38, RM-PR-49.
- **Componenti:** `151`, `152`, `153`, `154`, `155`, `156`, `157`, `158`, `159`, `160`, `161`, `162`, `163`, `164`, `165`, `166`, `AN08`, `AI01`, `AI02`, `AI03`, `AI04`, `AI05`, `AI06`, `AI07`, `AI08`, `AI09`, `AI10`, `167`, `168`, `169`, `170`, `171`, `172`, `173`, `174`, `175`, `177`, `178`, `179`, `180`, `273`, `274`, `275`, `276`, `277`, `278`, `279`, `280`, `PB18`, `AN11`. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Runner CPU, notebook, checkpoint e handoff sintetico; preventivi su fixture.
- **Da implementare/verificare:** Qualificare fit CPU reale riproducibile, freeze artefatti, no provisioning implicito.
- **Prerequisiti:** 02. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** Fit su CSV verificati, checkpoint interrotto e ripreso, Linux, policy zero-spesa.
- **Accettazione ed evidenze di merge:** SHA dati/config/modello e metriche; output riprodotto e budget invariato.

#### Integrare

- Motore di addestramento CPU.
- Interfaccia unica del Training Center.
- Checkpoint portabili.
- Salvataggio dei modelli e delle configurazioni.
- Predisposizione dei backend esterni.

#### Testare

- Addestramento su partite reali.
- Interruzione e ripristino.
- Ripresa senza riaddestramento.
- Trasferimento dei checkpoint.
- Rifiuto dei checkpoint alterati.

#### Certificare

- Funzionamento del Training Center CPU.
- Riproducibilità dei risultati.
- Integrità dei checkpoint.
- Assenza di attivazioni a pagamento non autorizzate.

**Nota operativa:** PR #38 integrata.

### V6-E04

**Fondazioni, runtime e CI permanente**

- **Unità da chiudere:** RM-PR-01, RM-PR-02, RM-PR-05
- **Componenti:** Trasversale/infrastruttura; nessun nuovo slot individuale attribuito senza test.. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Package e runtime di base, CI mirata.
- **Da implementare/verificare:** Installazione pulita, lock, dipendenze impattate e invalidazione automatica della certificazione; gate di merge sul ramo candidato.
- **Prerequisiti:** 02. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** Install da zero e FAST/HARD/REGRESSION su Linux (Windows non richiesto), modifica formula e del suo dipendente.
- **Accettazione ed evidenze di merge:** Workflow exact-SHA e prova che una regressione blocchi la promozione; nessuna modifica alle protezioni main senza gate.

#### Integrare

- Runtime Linux indipendente.
- Dipendenze software bloccate.
- GitHub Actions permanente.
- Registro delle impronte SHA-256.
- Invalidazione automatica delle certificazioni quando cambia il codice.

#### Testare

- Installazione da zero.
- FAST, HARD e REGRESSION.
- Modifica intenzionale delle formule.
- Invalidazione delle certificazioni dei componenti dipendenti.

#### Certificare

- Riproducibilità dell'ambiente Linux.
- Esecuzione permanente degli oracoli registrati.
- Integrità delle attestazioni.
- Blocco obbligatorio delle integrazioni non conformi.

**Nota operativa:** PR #39 integrata. Residuo noto: la protezione obbligatoria del merge su GitHub non risultava ancora attivata nell'ultima verifica.

### V6-E05

**Drive, checkpoint e raccordo LOSSLESS**

- **Unità da chiudere:** RM-PR-03, RM-PR-04, RM-PR-07
- **Componenti:** Trasversale/infrastruttura; nessun nuovo slot individuale attribuito senza test.. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Warehouse CSV, lock/ripristino e worker separato #37.
- **Da implementare/verificare:** Qualificare restore, read-back, writer unico e raccordo coi 437 certificati. La PR non gestisce il worker né sostituisce #31.
- **Prerequisiti:** 04; #31 per input ufficiali. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** SHA-256, crash/restart, concorrenti, continuità, FULL STRICT_DATA sui dati ammessi.
- **Accettazione ed evidenze di merge:** Manifest MASTER verificabile e prova reale di ripristino; senza #31 completata RM-PR-07 rimane aperta.

#### Integrare

- Accesso al Data Warehouse.
- Collegamento agli archivi MASTER certificati.
- Checkpoint persistenti.
- Meccanismi di backup e ripristino.
- Controlli di scrittura esclusiva.

#### Testare

- Upload e rilettura.
- Confronto SHA-256.
- Interruzioni improvvise.
- Ripartenza automatica.
- Concorrenza tra processi.
- FULL STRICT_DATA.

#### Certificare

- Integrità dei dati.
- Assenza di perdite informative.
- Assenza di duplicazioni e sovrascritture concorrenti.
- Ripristino effettivo.
- Compatibilità con l'archivio LOSSLESS.

**Nota operativa:** La certificazione dell'intero archivio rimane subordinata al completamento della Issue #31, senza modificare il worker operativo.

### V6-E06

**Fonti, API, dizionario e recupero storico**

- **Unità da chiudere:** RM-PR-08, RM-PR-09, RM-PR-11, RM-PR-15, RM-PR-48
- **Componenti:** Trasversale/infrastruttura; nessun nuovo slot individuale attribuito senza test.. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Client API, dizionario e gap registry parziali.
- **Da implementare/verificare:** Recupero incrementale dei mancanti, mapping di schemi, riconciliazione CSV/Parquet/API senza inventare fonti.
- **Prerequisiti:** 04; 05 per equivalenza con Parquet. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** Contratti, rate limit/budget, idempotenza, integrità, HARD REAL DATA su sorgenti autorizzate.
- **Accettazione ed evidenze di merge:** Inventario gap con esiti e manifest SHA; endpoint e accessi non dimostrati rimangono bloccati.

#### Integrare

- Client API FUTODDS.
- Dizionario completo dei dati.
- Storico CSV PRE-MATCH.
- Collegamento ai dati Parquet certificati.
- Registro dei dati mancanti.
- Recupero incrementale.

#### Testare

- Contratti API.
- Limiti delle richieste.
- Gestione degli errori.
- Idempotenza.
- Compatibilità CSV, Parquet e API.
- HARD REAL DATA.

#### Certificare

- Provenienza dei dati.
- Integrità delle fonti.
- Copertura storica effettiva.
- Corrispondenza tra le diverse sorgenti.
- Gestione verificabile dei dati mancanti.

### V6-E07

**Specifiche originali e 44 implementazioni mancanti**

- **Unità da chiudere:** RM-PR-18
- **Componenti:** `107`, `108`, `109`, `110`, `111`, `112`, `113`, `114`, `115`, `116`, `117`, `118`, `119`, `120`, `121`, `122`, `123`, `124`, `125`, `126`, `127`, `128`, `129`, `130`, `131`, `132`, `133`, `134`, `135`, `136`, `137`, `138`, `139`, `140`, `141`, `142`, `143`, `144`, `145`, `146`, `147`, `148`, `149`, `150`, `176`, `192`, `193`, `233`, `234`, `235`, `236`, `237`, `238`, `239`, `240`, `241`, `242`, `243`, `244`, `245`, `246`, `247`, `248`, `249`, `250`. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Catalogo presente e 467 implementazioni registrate.
- **Da implementare/verificare:** Per 23 calendario/giocatori/arbitri, 18 quote e 3 ensemble/Monte Carlo/copule, documentare la ricerca in Issue #1 e MatchPilot #94. Implementare l'originale verificato o, se irrecuperabile, un nuovo calcolo della stessa categoria senza duplicati.
- **Prerequisiti:** 01,02; ricerca documentata per i 44. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** Join 511/511, unit/HARD, oracoli e riferimenti per implementazione, controlli delle fonti.
- **Accettazione ed evidenze di merge:** Schede versionate con ORIGINAL_RECOVERED oppure REPLACEMENT_APPROVED, log delle fonti, formula e oracolo indipendente per ID. Nessuna attribuzione al fornitore per i sostituti.

#### Integrare

- Recupero delle definizioni originali.
- Implementazione delle formule mancanti.
- Sostituzione scientifica autorizzata delle formule irrecuperabili.
- Aggiornamento del catalogo dei 511 componenti.

#### Testare

- Test unitari per ciascun calcolo.
- HARD matematici.
- Oracoli indipendenti.
- Controllo dei duplicati.
- Verifica delle fonti.

#### Certificare

- Implementazione completa 511/511.
- Identità e provenienza di ogni componente.
- Correttezza delle formule implementate.
- Distinzione tra originali recuperati e sostituzioni autorizzate.

**Nota operativa:** Censimento di riferimento: 23 calendario/giocatori/arbitri, 18 matematica delle quote, 3 ensemble/Monte Carlo/copule; totale 44.

### V6-E08

**Riferimenti matematici, stabilità e test permanenti**

- **Unità da chiudere:** RM-PR-19, RM-PR-20, RM-PR-21, RM-PR-22, RM-PR-23
- **Componenti:** `1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9`, `10`, `18`, `19`, `20`, `21`, `22`, `23`, `24`, `25`, `26`, `27`, `28`, `29`, `30`, `31`, `32`, `33`, `34`, `35`, `68`, `65`, `66`, `67`, `70`, `71`, `72`, `73`, `74`, `75`, `76`, `77`, `11`, `12`, `13`, `14`, `15`, `16`, `17`, `36`, `37`, `38`, `39`, `40`, `41`, `42`, `43`, `44`, `45`, `46`, `47`, `48`, `49`, `50`, `51`, `52`, `53`, `54`, `55`, `56`, `57`, `58`, `59`, `60`, `61`, `62`, `63`, `64`, `181`, `182`, `183`, `184`, `185`, `186`, `187`, `188`, `189`, `190`, `191`, `251`, `252`, `253`, `254`, `255`, `256`, `257`, `258`, `259`, `260`, `261`, `262`, `AN04`, `QR01`, `QR02`, `QR03`, `QR04`, `QR05`, `QR06`, `QR07`, `QR08`, `QR09`, `QR10`, `QR11`, `QR12`, `QR13`, `QR14`, `QR15`, `SP01`, `SP02`, `SP03`, `SP04`, `SP05`, `SP06`, `SP07`, `SP08`, `SP09`, `SP10`, `SD01`, `SD02`, `SD03`, `SD04`, `SD05`, `SD06`, `SD07`, `SD08`, `SD09`, `SD10`. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Calcoli e oracoli parziali, crosswalk 266/144 disponibile.
- **Da implementare/verificare:** Chiudere le evidenze non confermate, fornire riferimenti indipendenti per ogni slot applicabile; validare precisione, convergenza e code.
- **Prerequisiti:** 01,02,04; 07 solo per gli slot che ne dipendono. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** FAST/HARD/PROPERTY/REGRESSION/MUTATION, stress, HARD REAL DATA applicabile.
- **Accettazione ed evidenze di merge:** Esito indipendente per ID, precisione/tolleranze e SHA; nessuna promozione massiva.

#### Integrare

- Riferimenti matematici indipendenti.
- Test permanenti per ogni componente applicabile.
- Registro delle tolleranze numeriche.
- Riconciliazione delle 122 evidenze storiche residue.

#### Testare

- FAST.
- HARD.
- PROPERTY.
- REGRESSION.
- MUTATION.
- Stress numerico.
- HARD REAL DATA applicabile.

#### Certificare

- Correttezza delle formule.
- Precisione numerica.
- Stabilità e convergenza.
- Comportamento nei casi estremi.
- Evidenza indipendente per ciascun ID.

### V6-E09

**97 indicatori: integrazione e dati reali**

- **Unità da chiudere:** RM-PR-24, RM-PR-25, RM-PR-26, RM-PR-27
- **Componenti:** `I06`, `I07`, `I08`, `I09`, `I10`, `I35`, `I36`, `I40`, `I41`, `I42`, `I43`, `I23`, `I38`, `I39`, `I53`, `I54`, `I55`, `I56`, `I57`, `I58`, `I59`, `I60`, `I61`, `I64`, `I65`, `I66`, `I67`, `I02`, `I15`, `I24`, `I25`, `I26`, `I28`, `I29`, `I44`, `I45`, `I46`, `I47`, `I62`, `I63`, `I01`, `I03`, `I04`, `I05`, `I11`, `I12`, `I13`, `I14`, `I16`, `I17`, `I18`, `I19`, `I20`, `I21`, `I22`, `I27`, `I30`, `I31`, `I32`, `I33`, `I34`, `I37`, `I48`, `I49`, `I50`, `I51`, `I52`. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** 97/97 a codice; 67 PRE-MATCH, 30 LIVE differiti; coperture parziali.
- **Da implementare/verificare:** Completare contratti, oracoli, feature PIT e collegamento al motore per ogni indicatore applicabile.
- **Prerequisiti:** 06,08. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** HARD, oracoli, fixture estreme, HARD REAL DATA e integrazione per slot.
- **Accettazione ed evidenze di merge:** Traccia formula-input-output, disponibilità temporale e copertura singola; LIVE non attivato.

#### Integrare

- Formule dei 97 indicatori.
- Collegamento dei 67 indicatori PRE-MATCH al motore.
- Feature storiche utilizzabili prima della partita.
- Contratti input/output.
- Gestione dei dati insufficienti.

#### Testare

- Correttezza matematica.
- Valori estremi.
- Dati reali.
- Integrazione individuale.
- Disponibilità temporale delle informazioni.

#### Certificare

- Tracciabilità dei 97 indicatori.
- Funzionamento operativo dei 67 PRE-MATCH applicabili.
- Assenza di contaminazione temporale.
- Separazione dei 30 indicatori LIVE, differiti alla fase successiva.

**Nota operativa:** 97 indicatori: 67 PRE-MATCH, 30 LIVE differiti.

### V6-E10

**Motori 1X2, handicap, gol e scoreline**

- **Unità da chiudere:** RM-PR-28, RM-PR-29, RM-PR-30, RM-PR-33
- **Componenti:** `194`, `195`, `199`, `201`, `202`, `203`, `204`, `PB08`, `PB12`, `196`, `197`, `198`, `200`, `205`, `206`, `PB01`, `PB03`, `PB11`, `207`, `208`, `209`, `213`, `214`, `215`, `216`, `PB02`, `PB13`, `PB15`, `PB16`, `219`, `220`, `221`, `222`, `223`, `224`, `225`, `226`, `227`, `228`, `229`, `230`, `231`, `232`, `320`, `321`, `322`, `323`, `324`, `325`, `326`, `327`, `PB14`, `PB17`, `AN12`, `OP01`, `OP02`, `OP03`, `OP04`, `OP05`, `OP06`, `OP07`, `OP08`, `OP09`, `OP10`, `OP11`, `OP12`. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Proiezioni e benchmark parziali.
- **Da implementare/verificare:** Motori 1X2/DC/DNB/handicap, gol squadra/BTTS, risultati esatti HT/FT/Altro e coerenza tra mercati.
- **Prerequisiti:** 08,09; 11 per coerenza completa di RM-PR-33. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** Oracoli, proiezioni PMF e code, monotonicità, contract test e replay reale.
- **Accettazione ed evidenze di merge:** Distribuzioni congiunte/marginali riconciliate senza normalizzazioni che occultano errori.

#### Integrare

- 1X2.
- Doppia chance.
- Draw No Bet.
- Handicap.
- Gol squadra.
- Over/Under.
- Goal/No Goal.
- Risultato esatto HT e FT.
- Distribuzioni congiunte dei risultati.

#### Testare

- Oracoli matematici.
- Distribuzioni di probabilità.
- Coerenza tra mercati.
- Monotonicità.
- Replay delle partite reali.
- Casi estremi delle distribuzioni.

#### Certificare

- Coerenza matematica delle probabilità.
- Riconciliazione tra distribuzioni congiunte e marginali.
- Correttezza delle proiezioni.
- Funzionamento dei motori sui dati ammessi.

### V6-E11

**Timing, primo gol, corner e cartellini**

- **Unità da chiudere:** RM-PR-31, RM-PR-32
- **Componenti:** `87`, `89`, `90`, `91`, `93`, `99`, `100`, `104`, `PB04`, `PB09`, `PB10`, `PB05`, `PB06`, `PB07`. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Indicatori disponibili non equivalgono a motori qualificati.
- **Da implementare/verificare:** Implementare distribuzioni timing/first goal, corner e cartellini nei feed supportati.
- **Prerequisiti:** 06,08,09. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** Oracoli, censura/edge cases, HARD REAL DATA e walk-forward PIT.
- **Accettazione ed evidenze di merge:** Matrice campionato/mercato con feed attestato, metrica e limiti espliciti.

#### Integrare

- Distribuzione temporale dei gol.
- Probabilità del primo gol.
- Motori corner.
- Motori cartellini.
- Distribuzioni specifiche per campionato e mercato.

#### Testare

- Oracoli matematici.
- Casi senza eventi.
- Casi estremi.
- HARD REAL DATA.
- Walk-forward temporale.

#### Certificare

- Correttezza delle distribuzioni.
- Compatibilità con i feed disponibili.
- Copertura per campionato e mercato.
- Limiti delle previsioni.

### V6-E12

**Profili squadra/campionato e feature PIT**

- **Unità da chiudere:** RM-PR-34, RM-PR-35, RM-PR-36
- **Componenti:** `AN01`, `AN02`, `69`, `78`, `79`, `80`, `81`, `82`, `83`, `84`, `85`, `86`, `88`, `92`, `94`, `95`, `96`, `97`, `98`, `101`, `102`, `103`, `105`, `106`, `210`, `211`, `212`, `217`, `218`, `271`, `I68`, `I69`, `I70`, `I71`, `I72`, `I73`, `I74`, `I75`, `I76`, `I77`, `I78`, `I79`, `I80`, `I81`, `I82`, `I83`, `I84`, `I85`, `I86`, `I87`, `I88`, `I89`, `I90`, `I91`, `I92`, `I93`, `I94`, `I95`, `I96`, `I97`, `AN03`, `AN05`, `AN07`. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Profili incrementali e test di perturbazione su cutoff.
- **Da implementare/verificare:** Validare tutti i profili supportati, timestamp reali, snapshot pre-kickoff e catena delle feature.
- **Prerequisiti:** 06,09. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** Anti-leakage (future perturbation), invarianti identità, HARD REAL DATA e ripetibilità.
- **Accettazione ed evidenze di merge:** Dataset manifest con disponibilità per feature e nessun dato post-cutoff.

#### Integrare

- Profili statistici delle squadre.
- Profili dei campionati.
- Feature storiche incrementali.
- Snapshot PRE-MATCH.
- Disponibilità temporale Point-in-Time (PIT).

#### Testare

- Aggiornamento dei profili.
- Modifica intenzionale dei risultati futuri.
- Identità delle squadre.
- Riproducibilità.
- HARD REAL DATA.

#### Certificare

- Integrità dei profili.
- Provenienza delle feature.
- Assenza di dati successivi al cutoff.
- Riproducibilità dello stato precedente a ogni partita.

### V6-E13

**Training per campionato e checkpoint su Drive**

- **Unità da chiudere:** RM-PR-37
- **Componenti:** `151`, `152`, `153`, `154`, `155`, `156`, `157`, `158`, `159`, `160`, `161`, `162`, `163`, `164`, `165`, `166`, `AN08`, `AI01`, `AI02`, `AI03`, `AI04`, `AI05`, `AI06`, `AI07`, `AI08`, `AI09`, `AI10`. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Training walk-forward e runner CPU; handoff solo sintetico.
- **Da implementare/verificare:** Freeze artefatti reali, training riproducibile per campionato, TC-02 preventivi e TC-03 restore autentico. Colab gratuito dove disponibile.
- **Prerequisiti:** 03,12. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** Fit/restore tra due ambienti, digest modello, parità CPU/Colab se accessibile e test guardia provisioning.
- **Accettazione ed evidenze di merge:** Manifest dati/modelli/config, read-back Drive, metriche a parità di split e nessuna spesa.

#### Integrare

- Addestramento specializzato per campionato.
- Salvataggio dei modelli su Google Drive.
- Checkpoint di addestramento.
- Configurazioni riproducibili.
- Google Colab, dove disponibile.

#### Testare

- Training su dati reali.
- Ripristino tra ambienti differenti.
- Integrità dei modelli.
- Confronto CPU e Colab.
- Ripresa senza riaddestramento.

#### Certificare

- Riproducibilità del training.
- Integrità dei modelli salvati.
- Persistenza autentica su Drive.
- Equivalenza dei risultati a parità di configurazione e dataset.

### V6-E14

**Backend Training Center e qualificazione comparabile**

- **Unità da chiudere:** Nessuna in esclusiva; PR abilitante. **Unità supportate:** RM-PR-37.
- **Componenti:** `151`, `152`, `153`, `154`, `155`, `156`, `157`, `158`, `159`, `160`, `161`, `162`, `163`, `164`, `165`, `166`, `AN08`, `AI01`, `AI02`, `AI03`, `AI04`, `AI05`, `AI06`, `AI07`, `AI08`, `AI09`, `AI10`. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Preventivi e contratti in parte testati offline.
- **Da implementare/verificare:** TC-04 adattatori lifecycle Vast.ai/RunPod con budget e cleanup; TC-05 equivalenza. Distinguere backend pronto e prova provider bloccata senza autorizzazione alla spesa.
- **Prerequisiti:** 13. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** FAST/HARD/REGRESSION offline; idempotenza, timeout, costo, lifecycle e prove autentiche solo se gratuite/autorizzate.
- **Accettazione ed evidenze di merge:** Esiti separati per CPU, Colab, Vast.ai e RunPod; nessuna attivazione a pagamento.

#### Integrare

- Adattatori CPU, Google Colab, Vast.ai e RunPod.
- Preventivi dei costi.
- Gestione delle risorse.
- Trasferimento dei checkpoint.
- Arresto e rilascio delle risorse.
- Controllo centralizzato.

#### Testare

- Compatibilità dei backend.
- Timeout.
- Idempotenza.
- Ripristino.
- Limiti di spesa.
- Equivalenza degli addestramenti.

#### Certificare

- Portabilità del Training Center.
- Compatibilità effettiva di ogni backend collaudato.
- Assenza di attivazioni non autorizzate.
- Equivalenza dei risultati entro le tolleranze previste.

**Nota operativa:** Architettura prevista: unica interfaccia CPU/Colab/Vast.ai/RunPod. I backend a pagamento non possono essere dichiarati operativamente certificati sulla sola base di test offline.

### V6-E15

**Ensemble, walk-forward e calibrazione**

- **Unità da chiudere:** RM-PR-38, RM-PR-39, RM-PR-40
- **Componenti:** `167`, `168`, `169`, `170`, `171`, `172`, `173`, `174`, `175`, `177`, `178`, `179`, `180`, `273`, `274`, `275`, `276`, `277`, `278`, `279`, `280`, `PB18`, `AN11`, `281`, `282`, `283`, `284`, `285`, `286`, `287`, `288`, `289`, `290`, `291`, `292`, `293`, `294`, `295`, `296`, `297`, `298`, `299`, `300`, `301`, `302`, `303`, `304`, `305`, `306`, `307`, `308`, `309`, `310`, `311`, `312`, `313`, `314`, `315`, `316`, `317`, `318`, `319`, `AN06`, `AN09`, `263`, `264`, `265`, `266`, `267`, `268`, `269`, `270`, `272`, `AN10`. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Pilot ensemble/calibrazione e gate Champion/Challenger offline.
- **Da implementare/verificare:** Integrare ensemble e calibratori, rieseguire walk-forward con training/calibrazione/holdout separati, congelare configurazioni.
- **Prerequisiti:** 10,11,12,13. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** Confronti paired, leakage, Brier/Log Loss/ECE, intervalli a blocchi, mutanti e stabilità.
- **Accettazione ed evidenze di merge:** Protocollo preregistrato, manifest e artefatti; il campione esplorativo non decide promozioni.

#### Integrare

- Ensemble dei modelli probabilistici.
- Walk-forward.
- Calibratori delle probabilità.
- Sistema Champion/Challenger.
- Separazione training, calibrazione e holdout.

#### Testare

- Log Loss.
- Brier Score.
- ECE.
- Stabilità delle previsioni.
- Confronti tra modelli.
- Intervalli statistici.
- Assenza di leakage.

#### Certificare

- Qualità della calibrazione.
- Riproducibilità del backtest.
- Stabilità statistica.
- Criteri oggettivi di selezione dei modelli.

### V6-E16

**Baseline e validazione confermativa**

- **Unità da chiudere:** RM-PR-41, RM-PR-42, RM-PR-43
- **Componenti:** Trasversale/infrastruttura; nessun nuovo slot individuale attribuito senza test.. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Pipeline benchmarking e pilot reali.
- **Da implementare/verificare:** Allineare baseline scientifiche e bookmaker/exchange alla stessa partita e cutoff; holdout indipendente, ranking e gate per lega/mercato. Il confronto con Futodds è facoltativo e informativo.
- **Prerequisiti:** 15; fonti con stessa disponibilità temporale. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** Metriche paired, bootstrap temporale, robustezza, calibrazione e qualità per mercato.
- **Accettazione ed evidenze di merge:** Esiti positivi e negativi, prove point-in-time; niente superiorità senza evidenza statistica.

#### Integrare

- Baseline scientifiche.
- Benchmark per campionato.
- Benchmark per mercato.
- Holdout indipendenti.
- Ranking dei modelli.

#### Testare

- Previsioni Out-of-Sample.
- Confronti a parità di partita e cutoff.
- Bootstrap temporale.
- Robustezza.
- Qualità della calibrazione.

#### Certificare

- Prestazioni predittive effettivamente misurate.
- Validità temporale.
- Generalizzazione nei campionati collaudati.
- Limiti statistici dei modelli.

**Nota operativa:** Il confronto con i pronostici del fornitore FUTODDS rimane facoltativo.

### V6-E17

**Generatore PRE-MATCH, backend e MCP sola lettura**

- **Unità da chiudere:** RM-PR-44, RM-PR-45
- **Componenti:** Trasversale/infrastruttura; nessun nuovo slot individuale attribuito senza test.. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Generatore di base e stadi orchestrati; backend V6 non qualificato.
- **Da implementare/verificare:** Integrare dati→indicatori→feature→probabilità→pronostico→persistenza, API interne e MCP read-only.
- **Prerequisiti:** 10,11,12,15. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** E2E su dati ammessi, schema/negative test MCP, timeout, storage, replay e separazione PRE/LIVE.
- **Accettazione ed evidenze di merge:** Traccia per partita, versione del modello, evidenza di non mutazione e dataset SHA.

#### Integrare

- Pipeline completa di generazione pronostici.
- Calcoli e indicatori applicabili.
- Motori probabilistici.
- Persistenza delle previsioni.
- Backend.
- API interne.
- Server MCP in sola lettura.

#### Testare

- Intero ciclo end-to-end.
- Contratti MCP.
- Schemi input/output.
- Errori e timeout.
- Replay storico.
- Separazione PRE-MATCH e LIVE.

#### Certificare

- Generazione completa del pronostico.
- Tracciabilità per partita.
- Versione del modello utilizzato.
- Integrità dei risultati.
- Funzionamento del server MCP nel perimetro collaudato.

**Nota operativa:** Flusso: acquisizione dati → calcoli e indicatori → feature PRE-MATCH → motori probabilistici → ensemble e calibrazione → pronostico finale → backend e MCP.

### V6-E18

**Dashboard e consultazione**

- **Unità da chiudere:** RM-PR-46, RM-PR-47
- **Componenti:** Trasversale/infrastruttura; nessun nuovo slot individuale attribuito senza test.. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Report offline, nessuna consultazione integrata attestata.
- **Da implementare/verificare:** Dashboard e navigazione partita/squadra/campionato, provenienza, metriche e storico.
- **Prerequisiti:** 17. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** UI e API integration, accesso autorizzato, snapshot reali, regressione Linux.
- **Accettazione ed evidenze di merge:** Casi verificabili dalla fonte alla schermata; output privato, niente diffusione di dati proprietari.

#### Integrare

- Dashboard del programma.
- Consultazione delle partite.
- Consultazione delle squadre.
- Consultazione dei campionati.
- Storico dei pronostici.
- Metriche e provenienza dei risultati.

#### Testare

- Interfaccia utente.
- Collegamento frontend/backend.
- API.
- Accessi autorizzati.
- Visualizzazione dei dati reali.
- Regressione Linux.

#### Certificare

- Corrispondenza tra dati sorgente e schermate.
- Correttezza delle informazioni visualizzate.
- Funzionamento della consultazione.
- Protezione dei dati proprietari.

### V6-E19

**Automazione PRE-MATCH H24 e riaddestramento**

- **Unità da chiudere:** RM-PR-49
- **Componenti:** Trasversale/infrastruttura; nessun nuovo slot individuale attribuito senza test.. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Coda, supervisore e hook training già integrati.
- **Da implementare/verificare:** Connettere acquisizione, predizione, valutazione, monitoraggio e riaddestramento con promozione controllata.
- **Prerequisiti:** 06,13,14,16,17. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** Recovery, SIGTERM/SIGKILL, checkpoint, lock, backfill, previsioni emesse prima dell’evento.
- **Accettazione ed evidenze di merge:** Ciclo automatico verificato con log/SHA e allarmi; nessuna interferenza col worker Parquet.

#### Integrare

- Acquisizione automatica dei dati.
- Aggiornamento delle feature.
- Generazione automatica delle previsioni.
- Valutazione dei risultati.
- Monitoraggio.
- Riaddestramento.
- Promozione controllata dei modelli.

#### Testare

- Funzionamento continuativo.
- Interruzioni SIGTERM e SIGKILL.
- Recovery.
- Checkpoint.
- Lock.
- Recupero delle elaborazioni arretrate.
- Emissione delle previsioni prima degli eventi.

#### Certificare

- Ciclo automatico completo.
- Continuità operativa dimostrata.
- Ripartenza senza perdite.
- Assenza di duplicazioni.
- Indipendenza dal worker Parquet.

### V6-E20

**Audit indipendente e candidato PRE-MATCH 1.0**

- **Unità da chiudere:** RM-PR-50
- **Componenti:** Trasversale/infrastruttura; nessun nuovo slot individuale attribuito senza test.. IDs tracciati nelle unità interessate secondo la matrice: non sono promossi automaticamente.
- **Già presente:** Collaudi mirati e candidato; release finale non attestata.
- **Da implementare/verificare:** Integrare soltanto dopo tutte le unità applicabili e chiudere evidenze, hardening, installazione, backup e ripristino.
- **Prerequisiti:** 04,05,06,07,08,09,10,11,12,13,14,15,16,17,18,19. I vincoli RM-PR puntuali restano quelli di `PR_MATRIX.json`; una PR può iniziare prima della chiusura di un prerequisito non necessario a quel lotto, ma non chiudere la relativa unità prima dell'evidenza.
- **Test obbligatori:** Linux FAST/HARD/REGRESSION, REAL DATA/FULL STRICT_DATA, integrazione, E2E e revisione indipendente.
- **Accettazione ed evidenze di merge:** SHA esatto, dataset, report indipendente e artefatti verificati. Congelare il candidato tecnico, senza pubblicare la release prima di E21.

#### Integrare

- Tutti i moduli applicabili.
- Pacchetto di installazione Linux.
- Configurazioni cloud e VPS.
- Backup e recovery.
- Hardening.
- Candidato tecnico alla release.

#### Testare

- FAST completo.
- HARD completo.
- REGRESSION completa.
- REAL DATA.
- FULL STRICT_DATA.
- Integrazione.
- End-to-end.
- Installazione e ripristino.

#### Certificare

- Completezza del candidato tecnico.
- Tutte le unità operative applicabili.
- Evidenze scientifiche individuali.
- Funzionamento del programma integrato.
- Revisione indipendente.
- SHA-256 del candidato definitivo.

### V6-E21

**Riconciliazione finale del README e manuale scientifico**

- **Unità supportata:** RM-PR-50. Nessuna unità o certificazione duplicata; copertura 511/511 nel rispetto delle autorizzazioni di pubblicazione.
- **Già presente:** README, catalogo, schede e matrici di tracciabilità separati; riconciliazione conclusiva non eseguita.
- **Da implementare/verificare:** README come copertina e indice dei 511 ID, manuale scientifico canonico con formule LaTeX dove applicabili, collegamenti a codice, test, evidenze e licenze. Vedere la [specifica E21](v6-prematch-evidence/README_RELEASE_RECONCILIATION.md).
- **Prerequisiti:** E20 e tutte le PR funzionali; nuovo SHA finale da collaudare.
- **Test obbligatori:** CI Linux permanente, corrispondenza 511/511 e conteggi, link/simboli/test effettivi, negative test per dati mancanti, evidenze incoerenti e contenuti riservati.
- **Accettazione ed evidenze di merge:** riconciliazione indipendente di README, manuale, prove, catalogo, codice e roadmap; manifest versionato e run exact-SHA. Documenti e controlli documentali soltanto, nessuna promozione scientifica. Pubblicazione della release e chiusura della #35 solo dopo il PASS E21 e tutti gli altri gate.

#### Integrare

- README ufficiale come copertina del programma.
- Manuale scientifico.
- Catalogo dei 511 componenti.
- Formule matematiche LaTeX.
- Variabili e unità di misura.
- Collegamenti al codice.
- Collegamenti ai test.
- Evidenze di certificazione.
- Architettura del programma.
- Istruzioni di installazione.
- Documentazione API e MCP.
- Licenze e limitazioni.

#### Testare

- Corrispondenza documentazione/codice.
- Completezza 511/511.
- Validità dei collegamenti.
- Coerenza delle formule.
- Coerenza delle certificazioni.
- Assenza di informazioni riservate non autorizzate.
- CI Linux sullo SHA finale.

#### Certificare

- Completezza documentale.
- Corrispondenza tra quanto dichiarato e quanto implementato.
- Riconciliazione del catalogo scientifico.
- Revisione indipendente finale.
- Idoneità documentale alla pubblicazione della release.


## Obiettivo finale delle 21 PR

327 calcoli, 97 indicatori proprietari, 18 famiglie probabilistiche, 12 componenti analitici e 57 componenti di ricerca: 511 componenti totali.

| Obiettivo | Traguardo previsto |
|---|---|
| Componenti implementati | 511/511 |
| Unità operative | 50/50, secondo applicabilità |
| Certificazione matematica | Permanente |
| Training Center | Universale |
| Motori probabilistici | Specializzati |
| Generatore PRE-MATCH | Automatico |
| Server MCP | Operativo in sola lettura |
| Dashboard | Integrata |
| Automazione | H24 |
| Ambiente di rilascio | Linux cloud/VPS |
| README e manuale | Riconciliati |
| Release | FUTODDS PRE-MATCH 1.0 |

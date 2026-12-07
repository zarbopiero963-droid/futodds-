# FUTODDS — ROADMAP MASTER V6 (PRE-MATCH ONLY)

**Ambiente di rilascio V6 (decisione del 7 dicembre 2026): Linux**, su cloud o VPS. Windows è fuori dal perimetro di qualifica e non blocca merge, certificazione o release. Restano obbligatori su Linux FAST, HARD, REGRESSION, REAL DATA/FULL STRICT_DATA, integrazione e revisione indipendente, secondo applicabilità. La decisione riguarda V6 e Training Center, non lo scompattatore Parquet, MASTER o altri progetti.

## Decisioni operative del 7 dicembre 2026

1. **Fornitore FUTODDS:** [decisione del proprietario](https://github.com/zarbopiero963-droid/futodds-/issues/35#issuecomment-7483939689). Il confronto con le probabilità del fornitore è facoltativo e informativo; né il confronto né il suo esito costituiscono gate di merge, certificazione, release o chiusura. Se non svolto si registra `OPTIONAL_NOT_RUN`, senza eccezione o waiver. Se svolto, confronto solo con partite, mercati e cutoff allineati e fonte verificata. Restano obbligatori baseline scientifiche appropriate, validazione indipendente, dati reali applicabili, backtest temporale, calibrazione e riproducibilità.
2. **44 slot di RM-PR-18:** [decisione del proprietario](https://github.com/zarbopiero963-droid/futodds-/issues/35#issuecomment-7483998627). Cercare prima le definizioni originali nella Issue #1 e in MatchPilot #94 (sola lettura). Per ogni ID: definizione verificata → `ORIGINAL_RECOVERED`; quando irrecuperabile dopo ricerca documentata → `REPLACEMENT_APPROVED`, un nuovo calcolo della stessa categoria, senza duplicati e mai attribuito al fornitore. Conservare ID, origine, storico, fonti, dati, applicabilità PRE-MATCH/LIVE e test indipendenti. L'autorizzazione non promuove nessuno slot: oggi gli ID ancora privi di evidenza restano `UNRESOLVED`.

Stato ufficiale della pianificazione. Sostituisce operativamente la Roadmap V5 della issue #2 per lo sviluppo applicativo, **conservando ogni requisito precedente** e rinviando esplicitamente i motori LIVE a una roadmap separata, solo dopo il gate `PRE-MATCH 1.0`.

**Addendum 5 dicembre 2026:** [certificazione matematica e software permanente](v6-prematch-evidence/CERTIFICAZIONE_PERMANENTE.md), coordinata nella Issue #35. Integra i gate esistenti senza modificare lo stato storico delle unità V6.

**Estensione Training Center:** [quattro backend, fasi e gate di accettazione](v6-prematch-evidence/TRAINING_CENTER.md), collegati alla Issue #35. Nessuna variazione al conteggio delle 50 unità.

- Identificativi di piano: `RM-PR-01` … `RM-PR-50`.
- Numeri GitHub reali: ad esempio la pull request GitHub `#9` (già mergiata in `main` allo SHA `7e2a83578262b0347bcaa4c47b724e8ac7988b0e`).
- **Non confondere** `RM-PR-09` (Dizionario universale) con la GitHub PR `#9` (foundation package).
- Non aprire 50 pull request GitHub vuote. Si apre una PR GitHub solo quando esistono codice, documentazione tecnica o prodotti concreti da revisionare.
- Matrice macchina: [PR_MATRIX.json](PR_MATRIX.json), [DEPENDENCY_GRAPH.json](DEPENDENCY_GRAPH.json), [SCIENTIFIC_TRACEABILITY.csv](SCIENTIFIC_TRACEABILITY.csv).

## Riconciliazione operativa · 7 dicembre 2026

**Piano esecutivo corrente:** [21 PR numerate, con schede e criteri di merge](ROADMAP_V6_EXECUTION_PLAN.md). Dopo E20 e prima della release PRE-MATCH, [E21](v6-prematch-evidence/README_RELEASE_RECONCILIATION.md) riconcilia README e manuale; è un gate di RM-PR-50, non una nuova unità.

**43 unità della Roadmap V6 restano da chiudere.** Le 50 unità di lavoro non corrispondono a 50 pull request GitHub. La rilettura mantiene 7 chiusure nel rispettivo perimetro storico; il quadro operativo è **34 parziali, 1 in esecuzione, 8 da avviare**. La matrice storica riporta 32/1/10: RM-PR-38 (codice candidato nella #36) e RM-PR-49 (codice già integrato con #14/#28/#29) non sono più “da avviare”; non soddisfano però tutti i gate. La tabella sotto aggiorna il backlog operativo senza alterare la baseline storica o promuovere certificazioni.

- **3 PR GitHub scientifiche aperte:** [#30](https://github.com/zarbopiero963-droid/futodds-/pull/30) oracoli, [#36](https://github.com/zarbopiero963-droid/futodds-/pull/36) PRE-MATCH, [#38](https://github.com/zarbopiero963-droid/futodds-/pull/38) Training Center. Le PR [#16](https://github.com/zarbopiero963-droid/futodds-/pull/16) e [#37](https://github.com/zarbopiero963-droid/futodds-/pull/37) sono corsie Parquet/MASTER: 5 PR aperte nel repo al controllo, non 5 PR scientifiche. Le altre PR GitHub saranno numerate alla creazione, quando esistono deliverable da revisionare. Non stimare il lavoro contando ticket o duplicando Training Center e V6.
- **511 componenti ricontati alla revisione candidata `daf62fb27fb9ff87a9e5daaf6d48595cebe4ab7a`**: 467 con codice e unit test, 44 senza implementazione (23 calendario/giocatori/arbitri; 18 quote; 3 ensemble/Monte Carlo/copule, senza definizioni originali verificabili nel registro). Matrice: 144 marcati con evidenza matematica indipendente, 323 con test sintetici senza quel riscontro registrato, 331 HARD, 97 esercitati su dati reali, 9 addestrati, 0 certificati predittivamente OOS. Nessuno con integrazione attestata individualmente nella matrice; questo non significa assenza totale di integrazione nel codice. 58 slot implementati sono “LIVE differito” e non autorizzano l’avvio di LIVE.
- Il [riconcilio storico](https://github.com/zarbopiero963-droid/futodds-/blob/daf62fb27fb9ff87a9e5daaf6d48595cebe4ab7a/scripts/v6_math_evidence_crosswalk.py) separa le 266 voci di registro da 144 etichette concordanti, 89 solo storiche da verificare e 33 con metodo indicato come non eseguito. La #30 contiene 23 nuove prove proposte per altrettanti ID qui marcati sintetici, ma non è integrata e non risulta una run per il suo SHA: non sommare 23 ai contatori. Le prove mirate della #36 e i nuovi report HARD non promuovono automaticamente gli stati nella matrice.
- [CI candidata](https://github.com/zarbopiero963-droid/futodds-/actions/runs/47812387622): matrice, riferimenti mirati, FAST, HARD e REGRESSION eseguiti con successo su Linux e Windows. È CI software della #36, non un PASS di FULL STRICT_DATA, per tutti i 511, per il rilascio o per la capacità predittiva. La #38 ha runner CPU e handoff sintetico verificato nelle due piattaforme separatamente; Colab autentico, restore Drive fra ambienti e Vast.ai/RunPod restano da qualificare. I preventivi via API hanno test di contratto, non provider autenticati.
- Fonti fissate: [`main`](https://github.com/zarbopiero963-droid/futodds-/tree/ae86708e16c6f2129f392b443efd0da9327fbc68), [matrice unità](https://github.com/zarbopiero963-droid/futodds-/blob/daf62fb27fb9ff87a9e5daaf6d48595cebe4ab7a/docs/v6-prematch-evidence/V6_UNITS_EVIDENCE.csv), [matrice scientifica](https://github.com/zarbopiero963-droid/futodds-/blob/daf62fb27fb9ff87a9e5daaf6d48595cebe4ab7a/docs/v6-prematch-evidence/SCIENCE_FIVE_STAGES.csv), [Issue #35](https://github.com/zarbopiero963-droid/futodds-/issues/35) e [Issue #31](https://github.com/zarbopiero963-droid/futodds-/issues/31). Stati operativi verificati rispetto a file, PR e CI citati; non è una riesecuzione indipendente dei 511 calcoli né delle prove reali.

**Ordine residuo senza perdere requisiti:** (1) fondamenta, fonti e gate 01–05, 08–09, 11, 15, mentre 07 resta sulla corsia #31; (2) catalogo, matematica e indicatori 18–27, senza inventare i 44 elementi; (3) motori e feature 28–36; (4) training, calibrazione e validazione 37–43, con CSV verificati dove bastano e coorte non ancora osservata; (5) prodotto, recupero e qualifica 44–50, con le dipendenze individuali sotto. Per ogni chiusura: SHA, test richiesti, prova pertinente e revisione. Nessun merge sul MASTER, spesa o avvio LIVE implicito.

| Unità | Esito operativo | Perimetro | Dipendenze RM-PR | Riscontro | Resta da chiudere |
|---|---|---|---|---|---|
| RM-PR-01 | Parziale | Struttura repository Python e architettura generale | — | #9: package e contratti di base | Chiudere collaudo installazione pulita e contratti finali tra moduli |
| RM-PR-02 | Parziale | Ambiente, dipendenze, configurazioni e sicurezza | 01 | #9 e #38: runtime base e lock CPU candidato | Completare qualificazione configurazioni, lock e sicurezza per il rilascio |
| RM-PR-03 | Parziale | Integrazione Google Drive e gestione archivi | 01, 02 | #11, #34 e #37: warehouse CSV e trasporto Drive su corsia separata | Qualificare accesso end-to-end al warehouse ufficiale e vincolare le destinazioni |
| RM-PR-04 | Parziale | Checkpoint, lock, manifest e ripristino | 01, 02 | #14 e #36: checkpoint, lock e prove ripresa; #37 staging | Convalidare checkpoint, writer unico e ripristino sul perimetro di rilascio |
| RM-PR-05 | Parziale | Test automatici, GitHub Actions e controllo qualita | 01, 02 | #36: FAST/HARD/REGRESSION su Linux e Windows | Rendere obbligatori i gate, includere dati reali applicabili e invalidazione a ogni modifica |
| RM-PR-06 | Chiuso nel perimetro | Audit LOSSLESS dei 25 ZIP CSV | 01, 04 | #9: audit 25 ZIP CSV | Chiuso per lo storico CSV, non per i Parquet |
| RM-PR-07 | In corso | Completamento e verifica MASTER dei 437 Parquet | 01, 04 | #37: elaborazione reale in Drive privato; MASTER 13/437 all’ultimo controllo | Chiudere inventario, verifica e promozione ufficiale senza concorrenza di writer |
| RM-PR-08 | Parziale | Collaudo API Premium con 100 richieste | 01, 02 | #9: client, budget e test | Completare casi documentati con quota e accesso autorizzati |
| RM-PR-09 | Parziale | Dizionario universale CSV, Parquet, Token e API | 06, 08 | #9/#11: schemi e riconciliazione noti | Validare copertura campi Parquet e API, unità e provenienza |
| RM-PR-10 | Chiuso nel perimetro | Analisi completezza, anomalie e qualita dei dati | 06, 09 | #9/#11: audit qualità e lacune | Chiuso per il perimetro documentato |
| RM-PR-11 | Parziale | Motore incrementale per recuperare lo storico mancante | 08, 09, 10 | #11: registro lacune e riconciliazione | Implementare recupero automatico e riconciliazione autenticata dei giorni mancanti |
| RM-PR-12 | Chiuso nel perimetro | Registro universale delle partite e identificativi | 06, 09, 10 | #9/#11: registro partite e ID | Chiuso per il perimetro documentato |
| RM-PR-13 | Chiuso nel perimetro | Registro squadre, alias e riconciliazione | 12 | #13: alias e test canonici | Chiuso per il perimetro documentato |
| RM-PR-14 | Chiuso nel perimetro | Registro campionati, nazioni e stagioni | 12 | #9: entità campionato/paese/stagione | Chiuso per il perimetro documentato |
| RM-PR-15 | Parziale | Riconciliazione CSV, Parquet e API | 12, 13, 14 | #11: confronto e collisioni CSV | Riconciliare le sorgenti applicabili, con esiti verificabili ed eccezioni tracciate |
| RM-PR-16 | Chiuso nel perimetro | Database storico di statistiche, quote e mercati | 12, 13, 14, 15 | #11: DW storico CSV | Chiuso nel perimetro CSV; non certifica l’archivio Parquet |
| RM-PR-17 | Chiuso nel perimetro | Motore universale di interrogazione e finestre temporali | 16 | #13: motore PIT e test finestre | Chiuso nel perimetro documentato |
| RM-PR-18 | Parziale | Catalogo scientifico, formule e grafo delle dipendenze | 01 | #9, #18–25, #30 e #36: catalogo, sorgenti e riferimenti parziali | Risolvere i 44 ID senza specifica e documentare fonte, formula, dipendenze e prova per slot |
| RM-PR-19 | Parziale | Statistica descrittiva, dispersione e correlazioni | 18 | #12/#18–25: statistica descrittiva e calcoli | Riferimenti indipendenti, HARD individuali e prove su dati reali applicabili |
| RM-PR-20 | Parziale | Distribuzioni probabilistiche e combinatoria | 18 | #9/#36: modelli delle distribuzioni e oracoli mirati | Completare casi limite e invarianti, massa nelle code e integrazione |
| RM-PR-21 | Parziale | Inferenza bayesiana e modelli gerarchici | 18, 20 | #12/#18–25: shrinkage e modelli; pilot #36 | Verificare famiglie bayesiane applicabili e calibrazione su campione indipendente |
| RM-PR-22 | Parziale | Regressioni, rating e analisi temporale | 18, 19 | #9/#12/#36: rating e benchmark temporale | Completare stabilità, oracoli e verifica temporale delle feature e dei modelli |
| RM-PR-23 | Parziale | Simulazioni, ottimizzazione e laboratorio scientifico | 18, 20, 21, 22 | #18–25 e #36: moduli scientifici e pilot | Chiudere convergenza, riproducibilità, Monte Carlo e prove reali |
| RM-PR-24 | Parziale | Indicatori offensivi, difensivi e di efficienza | 18, 19, 22 | #9/#12: indicatori base | Completare oracoli e integrazione degli indicatori offensivi e difensivi |
| RM-PR-25 | Parziale | Indicatori di forma, stabilita, trend e forza | 18, 22 | #12: indicatori e profili incrementali | Verificare finestre PIT, stabilità e applicabilità per campionato |
| RM-PR-26 | Parziale | Indicatori gol, corner, cartellini, timing e xG | 18, 20, 22 | #9/#12 e inventario #36: indicatori presenti a catalogo | Validare semantica dei feed, finestre, copertura e output su dati autentici |
| RM-PR-27 | Parziale | Completamento, test e integrazione dei 97 indicatori | 24, 25, 26 | #36: 97/97 a codice; 30 con riferimento indipendente e 18 su dati reali nella matrice | Collegare al motore e chiudere evidenze individuali, distinguendo 67 PRE-MATCH e 30 LIVE differiti |
| RM-PR-28 | Parziale | Motori probabilistici 1X2, doppia chance, DNB e handicap | 20, 22, 27 | #9 e #36: 1X2 e proiezioni/benchmark parziali | Completare doppia chance, DNB, handicap e coerenza con scoreline |
| RM-PR-29 | Parziale | Motori Over/Under, BTTS e gol squadra | 20, 27 | #9/#36: Over/Under e BTTS presenti nei pilot | Completare gol squadra e coerenza con la distribuzione congiunta |
| RM-PR-30 | Parziale | Motori risultati esatti HT, FT e altri risultati | 20, 28, 29 | #9/#36: distribuzioni score e proiezioni FT | Completare HT, esiti Altro, code e compatibilità HT/FT |
| RM-PR-31 | Da avviare | Motori timing, primo gol e distribuzione temporale | 20, 21, 26 | Nessun candidato end-to-end del motore nelle evidenze esaminate | Implementare e verificare motore timing e primo gol con feed idonei |
| RM-PR-32 | Da avviare | Motori corner, cartellini e statistiche avanzate | 20, 26 | Indicatori non equivalgono a motori corner/cartellini | Implementare e certificare motori per i campionati e feed applicabili |
| RM-PR-33 | Parziale | Motori analisi quote, probabilita e coerenza tra mercati | 28, 29, 30, 31, 32 | #9/#36: scoring e proiezioni di coerenza nel gate offline | Completare vincoli congiunti per mercati e verifica prezzi/baseline |
| RM-PR-34 | Parziale | Profili dinamici di tutte le squadre | 13, 16, 17, 25 | #12: profili squadra incrementali | Verificare copertura, alias, sparse data e freeze PIT |
| RM-PR-35 | Parziale | Profili statistici di tutti i campionati | 14, 16, 17 | #12: profili campionato incrementali | Validare copertura, stagioni, segregazione e dati insufficienti |
| RM-PR-36 | Parziale | Feature engineering e controllo data leakage | 16, 17, 27, 34, 35 | #12/#17/#36: motore PIT, cutoff esplicito e perturbazione sui risultati | Attestare il timestamp reale delle feature e ripetere sull’insieme dei campionati |
| RM-PR-37 | Parziale | Training modelli globali e specifici per campionato | 36 | #27/#29 e #38: training walk-forward e runner CPU | Congelare artefatti/modelli riproducibili; chiudere TC e matrice campionato/mercato |
| RM-PR-38 | Parziale | Ensemble, selezione modelli e quantificazione dell'incertezza | 33, 37 | #36: ensemble valutato e gate Champion/Challenger implementato offline | Integrare artefatti congelati, campione confermativo indipendente, incertezza e coerenza tra mercati; nessuna promozione |
| RM-PR-39 | Parziale | Backtesting cronologico walk-forward | 36, 38 | #17/#27/#36: walk-forward e replay, confronto su campione abbinato | Rivalidare con timestamp autentici, holdout intatto e mercati/campionati rimanenti |
| RM-PR-40 | Parziale | Calibrazione probabilistica | 39 | #27/#36: calibratori e misure pilota | Congelare split di calibrazione, verificare reliability e test OOS senza selezione retroattiva |
| RM-PR-41 | Parziale | Confronto con probabilita bookmaker ed Exchange | 39, 40 | #12/#17: benchmark e scoring storico | Allineare quote bookmaker/exchange per partita, mercato e timestamp e convalidare costi/margini applicabili |
| RM-PR-42 | Parziale | Confronto scientifico diretto con Futodds | 39, 40, 41 | #27/#36: strumenti di confronto e campioni parziali | Confronto facoltativo a pari cutoff; altrimenti OPTIONAL_NOT_RUN, senza bloccare RM-PR-43 |
| RM-PR-43 | Da avviare | Validazione finale per campionato, mercato e modello | 41 | Nessun esito finale; i pilot non sono il gate finale | Eseguire prova confermativa indipendente, con soglie preregistrate e gate per campionato/mercato/modello |
| RM-PR-44 | Parziale | Generatore universale di previsioni PRE-MATCH | 33, 38 | #9/#14: generatore di base e stadio orchestrato | Collegare i nuovi motori, calibratori e feature con prova E2E e fallback espliciti |
| RM-PR-45 | Da avviare | Backend, database applicativo e API interne | 44 | Nessun backend applicativo V6 qualificato; DW e CLI non bastano | Implementare backend e API interne, includere il contratto MCP read-only richiesto nella #35 |
| RM-PR-46 | Da avviare | Frontend, dashboard, partite, squadre e campionati | 45 | Nessun frontend V6 attestato | Implementare dashboard, schede partita/squadra/campionato e collaudo |
| RM-PR-47 | Da avviare | Consultazione probabilita, indicatori, risultati e performance | 46 | Report offline, nessuna consultazione V6 integrata attestata | Integrare consultazione, provenienza, risultati e metriche di performance |
| RM-PR-48 | Da avviare | Recupero retroattivo e riconciliazione dei giorni mancanti | 11, 15 | #11: gap registry, nessun recupero retroattivo end-to-end attestato | Raccogliere gli originali mancanti autorizzati, riconciliare e verificare idempotenza |
| RM-PR-49 | Parziale | Aggiornamento automatico, monitoraggio e aggiornamento modelli | 44, 45, 48 | #14/#28/#29 già integrati: coda, supervisore e hook training | Collegare aggiornamento dati e modelli all’applicazione, qualificare monitoraggio, H24 e riavvio |
| RM-PR-50 | Da avviare | Collaudo integrale, sicurezza, ripristino e release PRE-MATCH 1.0 | 05, 07, 43, 47, 49 | Suite parziali disponibili; rilascio PRE-MATCH 1.0 non avviato | Superare integrazione end-to-end, ripristino, sicurezza, dati e revisione indipendente prima del rilascio |

## Indipendenza degli agenti (nessuna VPS personale obbligatoria)

| Superficie | Ruolo permanente |
|---|---|
| **GitHub** (`zarbopiero963-droid/futodds-`) | Centro operativo: codice, formule, PR, test, specifiche, handover, issue. |
| **Google Drive** (ID in [drive-map.json](drive-map.json)) | Dati, originali immutabili, prodotti MASTER, modelli, checkpoint, audit, manifest. |
| **Ambiente di calcolo** | Ambiente Linux autorizzato, in cloud o su VPS. Nessuna VPS personale obbligatoria. |

Qualsiasi agente autorizzato (Grok, Codex, Claude Code, Cursor o successore) può riprendere il lavoro da GitHub + Drive, senza accesso a una VPS personale. Vedi [AGENT_HANDOVER.md](AGENT_HANDOVER.md) e [REPRODUCIBILITY.md](REPRODUCIBILITY.md).


## Automazione operativa permanente (orchestratore centrale, t432u)

La ROADMAP V6 include l'automazione operativa completa delle pipeline
PRE-MATCH. Il software versionato su GitHub esegue il lavoro quotidiano;
gli agenti sviluppano e migliorano il software, non riscrivono gli script
a ogni esecuzione.

- Entrypoint: `python -m futodds.orchestrator` (target Makefile `orch-*`,
  vedi [MAKEFILE_PATCH.md](MAKEFILE_PATCH.md) e `Makefile.orchestrator.inc`).
- Architettura e comandi: [AUTOMATION_ARCHITECTURE.md](AUTOMATION_ARCHITECTURE.md).
- Inventario e consolidamento (nessuna duplicazione): [AUTOMATION_INVENTORY.md](AUTOMATION_INVENTORY.md).
- Stage ufficiali: `sync-drive`, `ingest-csv`, `ingest-parquet`,
  `reconcile`, `build-dw`, `build-profiles`, `compute-science`,
  `train-eval`, `predict-prematch`, `publish-drive`, `verify`, più
  `run-all --from-stage --only --dry-run --resume`.
- Ogni elaborazione è idempotente, incrementale, riproducibile e
  riprendibile dopo un'interruzione (checkpoint atomici, lock con
  rilevamento stale, fingerprint SHA-256, restore bit-esatto da Drive).
- Destinazione Parquet: area isolata. Il MASTER Parquet di Codex non è
  scritto. I motori LIVE restano vietati.
- Lo scheduler quotidiano e i GitHub Actions operativi restano
  `RM-PR-49` / `RM-PR-05` (workflow ancora in `docs/ci-workflows/` finché
  manca lo scope `workflow` del token). Questa automazione non dichiara
  `RM-PR-49` completato.

## Autorizzazione operativa permanente e limiti invalidabili (t428u)

Tabella permanente. Vale per ogni agente autorizzato, indipendentemente dalla macchina.

| Ambito | Autorizzazione permanente | Limiti invalidabili |
|---|---|---|
| Formalizzazione roadmap e PR documentali | Autonoma | Non aprire 50 PR GitHub vuote; non effettuare push diretto su `main`. |
| Apertura di PR GitHub successive | Autonoma, quando esistono artefatti concreti e le dipendenze sono rispettate | Evidenze, test e criteri di accettazione obbligatori. |
| Merge di una PR GitHub **dopo che tutti i gate sono PASS** | Autonoma con squash/merge normale (t428u) | Vietato il bypass amministrativo. Gate: test verdi, zero segreti, DAG valido, tracciabilità 511 coerente, zero conflitti con `main`, rispetto dei lock Codex. |
| Release `PRE-MATCH 1.0` (RM-PR-50) | **Non autonoma** | Approvazione esplicita dell'owner. |
| Ambiente di calcolo | Cloud Linux o VPS Linux autorizzata | Nessun acquisto di VPS o GPU senza autorizzazione. Nessuna VPS personale obbligatoria. |
| API Futodds | Uso solo con ledger persistente e motivazione tecnica precisa | Chiave solo in cassaforte / `FUTODDS_API_KEY`. Mai in GitHub, Drive pubblico, log o report. Conservare il budget residuo (66/100 al 30/11/2026 CET). |
| Acquisti, denaro reale, deploy pubblico, GPU a pagamento | Vietati | Solo con autorizzazione esplicita e budget dell'owner. |
| Motori LIVE | Vietati in questa roadmap | I Parquet LIVE sono solo patrimonio storico per statistiche PRE-MATCH. Una roadmap LIVE sarà definita soltanto dopo `PRE-MATCH 1.0`. |
| MASTER Parquet di Codex | Sola lettura e piano di riconciliazione | Mai scrivere `MASTER_LOCK.json` o i checkpoint Parquet MASTER. |
| 44 slot UNRESOLVED | Restano UNRESOLVED | Vietato inventare nomi o formule e attribuirli a Futodds. |
| Certificazione scientifica | Promozione solo con evidenze | `IMPLEMENTED` ≠ `TRAINED` ≠ `CALIBRATED` ≠ `SCIENTIFICALLY_VALIDATED`. I 54 test della GitHub PR #9 non certificano i 53 componenti. |
| Progetti terzi | Completamente isolati | BETWATCH, TXODDS, MatchPilot, Pickfair non si modificano e non si mescolano. |

## Divisione Codex / Grok

| Agente | Responsabilità |
|---|---|
| **Codex** | MASTER Parquet: 437 file originali, normalizzazione lossless, indici, checkpoint, certificazione (`RM-PR-07`). |
| **Grok** | CSV, API, infrastruttura, dizionario, warehouse PRE-MATCH, catalogo 511, matematica, indicatori, motori PRE-MATCH, validazione, piattaforma, produzione documentale. |

Le due pipeline hanno checkpoint, manifest, lock e destinazioni indipendenti.

## Riconciliazione Roadmap V5 (issue #2) → V6

La V5 organizzava il PRE-MATCH in `P01`–`P18` e rinviava `L01`–`L06` al dopo Gate P. La V6 **non perde** quei requisiti: li distribuisce su 50 PR esclusivamente PRE-MATCH e rende esplicito che `L01`–`L06` restano fuori perimetro applicativo.

| V5 | Destinazione V6 | Requisito conservato |
|---|---|---|
| Gate A (audit fonti prima degli acquisti) | RM-PR-08, 09, 10 e [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) | Nessun acquisto per riempire il catalogo; Free API solo smoke. |
| P01 Bootstrap, CI, sicurezza | RM-PR-01, 02, 05 | Segreti fuori repo; CI FAST/HARD/FULL. |
| P02 Audit Parquet / sufficienza fonti | RM-PR-07, 10 | 437 file, lossless, anomalie documentate; Grok non scrive il MASTER. |
| P03 Matrice, CSV/API/Big Data, decisione acquisti | RM-PR-08, 09, 18 | Dizionario 4 fonti; 511 record; discrepanza Premium documentata. |
| P04 Ingestione fonti PRE-MATCH | RM-PR-06, 11, 12–17 | CSV 25/25 già certificati; warehouse PIT. |
| P05 Distribuzioni, Poisson, strength, score, timing | RM-PR-19, 20, 22 | Formula + test; non equivale a validazione. |
| P06 Elo, forma, H2H, Bayes PRE-MATCH | RM-PR-21, 22, 25 | Niente lookahead. |
| P07 Hazard/survival ex ante e feature storiche | RM-PR-31, 36 | Parquet solo come storia precedente al kickoff. |
| P08 Calendario, giocatori, arbitri (107–150) | RM-PR-18 | Inclusi 44 UNRESOLVED da non inventare. |
| P09 ML e orchestratore GPU RunPod/Vast.ai | RM-PR-37 + policy in AGENTS.md | CPU-first; GPU solo con budget owner; nessun provisioning in questa formalizzazione. |
| P10 Monte Carlo, copule | RM-PR-23 | Seed e laboratorio. |
| P11 Mercati e probabilità condizionali ex ante | RM-PR-28–33 | Motori PRE-MATCH. |
| P12 Quote e mercati PRE-MATCH | RM-PR-33, 41 | No microstruttura inventata; quote CSV non assumono LAY/opening. |
| P13 Rischio e portafoglio solo simulati | RM-PR-23 | Nessuna esecuzione reale. |
| P14 Ensemble, selezione, calibrazione | RM-PR-38, 40 | Pesi OOS; set di calibrazione ≠ test finale. |
| P15 Incertezza, metriche, backtest | RM-PR-39–43 | Walk-forward, Brier/LogLoss/RPS, leakage test. |
| P16 Coerenza centrale e output | RM-PR-33, 44 | Probabilità coerenti, cutoff, versioni. |
| P17 Scheduler, profili automatici, MCP autenticato | RM-PR-34, 35, 45, 49 | Calcoli in Python, non nell'LLM. |
| P18 Collaudo, benchmark Futodds, Gate owner PRE-MATCH | RM-PR-42, 43, 50 | Nessuna superiorità non dimostrata. |
| L01–L06 motori LIVE | **Fuori V6** | Tracciati come `LIVE_DEFERRED_HISTORICAL_ONLY` dove applicabile. |
| Estensioni #3, #4, #5, #6 (97+30+57+warehouse lossless) | Milestone 2–8 e 511-traceability | 511 record di tracciabilità, non 511 formule indipendenti. |
| Piano storico 10 PR e Roadmap v4 da 36 PR | Riferimento storico in issue #2 | La numerazione V6 prevale; i dettagli tecnici restano validi salvo conflitto. |

## CI FAST / HARD / FULL (RM-PR-05)

Vedi [TESTING.md](TESTING.md) e i template in [ci-workflows/](ci-workflows/).

- **FAST**: ogni PR e ogni push; `make test-fast` (test non marcati `hard`/`real_data`/`full`).
- **HARD**: `main` / nightly; Hypothesis, stress numerici, proprietà.
- **FULL**: release o `workflow_dispatch`; include `real_data` solo con dataset autorizzati.

I template YAML **non** sono in `.github/workflows/` perché il token di push attuale ha scope `gist`, `read:org`, `repo` e manca lo scope `workflow`. Lo step esatto per abilitarli è in `docs/ci-workflows/README.md` e non richiede una VPS.

## Le 10 milestone e le 50 roadmap PR

I 15 campi obbligatori di ciascuna PR sono in [PR_MATRIX.json](PR_MATRIX.json). Qui il quadro umano e lo stato effettivo verificato al 30/11/2026 (Europe/Rome, CET, UTC+1).

### Milestone 1 — Infrastruttura (RM-PR-01–05)

| ID piano | Titolo | Owner | GitHub PR | Dipendenze | Stato effettivo |
|---|---|---|---|---|---|
| `RM-PR-01` | Struttura repository Python e architettura generale | Grok | #9 | — | `PARTIALLY_COMPLETED` |
| `RM-PR-02` | Ambiente, dipendenze, configurazioni e sicurezza | Grok | #9 | RM-PR-01 | `PARTIALLY_COMPLETED` |
| `RM-PR-03` | Integrazione Google Drive e gestione archivi | Grok | #9 | RM-PR-01, RM-PR-02 | `PARTIALLY_COMPLETED` |
| `RM-PR-04` | Checkpoint, lock, manifest e ripristino | Grok | #9 | RM-PR-01, RM-PR-02 | `PARTIALLY_COMPLETED` |
| `RM-PR-05` | Test automatici, GitHub Actions e controllo qualita | Grok | #9 | RM-PR-01, RM-PR-02 | `PARTIALLY_COMPLETED` |

#### `RM-PR-01` — Struttura repository Python e architettura generale

- **Obiettivo:** Definire e consolidare il package Python, i moduli (ingest, warehouse, reconcile, api_client, science, engines) e i contratti architetturali PRE-MATCH.
- **Descrizione tecnica:** Il package futodds sotto src/futodds e stato introdotto dalla GitHub PR #9 (SHA merged 7e2a8357). Questa roadmap PR formalizza l'architettura come contratto stabile: confini dei moduli, assenza di motori LIVE, separazione implementazione/addestramento/validazione, e indipendenza degli agenti da una VPS personale (GitHub + Drive sono sufficienti per riprendere il lavoro).
- **Criteri di accettazione:** Il package e installabile da requirements.lock; l'architettura PRE-MATCH e documentata; nessun codice LIVE engine; agenti possono riprendere da GitHub+Drive senza VPS personale.
- **Test obbligatori:** tests/unit e tests/test_integration_foundation.py; test di import del package; test roadmap V6 di coerenza documentale.

#### `RM-PR-02` — Ambiente, dipendenze, configurazioni e sicurezza

- **Obiettivo:** Ambiente riproducibile, dipendenze bloccate, configurazione e igiene dei segreti.
- **Descrizione tecnica:** PR #9 ha introdotto pyproject.toml, requirements.lock, .env.example e il vincolo FUTODDS_API_KEY solo da ambiente. Restano: ambiente isolato dedicato FUTODDS documentato per ogni agente, politica secret manager, e docs/REPRODUCIBILITY.md. Nessun acquisto di VPS/GPU.
- **Criteri di accettazione:** Dipendenze riproducibili; nessun segreto nel repo; setup eseguibile su qualsiasi ambiente autorizzato (Linux Box, VPS opzionale, altro agente) senza VPS personale obbligatoria.
- **Test obbligatori:** test che il client rifiuti l'assenza di chiave; test che .env e ledger locali siano gitignore; tests/security.

#### `RM-PR-03` — Integrazione Google Drive e gestione archivi

- **Obiettivo:** Usare Drive come deposito dati/modelli/checkpoint/audit, con ID persistenti e originali immutabili.
- **Descrizione tecnica:** docs/drive-map.json e stato aggiornato a 68 cartelle verificati, inclusa CSV_MASTER (PL-5). Serve un client Drive autorizzato, nessuna dipendenza da percorsi locali di una VPS personale, e rispetto degli originali ZIP/Parquet. Codex scrive solo nei propri checkpoint Parquet MASTER.
- **Criteri di accettazione:** Ogni artefatto dati ha un ID Drive persistente; originali immutabili; CSV_MASTER e Parquet MASTER hanno destinazioni e lock distinti; un agente senza VPS personale puo localizzare e riprendere gli archivi da Drive.
- **Test obbligatori:** test di parsing della mappa Drive; test che gli script Grok non invocano writer MASTER Parquet; tests/data_quality su manifest ID.

#### `RM-PR-04` — Checkpoint, lock, manifest e ripristino

- **Obiettivo:** Contratti di checkpoint, lock, manifest e recovery indipendenti per le pipeline Grok, senza interferire con Codex.
- **Descrizione tecnica:** CSV_MASTER ha gia lock e checkpoint COMPLETED_DRIVE_VERIFIED (25/25). Il codice di provenance in PR #9 separa i writer MASTER. Va generalizzato il protocollo di ripristino da ambiente vuoto (solo GitHub+Drive) e vietata qualsiasi scrittura su MASTER_LOCK.json / checkpoint Parquet di Codex.

- **Aggiornamento t432u / GitHub PR #14:** l'orchestratore centrale (`src/futodds/orchestrator/`) generalizza il protocollo di checkpoint, lock, manifest SHA-256 e ripristino da ambiente vuoto (solo GitHub+Drive). Il ledger e il lock dell'orchestratore hanno nomi propri (`state/checkpoint.json`, `state/orchestrator.lock`) e rifiutano i percorsi riservati a Codex. Un crash/ripresa non tocca i lock Codex. Stato effettivo: l'avanzamento è materiale, ma `RM-PR-04` resta `PARTIALLY_COMPLETED` finché il ripristino da ambiente vuoto non è dimostrato su un checkout pulito con artefatti Drive reali e finché il subentro Parquet MASTER non è autorizzato dall'owner.
- **Criteri di accettazione:** Pipeline CSV e scientifiche usano destinazioni proprie; un crash/ripresa non tocca i lock Codex; il ripristino e possibile da GitHub+Drive senza stato residuo su una VPS personale.
- **Test obbligatori:** tests/reconcile/test_reconcile.py (refuse master write / lock awareness); tests/reproducibility sul recovery documentale.

#### `RM-PR-05` — Test automatici, GitHub Actions e controllo qualita

- **Obiettivo:** Introdurre la tassonomia di test a 16 cartelle, i marker FAST/HARD/REAL_DATA/FULL, Hypothesis e il piano CI, installando i workflow quando lo scope GitHub workflow sara disponibile.
- **Descrizione tecnica:** PR #9 ha 54 test di fondazione, tutti di livello FAST su dati sintetici. Questa formalizzazione scaffolda la tassonomia tests/{unit,math,properties,numerical,golden,integration,real_data,regression,data_quality,leakage,probability,calibration,backtesting,reproducibility,security,performance}, Makefile e marker pytest. I template GitHub Actions restano in docs/ci-workflows/ finche il token di push non ha scope workflow (oggi: gist, read:org, repo). CI FAST su ogni PR; HARD su main/nightly; FULL su release o dispatch manuale.
- **Criteri di accettazione:** I marker e i comandi standard sono documentati e funzionanti; i 54 test FAST restano verdi; i workflow sono pronti e non vengono committati in .github/workflows senza scope; nessuna pretesa che i 54 test certifichino scientificamente i 53 componenti.
- **Test obbligatori:** pytest -m 'not hard and not real_data and not full' deve eseguire i test FAST esistenti; tests/test_roadmap_v6.py; tests/security sulla assenza di segreti.

### Milestone 2 — Audit e acquisizione (RM-PR-06–11)

| ID piano | Titolo | Owner | GitHub PR | Dipendenze | Stato effettivo |
|---|---|---|---|---|---|
| `RM-PR-06` | Audit LOSSLESS dei 25 ZIP CSV | Grok | #9 | RM-PR-01, RM-PR-04 | `COMPLETED` |
| `RM-PR-07` | Completamento e verifica MASTER dei 437 Parquet | Codex | — | RM-PR-01, RM-PR-04 | `CODEX_OWNED_IN_PROGRESS` |
| `RM-PR-08` | Collaudo API Premium con 100 richieste | Grok | #9 | RM-PR-01, RM-PR-02 | `PARTIALLY_COMPLETED` |
| `RM-PR-09` | Dizionario universale CSV, Parquet, Token e API | Grok | #9 | RM-PR-06, RM-PR-08 | `PARTIALLY_COMPLETED` |
| `RM-PR-10` | Analisi completezza, anomalie e qualita dei dati | Grok | #9 | RM-PR-06, RM-PR-09 | `PARTIALLY_COMPLETED` |
| `RM-PR-11` | Motore incrementale per recuperare lo storico mancante | Grok | — | RM-PR-08, RM-PR-09, RM-PR-10 | `NOT_STARTED` |

#### `RM-PR-06` — Audit LOSSLESS dei 25 ZIP CSV

- **Obiettivo:** Certificare in modo lossless i 25 ZIP mensili CSV PRE-MATCH, con prodotti, manifest e audit indipendenti dal MASTER Parquet.
- **Descrizione tecnica:** Audit completato il 30/11/2026 alle 12:35:55 Europe/Rome (CET, UTC+1): 25/25 MASTER_PASS, COMPLETED_DRIVE_VERIFIED. 742 CSV giornalieri, 272.119 righe, 545 colonne originali, intervallo 2024-11-11..2026-11-30, 0 anomalie di parsing, 0 drift di schema, round-trip SHA-256 per riga 100% PASS. Pipeline e lock indipendenti da Codex. Anomalie sorgente conservate lossless (gap e collisioni) per RM-PR-10/11/15.
- **Criteri di accettazione:** 25/25 ZIP certificati MASTER_PASS con verifica remota; originali immutabili; nessuna scrittura sui lock Parquet; 272.119 righe e 545 campi conservati senza perdita.
- **Test obbligatori:** test unitari di audit gia in tests/ingest/test_csv_and_parquet.py; evidenze reali su Drive (non rieseguire l'intero audit senza necessita).

#### `RM-PR-07` — Completamento e verifica MASTER dei 437 Parquet

- **Obiettivo:** Completare la normalizzazione lossless e la certificazione MASTER dei 437 Parquet originali, di responsabilita esclusiva di Codex.
- **Descrizione tecnica:** Grok NON scrive nei checkpoint o lock MASTER Parquet. Stato verificato alla ricognizione: 11/437 dichiarati MASTER PASS (2,52%), da riconciliare; anomalie documentate in sola lettura (16/09/2025 per riferimento, ingest_state.json incoerente, indici duplicati, prodotti legacy). L'assenza di duplicazione fisica non e automaticamente un fallimento MASTER. I Parquet LIVE sono patrimonio storico per statistiche PRE-MATCH, non autorizzano motori LIVE.
- **Criteri di accettazione:** Quando Codex rilascia il lock: ogni file dichiarato MASTER ha evidenze di lettura integrale, round-trip e verifica remota. Grok puo solo leggere e pianificare la riconciliazione.
- **Test obbligatori:** Test di isolamento (Grok rifiuta write MASTER); verifica integrale a carico di Codex; nessun test che richieda di mutare il MASTER.

#### `RM-PR-08` — Collaudo API Premium con 100 richieste

- **Obiettivo:** Collaudare gli endpoint autenticati entro il budget Free 100 req/giorno, documentando la discrepanza Premium e senza acquisti.
- **Descrizione tecnica:** Collaudo Free completato il 30/11/2026 (12:36-12:39 CET): 34/100 richieste, 66 residue. Censiti 44 endpoint su https://csv.futodds.com/functions/v1. Verdetti: storico risultati VERIFIED (anche 2022-01-02); CSV via API Key NOT_SUPPORTED (401 Missing token); snapshot PREMIUM_GATED (403); equivalenza API/CSV/Parquet PARTIAL; Betfair pre-live corrente VERIFIED, storico 404; Pinnacle/Bet365 PARTIAL. La dichiarazione che Premium R$ 250 sostituisca sito+Token+Parquet e in contrasto con le condizioni pubbliche e con i test Free. Nessuna ulteriore richiesta in questa formalizzazione di roadmap.
- **Criteri di accettazione:** Contatore persistente; nessuna chiave nel repo; ogni richiesta reale e motivata e registrata; Premium non viene dichiarato testato; le 66 residue non sono consumate senza motivazione tecnica.
- **Test obbligatori:** tests/api_client/test_budget_and_client.py (mock, zero chiamate reali nei test).

#### `RM-PR-09` — Dizionario universale CSV, Parquet, Token e API

- **Obiettivo:** Censire tutte le 545 colonne CSV, tutte le colonne Parquet osservate e tutti i percorsi JSON API/Token, senza equivalenze non dimostrate.
- **Descrizione tecnica:** Lo schema del dizionario e in docs/UNIVERSAL_FIELD_DICTIONARY_SCHEMA.md (PR #9). Il censimento integrale delle quattro fonti e lavoro operativo parallelo (PL-9) e non risulta ancora completato in questo repository. Vietato dichiarare join o equivalenze non dimostrate. Utilizzabilita PRE-MATCH vs LIVE documentata per campo.
- **Criteri di accettazione:** Ogni campo delle quattro fonti e registrato oppure esplicitamente non ancora osservato; nessuna equivalenza non dimostrata; distinzione PRE-MATCH/LIVE.
- **Test obbligatori:** tests/warehouse/test_schemas.py (rifiuto equivalenze assunte); tests/data_quality sul dizionario quando disponibile.

#### `RM-PR-10` — Analisi completezza, anomalie e qualita dei dati

- **Obiettivo:** Trasformare le anomalie gia censite e ogni ulteriore gap in un registro di qualita formale, senza cancellare originali.
- **Descrizione tecnica:** Dal CSV MASTER: mancano 2024-11-01..10 (prima dell'inizio effettivo 2024-11-11, da distinguere da un buco interno); buco 2026-10-11..2026-10-18; 706 collisioni (date, time, home, away); 335 collisioni id_betfair; squadre TBC; season anomale. Anomalie Parquet solo documentate, non corrette mentre Codex scrive.
- **Criteri di accettazione:** Originali immutati; ogni anomalia e classificata e tracciata; i gap sono distinti tra pre-inizio archivio e buchi interni; nessuna riclassificazione MASTER Parquet senza lock esclusivo e verifica dei prodotti referenziati.
- **Test obbligatori:** tests/data_quality; nessun test che elimini righe originali.

#### `RM-PR-11` — Motore incrementale per recuperare lo storico mancante

- **Obiettivo:** Predisporre il motore e il registro dei gap (risultati storici vs feature PRE-MATCH originali) senza consumare API se non con motivazione precisa.
- **Descrizione tecnica:** Gap noti: 1-10 nov 2024 (pre-inizio vs eventuale recupero); 11-18 ott 2026; Parquet successivi al 26/11/2026; altri gap rilevati. Il fornitore ha dichiarato recuperabilita retroattiva anche dopo mesi: va verificata tecnicamente solo quando il budget API e la motivazione lo consentono. Distinguere recupero esiti da recupero feature pre-kickoff non ricostruibili.
- **Criteri di accettazione:** Il registro esiste; risultati vs feature PRE-MATCH sono distinti; nessuna richiesta API senza motivazione e senza aggiornamento del ledger; originali immutati.
- **Test obbligatori:** tests/integration e tests/data_quality su idempotenza e non doppio conteggio; test mock API; zero chiamate reali di default.

### Milestone 3 — Data Warehouse (RM-PR-12–17)

| ID piano | Titolo | Owner | GitHub PR | Dipendenze | Stato effettivo |
|---|---|---|---|---|---|
| `RM-PR-12` | Registro universale delle partite e identificativi | Grok | #9 | RM-PR-06, RM-PR-09, RM-PR-10 | `PARTIALLY_COMPLETED` |
| `RM-PR-13` | Registro squadre, alias e riconciliazione | Grok | #13 | RM-PR-12 | `COMPLETED` |
| `RM-PR-14` | Registro campionati, nazioni e stagioni | Grok | #9 | RM-PR-12 | `PARTIALLY_COMPLETED` |
| `RM-PR-15` | Riconciliazione CSV, Parquet e API | Grok | — | RM-PR-12, RM-PR-13, RM-PR-14 | `NOT_STARTED` |
| `RM-PR-16` | Database storico di statistiche, quote e mercati | Grok | — | RM-PR-12, RM-PR-13, RM-PR-14, RM-PR-15 | `NOT_STARTED` |
| `RM-PR-17` | Motore universale di interrogazione e finestre temporali | Grok | #13 | RM-PR-16 | `COMPLETED` |

#### `RM-PR-12` — Registro universale delle partite e identificativi

- **Obiettivo:** Costruire MATCH_REGISTRY distinguendo righe CSV da partite univoche e tracciando tutti gli identificativi.
- **Descrizione tecnica:** I contratti di schema sono in src/futodds/warehouse/schemas.py (PR #9). L'elaborazione integrale delle 272.119 righe e la risoluzione delle collisioni sono ancora da eseguire (blocco operativo parallelo PL-10).
- **Criteri di accettazione:** Ogni riga CSV e tracciata; le partite univoche sono proposte con associazioni certe/probabili/irrisolte; nessuna eliminazione arbitraria.
- **Test obbligatori:** tests/warehouse; tests/data_quality su unicita e collisioni.

#### `RM-PR-13` — Registro squadre, alias e riconciliazione

- **Obiettivo:** Censire e riconciliare le 21.492 etichette squadra, inclusi alias e TBC, senza identita presunte.
- **Descrizione tecnica:** Motore non distruttivo in `src/futodds/warehouse/aliases.py` (GitHub PR #13). Census reale 21.492 etichette; 70 gruppi typographic CERTAIN collegati e non fusi; TBC e placeholder isolati UNRESOLVED; leghe chiave `(country, competition)` (1.903), omonimi non collassati; `Macedonia` / `North Macedonia` solo CANDIDATE. Nessuna identità di club presunta. La riconciliazione inter-fonte resta RM-PR-15.
- **Criteri di accettazione:** Nessuna identita squadra assunta; TBC restano irrisolti finche non identificati; copertura dichiarata sul totale etichette.
- **Test obbligatori:** tests/reconcile/test_reconcile.py; test su TBC e omonimie.

#### `RM-PR-14` — Registro campionati, nazioni e stagioni

- **Obiettivo:** Costruire LEAGUE_REGISTRY, COUNTRY_REGISTRY e SEASON_REGISTRY sui 1.591 campionati e 185 nazioni censiti, trattando le season anomale.
- **Descrizione tecnica:** I contratti schema esistono (PR #9). Il popolamento e la verifica delle identita restano aperti. Le season che indicano fasi di competizione non vanno forzatamente normalizzate in anni civili se cio distrugge informazione.
- **Criteri di accettazione:** 1.591 campionati e nazioni sono censiti con identita verificate o irrisolte esplicite; nessuna perdita dei valori season originali.
- **Test obbligatori:** tests/warehouse; tests/data_quality su copertura campionati.

#### `RM-PR-15` — Riconciliazione CSV, Parquet e API

- **Obiettivo:** Riconciliare le fonti su identita di partita/squadra/campionato con associazioni certe, probabili e irrisolte, senza attendere il lock Parquet per preparare il piano e senza correggere il MASTER Codex mentre e in scrittura.
- **Descrizione tecnica:** Usa dizionario e registry. Join solo su chiavi dimostrate. Parquet entra progressivamente appena i prodotti sono leggibili, mai scrivendo i checkpoint Codex.
- **Criteri di accettazione:** Nessuna equivalenza non dimostrata; originali immutati; piano Parquet eseguibile solo con lock esclusivo quando si corregge.
- **Test obbligatori:** tests/reconcile; golden su casi noti; divieto di join inventati.

#### `RM-PR-16` — Database storico di statistiche, quote e mercati

- **Obiettivo:** Materializzare ODDS_REGISTRY, PROBABILITY_REGISTRY, STATISTICS_REGISTRY, MARKET_REGISTRY e INDICATOR_REGISTRY sul perimetro CSV certificato, con lineage.
- **Descrizione tecnica:** Elaborazione integrale delle 272.119 righe in streaming (DuckDB/PyArrow, un file alla volta). Le probabilita Futodds storiche sono conservate come campi sorgente, non come verita scientificamente verificata finche non si dimostra che non sono state ricalcolate dopo il kickoff.
- **Criteri di accettazione:** Tutti i mercati, probabilita, indicatori e quote CSV sono materializzati senza perdita; quote e probabilita restano tracciate per fonte e timestamp.
- **Test obbligatori:** tests/data_quality su conteggi vs 272.119; tests/reproducibility su checksum partizioni.

#### `RM-PR-17` — Motore universale di interrogazione e finestre temporali

- **Obiettivo:** Esporre interrogazioni point-in-time e finestre configurabili (3,5,10,15,20,30, stagione, storico) casa/trasferta/globale senza leakage.
- **Descrizione tecnica:** Motore PIT in `src/futodds/warehouse/pit_store.py` (GitHub PR #13) su DuckDB/PyArrow e sulle 25 partizioni FEATURE_STORE già materializzate. Cutoff stretto `kickoff_utc < t_m`, stesso kickoff escluso, colonne di esito isolate, `prob_*` / medie vendor con caveat temporale, `is_primary` mai su `id_betfair`. Finestre `last_n_matches`, `lookback_days`, venue casa/trasferta/globale. I Parquet LIVE, se arrivano, entrano solo come storia precedente.
- **Criteri di accettazione:** Nessuna query di training/previsione puo vedere dati post-kickoff della partita target; le finestre sono configurabili e testate.
- **Test obbligatori:** tests/leakage (perturbazione timestamp e uso di esiti futuri deve fallire); tests/integration su finestre.

### Milestone 4 — Laboratorio matematico (RM-PR-18–23)

| ID piano | Titolo | Owner | GitHub PR | Dipendenze | Stato effettivo |
|---|---|---|---|---|---|
| `RM-PR-18` | Catalogo scientifico, formule e grafo delle dipendenze | Grok | #9 | RM-PR-01 | `PARTIALLY_COMPLETED` |
| `RM-PR-19` | Statistica descrittiva, dispersione e correlazioni | Grok | #9 | RM-PR-18 | `PARTIALLY_COMPLETED` |
| `RM-PR-20` | Distribuzioni probabilistiche e combinatoria | Grok | #9 | RM-PR-18 | `PARTIALLY_COMPLETED` |
| `RM-PR-21` | Inferenza bayesiana e modelli gerarchici | Grok | #9 | RM-PR-18, RM-PR-20 | `PARTIALLY_COMPLETED` |
| `RM-PR-22` | Regressioni, rating e analisi temporale | Grok | #9 | RM-PR-18, RM-PR-19 | `PARTIALLY_COMPLETED` |
| `RM-PR-23` | Simulazioni, ottimizzazione e laboratorio scientifico | Grok | — | RM-PR-18, RM-PR-20, RM-PR-21, RM-PR-22 | `NOT_STARTED` |

#### `RM-PR-18` — Catalogo scientifico, formule e grafo delle dipendenze

- **Obiettivo:** Mantenere i 511 slot, risolvere i 44 UNRESOLVED via recupero documentato o sostituzione scientifica autorizzata, preservando ID, storico e provenienza.
- **Descrizione tecnica:** catalog_511.json e test di catalogo sono in PR #9: 53 IMPLEMENTED tecnici, 414 CATALOGUED, 44 UNRESOLVED (ID 108,110-112,114,116,128-138,145-150,176,192-193,233-250) ancora senza nome. Questa roadmap PR aggiunge SCIENTIFIC_TRACEABILITY.csv e la matrice a 9 stati. I 53 IMPLEMENTED non sono VALIDATED ne TRAINED. I componenti LIVE-only sono classificazione + uso storico, non motori LIVE. Tutti i 511 slot sono tracciati da questa PR come catalogo; l'implementazione specifica resta nelle PR dedicate. I 44 UNRESOLVED restano senza formula.
- **Criteri di accettazione:** 511 slot tracciati 1:1; risoluzione documentata dei 44 tramite ORIGINAL_RECOVERED o REPLACEMENT_APPROVED, con verifica indipendente. Stati IMPLEMENTED/TRAINED/VALIDATED separati.
- **Test obbligatori:** test_catalog_* esistenti; tests/test_roadmap_v6.py (511 righe, 44 UNRESOLVED, mapping PR).

#### `RM-PR-19` — Statistica descrittiva, dispersione e correlazioni

- **Obiettivo:** Implementare e testare i calcoli di statistica descrittiva, dispersione e correlazione del catalogo, su dati PIT.
- **Descrizione tecnica:** Parte delle fondazioni (media pesata, CV proprietario) e gia codice. Il blocco catalogato va implementato con formule dichiarate, test numerici e, solo dopo, test su dati reali.
- **Criteri di accettazione:** Ogni slot assegnato ha formula, test e stato di certificazione onesto; niente leakage; CV/ROMA restano etichettati proprietari e non attribuiti a Futodds vendor.
- **Test obbligatori:** tests/math, tests/numerical, tests/properties (Hypothesis in HARD).

#### `RM-PR-20` — Distribuzioni probabilistiche e combinatoria

- **Obiettivo:** Completare le famiglie di distribuzione dei gol e le matrici di punteggio (Poisson, Dixon-Coles, bivariate, NegBin, Gamma-Poisson, e le restanti catalogate).
- **Descrizione tecnica:** Implementati e unit-tested su sintetici: 1-5, 18-22, 68. Restano catalogati 6-10, 23-35 e altri collegati. Nessuna validazione OOS in questa PR scientifica di laboratorio.
- **Criteri di accettazione:** Identita numeriche verificate per gli implementati; slot non fattibili restano BLOCKED_DATA motivati; nessuno stato SCIENTIFICALLY_VALIDATED.
- **Test obbligatori:** test_distributions esistenti; estendere math/properties/numerical; real_data solo in marker dedicato.

#### `RM-PR-21` — Inferenza bayesiana e modelli gerarchici

- **Obiettivo:** Implementare i modelli bayesiani e gerarchici PRE-MATCH del catalogo (non le varianti LIVE).
- **Descrizione tecnica:** Slot 65-73 includono Gamma-Poisson (68 gia implementato) e Bayesian Live Updating (69, LIVE deferred). 70-73 e gerarchie restano da specificare/implementare. Vietato usare eventi della partita target.
- **Criteri di accettazione:** Slot 69 classificato LIVE_DEFERRED; gli altri slot P hanno implementazione o blocco motivato; nessuna validazione OOS implicita.
- **Test obbligatori:** tests/math e tests/probability; tests/leakage.

#### `RM-PR-22` — Regressioni, rating e analisi temporale

- **Obiettivo:** Implementare Elo, rating attacco/difesa, forma temporale e regressioni PRE-MATCH senza lookahead.
- **Descrizione tecnica:** Gia implementati e unit-tested: 11-17, 36-38, 50-54. Restano 39-49, 55-64 e parti di rating/tempo non ML pesante (ML vero e RM-PR-37).
- **Criteri di accettazione:** Nessun uso di risultati futuri; aggiornamenti sequenziali testati; stati di certificazione onesti.
- **Test obbligatori:** test_elo_*, test_rolling_form_*, test_no_leakage_rejects_negative_ages; estensioni math/leakage.

#### `RM-PR-23` — Simulazioni, ottimizzazione e laboratorio scientifico

- **Obiettivo:** Laboratorio per Monte Carlo, copule, ottimizzazione, QR/SP/SD e rischio esclusivamente simulato, piu identificazione condivisa dei 44 UNRESOLVED con RM-PR-18.
- **Descrizione tecnica:** Nessuna esecuzione reale di scommesse (ID 251-262 solo simulati). GPU/RunPod/Vast.ai restano opzionali e vietati senza budget owner (requisito V5 P09 conservato, non attivato). I 44 UNRESOLVED non ricevono formule inventate.
- **Criteri di accettazione:** Seed e checksum dei run pesanti; nessun trading reale; componenti privi di dati restano tracciati e non implementati con dati inventati.
- **Test obbligatori:** tests/math, tests/reproducibility (seed), tests/performance eventuali.

### Milestone 5 — Indicatori proprietari (RM-PR-24–27)

| ID piano | Titolo | Owner | GitHub PR | Dipendenze | Stato effettivo |
|---|---|---|---|---|---|
| `RM-PR-24` | Indicatori offensivi, difensivi e di efficienza | Grok | #9 | RM-PR-18, RM-PR-19, RM-PR-22 | `PARTIALLY_COMPLETED` |
| `RM-PR-25` | Indicatori di forma, stabilita, trend e forza | Grok | #9 | RM-PR-18, RM-PR-22 | `PARTIALLY_COMPLETED` |
| `RM-PR-26` | Indicatori gol, corner, cartellini, timing e xG | Grok | #9 | RM-PR-18, RM-PR-20, RM-PR-22 | `PARTIALLY_COMPLETED` |
| `RM-PR-27` | Completamento, test e integrazione dei 97 indicatori | Grok | — | RM-PR-24, RM-PR-25, RM-PR-26 | `NOT_STARTED` |

#### `RM-PR-24` — Indicatori offensivi, difensivi e di efficienza

- **Obiettivo:** Implementare gli indicatori di efficienza, attacco, difesa e mismatch, con I06 gia presente come implementazione tecnica non validata.
- **Descrizione tecnica:** I06 Attack Efficiency e IMPLEMENTED e UNIT_TESTED su sintetici. Gli altri indicatori del gruppo restano CATALOGUED. Nessuna soglia certificata.
- **Criteri di accettazione:** Formule proprietarie etichettate come tali; I06 non dichiarato SCIENTIFICALLY_VALIDATED; anti-leakage rispettato.
- **Test obbligatori:** test_goal_cost_and_efficiency_*; tests/math; niente real_data come prova scientifica definitiva.

#### `RM-PR-25` — Indicatori di forma, stabilita, trend e forza

- **Obiettivo:** Implementare forma, stabilita, trend, fragilita del favourite e indici di prevedibilita PRE-MATCH.
- **Descrizione tecnica:** Fondazioni proprietarie CV e ROMA-style esistono ma non sono ID di catalogo (non attribuirle a I23/I42/I57).
- **Criteri di accettazione:** ROMA/CV non spacciati per formule vendor Futodds; nessuno stato VALIDATED.
- **Test obbligatori:** test_roma_stability_*; tests/math; tests/leakage.

#### `RM-PR-26` — Indicatori gol, corner, cartellini, timing e xG

- **Obiettivo:** Implementare gli indicatori di gol, timing, corner, cartellini e xG PRE-MATCH, con I44 gia unit-tested.
- **Descrizione tecnica:** I44 Goal Distribution Entropy e IMPLEMENTED/UNIT_TESTED. I68-I97 sono LIVE e in questa roadmap si classificano e, dove lecito, si derivano solo aggregati storici PRE-MATCH, senza motori LIVE.
- **Criteri di accettazione:** I44 non VALIDATED; I68-I97 non diventano motori LIVE; xG bloccato se i dati mancano.
- **Test obbligatori:** test_shannon_entropy_*; tests/math; test che i moduli I68-I97 non attivino un engine LIVE.

#### `RM-PR-27` — Completamento, test e integrazione dei 97 indicatori

- **Obiettivo:** Chiudere il perimetro 97/97 con KEEP/MERGE/REJECT/BLOCKED_DATA o LIVE_DEFERRED, test di integrazione tecnica e nessun salto a SCIENTIFICALLY_VALIDATED.
- **Descrizione tecnica:** Inclusi I01-I37 (originali, da classificare PRE/LIVE/BOTH), I38-I67 PRE-MATCH, I68-I97 LIVE deferred. Completare anche gli indicatori residui come carico di integrazione.
- **Criteri di accettazione:** 97/97 hanno uno stato verificato; i 44 math UNRESOLVED restano fuori da questo PR; nessun indicatore dichiarato scientificamente validato qui.
- **Test obbligatori:** tests/integration, tests/math, tests/leakage; non confondere integrazione tecnica con validazione OOS (RM-PR-43).

### Milestone 6 — Motori probabilistici PRE-MATCH (RM-PR-28–33)

| ID piano | Titolo | Owner | GitHub PR | Dipendenze | Stato effettivo |
|---|---|---|---|---|---|
| `RM-PR-28` | Motori probabilistici 1X2, doppia chance, DNB e handicap | Grok | #9 | RM-PR-20, RM-PR-22, RM-PR-27 | `PARTIALLY_COMPLETED` |
| `RM-PR-29` | Motori Over/Under, BTTS e gol squadra | Grok | #9 | RM-PR-20, RM-PR-27 | `PARTIALLY_COMPLETED` |
| `RM-PR-30` | Motori risultati esatti HT, FT e altri risultati | Grok | #9 | RM-PR-20, RM-PR-28, RM-PR-29 | `PARTIALLY_COMPLETED` |
| `RM-PR-31` | Motori timing, primo gol e distribuzione temporale | Grok | — | RM-PR-20, RM-PR-21, RM-PR-26 | `NOT_STARTED` |
| `RM-PR-32` | Motori corner, cartellini e statistiche avanzate | Grok | — | RM-PR-20, RM-PR-26 | `NOT_STARTED` |
| `RM-PR-33` | Motori analisi quote, probabilita e coerenza tra mercati | Grok | #9 | RM-PR-28, RM-PR-29, RM-PR-30, RM-PR-31, RM-PR-32 | `PARTIALLY_COMPLETED` |

#### `RM-PR-28` — Motori probabilistici 1X2, doppia chance, DNB e handicap

- **Obiettivo:** Motori PRE-MATCH per 1X2, DC, DNB e handicap, riusando la score matrix gia implementata tecnicamente.
- **Descrizione tecnica:** Slot 194,199,201,202 e PB08/PB12 sono IMPLEMENTED e UNIT_TESTED su sintetici. Non addestrati e non validati OOS. Completare varianti e mercati residui del gruppo.
- **Criteri di accettazione:** Identita di mercato verificate; output NOT_TRAINED/NOT_VALIDATED finche RM-PR-39-43 non dicono altrimenti.
- **Test obbligatori:** test_one_x_two_*; test_asian_handicap_*; tests/probability.

#### `RM-PR-29` — Motori Over/Under, BTTS e gol squadra

- **Obiettivo:** Motori PRE-MATCH O/U, BTTS, team totals e clean sheet.
- **Descrizione tecnica:** 196,198,200, PB11 gia UNIT_TESTED. Completare soglie e varianti catalogate.
- **Criteri di accettazione:** Complementarita e monotonia testate; nessuno stato VALIDATED.
- **Test obbligatori:** test_over_under_*; test_btts_*; tests/probability.

#### `RM-PR-30` — Motori risultati esatti HT, FT e altri risultati

- **Obiettivo:** Motori correct score e distribuzioni di risultato HT/FT, se i dati consentono una valutazione corretta.
- **Descrizione tecnica:** 22 e 207 gia UNIT_TESTED via ScoreMatrix. Estendere HT e altri risultati PRE-MATCH. 210-212, 217-218 sono LIVE deferred.
- **Criteri di accettazione:** La valutazione CS e consentita solo con dati e massa sufficienti; mercati LIVE deferred non implementati come engine LIVE.
- **Test obbligatori:** test_team_totals_and_correct_score; tests/probability; guardie su supporto insufficiente.

#### `RM-PR-31` — Motori timing, primo gol e distribuzione temporale

- **Obiettivo:** Motori PRE-MATCH di timing, primo gol e hazard ex ante, usando eventuale storia Parquet solo come patrimonio precedente al kickoff.
- **Descrizione tecnica:** V5 P07: 74-77, 87, 89-91, 93, 99-100, 104 come feature storiche ex ante. Varianti LIVE 69, 78-86, 88, 92, 94-98, 101-103, 105-106 deferred. PB04, PB09, PB10 collegati.
- **Criteri di accettazione:** Nessun motore LIVE; hazard ex ante senza lookahead; slot LIVE tracciati come deferred.
- **Test obbligatori:** tests/probability, tests/leakage, tests/math.

#### `RM-PR-32` — Motori corner, cartellini e statistiche avanzate

- **Obiettivo:** Motori PRE-MATCH per corner, cartellini, tiri e statistiche avanzate, solo con dati verificati.
- **Descrizione tecnica:** PB05-PB07 e indicatori collegati. Se i campi mancano, BLOCKED_DATA, niente proxy silenziosi.
- **Criteri di accettazione:** Nessun proxy non dichiarato; PRE-MATCH only.
- **Test obbligatori:** tests/probability; tests/data_quality sulla presenza campi.

#### `RM-PR-33` — Motori analisi quote, probabilita e coerenza tra mercati

- **Obiettivo:** De-vig, fair odds, coerenza tra mercati, probabilita implicite e componenti OP, piu gli UNRESOLVED 233-250 da non inventare.
- **Descrizione tecnica:** 219, 220, 321-323, 326, PB14, PB17 gia UNIT_TESTED. 233-250 sono UNRESOLVED (issue #1): restano senza formula finche identificati. 249-250 LIVE deferred se/quando identificati come tali.
- **Criteri di accettazione:** Nessuna formula inventata per 233-250; timestamp delle quote documentato; coerenza testata su sintetici prima dei dati reali.
- **Test obbligatori:** test_devig_and_fair_odds; test_consistency_report_*; tests/probability.

### Milestone 7 — Intelligenza predittiva (RM-PR-34–38)

| ID piano | Titolo | Owner | GitHub PR | Dipendenze | Stato effettivo |
|---|---|---|---|---|---|
| `RM-PR-34` | Profili dinamici di tutte le squadre | Grok | — | RM-PR-13, RM-PR-16, RM-PR-17, RM-PR-25 | `NOT_STARTED` |
| `RM-PR-35` | Profili statistici di tutti i campionati | Grok | — | RM-PR-14, RM-PR-16, RM-PR-17 | `NOT_STARTED` |
| `RM-PR-36` | Feature engineering e controllo data leakage | Grok | — | RM-PR-16, RM-PR-17, RM-PR-27, RM-PR-34, RM-PR-35 | `NOT_STARTED` |
| `RM-PR-37` | Training modelli globali e specifici per campionato | Grok | — | RM-PR-36 | `NOT_STARTED` |
| `RM-PR-38` | Ensemble, selezione modelli e quantificazione dell'incertezza | Grok | — | RM-PR-33, RM-PR-37 | `NOT_STARTED` |

#### `RM-PR-34` — Profili dinamici di tutte le squadre

- **Obiettivo:** Profili incrementali per tutte le squadre con finestre 3/5/10/15/20/30/stagione/storico, casa/trasferta/globale, senza informazione futura.
- **Descrizione tecnica:** Dipende dai registry e dal query engine. Output usabile come feature PRE-MATCH. AN01 Team DNA si implementa qui in forma PRE-MATCH.
- **Criteri di accettazione:** Nessun profilo usa l'esito della partita target; copertura dichiarata sul census squadre risolte.
- **Test obbligatori:** tests/leakage, tests/integration, tests/real_data quando i profili girano su 272.119 righe.

#### `RM-PR-35` — Profili statistici di tutti i campionati

- **Obiettivo:** Profili per tutti i campionati scoperti, con le stesse finestre e vincoli PIT.
- **Descrizione tecnica:** AN02 League DNA in forma PRE-MATCH. Discovery automatica dei campionati (requisito V5 conservato).
- **Criteri di accettazione:** Profili per ogni campionato risolto o UNAVAILABLE motivato; niente leakage.
- **Test obbligatori:** tests/leakage, tests/integration, tests/data_quality sulla copertura 1.591 campionati.

#### `RM-PR-36` — Feature engineering e controllo data leakage

- **Obiettivo:** Costruire il feature store PRE-MATCH e i test di perturbazione anti-leakage, usando i Parquet LIVE solo come storia precedente.
- **Descrizione tecnica:** Include feature storiche da snapshot pre-kickoff. AN03, AN05, AN07 come discovery assistita, senza automazioni che rompano il PIT. Protocollo temporale obbligatorio prima del training (V5). Gli slot LIVE-only sono classificati e usati solo come patrimonio storico.
- **Criteri di accettazione:** Nessuna feature di previsione vede dati post-kickoff della target; gli slot LIVE non attivano engine LIVE.
- **Test obbligatori:** tests/leakage obbligatori (shift cutoff, inclusione esiti futuri deve fallire, shuffle temporale).

#### `RM-PR-37` — Training modelli globali e specifici per campionato

- **Obiettivo:** Addestrare modelli PRE-MATCH (statistici e, se appropriato, LightGBM/XGBoost/CatBoost o altri) con split temporali, seed e stati TRAINED distinti da VALIDATED.
- **Descrizione tecnica:** Slot ML 151-166 e AI01-AI10 restano CATALOGUED finche fattibili. GPU RunPod/Vast.ai solo con budget owner (V5 conservato, nessun provisioning in questa formalizzazione). CPU-first. Hierarchical e low-data profiles.
- **Criteri di accettazione:** Nessun modello e SCIENTIFICALLY_VALIDATED solo perche addestrato; nessun job GPU a pagamento senza budget; seed e cutoff documentati.
- **Test obbligatori:** tests/reproducibility (seed); divieto di test che usino il set di validazione finale per il fitting; tests/leakage.

#### `RM-PR-38` — Ensemble, selezione modelli e quantificazione dell'incertezza

- **Obiettivo:** Ensemble, selezione OOS e incertezza (slot 167-180, 273-280, PB18, AN08/AN11), con pesi da validazione temporale non contaminata.
- **Descrizione tecnica:** I pesi non si stimano sul test finale. Gestire modelli assenti. Requisiti V5 P14/P15 conservati. Slot 176,192,193 UNRESOLVED restano in RM-PR-18/23, non inventati qui.
- **Criteri di accettazione:** Pesi OOS; nessuna contaminazione del test finale; incertezza riportata; non equivale a Gate PRE-MATCH 1.0.
- **Test obbligatori:** tests/probability, tests/reproducibility, tests/calibration preliminare.

### Milestone 8 — Validazione scientifica (RM-PR-39–43)

| ID piano | Titolo | Owner | GitHub PR | Dipendenze | Stato effettivo |
|---|---|---|---|---|---|
| `RM-PR-39` | Backtesting cronologico walk-forward | Grok | — | RM-PR-36, RM-PR-38 | `NOT_STARTED` |
| `RM-PR-40` | Calibrazione probabilistica | Grok | #9 | RM-PR-39 | `PARTIALLY_COMPLETED` |
| `RM-PR-41` | Confronto con probabilita bookmaker ed Exchange | Grok | — | RM-PR-39, RM-PR-40 | `NOT_STARTED` |
| `RM-PR-42` | Confronto scientifico diretto con Futodds | Grok | — | RM-PR-39, RM-PR-40, RM-PR-41 | `NOT_STARTED` |
| `RM-PR-43` | Validazione finale per campionato, mercato e modello | Grok | — | RM-PR-41 | `NOT_STARTED` |

#### `RM-PR-39` — Backtesting cronologico walk-forward

- **Obiettivo:** Backtest walk-forward fuori campione con Log Loss, Brier, RPS, accuratezza, stabilita e intervalli di confidenza, sui mercati iniziali 1X2 FT, O/U 2.5, BTTS, O/U 0.5 HT e CS se valutabile.
- **Descrizione tecnica:** Primo laboratorio scientifico autorizzato nel secondo blocco operativo, formalizzato come gate. Baseline empiriche, Poisson, Dixon-Coles, Elo, Gamma-Poisson, gerarchici, bookmaker de-vigged, probabilita Futodds solo se dimostrate pre-kickoff. Vietato usare statistiche finali della partita da prevedere.
- **Criteri di accettazione:** Split cronologici; nessuna fuga temporale; metriche con denominatori espliciti; le probabilita Futodds sono benchmark solo se PIT e dimostrato, altrimenti NOT_VERIFIED.
- **Test obbligatori:** tests/backtesting, tests/leakage, tests/reproducibility; marker hard/real_data/full.

#### `RM-PR-40` — Calibrazione probabilistica

- **Obiettivo:** Calibrare le probabilita su un set distinto dal test finale (slot 263-270, 272, AN10; 271 LIVE deferred).
- **Descrizione tecnica:** ECE gia unit-tested su sintetici (287). La calibrazione reale e un processo separato, con stato CALIBRATED distinto da VALIDATED.
- **Criteri di accettazione:** Set di calibrazione non coincide col test finale; 271 resta LIVE deferred; nessuno claim di superiorita.
- **Test obbligatori:** tests/calibration; divieto di calibrare sul test finale.

#### `RM-PR-41` — Confronto con probabilita bookmaker ed Exchange

- **Obiettivo:** Confrontare i modelli con probabilita de-vigged dei bookmaker e, solo se i dati PIT Exchange esistono, con l'Exchange, senza inferire campi non osservati.
- **Descrizione tecnica:** Le quote CSV sono dichiarate medie sportsbook / ultima disponibile / BACK: non assumere LAY, opening o microstruttura. 249-250 UNRESOLVED/LIVE deferred.
- **Criteri di accettazione:** Stessi split/mercati/cutoff dei modelli; nessuna microstruttura inventata; valuta Exchange verificata prima dell'uso.
- **Test obbligatori:** tests/calibration, tests/backtesting, tests/data_quality sulla presenza timestamp.

#### `RM-PR-42` — Confronto scientifico diretto con Futodds

- **Obiettivo:** Confronto facoltativo e informativo con Futodds; se svolto, solo fuori campione e sulle stesse fixture, mercati e cutoff.
- **Descrizione tecnica:** Prevale la decisione del 7 dicembre: OPTIONAL_NOT_RUN se non svolto, oppure NOT_VERIFIED se dati e timestamp non sono verificabili. Nessuno dei due stati blocca i gate obbligatori.
- **Criteri di accettazione:** Nessun confronto con il fornitore richiesto; non dichiarare superiorità senza evidenza statistica. Conservare criteri PIT se il confronto informativo viene svolto.
- **Test obbligatori:** Obblighi del backtest scientifico in RM-PR-39/43. Solo se si confronta il fornitore: comparabilità PIT e incertezza.

#### `RM-PR-43` — Validazione finale per campionato, mercato e modello

- **Obiettivo:** Gate scientifico: promuovere a SCIENTIFICALLY_VALIDATED solo i componenti con evidenze OOS per campionato, mercato e modello.
- **Descrizione tecnica:** Questa e la PR di certificazione scientifica. I 53 IMPLEMENTED di PR #9 partono da zero su questo asse. I componenti non validabili restano tracciati con motivo. Gate owner prima di PRE-MATCH 1.0. Tutti i 511 slot hanno questa PR come validazione finale o intermedia, ma i 44 UNRESOLVED non possono essere validati inventando formule.
- **Criteri di accettazione:** Nessuno slot e SCIENTIFICALLY_VALIDATED senza evidenza OOS; i 44 slot seguono la decisione RM-PR-18 e non vengono promossi senza prove indipendenti; il sistema non e dichiarato superiore a Futodds in assenza di prova.
- **Test obbligatori:** tests/backtesting, tests/calibration, tests/reproducibility; checklist di promozione automatizzata.

### Milestone 9 — Piattaforma proprietaria (RM-PR-44–47)

| ID piano | Titolo | Owner | GitHub PR | Dipendenze | Stato effettivo |
|---|---|---|---|---|---|
| `RM-PR-44` | Generatore universale di previsioni PRE-MATCH | Grok | #9 | RM-PR-33, RM-PR-38 | `PARTIALLY_COMPLETED` |
| `RM-PR-45` | Backend, database applicativo e API interne | Grok | — | RM-PR-44 | `NOT_STARTED` |
| `RM-PR-46` | Frontend, dashboard, partite, squadre e campionati | Grok | — | RM-PR-45 | `NOT_STARTED` |
| `RM-PR-47` | Consultazione probabilita, indicatori, risultati e performance | Grok | — | RM-PR-46 | `NOT_STARTED` |

#### `RM-PR-44` — Generatore universale di previsioni PRE-MATCH

- **Obiettivo:** Generare previsioni PRE-MATCH idempotenti per fixture future, con cutoff, versioni modello, incertezza e stato di copertura.
- **Descrizione tecnica:** Puo essere costruito dopo i motori e l'ensemble; la promozione produttiva resta condizionata a RM-PR-43. Output standard: probabilita coerenti, modelli usati, copertura, incertezza, cutoff, versioni, metriche. Nessuna promessa di redditivita. I Parquet post-evento non garantiscono il calendario futuro.
- **Criteri di accettazione:** Idempotenza; cutoff esplicito; output UNAVAILABLE se i dati mancano; nessuna esecuzione di scommesse.
- **Test obbligatori:** tests/integration, tests/reproducibility, tests/leakage sul cutoff.

#### `RM-PR-45` — Backend, database applicativo e API interne

- **Obiettivo:** Backend e API interne di consultazione (incluso il requisito V5 dell'MCP autenticato, conservato) con calcoli eseguiti in Python, non dall'LLM.
- **Descrizione tecnica:** PostgreSQL solo per metadati/previsioni se utile, senza duplicare l'intero warehouse. Autenticazione obbligatoria. Nessun frontend pubblico non autorizzato.
- **Criteri di accettazione:** Niente dati o segreti esposti; calcoli in Python; consultazione soltanto.
- **Test obbligatori:** tests/integration, tests/security (auth, redaction).

#### `RM-PR-46` — Frontend, dashboard, partite, squadre e campionati

- **Obiettivo:** Interfaccia di consultazione PRE-MATCH (V5 escludeva il frontend dal MVP; V6 lo reintroduce in milestone 9, senza pubblicazione esterna senza autorizzazione).
- **Descrizione tecnica:** Dashboard interna. Nessun deploy pubblico. Nessun pulsante di scommessa reale.
- **Criteri di accettazione:** Nessuna pubblicazione esterna senza autorizzazione owner; nessuna esecuzione scommesse.
- **Test obbligatori:** test e2e interni; tests/security.

#### `RM-PR-47` — Consultazione probabilita, indicatori, risultati e performance

- **Obiettivo:** Esporre probabilita, indicatori, risultati e performance con provenienza, cutoff e stato di validazione visibili.
- **Descrizione tecnica:** L'UI/API deve mostrare NOT_TRAINED / NOT_VALIDATED / NOT_VERIFIED quando applicabile, per non comunicare certificazioni inesistenti.
- **Criteri di accettazione:** Trasparenza degli stati; nessuna promise di accuratezza o profitto.
- **Test obbligatori:** tests/integration; test che gli stati non VALIDATED non siano etichettati come certificati.

### Milestone 10 — Produzione e release PRE-MATCH 1.0 (RM-PR-48–50)

| ID piano | Titolo | Owner | GitHub PR | Dipendenze | Stato effettivo |
|---|---|---|---|---|---|
| `RM-PR-48` | Recupero retroattivo e riconciliazione dei giorni mancanti | Grok | — | RM-PR-11, RM-PR-15 | `NOT_STARTED` |
| `RM-PR-49` | Aggiornamento automatico, monitoraggio e aggiornamento modelli | Grok | — | RM-PR-44, RM-PR-45, RM-PR-48 | `NOT_STARTED` |
| `RM-PR-50` | Collaudo integrale, sicurezza, ripristino e release PRE-MATCH 1.0 | Grok | — | RM-PR-05, RM-PR-07, RM-PR-43, RM-PR-47, RM-PR-49 | `NOT_STARTED` |

#### `RM-PR-48` — Recupero retroattivo e riconciliazione dei giorni mancanti

- **Obiettivo:** Eseguire il recupero e la riconciliazione dei gap (risultati vs feature PRE-MATCH) secondo il motore RM-PR-11, a pipeline warehouse gia predisposta.
- **Descrizione tecnica:** Gap noti elenco RM-PR-11. Puo procedere in parallelo quando il motore e pronto. API solo con motivazione e ledger.
- **Criteri di accettazione:** Nessun doppio conteggio; distinzione esiti/feature; originali immutati; quota API rispettata.
- **Test obbligatori:** tests/data_quality, tests/reproducibility, idempotenza.

#### `RM-PR-49` — Aggiornamento automatico, monitoraggio e aggiornamento modelli

- **Obiettivo:** Scheduler di aggiornamento incrementale, monitoraggio, retraining su trigger di drift/nuovi dati secondo policy e budget, senza retraining indiscriminato quotidiano.
- **Descrizione tecnica:** Requisito V5 P17 conservato (scheduler, profili automatici). Eseguibile in ambiente Linux autorizzato, cloud o VPS. Non richiede una VPS personale dell'operatore.

- **Predisposizione t432u / GitHub PR #14:** i comandi permanenti `python -m futodds.orchestrator run-all --resume` e i target `orch-*` sono la base eseguibile dello scheduler quotidiano. `RM-PR-49` resta `NOT_STARTED` fino all'introduzione dello scheduler, del monitoraggio e dell'aggiornamento automatico dei modelli su ambiente autorizzato.
- **Criteri di accettazione:** Idempotenza; nessun training a pagamento implicito; recovery documentato; isolamento dai lock Codex.
- **Test obbligatori:** tests/integration su incremental update; tests/reproducibility; tests/security.

#### `RM-PR-50` — Collaudo integrale, sicurezza, ripristino e release PRE-MATCH 1.0

- **Obiettivo:** Gate finale FUTODDS PRE-MATCH 1.0: pipeline verificata, modelli addestrati dove previsto, probabilita calibrate, backtesting indipendente, aggiornamento incrementale, sicurezza e ripristino. Solo dopo l'approvazione owner si definira una roadmap LIVE separata.
- **Descrizione tecnica:** Dipende dal CI (RM-PR-05), dalla validazione scientifica (43), dalla piattaforma consultiva (47) e dall'operativita (49). Il completamento Parquet 07 e richiesto per le feature storiche che ne dipendono, oppure va esplicitamente waivato dall'owner se Gate A dimostra che non e fonte essenziale. Nessun bypass admin. L'autorizzazione permanente consente a Grok di aprire e, quando tutti i gate passano, mergiare con squash normale le PR successive; la release 1.0 resta un gate owner.
- **Criteri di accettazione:** Tutti i gate in docs/ACCEPTANCE_CRITERIA.md sono PASS o waivers owner scritti; 0 segreti nel repo; motori LIVE assenti; 511 slot tracciati; nessuna superiorita non dimostrata; approvazione owner alla release.
- **Test obbligatori:** pytest FULL disponibile; tests/security; tests/reproducibility; restore test; stress dove fattibile.

## Grafo delle dipendenze

- Nodi: 50. Archi: 113. Aciclico: `True`.
- Cammino critico (21 nodi): `RM-PR-01` → `RM-PR-02` → `RM-PR-04` → `RM-PR-06` → `RM-PR-09` → `RM-PR-10` → `RM-PR-12` → `RM-PR-13` → `RM-PR-15` → `RM-PR-16` → `RM-PR-17` → `RM-PR-34` → `RM-PR-36` → `RM-PR-37` → `RM-PR-38` → `RM-PR-39` → `RM-PR-40` → `RM-PR-41` → `RM-PR-42` → `RM-PR-43` → `RM-PR-50`.
- Tracce parallele: Codex su `RM-PR-07` e Grok su CSV/API/matematica possono avanzare insieme. `RM-PR-07` non è dipendenza dura del warehouse o della matematica; lo è della release 1.0, salvo waiver owner se Gate A dimostra che il Parquet non è fonte essenziale.

## Catalogo scientifico 511 e stati di certificazione

Nove stati: `UNRESOLVED`, `CATALOGUED`, `COMPUTABLE`, `IMPLEMENTED`, `UNIT_TESTED`, `HARD_TESTED`, `REAL_DATA_TESTED`, `INTEGRATION_TESTED`, `SCIENTIFICALLY_VALIDATED`.

Quattro livelli di avanzamento, tutti obbligatori e distinti:

1. Codice implementato
2. Matematica verificata (test numerici / proprietà)
3. Test su dati reali
4. Validazione scientifica fuori campione

Più, per i modelli addestrabili: `NOT_TRAINED` / `TRAINED` e `NOT_CALIBRATED` / `CALIBRATED`.

### Audit retroattivo della GitHub PR #9 (onesto)

- SHA mergiato: `7e2a83578262b0347bcaa4c47b724e8ac7988b0e`.
- Test pytest nella PR #9: **54** (fondazione FAST su sintetici + 1 integrazione toy).
- Slot `IMPLEMENTED` tecnicamente: **53**.
- Di questi, con unit test sintetici indipendenti (identità/oracle): **53**.
- HARD / REAL DATA / integrazione per-slot / TRAINED / CALIBRATED / SCIENTIFICALLY_VALIDATED: **0**.
- UNRESOLVED preservati: **44**.

I 54 test di GitHub PR #9 sono test di fondazione FAST su dati sintetici (e 1 integrazione toy). Non certificano scientificamente i 53 componenti IMPLEMENTED. Nessuno slot e HARD_TESTED, REAL_DATA_TESTED, INTEGRATION_TESTED per-slot, TRAINED, CALIBRATED o SCIENTIFICALLY_VALIDATED.

## Gate di release PRE-MATCH 1.0

Il gate finale è descritto in [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md). Solo dopo l'approvazione owner della release si definirà una roadmap LIVE separata.

## Stato immediato e tracce parallele

- Questa formalizzazione è la traccia PL-8 (`docs/roadmap-prematch-v6`).
- Restano autorizzate, in parallelo e fuori da questa sola PR documentale, le attività già mandate: dizionario universale (PL-9), Data Warehouse e riconciliazione (PL-10), profili e primo benchmark scientifico, senza toccare il MASTER Parquet e senza consumare le 66 richieste API residue senza motivazione.


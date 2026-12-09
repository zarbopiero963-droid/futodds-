# Istruzioni operative per agenti FUTODDS

## Certificazione E08 a lotti (bozza #43)

Prima di avviare verifica `docs/PR_QUEUE.md`: una sola PR scientifica attiva. Usa il piano SHA-pinned del runner offline e ricevute private sotto lock esistente. Su dati compatibili usa un solo scan. Solo il valutatore con revisione indipendente per bundle può registrare un certificato; i test osservati non cambiano lo stato scientifico. Non ripubblicare né trasferire implicitamente ricevute tra SHA.

## Punto di ingresso e regola corrente — MASTER CONTROL #60
Iniziare da [Issue #60](https://github.com/zarbopiero963-droid/futodds-/issues/60) e dai file [MASTER_CONTROL](docs/MASTER_CONTROL.md), [PR_QUEUE](docs/PR_QUEUE.md), [AGENT_HANDOVER](docs/AGENT_HANDOVER.md), [HARD_REAL_PROTOCOL](docs/HARD_REAL_PROTOCOL.md). In caso di conflitto sul metodo operativo prevale questa sezione: una sola PR scientifica o funzionale in esecuzione, #43 finché non viene chiusa con evidenze o motivatamente sospesa. Le bozze preesistenti sono coda; no duplicazioni né push diretto su main. Le #16/#37 e il worker costituiscono infrastruttura separata. Nessuna spesa, API Premium OFF, trading LIVE OFF, MASTER/worker intatti.
Esecuzione scientifica con strumenti Python portabili: [comandi e checkpoint](docs/AGENT_HANDOVER.md). Non considerare report, CI o un singolo lotto come certificazione. Rileggere i gate esatti, riprendere il ledger e non avviare due processi; lock locale su unico Linux autorizzato. Prima del merge aggiornare README su evidenze effettive; dopo il merge verificare main, aggiornare #60 e passare alla prossima PR. C Hybrid Pro è base preliminare, non autorizzazione di release.


Valide per qualsiasi agente autorizzato (Grok, Codex, Claude Code, Cursor o successore). Non richiedono una VPS personale.

## Superfici permanenti

- **GitHub** (`zarbopiero963-droid/futodds-`) è il centro operativo: codice, formule, PR, test, specifiche, handover e issue.
- **Google Drive** (ID in [docs/drive-map.json](docs/drive-map.json)) conserva originali, prodotti, modelli, checkpoint, audit e manifest.
- Un agente riprende il lavoro da GitHub + Drive. Una VPS di progetto, se esiste, è solo capacità di calcolo opzionale.

## Autorizzazione operativa permanente e limiti invalidabili (t428u)

| Ambito | Autorizzazione permanente | Limiti invalidabili |
|---|---|---|
| Formalizzazione roadmap e PR documentali | Autonoma | Non aprire 50 PR GitHub vuote; non effettuare push diretto su `main`. |
| Apertura di PR GitHub successive | Autonoma, con artefatti concreti e dipendenze rispettate | Evidenze, test e criteri di accettazione obbligatori. |
| Merge dopo che tutti i gate sono PASS | Autonoma con squash/merge normale (t428u) | Vietato il bypass amministrativo. Gate: test verdi, zero segreti, DAG valido, tracciabilità 511 coerente, zero conflitti con `main`, rispetto dei lock Codex. |
| Release `PRE-MATCH 1.0` | **Non autonoma** | Approvazione esplicita dell'owner. |
| Ambiente di calcolo | Box Linux 8 vCPU / 15,6 GB prioritario; VPS Windows opzionale dopo benchmark | Nessun acquisto di VPS o GPU senza autorizzazione. Nessuna VPS personale obbligatoria. |
| API Futodds | Solo con ledger persistente e motivazione tecnica precisa | Chiave solo in cassaforte / `FUTODDS_API_KEY`. Mai in GitHub, Drive pubblico, log o report. |
| Acquisti, denaro reale, deploy pubblico | Vietati | Solo con autorizzazione esplicita dell'owner. |
| Motori LIVE | Vietati nella ROADMAP MASTER V6 | I Parquet LIVE sono solo patrimonio storico per statistiche PRE-MATCH. |
| MASTER Parquet di Codex | Sola lettura e piano di riconciliazione | Mai scrivere `MASTER_LOCK.json` o i checkpoint Parquet MASTER. |
| 44 slot UNRESOLVED | Restano UNRESOLVED | Vietato inventare nomi o formule e attribuirli a Futodds. |
| Certificazione scientifica | Promozione solo con evidenze | `IMPLEMENTED` ≠ `TRAINED` ≠ `CALIBRATED` ≠ `SCIENTIFICALLY_VALIDATED`. I 54 test della GitHub PR #9 non certificano i 53 componenti. Dopo la PR #12: 136 IMPLEMENTED. Dopo il batch 2: 273 IMPLEMENTED / 194 CATALOGUED / 44 UNRESOLVED (storico); Batch 3 (t460u) aggiorna i conteggi: vedi docs/science/verification/BATCH3_PROGRESS.md; 9 TRAINED restano `OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION` (OOS misurato, non superiorità vs Futodds; `scientifically_validated_oos` = 0). |
| Progetti terzi | Completamente isolati | BETWATCH, TXODDS, MatchPilot, Pickfair. |

Roadmap: identificativi di piano `RM-PR-01`…`RM-PR-50` in [docs/ROADMAP_PREMATCH_V6.md](docs/ROADMAP_PREMATCH_V6.md). Non coincidono con i numeri delle pull request GitHub.

## Regole operative quotidiane

1. Leggere [README.md](README.md), [docs/AGENT_HANDOVER.md](docs/AGENT_HANDOVER.md), [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md) e [docs/drive-map.json](docs/drive-map.json). Usare gli ID Drive diretti, non percorsi locali presunti. Verificare accesso e metadati; la mappa non concede permessi.
2. Originali immutabili: ZIP CSV in PREMATCH_CSV_ORIGINALS/anno; Parquet nella cartella originale sotto 01_RAW_DATA. Non cancellare, sovrascrivere o alterare le fonti. Registrare SHA-256, schema, righe, provenienza e ID.
3. Per riprendere il lavoro leggere i checkpoint, manifest e lock/lease della **propria** pipeline. CSV_MASTER è indipendente dal MASTER Parquet di Codex. Verificare lo stato reale e impedire scritture concorrenti. Non avviare pipeline concorrenti alle automazioni Parquet esistenti.
4. Distinguere MASTER PASS da NORMALIZED e DERIVED_NOT_MASTER. Richiedere lettura integrale, round-trip lossless, tipi/null/precisione, tracciabilità, integrità referenziale, zero perdite e zero discrepanze irrisolte; verifica remota e ripristino. Non sostituire controlli integrali con campioni.
5. CSV e Parquet hanno granularità e schemi distinti. Audit CSV separato prima di collegare eventi/squadre/campionati; non inventare join o quote mancanti. Quote storiche CSV dichiarate medie sportsbook, ultima quota disponibile, mercati principali, BACK; non assumere LAY, opening o serie temporali se non dimostrati.
6. PRE-MATCH: tutte le feature devono essere disponibili prima del kickoff; risultati e statistiche finali soltanto come storia di incontri precedenti o target. Validare temporalmente fuori campione. I modelli restano `NOT_TRAINED` finché non addestrati e `NOT_VALIDATED` finché non validati OOS.
7. Catalogo scientifico: 327 slot calcoli (44 UNRESOLVED senza nome), 97 indicatori, 30 motori, 57 componenti scientifici — 511 record di tracciabilità, non 511 formule indipendenti. Verificare issue #1, #3, #4, #5 e `src/futodds/science/data/catalog_511.json`. Nessuna formula inventata. Nove stati di certificazione e quattro livelli di avanzamento sono in [docs/SCIENTIFIC_TRACEABILITY.csv](docs/SCIENTIFIC_TRACEABILITY.csv).
8. Nessun LIVE operativo, acquisto, deploy o integrazione di Betwatch/TXODDS senza mandato esplicito. Non accedere o modificare checkpoint dei progetti separati.
9. Credenziali soltanto in secret manager o variabili d'ambiente; mai in Git, log o report. Nessuna modifica dei permessi Drive.
10. Aggiornare `docs/drive-map.json` dopo ogni riorganizzazione verificata, preservando gli ID. Segnalare sempre blocchi, verifiche mancanti e stato effettivo. Nessun dato o modello va dichiarato completo sulla sola base di una cartella esistente.
11. Test: usare `make test-fast` (e i livelli HARD / REAL DATA / FULL documentati in [docs/TESTING.md](docs/TESTING.md)). Non dichiarare PASS scientifico per l'assenza di prova.

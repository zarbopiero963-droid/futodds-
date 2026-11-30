# Stato di progetto verificato — FUTODDS PRE-MATCH

**Istantanea di ground-truth**, non una checklist manuale. Aggiornare a ogni traguardo verificato.

Questo file traccia lo **SHA di `main` all'ultimo merge già atterrato**. Alla stesura di questa istantanea quello SHA è il merge della GitHub PR #10. Lo SHA del merge della PR di integrazione PL-9 sarà registrato dopo lo squash-merge (nelle note della PR e nell'handover successivo).

- **Fuso orario:** Europe/Rome (CET, UTC+1).
- **Istantanea al:** 2026-11-30 13:41:00 Europe/Rome (CET, UTC+1)
- **`main` (ultimo merge già atterrato):** `0e8594fc9455d40bb70a4106b0486a5987f51605` (GitHub PR #10, formalizzazione ROADMAP MASTER V6 PRE-MATCH ONLY).
- **PR in corso (questa integrazione PL-9):** branch `feat/dw-dictionary-reconciliation-gaps` (il numero GitHub è assegnato all'apertura).

## GitHub

| Voce | Stato verificato |
|---|---|
| GitHub PR #9 | Mergiata in `main` allo SHA `7e2a83578262b0347bcaa4c47b724e8ac7988b0e`. Foundation package, catalogo 511, matematica PRE-MATCH di base. |
| GitHub PR #10 | Mergiata in `main` allo SHA `0e8594fc9455d40bb70a4106b0486a5987f51605` il 30/11/2026. Formalizzazione ROADMAP MASTER V6 PRE-MATCH ONLY (issue #2, sei documenti, matrice 50 PR). |
| Issue #2 | Aggiornata a ROADMAP MASTER V6 PRE-MATCH ONLY. |
| Issue #1, #3, #4, #5 | Fonti del catalogo 327 + 97 + 30 + 57 = 511 record di tracciabilità. |
| Issue #6, #7 | Warehouse Parquet e handover; Codex resta owner del MASTER. |
| Issue #8 | BETWATCH, progetto isolato, fuori da questa roadmap. |
| Roadmap IDs vs GitHub | `RM-PR-01`…`RM-PR-50` non sono numeri di pull request GitHub. |

## Dati

| Voce | Stato verificato |
|---|---|
| CSV MASTER | **25/25 MASTER_PASS**, `COMPLETED_DRIVE_VERIFIED` il 30/11/2026 alle 12:35:55 Europe/Rome (CET, UTC+1). 742 CSV giornalieri, **272.119** righe, **545** campi originali, intervallo 2024-11-11..2026-11-30. 0 anomalie di parsing, 0 drift di schema, round-trip SHA-256 per riga 100% PASS. Pipeline e lock indipendenti da Codex. |
| DW PRE-MATCH (PL-9, perimetro CSV) | 272.119 righe, 271.641 entità partita, 1.903 leghe `(country, competition)`, 21.492 etichette squadra, 185 nazioni, 14 season. FEATURE_STORE: 25 partizioni ZSTD, massima 7.605.658 byte (≤ 64 MiB). 1.079 record di anomalia, 0 righe cancellate. Cartelle Drive `CSV_MASTER/*/PL9` in `docs/drive-map.json`. |
| Anomalie CSV classificate | Gap 2024-11-01..10 (pre-inizio archivio); buco 2026-10-11..2026-10-18; lag Parquet vs CSV 2026-11-27..30 (i giorni sono presenti nel CSV); 706 collisioni DTHA (definizione audit); 335 collisioni `id_betfair` in-mese; squadre TBC; season anomale. Confidence: CERTAIN 722, PROBABLE 2, UNRESOLVED 355. |
| Dizionario universale | 4.765 righe flat, 20 link registrati. Copertura Parquet **PARTIAL** (1 di 437 file: `2025-09-26.parquet`); strutturato per arricchimento progressivo, MASTER Codex non aperto. `/matches-ai-pregame` è `PENDING_OWNER_JSON_SAMPLE` (nessun JSON Token già catturato sulla box; 0 chiamate API/Token). |
| Correzione PL9-IDNS-001 | Rimosso il `VERIFIED_EXACT` errato `csv.id_betfair` ↔ `parquet.event_id`. Sul test 2025-09-26 Atletico GO vs America MG: `parquet.event_id` = `api.fixture_id` = **9568409** (namespace `internal_futodds_match_id`); `csv.id_betfair` = `api.id_betfair` = **34759166** (namespace distinto `betfair_event_id`). `api.data.event_id` è un nome sovraccarico e non ha un singolo namespace. |
| Benchmark streaming | Box Linux 8 vCPU / 15,6 GB: 2,80 s. VPS Windows 2 vCPU / 4 GB: 6,80 s, picco RAM 90,86 MB, spill 0. La VPS non è inutilizzabile in streaming; l'ambiente Linux resta prioritario. |
| Parquet MASTER | **11/437** dichiarati MASTER PASS alla ricognizione (2,52%), **CODEX_OWNED_IN_PROGRESS**. Grok non scrive lock/checkpoint MASTER. |
| API Free | Collaudo **34/100** il 30/11/2026 (12:36–12:39 CET). **66 residue** quel giorno. PL-9 e questa integrazione: **0 nuove chiamate**. Premium non acquistato e non testato. |

## Catalogo scientifico 511 — audit retroattivo PR #9

I 54 test della GitHub PR #9 **non** certificano scientificamente i 53 componenti. Questa integrazione PL-9 aggiunge test FAST/HARD/REAL_DATA sul dizionario, sulle anomalie, sui gap e sui conteggi DW: **non** promuove nessuno dei 53 slot a `HARD_TESTED`, `REAL_DATA_TESTED` o `SCIENTIFICALLY_VALIDATED`.

| Metrica | Conteggio verificato |
|---|---|
| Slot totali | 511 |
| Tecnicamente `IMPLEMENTED` | 53 |
| Di cui con unit test sintetici indipendenti (identità/oracle) | 53 |
| Di cui senza unit test dedicato | 0 |
| `CATALOGUED` | 414 |
| `UNRESOLVED` (nomi/formule non inventati) | 44 |
| `HARD_TESTED` | 0 |
| `REAL_DATA_TESTED` | 0 |
| Integrazione per-slot | 0 (esiste 1 test di integrazione toy end-to-end, non una certificazione per ciascuno dei 53) |
| `TRAINED` | 0 |
| `CALIBRATED` | 0 |
| `SCIENTIFICALLY_VALIDATED` (OOS) | 0 |
| Test pytest nella PR #9 | 54 (32 di matematica/mercati/rating su sintetici; 7 di catalogo; 5 ingest; 3 API mock; 3 reconcile; 3 warehouse schema; 1 integrazione toy) |

Quattro livelli di avanzamento oggi: (1) codice implementato su 53 slot; (2) matematica verificata su sintetici per 53 slot; (3) test su dati reali per quei 53 slot: 0; (4) validazione scientifica fuori campione: 0.

## Roadmap V6 — conteggio stati (ID di piano, non PR GitHub)

| Stato | Quante roadmap PR |
|---|---|
| COMPLETED | 5 (`RM-PR-06` CSV LOSSLESS; `RM-PR-10` qualità/anomalie CSV; `RM-PR-12` MATCH_REGISTRY CSV; `RM-PR-14` campionati/nazioni/stagioni CSV; `RM-PR-16` registry storici CSV) |
| PARTIALLY_COMPLETED | 25 (fondazione PR #9, dizionario RM-PR-09 ancora parziale, gap registry senza motore, alias squadra non chiusi, riconciliazione inter-fonte parziale, FEATURE_STORE senza motore PIT, Drive/test/CI parziali, ecc.) |
| CODEX_OWNED_IN_PROGRESS | 1 (`RM-PR-07`) |
| NOT_STARTED | 19 |
| IN_PROGRESS | 0 |

`RM-PR-09` resta **PARTIALLY_COMPLETED** (census osservato sì; Parquet 1/437; Token `/matches-ai-pregame` in attesa del JSON dell'owner). `RM-PR-11`, `RM-PR-15`, `RM-PR-17` avanzano a **PARTIALLY_COMPLETED**, non a COMPLETED. `RM-PR-13` resta parziale (alias candidati non uniti). `RM-PR-01`…`08` non sono stati riclassificati da questa integrazione, salvo evidenze Drive/test già citate per `RM-PR-03` e `RM-PR-05` che restano parziali.

## Tracce parallele

- **PL-8:** formalizzazione ROADMAP MASTER V6, mergiata come GitHub PR #10 allo SHA `0e8594fc9455d40bb70a4106b0486a5987f51605`.
- **PL-9:** dizionario, DW CSV, riconciliazione anomalie, registro gap — integrazione in questa PR. Non include profili incrementali squadra/lega né il primo benchmark scientifico (altre tracce).
- Profili e primo benchmark: non rivendicati qui.

Vincoli invariati: zero chiamate API senza motivazione, zero scritture sul MASTER Parquet, solo PRE-MATCH, nessun acquisto, nessuno scope workflow committato in `.github/workflows/`.

## Cosa questa istantanea non dichiara

- Non dichiara il Parquet 100% certificato, né un census dei 437 file.
- Non dichiara l'API Premium testata o sostitutiva di sito/Token/Parquet.
- Non dichiara `/matches-ai-pregame` osservato.
- Non dichiara i 53 componenti scientificamente validati, addestrati o calibrati.
- Non dichiara il sistema superiore a Futodds.
- Non dichiara il motore PIT / finestre / recovery incrementale completati.

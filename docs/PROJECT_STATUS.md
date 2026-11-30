# Stato di progetto verificato — FUTODDS PRE-MATCH

**Istantanea di ground-truth**, non una checklist manuale. Aggiornare a ogni traguardo verificato.

Questo file traccia lo **SHA di `main` all'ultimo merge già atterrato**. Alla stesura di questa istantanea quello SHA è il merge della GitHub PR #11. Lo SHA del merge della PR di integrazione PL-10 (GitHub PR #12) sarà registrato dopo lo squash-merge (nelle note della PR e nell'handover successivo).

- **Fuso orario:** Europe/Rome (CET, UTC+1).
- **Istantanea al:** 2026-11-30 14:25:00 Europe/Rome (CET, UTC+1)
- **`main` (ultimo merge già atterrato):** `73d980920a400ea3dadc9cef21f9efd963520962` (GitHub PR #11, dizionario universale, Data Warehouse CSV, riconciliazione anomalie e registro gap).
- **PR in corso (questa integrazione PL-10):** branch `feat/profiles-walkforward-science-136` (GitHub PR #12).

## GitHub

| Voce | Stato verificato |
|---|---|
| GitHub PR #9 | Mergiata in `main` allo SHA `7e2a83578262b0347bcaa4c47b724e8ac7988b0e`. Foundation package, catalogo 511, matematica PRE-MATCH di base. |
| GitHub PR #10 | Mergiata in `main` allo SHA `0e8594fc9455d40bb70a4106b0486a5987f51605` il 30/11/2026. Formalizzazione ROADMAP MASTER V6 PRE-MATCH ONLY (issue #2, sei documenti, matrice 50 PR). |
| GitHub PR #11 | Mergiata in `main` allo SHA `73d980920a400ea3dadc9cef21f9efd963520962` il 30/11/2026. Dizionario universale, DW CSV, riconciliazione anomalie, registro gap, correzione PL9-IDNS-001. |
| GitHub PR #12 | Integrazione PL-10 su questo branch: profili incrementali leak-free, primo benchmark walk-forward OOS, espansione catalogo a 136 IMPLEMENTED, 9 slot TRAINED+VALIDATED con puntatore `docs/benchmark_walkforward_v1.json`. |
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
| Correzione PL9-IDNS-001 | Rimosso il `VERIFIED_EXACT` errato `csv.id_betfair` ↔ `parquet.event_id`. Sul test 2025-09-26 Atletico GO vs America MG: `parquet.event_id` = `api.fixture_id` = **9568409** (namespace `internal_futodds_match_id`); `csv.id_betfair` = `api.id_betfair` = **34759166** (namespace distinto `betfair_event_id`). `api.data.event_id` è un nome sovraccarico e non ha un singolo namespace. `futodds.identity` in PR #12 è una facade tipizzata su `futodds.warehouse.identifiers`, non un secondo modello. |
| Profili PRE-MATCH (PL-10) | Profili incrementali leak-free (finestre 3/5/10/15/20/30/season/full_history; split home/away/overall) su universo history/eval di 257.901 righe primary FT. Artefatti voluminosi su Drive (`docs/drive-map.json` → `pl10_status`); non committati su GitHub. |
| Primo benchmark walk-forward | Burn-in 2024-11-11..2025-05-31, OOS 2025-06-01..2026-11-26, n any-market 182.965. Report e JSON in `docs/benchmark_walkforward_v1.json`. Probabilità storiche Futodds: `TEMPORAL_STATUS_UNVERIFIED_CAVEAT`. Il laboratorio **non** è superiore a Futodds sul sistema (1X2 / O/U 2.5 / BTTS). Un solo mercato (Over 0.5 HT) ha log loss di laboratorio inferiore a bookmaker e Futodds, con CI che escludono 0 e con il caveat temporale: non è una pretesa di superiorità di sistema. |
| Restore SHA-256 PL-10 | PASS su tre artefatti audit Drive ri-scaricati: benchmark JSON `c868ce03b44b130a71ec962a49fc7107329c7149addab89aeafbf71d021228b0`, precertification JSON `f1aed930117e5a73626e4f92e07f3bd3a4dc503203885ca5ee9a98afa8f4333b`, report testuale `5817beadd2c20b2b6d93d841c7ce112e5caccd35833413e025736eef41ae93d3`. Evidenza: `docs/pl10_drive_sha256_manifest.json`. |
| Parquet MASTER | **11/437** dichiarati MASTER PASS alla ricognizione (2,52%), **CODEX_OWNED_IN_PROGRESS**. Grok non scrive lock/checkpoint MASTER. |
| API Free | Collaudo **34/100** il 30/11/2026 (12:36–12:39 CET). **66 residue** quel giorno. PL-9, PL-10 e questa integrazione: **0 nuove chiamate**. Premium non acquistato e non testato. |

## Catalogo scientifico 511

I 54 test della GitHub PR #9 **non** certificano scientificamente i 53 componenti di fondazione. La PR #11 non ha promosso alcuno di quei 53 slot a validazione scientifica. Questa integrazione PL-10 promuove tecnicamente il catalogo a **136 IMPLEMENTED / 331 CATALOGUED / 44 UNRESOLVED** (stessi 44 ID UNRESOLVED) e misura fuori campione 9 slot (`1`, `3`, `5`, `36`, `37`, `44`, `48`, `68`, `71`) come `TRAINED`+`VALIDATED` con puntatore `docs/benchmark_walkforward_v1.json`. `VALIDATED` significa **metriche OOS misurate**, non certificazione di superiorità rispetto a Futodds e non `scientifically_validated_oos = YES`.

| Metrica | Conteggio verificato |
|---|---|
| Slot totali | 511 |
| Tecnicamente `IMPLEMENTED` | 136 |
| Di cui con unit test sintetici indipendenti | 136 |
| `CATALOGUED` | 331 |
| `UNRESOLVED` (nomi/formule non inventati) | 44 |
| `TRAINED` (con artefatto walk-forward) | 9 |
| `VALIDATED` (OOS misurato, non superiorità) | 9 |
| `CALIBRATED` | 0 |
| `scientifically_validated_oos` | 0 |
| `HARD_TESTED` per-slot | 0 |
| `REAL_DATA_TESTED` | 9 (i nove slot misurati nel walk-forward; gli altri 127 IMPLEMENTED restano NO) |

Quattro livelli di avanzamento oggi: (1) codice implementato su 136 slot; (2) matematica verificata su sintetici per 136 slot; (3) test/misure su dati reali per 9 slot; (4) certificazione scientifica fuori campione / superiorità vs Futodds: 0.

## Roadmap V6 — conteggio stati (ID di piano, non PR GitHub)

| Stato | Quante roadmap PR |
|---|---|
| COMPLETED | 5 (`RM-PR-06` CSV LOSSLESS; `RM-PR-10` qualità/anomalie CSV; `RM-PR-12` MATCH_REGISTRY CSV; `RM-PR-14` campionati/nazioni/stagioni CSV; `RM-PR-16` registry storici CSV) |
| PARTIALLY_COMPLETED | 32 (fondazione, dizionario ancora parziale, catalogo/matematica, profili, leakage, primo training/walk-forward, confronti bookmaker/Futodds ancora parziali, ecc.) |
| CODEX_OWNED_IN_PROGRESS | 1 (`RM-PR-07`) |
| NOT_STARTED | 12 |
| IN_PROGRESS | 0 |

Questa PR avanza a **PARTIALLY_COMPLETED** (non COMPLETED): `RM-PR-34`, `RM-PR-35`, `RM-PR-36`, `RM-PR-37`, `RM-PR-39`, `RM-PR-41`, `RM-PR-42`. `RM-PR-18`…`22` e `RM-PR-40` restano parziali, con il catalogo aggiornato a 136/331/44. `RM-PR-09` resta **PARTIALLY_COMPLETED** (Parquet 1/437; Token `/matches-ai-pregame` in attesa). `RM-PR-38` (ensemble) e `RM-PR-43` (validazione finale) non sono avviati come chiusura di milestone.

## Tracce parallele

- **PL-8:** formalizzazione ROADMAP MASTER V6, mergiata come GitHub PR #10 allo SHA `0e8594fc9455d40bb70a4106b0486a5987f51605`.
- **PL-9:** dizionario, DW CSV, riconciliazione anomalie, registro gap — mergiata come GitHub PR #11 allo SHA `73d980920a400ea3dadc9cef21f9efd963520962`.
- **PL-10:** profili incrementali, anti-leakage, primo benchmark scientifico, espansione catalogo — questa PR.

Vincoli invariati: zero chiamate API senza motivazione, zero scritture sul MASTER Parquet, solo PRE-MATCH, nessun acquisto, nessuno scope workflow committato in `.github/workflows/`.

## Cosa questa istantanea non dichiara

- Non dichiara il Parquet 100% certificato, né un census dei 437 file.
- Non dichiara l'API Premium testata o sostitutiva di sito/Token/Parquet.
- Non dichiara `/matches-ai-pregame` osservato.
- Non dichiara i 136 componenti scientificamente certificati, né superiorità rispetto a Futodds.
- Non dichiara il motore PIT / recovery incrementale / ensemble completati.
- Non dichiara i timestamp delle probabilità storiche Futodds verificati dopo il kickoff.

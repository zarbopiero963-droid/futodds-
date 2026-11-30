# Stato di progetto verificato — FUTODDS PRE-MATCH

**Istantanea di ground-truth**, non una checklist manuale. Aggiornare a ogni traguardo verificato.

Questo file traccia lo **SHA di `main` all'ultimo merge già atterrato**. Alla stesura di questa istantanea quello SHA è il merge della GitHub PR #13 (`26beed8bf850a147688885c6efc0a123e84379a3`). Lo SHA del merge di questa PR (GitHub PR #14, orchestratore centrale) sarà registrato dopo lo squash-merge (nelle note della PR e nell'handover successivo).

- **Fuso orario:** Europe/Rome (CET, UTC+1).
- **Istantanea al:** 2026-11-30 15:09:25 Europe/Rome (CET, UTC+1)
- **`main` (ultimo merge già atterrato):** `26beed8bf850a147688885c6efc0a123e84379a3` (GitHub PR #13, motore alias non distruttivo RM-PR-13 e motore PIT RM-PR-17).
- **PR in corso (questa integrazione, orchestratore centrale t432u / PL-14):** branch `feat/central-orchestrator-v6-automation` (GitHub PR #14). Il Benchmark V2 (PL-13 scientifico) resta in workspace isolato e atterrerà come GitHub PR #15.

## GitHub

| Voce | Stato verificato |
|---|---|
| GitHub PR #9 | Mergiata in `main` allo SHA `7e2a83578262b0347bcaa4c47b724e8ac7988b0e`. Foundation package, catalogo 511, matematica PRE-MATCH di base. |
| GitHub PR #10 | Mergiata in `main` allo SHA `0e8594fc9455d40bb70a4106b0486a5987f51605` il 30/11/2026. Formalizzazione ROADMAP MASTER V6 PRE-MATCH ONLY (issue #2, sei documenti, matrice 50 PR). |
| GitHub PR #11 | Mergiata in `main` allo SHA `73d980920a400ea3dadc9cef21f9efd963520962` il 30/11/2026. Dizionario universale, DW CSV, riconciliazione anomalie, registro gap, correzione PL9-IDNS-001. |
| GitHub PR #12 | Mergiata in `main` allo SHA `0118725037cb518dfffc9f007666a5c53c9927c3` il 30/11/2026. Profili incrementali leak-free, primo benchmark walk-forward OOS, espansione catalogo a 136 IMPLEMENTED, 9 slot TRAINED+VALIDATED. |
| GitHub PR #13 | Mergiata in `main` allo SHA `26beed8bf850a147688885c6efc0a123e84379a3` il 30/11/2026. Motore alias non distruttivo (RM-PR-13) e motore di query point-in-time del FEATURE_STORE (RM-PR-17). |
| GitHub PR #14 | Orchestratore centrale PRE-MATCH (`src/futodds/orchestrator/`, t432u) su questo branch. Avanza `RM-PR-04` (resta `PARTIALLY_COMPLETED`). Non chiude `RM-PR-49` (resta `NOT_STARTED`: nessuno scheduler, nessuna GitHub Action operativa). |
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
| Correzione PL9-IDNS-001 | Rimosso il `VERIFIED_EXACT` errato `csv.id_betfair` ↔ `parquet.event_id`. Sul test 2025-09-26 Atletico GO vs America MG: `parquet.event_id` = `api.fixture_id` = **9568409** (namespace `internal_futodds_match_id`); `csv.id_betfair` = `api.id_betfair` = **34759166** (namespace distinto `betfair_event_id`). `api.data.event_id` è un nome sovraccarico e non ha un singolo namespace. `futodds.identity` è una facade tipizzata su `futodds.warehouse.identifiers`, non un secondo modello. |
| Alias squadre e leghe (RM-PR-13, Gate 3) | Motore non distruttivo `futodds.warehouse.aliases` (`canonical_team_id`, `canonical_league_id`, `attach_canonical_ids`): 21.492 stringhe originali preservate, 70 gruppi typographic CERTAIN collegati e non fusi, 5 placeholder isolati (di cui 1 TBC) UNRESOLVED, 1.903 identità `(country, competition)` mai collassate tra nazioni, `Macedonia` / `North Macedonia` solo CANDIDATE. `destructive_merges = 0`, `cross_country_league_collapses = 0`. Nessuna identità di club omonimi presunta. La riconciliazione inter-fonte resta RM-PR-15. |
| Motore PIT FEATURE_STORE (RM-PR-17) | `futodds.warehouse.pit_store` + `availability` + `collisions`. Gate 1: `as_of_utc` è il `prediction_cutoff_utc`; i *risultati* storici entrano solo se `result_available_at_utc < cutoff`. Un kickoff alle 15:00 non è usabile come risultato alle 15:30. In assenza di timestamp di pubblicazione si applica un lag conservativo di 180 minuti (90+15+15+30+15+15, extra time e late update inclusi) con flag `AVAILABILITY_ESTIMATED_CONSERVATIVE` (mai dichiarato verificato). Posticipi, live e ritardi restano non disponibili. Le feature PRE-MATCH usano `feature_available_at_utc`. Gate 4: tassonomia IDENTICAL / COMPLEMENTARY / CONFLICTING / UNRESOLVED; niente first-row win sui conflitti; i conflitti sono esclusi dalla vista certificata e le righe originali restano nel warehouse. Gate 3: `league_id` e `canonical_team_id` esposti in metadata. Verificato su dati reali: 0 righe con risultato non ancora disponibile, 0 target leak, perturbazione 2026-06 bit-identica, 272.119 righe originali / 271.641 entità a fine archivio. |
| Profili PRE-MATCH (PL-10) | Profili incrementali leak-free (finestre 3/5/10/15/20/30/season/full_history; split home/away/overall) su universo history/eval di 257.901 righe primary FT. Artefatti voluminosi su Drive (`docs/drive-map.json` → `pl10_status`); non committati su GitHub. |
| Primo benchmark walk-forward | Burn-in 2024-11-11..2025-05-31, OOS 2025-06-01..2026-11-26, n any-market 182.965. Report e JSON in `docs/benchmark_walkforward_v1.json`. Probabilità storiche Futodds: `TEMPORAL_STATUS_UNVERIFIED_CAVEAT`. Il laboratorio **non** è superiore a Futodds sul sistema (1X2 / O/U 2.5 / BTTS). Un solo mercato (Over 0.5 HT) ha log loss di laboratorio inferiore a bookmaker e Futodds, con CI che escludono 0 e con il caveat temporale: non è una pretesa di superiorità di sistema. |
| Restore SHA-256 PL-10 | PASS su tre artefatti audit Drive ri-scaricati: benchmark JSON `c868ce03b44b130a71ec962a49fc7107329c7149addab89aeafbf71d021228b0`, precertification JSON `f1aed930117e5a73626e4f92e07f3bd3a4dc503203885ca5ee9a98afa8f4333b`, report testuale `5817beadd2c20b2b6d93d841c7ce112e5caccd35833413e025736eef41ae93d3`. Evidenza: `docs/pl10_drive_sha256_manifest.json`. |
| Parquet MASTER | **11/437** dichiarati MASTER PASS alla ricognizione (2,52%), **CODEX_OWNED_IN_PROGRESS**. Grok non scrive lock/checkpoint MASTER. |
| API Free | Collaudo **34/100** il 30/11/2026 (12:36–12:39 CET). **66 residue** quel giorno. PL-9, PL-10, PR #13, PR #14: **0 nuove chiamate**. Premium non acquistato e non testato. |

## Catalogo scientifico 511

I 54 test della GitHub PR #9 **non** certificano scientificamente i 53 componenti di fondazione. La PR #11 non ha promosso alcuno di quei 53 slot a validazione scientifica. La PR #12 ha promosso tecnicamente il catalogo a **136 IMPLEMENTED / 331 CATALOGUED / 44 UNRESOLVED** (stessi 44 ID UNRESOLVED) e misura fuori campione 9 slot (`1`, `3`, `5`, `36`, `37`, `44`, `48`, `68`, `71`) come `TRAINED`+`VALIDATED` con puntatore `docs/benchmark_walkforward_v1.json`. La PR #13 non ha promosso ulteriori slot scientifici (infrastruttura warehouse: alias + motore PIT). Questa PR #14 (orchestratore) non promuove ulteriormente il catalogo. `VALIDATED` significa **metriche OOS misurate**, non certificazione di superiorità rispetto a Futodds e non `scientifically_validated_oos = YES`.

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
| COMPLETED | 7 (`RM-PR-06` CSV LOSSLESS; `RM-PR-10` qualità/anomalie CSV; `RM-PR-12` MATCH_REGISTRY CSV; `RM-PR-13` alias squadre/leghe non distruttivi; `RM-PR-14` campionati/nazioni/stagioni CSV; `RM-PR-16` registry storici CSV; `RM-PR-17` motore query PIT) |
| PARTIALLY_COMPLETED | 30 (fondazione, dizionario ancora parziale, catalogo/matematica, profili, leakage, primo training/walk-forward, confronti bookmaker/Futodds ancora parziali, ecc.) |
| CODEX_OWNED_IN_PROGRESS | 1 (`RM-PR-07`) |
| NOT_STARTED | 12 |
| IN_PROGRESS | 0 |

La GitHub PR #13 ha chiuso come **COMPLETED** `RM-PR-13` e `RM-PR-17` sul perimetro CSV già materializzato. Questa PR #14 avanza `RM-PR-04` (checkpoint/lock/ripristino dell'orchestratore) ma lo lascia **PARTIALLY_COMPLETED** (ripristino da ambiente vuoto su artefatti Drive reali e subentro Parquet MASTER ancora da dimostrare). `RM-PR-49` resta **NOT_STARTED** (nessuno scheduler quotidiano e nessuna GitHub Action operativa; i template restano in `docs/ci-workflows/`). Non chiude `RM-PR-15`. `RM-PR-09` resta **PARTIALLY_COMPLETED** (Parquet 1/437; Token `/matches-ai-pregame` in attesa). I conteggi restano: COMPLETED 7, PARTIALLY_COMPLETED 30, CODEX_OWNED_IN_PROGRESS 1, NOT_STARTED 12.

## Tracce parallele

- **PL-8:** formalizzazione ROADMAP MASTER V6, mergiata come GitHub PR #10 allo SHA `0e8594fc9455d40bb70a4106b0486a5987f51605`.
- **PL-9:** dizionario, DW CSV, riconciliazione anomalie, registro gap — mergiata come GitHub PR #11 allo SHA `73d980920a400ea3dadc9cef21f9efd963520962`.
- **PL-10:** profili incrementali, anti-leakage, primo benchmark scientifico, espansione catalogo — mergiata come GitHub PR #12 allo SHA `0118725037cb518dfffc9f007666a5c53c9927c3`.
- **RM-PR-13 / RM-PR-17:** motore alias non distruttivo e motore PIT — mergiata come GitHub PR #13 allo SHA `26beed8bf850a147688885c6efc0a123e84379a3`.
- **PL-14 / t432u:** orchestratore centrale PRE-MATCH — questa PR (GitHub PR #14). Il Benchmark V2 (gate scientifici sulla V1) atterrerà come GitHub PR #15 da workspace isolato.

Vincoli invariati: zero chiamate API senza motivazione, zero scritture sul MASTER Parquet, solo PRE-MATCH, nessun acquisto, nessuno scope workflow committato in `.github/workflows/`.

## Cosa questa istantanea non dichiara

- Non dichiara il Parquet 100% certificato, né un census dei 437 file.
- Non dichiara l'API Premium testata o sostitutiva di sito/Token/Parquet.
- Non dichiara `/matches-ai-pregame` osservato.
- Non dichiara i 136 componenti scientificamente certificati, né superiorità rispetto a Futodds.
- Non dichiara la riconciliazione inter-fonte CSV/Parquet/API (`RM-PR-15`) completata.
- Non dichiara identità di club omonimi (stessa stringa in paesi diversi) come risolte.
- Non dichiara i timestamp delle probabilità storiche Futodds verificati dopo il kickoff.

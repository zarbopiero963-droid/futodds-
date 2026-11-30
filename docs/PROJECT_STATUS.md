# Stato di progetto verificato — FUTODDS PRE-MATCH

**Istantanea di ground-truth**, non una checklist manuale. Aggiornare a ogni traguardo verificato.

- **Fuso orario:** Europe/Rome (CET, UTC+1).
- **Istantanea al:** 2026-11-30 13:23:54 Europe/Rome (CET, UTC+1)
- **Branch di formalizzazione roadmap:** `docs/roadmap-prematch-v6` (non è `main` finché questa PR non è mergiata).
- **`main` al momento della formalizzazione:** `7e2a83578262b0347bcaa4c47b724e8ac7988b0e` (GitHub PR #9 già mergiata).

## GitHub

| Voce | Stato verificato |
|---|---|
| GitHub PR #9 | Mergiata in `main` allo SHA `7e2a83578262b0347bcaa4c47b724e8ac7988b0e`. Foundation package, catalogo 511, matematica PRE-MATCH di base. |
| Issue #2 | Roadmap V5 storica; questa formalizzazione la aggiorna a ROADMAP MASTER V6 PRE-MATCH ONLY senza perdere i requisiti. |
| Issue #1, #3, #4, #5 | Fonti del catalogo 327 + 97 + 30 + 57 = 511 record di tracciabilità. |
| Issue #6, #7 | Warehouse Parquet e handover; Codex resta owner del MASTER. |
| Issue #8 | BETWATCH, progetto isolato, fuori da questa roadmap. |
| Roadmap IDs vs GitHub | `RM-PR-01`…`RM-PR-50` non sono numeri di pull request GitHub. |

## Dati

| Voce | Stato verificato |
|---|---|
| CSV MASTER | **25/25 MASTER_PASS**, `COMPLETED_DRIVE_VERIFIED` il 30/11/2026 alle 12:35:55 Europe/Rome (CET, UTC+1). 742 CSV giornalieri, **272.119** righe, **545** campi originali, intervallo 2024-11-11..2026-11-30. 0 anomalie di parsing, 0 drift di schema, round-trip SHA-256 per riga 100% PASS. Pipeline e lock indipendenti da Codex. |
| Anomalie CSV conservate | Gap 2024-11-01..10 (pre-inizio effettivo dell'archivio vs 2024-11-11); buco 2026-10-11..2026-10-18; 706 collisioni (date, time, home, away); 335 collisioni `id_betfair`; squadre TBC; season anomale. |
| Benchmark streaming | Box Linux 8 vCPU / 15,6 GB: 2,80 s. VPS Windows 2 vCPU / 4 GB: 6,80 s, picco RAM 90,86 MB, spill 0. La VPS non è inutilizzabile in streaming; l'ambiente Linux resta prioritario. |
| Parquet MASTER | **11/437** dichiarati MASTER PASS alla ricognizione (2,52%), **CODEX_OWNED_IN_PROGRESS**. Grok non scrive lock/checkpoint MASTER. Anomalie documentate in sola lettura (16/09/2025 per riferimento, `ingest_state.json` incoerente, indici duplicati, prodotti legacy). |
| API Free | Collaudo **34/100** il 30/11/2026 (12:36–12:39 CET). **66 residue**. Premium non acquistato e non testato (`403` su alcuni endpoint gated; CSV via API Key `401`). Nessuna nuova chiamata in questa formalizzazione. |

## Catalogo scientifico 511 — audit retroattivo PR #9

I 54 test della GitHub PR #9 **non** certificano scientificamente i 53 componenti.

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

Quattro livelli di avanzamento oggi: (1) codice implementato su 53 slot; (2) matematica verificata su sintetici per 53 slot; (3) test su dati reali: 0; (4) validazione scientifica fuori campione: 0.

## Roadmap V6 — conteggio stati (ID di piano, non PR GitHub)

| Stato | Quante roadmap PR |
|---|---|
| COMPLETED | 1 (`RM-PR-06` CSV LOSSLESS) |
| PARTIALLY_COMPLETED | 25 (fondazione PR #9 + audit/API/dizionario parziali) |
| CODEX_OWNED_IN_PROGRESS | 1 (`RM-PR-07`) |
| NOT_STARTED | 23 |
| IN_PROGRESS | 0 |

Checklist manuale 0/50 della bozza owner **non** è lo stato verificato: diversi item sono già parziali o completati come sopra.

## Tracce parallele attive (non bloccate da questa PR documentale)

- **PL-8** (questa): formalizzazione ROADMAP MASTER V6.
- **PL-9**: dizionario universale delle quattro fonti (schema già in repo; censimento integrale ancora aperto).
- **PL-10**: Data Warehouse PRE-MATCH e riconciliazione anomalie sulle 272.119 righe (contratti schema già in repo; popolamento aperto).

Vincoli invariati per le tracce parallele: zero chiamate API senza motivazione, zero scritture sul MASTER Parquet, solo PRE-MATCH, nessun acquisto.

## Cosa questa istantanea non dichiara

- Non dichiara il Parquet 100% certificato.
- Non dichiara l'API Premium testata o sostitutiva di sito/Token/Parquet.
- Non dichiara i 53 componenti scientificamente validati, addestrati o calibrati.
- Non dichiara il sistema superiore a Futodds.

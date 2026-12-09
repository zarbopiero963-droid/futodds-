# FUTODDS

> Stato della bozza #43, non di main: [3 certificazioni deterministiche al confine libreria/QA](https://github.com/zarbopiero963-droid/futodds-/issues/60#issuecomment-7551238612), ciascuna sul proprio SHA verificato. Nessuna certificazione di previsione o produzione.

> Stato verificato: 7/21 fasi V6 integrate. Una sola PR attiva (#43); conteggio scientifico e integrazioni non coincidono. Registro, schede di esecuzione e handover: [MASTER CONTROL #60](https://github.com/zarbopiero963-droid/futodds-/issues/60). Questa nota non dichiara integrate evidenze ancora in bozza.

> Batch 3 (t460u, in corso): stato corrente del catalogo e dettaglio per slot in [docs/science/verification/BATCH3_PROGRESS.md](docs/science/verification/BATCH3_PROGRESS.md) (generato da `scripts/update_catalog_batch3.py`); IMPLEMENTED ≠ TRAINED ≠ CALIBRATED ≠ SCIENTIFICALLY_VALIDATED; slot LIVE solo `LIVE_ONLY`, mai collegati alla pipeline PRE-MATCH.

Repository privato per codice, formule, documentazione, test e procedure del progetto Futodds (PRE-MATCH).

## Punto di ingresso per qualsiasi agente

Non è richiesta una VPS personale. Si riprende da GitHub + Google Drive.

- Leggere [AGENTS.md](AGENTS.md) e [docs/AGENT_HANDOVER.md](docs/AGENT_HANDOVER.md) prima di operare.
- Stato verificato: [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md).
- Roadmap ufficiale: [docs/ROADMAP_PREMATCH_V6.md](docs/ROADMAP_PREMATCH_V6.md) (`RM-PR-01`…`RM-PR-50`, da non confondere con i numeri delle PR GitHub).
- Consultare [docs/drive-map.json](docs/drive-map.json): mappa degli ID persistenti Google Drive. GitHub conserva codice e specifiche; Drive conserva originali, prodotti MASTER, manifest, checkpoint e modelli. Non caricare dataset o segreti su GitHub.

## Dati e stato (verificato)

- CSV PRE-MATCH: audit lossless CSV_MASTER completato il 30/11/2026 alle 12:35:55 Europe/Rome (CET, UTC+1): **25/25 ZIP MASTER_PASS**, 742 CSV giornalieri, 272.119 righe, 545 campi originali, intervallo 2024-11-11..2026-11-30. Pipeline indipendente dai checkpoint Parquet MASTER di Codex. Il fornitore ha chiarito che 2022–2023 non sono scaricabili dal sito.
- Parquet minuto per minuto: archivio originale dal 16/09/2025; **11/437** dichiarati MASTER PASS alla ricognizione, elaborazione in corso da **Codex**. Non scrivere sui lock/checkpoint MASTER.
- API Free: collaudo 34/100 il 30/11/2026; 66 residue quel giorno; Premium non acquistato. Chiave solo in `FUTODDS_API_KEY`.
- Catalogo 511: **273 IMPLEMENTED / 194 CATALOGUED / 44 UNRESOLVED** (stessi 44 ID UNRESOLVED). I 137 slot aggiunti da questa integrazione (PL-15 / science catalog batch 2) hanno unit test e HARD test indipendenti (45 anche `REAL_DATA_TESTED` su righe warehouse); **nessuno** di essi è TRAINED, CALIBRATED, INTEGRATION_TESTED o SCIENTIFICALLY_VALIDATED. 9 slot restano TRAINED e `OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION` con artefatto `docs/benchmark_walkforward_v2.json` (V1 SUPERSEDED; metriche OOS misurate, **non** superiorità vs Futodds, `scientifically_validated_oos` = 0). I 54 test della GitHub PR #9 (SHA `7e2a8357`) non certificano i 53 componenti di fondazione; la PR #11 (SHA `73d980920a400ea3dadc9cef21f9efd963520962`) non li ha certificati scientificamente. Le discrepanze note PL-16 (Shin 220/PB17, ZIP slot 6, skewness/kurtosis vs SciPy) restano non certificate e non sono state ritoccate.
- PRE-MATCH prima del LIVE. Nessuna certificazione scientifica implicita nella normalizzazione o nel codice di fondazione.
- Betwatch e TXODDS sono progetti indipendenti, fuori dalla cartella FUTODDS. MatchPilot e Pickfair restano isolati.

## Software

Package Python `futodds` (`src/futodds`), test in `tests/`, dipendenze in `requirements.lock`.

- `ingest/` — audit lossless CSV; helper schema/lineage Parquet in streaming; i writer MASTER Codex non vanno invocati da questa pipeline.
- `warehouse/` — contratti dei registry (MATCH, TEAM, LEAGUE, …).
- `reconcile/` — proposte di identità (mai equivalenze assunte) e piano anomalie Parquet in **sola lettura**.
- `api_client/` — ledger delle 100 richieste e client HTTP. La chiave si legge solo da `FUTODDS_API_KEY`.
- `science/` — catalogo 511, matematica PRE-MATCH, indicatori e motori di mercati derivati dalla score matrix.
- `profiles/` — profili incrementali leak-free di squadre e campionati.
- `benchmark/` — audit temporale, precertificazione anti-leakage e walk-forward OOS.
- `identity/` — facade tipizzata sui namespace PL-9 (`futodds.warehouse.identifiers`).
- `engines/prematch.py` — facade. I nove slot misurati nel walk-forward sono TRAINED+VALIDATED con artefatto; gli altri restano `NOT_TRAINED` / `NOT_VALIDATED`. Nessun uso con denaro reale.
- `orchestrator/` — pipeline PRE-MATCH centrale (`python -m futodds.orchestrator` / `make orch-run-all`). Idempotente, incrementale, riprendibile. Destinazione Parquet isolata; i writer MASTER Codex non vengono invocati.

## Test

Vedi [docs/TESTING.md](docs/TESTING.md).

```bash
python -m venv .venv-futodds
source .venv-futodds/bin/activate
pip install -r requirements.lock
pip install -e ".[dev]"
make test-fast
python -m futodds.orchestrator --help
make orch-dry-run
```

## Documentazione chiave

- [docs/ROADMAP_PREMATCH_V6.md](docs/ROADMAP_PREMATCH_V6.md)
- [docs/ACCEPTANCE_CRITERIA.md](docs/ACCEPTANCE_CRITERIA.md)
- [docs/PR_MATRIX.json](docs/PR_MATRIX.json)
- [docs/DEPENDENCY_GRAPH.json](docs/DEPENDENCY_GRAPH.json)
- [docs/SCIENTIFIC_TRACEABILITY.csv](docs/SCIENTIFIC_TRACEABILITY.csv)
- [docs/AUTOMATION_ARCHITECTURE.md](docs/AUTOMATION_ARCHITECTURE.md)
- [docs/AUTOMATION_INVENTORY.md](docs/AUTOMATION_INVENTORY.md)
- [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md)
- [docs/PARQUET_MASTER_ANOMALIES_AND_RECONCILIATION_PLAN.md](docs/PARQUET_MASTER_ANOMALIES_AND_RECONCILIATION_PLAN.md)
- [docs/RECOVERY_FROM_EMPTY_ENV.md](docs/RECOVERY_FROM_EMPTY_ENV.md)
- [docs/UNIVERSAL_FIELD_DICTIONARY_SCHEMA.md](docs/UNIVERSAL_FIELD_DICTIONARY_SCHEMA.md)

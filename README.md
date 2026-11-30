# FUTODDS

Repository privato per codice, formule, documentazione e procedure del progetto Futodds.

## Punto di ingresso per qualsiasi agente
- Leggere [AGENTS.md](AGENTS.md) prima di operare.
- Consultare [docs/drive-map.json](docs/drive-map.json): mappa verificata degli ID persistenti Google Drive al 29/11/2026.
- Google Drive conserva originali, prodotti MASTER, manifest, checkpoint e modelli. GitHub conserva codice e specifiche; non caricare dataset o segreti.

## Dati e stato
- CSV PRE-MATCH: 2024, 2025, 2026. Audit lossless CSV_MASTER completato il 30/11/2026 alle 12:35:55 Europe/Rome (CET, UTC+1): **25/25 ZIP MASTER_PASS**, 742 CSV giornalieri, 272.119 righe, 545 campi originali, intervallo 2024-11-11..2026-11-30. Pipeline indipendente dai checkpoint Parquet MASTER di Codex. Il fornitore ha chiarito che 2022–2023 non sono scaricabili dal sito.
- Parquet minuto per minuto: archivio originale dal 16/09/2025; leggere inventario e checkpoint per stato reale.
- PRE-MATCH prima del LIVE. Nessuna certificazione scientifica implicita nella normalizzazione.
- Betwatch e TXODDS sono progetti indipendenti, fuori dalla cartella FUTODDS.

## Roadmap
Le issue esistenti sono il riferimento per catalogo scientifico, calcoli, indicatori, motori e warehouse. Non assumere che una voce catalogata sia una formula implementata o validata.

## Software tree (from `feat/foundation-and-science-catalog`)

Python package `futodds` (`src/futodds`), tests in `tests/`, pinned dependencies in `requirements.lock`.

- `ingest/` — lossless CSV ZIP audit; Parquet schema/lineage streaming helpers; Drive script provenance (Codex MASTER writers are listed and must not be invoked from this pipeline).
- `warehouse/` — registry contracts for MATCH, TEAM, LEAGUE, COUNTRY, SEASON, MARKET, SELECTION, FIELD_DICTIONARY, SOURCE_LINEAGE, DATA_QUALITY, PARTITION_MANIFEST.
- `reconcile/` — entity name proposals (never assumed equivalences) and a **read-only** Parquet MASTER anomaly / reconciliation plan.
- `api_client/` — 100-request budget ledger and HTTP client. The key is read only from `FUTODDS_API_KEY`.
- `science/` — 511-slot catalog (`catalog_511.json`), proprietary PRE-MATCH mathematics (Poisson, Dixon-Coles, bivariate Poisson, Negative Binomial, Elo, time-decay form, attack-defence, scoring rules, de-vigging) and a coherent market engine derived from the joint score matrix.
- `engines/prematch.py` — facade around the scientific library. Outputs are `NOT_TRAINED` / `NOT_VALIDATED`. No real-money use.

Further documentation:

- [docs/PARQUET_MASTER_ANOMALIES_AND_RECONCILIATION_PLAN.md](docs/PARQUET_MASTER_ANOMALIES_AND_RECONCILIATION_PLAN.md)
- [docs/RECOVERY_FROM_EMPTY_ENV.md](docs/RECOVERY_FROM_EMPTY_ENV.md)
- [docs/UNIVERSAL_FIELD_DICTIONARY_SCHEMA.md](docs/UNIVERSAL_FIELD_DICTIONARY_SCHEMA.md)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.lock
pip install -e ".[dev]"
pytest
```

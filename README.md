# FUTODDS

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
- Catalogo 511: 53 componenti tecnicamente implementati, 0 addestrati, 0 validati scientificamente, 44 UNRESOLVED. I 54 test della GitHub PR #9 (SHA `7e2a8357`) non certificano i 53 componenti.
- PRE-MATCH prima del LIVE. Nessuna certificazione scientifica implicita nella normalizzazione o nel codice di fondazione.
- Betwatch e TXODDS sono progetti indipendenti, fuori dalla cartella FUTODDS. MatchPilot e Pickfair restano isolati.

## Software

Package Python `futodds` (`src/futodds`), test in `tests/`, dipendenze in `requirements.lock`.

- `ingest/` — audit lossless CSV; helper schema/lineage Parquet in streaming; i writer MASTER Codex non vanno invocati da questa pipeline.
- `warehouse/` — contratti dei registry (MATCH, TEAM, LEAGUE, …).
- `reconcile/` — proposte di identità (mai equivalenze assunte) e piano anomalie Parquet in **sola lettura**.
- `api_client/` — ledger delle 100 richieste e client HTTP. La chiave si legge solo da `FUTODDS_API_KEY`.
- `science/` — catalogo 511, matematica PRE-MATCH di base (non validata) e motore di mercati derivato dalla score matrix.
- `engines/prematch.py` — facade. Output `NOT_TRAINED` / `NOT_VALIDATED`. Nessun uso con denaro reale.

## Test

Vedi [docs/TESTING.md](docs/TESTING.md).

```bash
python -m venv .venv-futodds
source .venv-futodds/bin/activate
pip install -r requirements.lock
pip install -e ".[dev]"
make test-fast
```

## Documentazione chiave

- [docs/ROADMAP_PREMATCH_V6.md](docs/ROADMAP_PREMATCH_V6.md)
- [docs/ACCEPTANCE_CRITERIA.md](docs/ACCEPTANCE_CRITERIA.md)
- [docs/PR_MATRIX.json](docs/PR_MATRIX.json)
- [docs/DEPENDENCY_GRAPH.json](docs/DEPENDENCY_GRAPH.json)
- [docs/SCIENTIFIC_TRACEABILITY.csv](docs/SCIENTIFIC_TRACEABILITY.csv)
- [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md)
- [docs/PARQUET_MASTER_ANOMALIES_AND_RECONCILIATION_PLAN.md](docs/PARQUET_MASTER_ANOMALIES_AND_RECONCILIATION_PLAN.md)
- [docs/RECOVERY_FROM_EMPTY_ENV.md](docs/RECOVERY_FROM_EMPTY_ENV.md)
- [docs/UNIVERSAL_FIELD_DICTIONARY_SCHEMA.md](docs/UNIVERSAL_FIELD_DICTIONARY_SCHEMA.md)

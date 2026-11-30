# Test FUTODDS — livelli FAST / HARD / REAL DATA / FULL

## Comandi standard

Dal root del repository, con l'ambiente isolato (vedi [REPRODUCIBILITY.md](REPRODUCIBILITY.md)):

```bash
python -m venv .venv-futodds
source .venv-futodds/bin/activate
pip install -r requirements.lock
pip install -e ".[dev]"

make test-fast      # default locale e CI
make test-hard      # proprietà, stress numerici
make test-real-data # richiede dataset autorizzati su Drive
make test-full      # intera collezione disponibile
```

Pipeline operativa PRE-MATCH (t432u; vedi [AUTOMATION_ARCHITECTURE.md](AUTOMATION_ARCHITECTURE.md)):

```bash
python -m futodds.orchestrator --help
make orch-dry-run
make orch-run-all    # oppure --resume / --from-stage / --only
```

I test dell'orchestratore stanno nella tassonomia esistente: `tests/unit/test_orchestrator_*`, `tests/integration/test_orchestrator_*`, `tests/reproducibility/test_orchestrator_*` (HARD) e `tests/security/test_orchestrator_secrets.py`. Non è stata aggiunta una cartella fuori tassonomia.


Equivalenti pytest:

```bash
pytest -m "not hard and not real_data and not full"   # FAST
pytest -m "hard"                                      # HARD
FUTODDS_STRICT_DATA=1 pytest -m "real_data"           # REAL DATA certificazione
FUTODDS_STRICT_DATA=1 pytest                          # FULL certificazione
```

`make test-real-data` e `make test-full` esportano `FUTODDS_STRICT_DATA=1`. In quel modo i test `real_data` chiamano `pytest.fail` (fail-closed) se i dataset obbligatori PL-9 o PL-10 non sono presenti: una run di certificazione **non** può uscire 0 con quei test skippati. `make test-fast` resta veloce e self-contained su dati sintetici e non richiede `/workspace/futodds/dw_build/output/` né i Parquet di profili/benchmark PL-10. Una invocazione manuale di `pytest -m real_data` *senza* la variabile, su una macchina senza dataset, continua a fare skip pulito (non è una run di certificazione).

I test già presenti e **non marcati** appartengono al livello FAST. I marker sono dichiarati in `pyproject.toml` (`fast`, `hard`, `real_data`, `full`) con `--strict-markers`.

## I quattro livelli

| Livello | Cosa contiene | Dove gira | Cosa non prova |
|---|---|---|---|
| **FAST** | Unit test, contratti, catalogo, audit sintetici, coerenza roadmap, client API mock | Ogni PR, ogni push, qualsiasi agente senza VPS personale | Non prova proprietà estese, non usa dataset reali, non valida scientificamente |
| **HARD** | Hypothesis (property testing), stress numerici, identità lunghe, test di perturbazione anti-leakage su sintetici | `main` / nightly / manuale | Non sostituisce i test su dati reali né il backtest OOS |
| **REAL DATA** | Lettura controllata di partizioni CSV/Parquet/warehouse certificate, checksum SHA-256, conteggi, leakage su dati veri. `make test-real-data` è fail-closed | Manuale o FULL con dataset obbligatori presenti, mai nel CI FAST | Non equivale da solo a `SCIENTIFICALLY_VALIDATED` |
| **FULL** | Unione dei tre livelli più e2e di release, restore, security. Con `FUTODDS_STRICT_DATA=1` i dataset reali obbligatori devono essere presenti (`pytest.fail` altrimenti) | Release `PRE-MATCH 1.0`, `make test-full`, o `workflow_dispatch` | Resta soggetto ai gate di [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) |

Hypothesis sarà aggiunto a `requirements.lock` quando nasceranno i primi test in `tests/properties` (lavoro di `RM-PR-05` / laboratori). Non è una dipendenza oggi: non si aggiungono pacchetti non usati al lock.

## Tassonomia a 16 cartelle (`tests/`)

Cartelle scaffoldate (con `.gitkeep`); i 54 test della GitHub PR #9 restano dove sono per non romperne la raccolta. I nuovi test vanno nella cartella pertinente:

| Cartella | Uso |
|---|---|
| `unit` | Contratti e unità isolate non matematiche |
| `math` | Oracle e identità delle formule |
| `properties` | Hypothesis / invarianti |
| `numerical` | Stabilità numerica, bordi, overflow, precisione |
| `golden` | Fixture di regressione versionate (niente dati proprietari) |
| `integration` | Collegamenti fra moduli su dati toy o partizioni minime |
| `real_data` | Dataset Drive certificati, marker `real_data` |
| `regression` | Protezione da regressioni già osservate |
| `data_quality` | Conteggio righe, schema, anomalie, manifest |
| `leakage` | Perturbazione di cutoff, esiti futuri, shuffle temporale |
| `probability` | Coerenza di mercati e masse di probabilità |
| `calibration` | ECE, reliability, split di calibrazione |
| `backtesting` | Walk-forward, metriche OOS |
| `reproducibility` | Seed, checksum, replay di run |
| `security` | Redazione segreti, gitignore, rifiuto write MASTER |
| `performance` | Benchmark di streaming/memoria, non gate di accuratezza |

`tests/test_roadmap_v6.py` verifica la coerenza della roadmap V6 ed è FAST.

## Anti-leakage — test di perturbazione

Ogni suite che tocca feature o previsioni deve includere, quando il codice esiste, almeno:

1. Cutoff spostato dopo il kickoff → il test deve fallire se la pipeline accetta la feature.
2. Inclusione dell'esito o delle statistiche finali della partita target tra gli input → deve fallire.
3. Età/finestre negative o non causali → deve essere rifiutata (già presente per la forma in PR #9).
4. Shuffle dell'ordine temporale che rompe il PIT → deve essere rilevato.

Questi test vivono in `tests/leakage` e, su dati reali, anche sotto marker `real_data`.

## Schema di evidenza di un run riproducibile

Ogni run HARD, REAL DATA o FULL che produce un artefatto da citare in una PR deve salvare su Drive (non su Git, se contiene dati) un record con:

```json
{
  "run_id": "uuid",
  "utc_start": "ISO-8601",
  "timezone_report": "Europe/Rome (CET or CEST)",
  "git_sha": "full sha",
  "roadmap_id": "RM-PR-NN",
  "tier": "FAST|HARD|REAL_DATA|FULL",
  "command": "make test-hard",
  "python": "3.x.y",
  "requirements_lock_sha256": "...",
  "dataset_ids_drive": ["..."],
  "dataset_checksums": {"...": "sha256"},
  "seeds": [0],
  "pytest_counts": {"passed": 0, "failed": 0, "skipped": 0},
  "exit_code": 0,
  "notes": "no secrets"
}
```

I run FAST ordinari della CI non richiedono questo record, ma il log pytest e lo SHA del commit sì.

## Piano CI e scope `workflow`

Template in [ci-workflows/](ci-workflows/):

- `ci-fast.yml` — `pull_request` e `push` su `main`
- `ci-hard.yml` — `push` su `main`, cron nightly, `workflow_dispatch`
- `ci-full.yml` — `workflow_dispatch` e release

**Non sono installati in `.github/workflows/`**. Il token di push verificato il 30/11/2026 ha scope `gist`, `read:org`, `repo` e **non** ha scope `workflow`. Per installarli l'owner (o un admin) deve:

1. Aggiungere lo scope `workflow` al token / GitHub App usato per `git push` (PAT classico: checkbox "workflow"; PAT fine-grained: Workflows Read and write; GitHub App: `workflows: write`).
2. Non incollare e non committare il valore del token.
3. Aprire una PR successiva che copia i template in `.github/workflows/`.

Questo passo **non richiede una VPS personale**.

FAST CI non deve mai ricevere `FUTODDS_API_KEY`.

## PR #12 (PL-10) — profili, anti-leakage e walk-forward

Nuovi test nella tassonomia V6:

- `tests/math/test_new_components.py` — componenti scientifici aggiuntivi (FAST, sintetici).
- `tests/leakage/test_anti_leakage.py` — perturbazione del futuro su frame sintetici (FAST).
- `tests/unit/test_identity_typed_ids.py` — facade `futodds.identity` allineata a PL9-IDNS-001.
- `tests/unit/test_certification_fail_closed.py` — `pytest.fail` se manca un dataset obbligatorio in STRICT/FULL.
- `tests/real_data/test_precertification.py` — audit di precertificazione e dataset PL-10; fail-closed con `FUTODDS_STRICT_DATA=1` o `FUTODDS_CERT_MODE=FULL`.

I test REAL_DATA PL-10 cercano i prodotti in `FUTODDS_SCIENCE_OUTPUTS` (default `/workspace/futodds/science_bench/outputs`). Non sono committati su GitHub (i Parquet superano le dimensioni ammesse). I JSON/MD/TXT di report sì, in `docs/`.

## Audit onesto dei 54 test della GitHub PR #9

Quei 54 test sono FAST. Coprono contratti di catalogo, ingest sintetico, client API mock, schema warehouse, isolamento lock, e identità numeriche delle 53 funzioni già implementate. Non sono test HARD, non usano i 25 ZIP reali in CI, non fanno walk-forward, e **non** certificano scientificamente i 53 componenti. Dettaglio numerico in [PROJECT_STATUS.md](PROJECT_STATUS.md).

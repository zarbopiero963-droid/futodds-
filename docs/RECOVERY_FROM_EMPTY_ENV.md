# Recovery from an empty environment

This procedure reconstructs the FUTODDS software tree on a blank machine. It does **not** reconstruct the 10.6 GB Parquet archive or the 25 CSV ZIP originals — those live on Google Drive and must be read, never rewritten. It also does **not** consume Futodds Premium API requests and does not write Codex Parquet MASTER artefacts.

## 1. Prerequisites

- Python 3.11 or newer (3.12 / 3.13 are fine).
- `git` and, for GitHub writes, an authenticated `gh` or Git credential with access to `zarbopiero963-droid/futodds-`.
- Network access to GitHub. Google Drive access is required only when ingesting originals.
- Optional: the Futodds Premium API key, exported solely as the environment variable `FUTODDS_API_KEY`. Never put the key in Git, Drive, tickets or reports.

## 2. Clone and install

```bash
git clone https://github.com/zarbopiero963-droid/futodds-.git
cd futodds-
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.lock
pip install -e ".[dev]"
```

Pinned versions live in `requirements.lock` and are mirrored in `pyproject.toml`. Use an isolated virtual environment so this project cannot interfere with BETWATCH, TXODDS, MatchPilot or Pickfair.

## 3. Verify the installation

```bash
pytest
```

The suite must pass without an API key and without Drive credentials. A failure here means the empty-environment recovery is not complete.

A GitHub Actions workflow is not included in this branch (the pushing credential has no `workflow` scope). Until a workflow is added by a token that can write `.github/workflows`, run `pytest` locally as the acceptance check.

## 4. Configuration (no secrets in git)

```bash
cp .env.example .env
# export FUTODDS_API_KEY from the credential vault if an API call is authorised
# export FUTODDS_API_BUDGET_PATH to a local ledger path (default: ./api_budget_ledger.local.json)
```

The 100-request budget ledger is created on first use. It records method, URL, status and timestamps only. It must never store the key.

## 5. Restore pointers to data (do not copy originals into git)

Read `docs/drive-map.json` for persistent Google Drive folder IDs.

- Original Parquet archive, original CSV ZIP years, and MASTER products stay on Drive.
- Independent CSV work uses `FUTODDS DATA WAREHOUSE/CSV_MASTER` (IDs verified 30/11/2026).
- Codex Parquet MASTER lives under `PREMATCH_INTELLIGENCE/MASTER`. Do not write those folders from this pipeline.
- BETWATCH, TXODDS, MatchPilot and Pickfair remain separate projects.

To resume Parquet MASTER work, re-read `MASTER_LOCK.json` and `MASTER_CHECKPOINT.json` first and refuse to start if a foreign lock is active. That work is Codex’s responsibility unless a later owner mandate changes the split.

## 6. Scientific catalog

The packaged registry is `src/futodds/science/data/catalog_511.json` (511 traceability slots, not 511 certified formulas). Load it with `futodds.science.catalog.load_and_validate()`. The 44 unnamed IDs in the range 1–327 stay `UNRESOLVED`. Technical `IMPLEMENTED` does not mean `TRAINED` or `VALIDATED`.

## 7. What this recovery does not restore

- The 437 original Parquet files (~10.6 GB) and 25 monthly CSV ZIPs.
- Codex MASTER lossless products, checkpoints and locks.
- Trained model weights (the `MODELS` / `TRAINING` folders were empty at reconnaissance).
- Any API quota already consumed on another machine — reconcile ledgers by hand before spending requests.
- Secrets. If a key was ever written to a file in an old environment, rotate it; do not copy that file.

## 8. Proof of recovery

A recovered environment is demonstrated when:

1. `pytest` exits with status 0.
2. `python -c "from futodds.science.catalog import load_and_validate; c=load_and_validate(); assert len(c['slots'])==511"` succeeds.
3. No secret appears in the working tree (`git status` clean of `.env` and ledger files with keys).
4. Drive originals, if used, are opened read-only and checksummed, not overwritten.

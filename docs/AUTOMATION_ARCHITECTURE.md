# Architettura dell'automazione permanente PRE-MATCH (PL-14 / t432u)

L'intelligenza artificiale sviluppa e migliora il software. Una volta
versionato, **sono gli script** a eseguire il lavoro quotidiano. Qualsiasi
agente autorizzato (Grok, Codex, Claude Code, Cursor o successore) può
lanciare un singolo stage o l'intera pipeline PRE-MATCH da GitHub + Drive,
senza accedere alla VPS personale e senza riscrivere gli script.

## 1. Entrypoint

```bash
python -m futodds.orchestrator --help
python -m futodds.orchestrator --work-dir var/orchestrator --drive-mode local-mirror --mirror-root /path/to/mirror run-all
python -m futodds.orchestrator run-all --from-stage reconcile --resume
python -m futodds.orchestrator run-all --only ingest-csv,reconcile --dry-run
python -m futodds.orchestrator verify --strict-data --science-outputs /path/to/pl10
```

Equivalent Makefile targets are documented in `docs/MAKEFILE_PATCH.md`.

## 2. DAG ufficiale

```
sync-drive
   ├─ ingest-csv ──────────────┐
   └─ ingest-parquet ──────────┤
                               ▼
                           reconcile
                               ▼
                            build-dw
                               ▼
                         build-profiles
                               ▼
                         compute-science
                               ▼
                           train-eval
                               ▼
                        predict-prematch
                               ▼
                         publish-drive
                               ▼
                             verify
```

`run-all` esegue gli stage in quest'ordine (deterministico). `ingest-csv` e
`ingest-parquet` sono indipendenti dopo `sync-drive`; i file Parquet possono
essere elaborati in parallelo (`--workers`), ma la **promozione** resta
cronologica e transazionale.

Flag di `run-all`:

| Flag | Effetto |
|---|---|
| `--from-stage NAME` | Parte da quello stage (incluso), senza rieseguire i predecessori. |
| `--only a,b,c` | Esegue solo il sottoinsieme indicato, nell'ordine del DAG, senza espandere automaticamente le dipendenze. |
| `--dry-run` | Stampa il piano. Non scrive artefatti, checkpoint o lock. |
| `--resume` | Salta gli stage già `completed` il cui fingerprint di input (SHA-256) e il manifest di output sono invariati. Riesegue `running` / `failed`. |

## 3. Idempotenza, incrementalità, ripresa dopo un crash

- `CheckpointStore` (`state/checkpoint.json`) registra per ogni stage lo
  stato, il fingerprint degli input, il digest SHA-256 degli output e i
  percorsi prodotti. La persistenza è **atomica** (file `.tmp` nello stesso
  directory + `os.replace` + `fsync`). Un `.tmp` residuo non viene mai
  usato come ledger.
- `PipelineLock` (`state/orchestrator.lock`) è esclusivo, contiene pid /
  host / stage, rifiuta un secondo acquirer se il titolare è vivo, e ruba
  un lock **stale** (pid morto). I nomi `MASTER_LOCK.json` e
  `MASTER_CHECKPOINT.json` sono rifiutati (`CodexMasterWriteError`).
- Dopo un'interruzione a metà pipeline, `--resume` non duplica gli output
  (percorsi deterministici, sovrascrittura dello stesso file) e, a parità
  di input, produce lo stesso manifest SHA-256 della run pulita.

## 4. Trasporto Drive pluggable

`futodds.orchestrator.drive_sync`:

| Modo | Uso | Credenziali |
|---|---|---|
| `local-mirror` | Test, CI, agenti offline. Una directory fa da Drive. | Nessuna. |
| `google-drive` | API ufficiale. Client iniettabile. | Solo env: `GOOGLE_APPLICATION_CREDENTIALS` o `FUTODDS_DRIVE_CREDENTIALS_PATH`. Mai in git, log o report. |
| `mcp` | Ponte verso un connettore Drive MCP già autenticato dall'agente host. | Nessuna credenziale letta dall'orchestratore; nessuna sessione VPS. |

`diff_manifest` classifica i file remoti in added / changed / removed /
unchanged. `publish-drive` ricarica ogni artefatto e verifica il ripristino
**bit-esatto** (SHA-256); un mismatch fallisce in modo fail-closed
(`IntegrityError`, exit code 3).

## 5. Isolamento MASTER Codex e motori LIVE

- Target Parquet predefinito: `isolated`. `parquet_target=codex-master` e
  `allow_codex_master_write=True` sollevano `CodexMasterWriteError`.
- `refuse_master_write` e l'ispezione in sola lettura di `MASTER_LOCK.json`
  restano attive. Se il lock Codex è attivo, `ingest-parquet` si ferma.
- Nessun codice di motore LIVE è presente in questo package.
- Zero chiamate API Futodds, zero acquisti, zero accesso alla VPS personale.

## 6. Identità canoniche e profili point-in-time

- `internal_futodds_match_id` = `parquet.event_id` = `api.fixture_id`.
- `betfair_event_id` = `csv.id_betfair` = `api.id_betfair`.
- I due namespace non sono intercambiabili (correzione PL9-IDNS-001 /
  Gate 3). Le leghe usano `league_id` (`country` + `competition`), mai il
  solo nome della competizione.
- I profili ammettono un risultato storico solo se
  `result_available_at_utc < prediction_cutoff_utc` (Gate 1). Un timestamp
  meramente stimato non è dichiarato verificato.
- Le collisioni discordanti sono escluse dal sottoinsieme certificato; gli
  originali sono sempre conservati (Gate 4).

## 7. Come un agente successore riprende il lavoro

1. Clona `zarbopiero963-droid/futodds-` e installa le dipendenze di
   `pyproject.toml`.
2. Configura il trasporto Drive (`local-mirror` di un checkout Drive, oppure
   credenziali env / connettore MCP già autenticato).
3. Punta `--work-dir` a una directory **non** MASTER Codex.
4. Lancia `python -m futodds.orchestrator run-all --resume`.
5. Esegue `make test-fast` (e, in certificazione, `make test-hard` /
   `make test-real-data` / `make test-full` con `FUTODDS_STRICT_DATA=1`).
6. Legge `docs/AGENT_HANDOVER.md`, `docs/PROJECT_STATUS.md` e questo
   documento. Non serve la VPS personale e non serve riscrivere gli script.

## 8. Integrazione con la ROADMAP MASTER V6

Questa automazione **avanza** `RM-PR-04` (checkpoint, lock, manifest,
ripristino indipendente da Codex e dalla VPS) e **predispone** `RM-PR-49`
(aggiornamento automatico quotidiano / scheduler), senza dichiarare
`RM-PR-49` completato. I 511 slot scientifici, i gate MASTER LOSSLESS e i
vincoli PRE-MATCH ONLY restano invariati. I template CI restano in
`docs/ci-workflows/`; `.github/workflows/` non viene modificato.

Istruzioni puntuali di patch: `docs/ROADMAP_V6_AUTOMATION_PATCH.md` e
`docs/MAKEFILE_PATCH.md`.

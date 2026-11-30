# FUTODDS — handover autonomia (orchestratore persistente)

Documento per Codex, Claude Code, Grok, un operatore umano o qualsiasi IA autorizzata. Fonte di verità del codice: GitHub `https://github.com/zarbopiero963-droid/futodds-`. Fonte di verità dei dati: Google Drive (vedi `docs/drive-map.json`). Nessun segreto è committato in questo file.

Questo pacchetto (`python -m futodds.autonomy`) è indipendente dalle sessioni IA: coda persistente SQLite, stati `PENDING` / `RUNNING` / `PASS` / `FAILED` / `BLOCKED`, dipendenze, retry con backoff, mutex tra Parquet e addestramento pesante, guardie RAM/CPU/disco, report giornalieri e backup dei checkpoint. Non chiama alcuna API di IA, non scrive il MASTER Parquet Codex, non tocca BETWATCH, non attiva il LIVE.

## Limiti invalidabili

- Parquet **isolated** finché la PR #16 non è approvata e un record di handover non valida il gate (`FUTODDS_PARQUET_MODE=production` **e** `FUTODDS_PARQUET_PRODUCTION_AUTHORIZED=1` **e** record valido). In mancanza, il task `parquet_production` resta `BLOCKED`.
- I 44 slot UNRESOLVED restano UNRESOLVED.
- Nessuna spesa, nessuna chiamata OpenRouter, nessuna installazione su una VPS non autorizzata dall'owner.
- Non modificare task, servizi o cartelle di altre applicazioni sulla stessa macchina, salvo mandato esplicito e backup verificato.

## Variabili d'ambiente (solo nomi)

| Nome | Scopo |
|---|---|
| `FUTODDS_HOST_PROFILE` | `box`, `dedicated-vps`, `shared-vps` |
| `FUTODDS_AUTONOMY_WORKERS` | tetto worker (default 1; su VPS 4 GiB al massimo 2) |
| `FUTODDS_MIN_FREE_RAM_MB` | soglia di pausa, default `700` |
| `FUTODDS_MIN_FREE_DISK_MB` | soglia di pausa, default `2048` |
| `FUTODDS_CPU_PAUSE_PERCENT` | pausa se la CPU resta sopra questa soglia (default `70`) |
| `FUTODDS_CPU_WINDOW_SECONDS` | finestra di sostenimento CPU (default `30`) |
| `FUTODDS_PROCESS_PRIORITY` | `below_normal` oppure `idle` |
| `FUTODDS_ALLOW_HEAVY` | `1` per ammettere Parquet isolato / `train-eval` (mutex `heavy`) |
| `FUTODDS_SAFE_ONLY` | default `1` |
| `FUTODDS_PARQUET_MODE` | default `isolated` |
| `FUTODDS_PARQUET_PRODUCTION_AUTHORIZED` | richiesto, da solo non basta, per il takeover |
| `FUTODDS_HANDOVER_RECORD` | percorso del record di handover PR #16 |
| `FUTODDS_ORCH_DRIVE_MODE` | `local-mirror` / `google-drive` / `mcp` |
| `FUTODDS_ORCH_MIRROR_ROOT` | root dello specchio Drive locale |
| `FUTODDS_STRICT_DATA` | `1` per la suite FULL fail-closed |
| `FUTODDS_CERT_MODE` | `FULL` in certificazione |

Non committare valori. Le credenziali (Drive, GitHub, VPS) restano nel vault / nell'ambiente della macchina, mai nel repository.

## Installazione

```bash
git clone https://github.com/zarbopiero963-droid/futodds-.git
cd futodds-
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
```

Su Windows, venv dedicato (esempio autorizzato): `C:\pfbots\futodds\.venv`.

```bat
cd C:\pfbots\futodds
C:\pfbots\futodds\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## Comandi di avvio

Coda e un ciclo:

```bash
python -m futodds.autonomy --work-dir var/autonomy --repo-root . seed
python -m futodds.autonomy --work-dir var/autonomy --repo-root . status
python -m futodds.autonomy --work-dir var/autonomy --repo-root . run-once
python -m futodds.autonomy --work-dir var/autonomy --repo-root . report
```

Supervisore in primo piano (systemd, Task Scheduler o un wrapper `nohup` lo riavviano se muore):

```bash
python -m futodds.autonomy --work-dir var/autonomy --repo-root . --workers 1 supervise
```

Distaccato (setsid su Linux, processo detached su Windows):

```bash
python -m futodds.autonomy --work-dir var/autonomy --repo-root . start
```

Solo attività leggere, senza Parquet/training pesanti (profilo VPS 4 GiB):

```bash
python -m futodds.autonomy --work-dir var/autonomy --repo-root . --host-profile dedicated-vps --workers 1 --no-heavy supervise
```

Sul box Linux, con mutex pesante (Parquet isolato e `train-eval` non contemporanei):

```bash
FUTODDS_ALLOW_HEAVY=1 python -m futodds.autonomy --work-dir var/autonomy --repo-root . --host-profile box --workers 1 --allow-heavy supervise
```

Pausa / ripresa operatore: `python -m futodds.autonomy ... pause` / `resume`.

## Persistenza

### Linux (systemd)

Unità e timer in `deploy/autonomy/linux/`. Copiare su un host autorizzato (non sulla VPS personale senza mandato), adattare i percorsi, poi:

```bash
sudo cp deploy/autonomy/linux/futodds-orchestrator.service /etc/systemd/system/
sudo cp deploy/autonomy/linux/futodds-orchestrator.timer /etc/systemd/system/
sudo cp deploy/autonomy/linux/logrotate.conf /etc/logrotate.d/futodds-orchestrator
sudo systemctl daemon-reload
sudo systemctl enable --now futodds-orchestrator.service
sudo systemctl enable --now futodds-orchestrator.timer
```

### Linux senza systemd (tini come PID 1, niente cron)

```bash
chmod +x deploy/autonomy/linux/supervisor.sh
# in un setsid / nohup:
setsid deploy/autonomy/linux/supervisor.sh /percorso/futodds /percorso/futodds/var/autonomy </dev/null >/dev/null 2>&1 &
```

Il wrapper rilegge il supervisore Python se il processo muore. Heartbeat: `var/autonomy/state/heartbeat.json`. PID: `var/autonomy/state/supervisor.pid`.

### Windows (Task Scheduler)

Script: `deploy/autonomy/windows/install_task.ps1`. Registra **solo** il task `FUTODDS-Orchestrator` (AtStartup, riavvio su fallimento, priorità 7 / BelowNormal, `RestartCount=3`). Non tocca altri task. Eventuale segreto di logon letto a installazione dalla variabile d'ambiente `VPS_WINDOWS_PASSWORD`, mai scritto nel repo. Disinstallazione: `deploy/autonomy/windows/uninstall_task.ps1` (solo quel task).

Verifica di sopravvivenza consentita: terminare **solo** il processo Python FUTODDS e controllare che il task lo rialzi. **Non riavviare la macchina** come prova.

## Stato e checkpoint

| Cosa | Percorso |
|---|---|
| Coda SQLite | `var/autonomy/state/queue.sqlite` |
| Heartbeat | `var/autonomy/state/heartbeat.json` |
| PID supervisore | `var/autonomy/state/supervisor.pid` |
| Flag di pausa | `var/autonomy/state/PAUSE` |
| Log (rotazione interna 10 MiB × 5) | `var/autonomy/logs/` |
| Report Markdown+JSON | `var/autonomy/reports/` e specchio `var/autonomy/drive_mirror/reports/` |
| Backup checkpoint | `var/autonomy/backups/` e `var/autonomy/drive_mirror/autonomy_backups/` |
| Pipeline PRE-MATCH esistente | `var/autonomy/pipeline/` (usa `python -m futodds.orchestrator`) |

Comandi di stato:

```bash
python -m futodds.autonomy --work-dir var/autonomy --repo-root . status
# Linux
ps -fp "$(cat var/autonomy/state/supervisor.pid)"
# Windows (solo il task FUTODDS)
Get-ScheduledTask -TaskName FUTODDS-Orchestrator
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'futodds.autonomy' }
```

## Dipendenze e entrypoint

- Orchestratore PRE-MATCH già su `main` (`python -m futodds.orchestrator`): `sync-drive`, `ingest-csv`, `build-dw`, `build-profiles`, `train-eval`, `ingest-parquet` (isolato).
- Runner Parquet di produzione (`python -m futodds.parquet_master run`): solo dopo merge PR #16 e handover valido. Fino ad allora `BLOCKED`.
- `scripts/train_prematch_engines.py` e i moduli `futodds.engines.*` della branch di addestramento: `BLOCKED` finché non sono su `main`.
- Dipendenze Python: quelle di `pyproject.toml` (stdlib per la coda; nessun pacchetto IA).

## Ripristino

1. Clonare il repo, installare il venv, leggere questo file, `docs/AGENT_HANDOVER.md`, `docs/PROJECT_STATUS.md`.
2. Copiare `var/autonomy/state/` da Drive / dall'ultimo backup se si parte da un ambiente vuoto.
3. `python -m futodds.autonomy --work-dir var/autonomy --repo-root . status`
4. Avviare `supervise` o il servizio/task del sistema.
5. I task `RUNNING` con heartbeat scaduto tornano `PENDING` e vengono ripresi. I `BLOCKED` restano tali finché un operatore non fa `reset` o non arriva l'entrypoint/gate mancante.
6. Non toccare `MASTER_LOCK.json` / `MASTER_CHECKPOINT.json` Codex.

## Test

```bash
# dal venv del progetto
FUTODDS_STRICT_DATA=1 FUTODDS_CERT_MODE=FULL python -m pytest
```

I test dell'autonomia sono in `tests/unit/test_autonomy_*.py`, `tests/reproducibility/test_autonomy_resume_after_kill.py`, `tests/security/test_autonomy_secrets.py`.

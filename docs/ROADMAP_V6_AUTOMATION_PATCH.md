# Patch instructions for `docs/ROADMAP_PREMATCH_V6.md` (PL-14 / t432u)

Apply these edits when the orchestrator payload is integrated into the
repository (after PR #13 / the scientific-gate PR land on `main`, or in
the same GitHub PR that adds `src/futodds/orchestrator/`). Do not rewrite
the historical status of already merged PR.

## 1. New section (insert after «Indipendenza degli agenti», before the
authorization table, or as a new subsection at the end of that chapter)

```markdown
## Automazione operativa permanente (orchestratore centrale, t432u)

La ROADMAP V6 include l'automazione operativa completa delle pipeline
PRE-MATCH. Il software versionato su GitHub esegue il lavoro quotidiano;
gli agenti sviluppano e migliorano il software, non riscrivono gli script
a ogni esecuzione.

- Entrypoint: `python -m futodds.orchestrator` (target Makefile `orch-*`,
  vedi `docs/MAKEFILE_PATCH.md` e `Makefile.orchestrator.inc`).
- Architettura e comandi: [AUTOMATION_ARCHITECTURE.md](AUTOMATION_ARCHITECTURE.md).
- Inventario e consolidamento (nessuna duplicazione): [AUTOMATION_INVENTORY.md](AUTOMATION_INVENTORY.md).
- Stage ufficiali: `sync-drive`, `ingest-csv`, `ingest-parquet`,
  `reconcile`, `build-dw`, `build-profiles`, `compute-science`,
  `train-eval`, `predict-prematch`, `publish-drive`, `verify`, più
  `run-all --from-stage --only --dry-run --resume`.
- Ogni elaborazione è idempotente, incrementale, riproducibile e
  riprendibile dopo un'interruzione (checkpoint atomici, lock con
  rilevamento stale, fingerprint SHA-256, restore bit-esatto da Drive).
- Destinazione Parquet: area isolata. Il MASTER Parquet di Codex non è
  scritto. I motori LIVE restano vietati.
- Lo scheduler quotidiano e i GitHub Actions operativi restano
  `RM-PR-49` / `RM-PR-05` (workflow ancora in `docs/ci-workflows/` finché
  manca lo scope `workflow` del token). Questa automazione non dichiara
  `RM-PR-49` completato.
```

## 2. Update of `RM-PR-04` technical description (append, do not replace)

After the existing paragraph ending with «vietata qualsiasi scrittura su
MASTER_LOCK.json / checkpoint Parquet di Codex.», append:

```markdown
- **Aggiornamento t432u / PL-14:** l'orchestratore centrale
  (`src/futodds/orchestrator/`) generalizza il protocollo di checkpoint,
  lock, manifest SHA-256 e ripristino da ambiente vuoto (solo
  GitHub+Drive). Il ledger e il lock dell'orchestratore hanno nomi
  propri (`state/checkpoint.json`, `state/orchestrator.lock`) e rifiutano
  i percorsi riservati a Codex. Un crash/ripresa non tocca i lock Codex.
  Stato effettivo: l'avanzamento è materiale, ma `RM-PR-04` resta
  `PARTIALLY_COMPLETED` finché il ripristino da ambiente vuoto non è
  dimostrato su un checkout pulito con artefatti Drive reali e finché il
  subentro Parquet MASTER non è autorizzato dall'owner.
```

Do **not** change `actual_status` from `PARTIALLY_COMPLETED` to
`COMPLETED` in this patch alone.

## 3. Update of `RM-PR-49` technical description (append)

```markdown
- **Predisposizione t432u / PL-14:** i comandi permanenti
  `python -m futodds.orchestrator run-all --resume` e i target `orch-*`
  sono la base eseguibile dello scheduler quotidiano. `RM-PR-49` resta
  `NOT_STARTED` fino all'introduzione dello scheduler, del monitoraggio
  e dell'aggiornamento automatico dei modelli su ambiente autorizzato.
```

## 4. `docs/PR_MATRIX.json` / `docs/PROJECT_STATUS.md` / `AGENT_HANDOVER.md`

When the GitHub PR that lands this payload is opened, update those
documents in that same PR with the real SHA and test counts. Do not
invent a GitHub PR number or a merge SHA in this payload.

## 5. Explicit non-goals of this patch

- No change to `.github/workflows/`.
- No status promotion of scientific slots (`scientifically_validated_oos`
  remains 0; the nine previously OOS-evaluated slots stay pending
  temporal recertification until Benchmark V2).
- No claim of superiority versus Futodds.
- No Codex Parquet MASTER write and no LIVE engine work.

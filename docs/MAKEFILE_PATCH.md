# Makefile patch — orchestrator targets (t432u / PL-14)

Do **not** edit `.github/workflows/`. Append the following block to the
repository `Makefile` when this payload is integrated (after PR #13 / #14
land on `main`, or in the orchestrator PR itself).

The existing `test`, `test-fast`, `test-hard`, `test-real-data` and
`test-full` targets must remain unchanged.

```make
# ---------------------------------------------------------------------------
# Central PRE-MATCH orchestrator (ROADMAP V6 operational automation, t432u)
# Usage: python -m futodds.orchestrator <stage|run-all> [flags]
# ---------------------------------------------------------------------------
ORCH ?= python -m futodds.orchestrator
ORCH_WORK_DIR ?= var/orchestrator
ORCH_FLAGS ?= --work-dir $(ORCH_WORK_DIR)

.PHONY: orch-help orch-sync-drive orch-ingest-csv orch-ingest-parquet \
	orch-reconcile orch-build-dw orch-build-profiles orch-compute-science \
	orch-train-eval orch-predict-prematch orch-publish-drive orch-verify \
	orch-run-all orch-dry-run orch-resume

orch-help:
	$(ORCH) --help

orch-sync-drive:
	$(ORCH) $(ORCH_FLAGS) sync-drive

orch-ingest-csv:
	$(ORCH) $(ORCH_FLAGS) ingest-csv

orch-ingest-parquet:
	$(ORCH) $(ORCH_FLAGS) ingest-parquet

orch-reconcile:
	$(ORCH) $(ORCH_FLAGS) reconcile

orch-build-dw:
	$(ORCH) $(ORCH_FLAGS) build-dw

orch-build-profiles:
	$(ORCH) $(ORCH_FLAGS) build-profiles

orch-compute-science:
	$(ORCH) $(ORCH_FLAGS) compute-science

orch-train-eval:
	$(ORCH) $(ORCH_FLAGS) train-eval

orch-predict-prematch:
	$(ORCH) $(ORCH_FLAGS) predict-prematch

orch-publish-drive:
	$(ORCH) $(ORCH_FLAGS) publish-drive

orch-verify:
	$(ORCH) $(ORCH_FLAGS) verify

orch-run-all:
	$(ORCH) $(ORCH_FLAGS) run-all

orch-dry-run:
	$(ORCH) $(ORCH_FLAGS) run-all --dry-run

orch-resume:
	$(ORCH) $(ORCH_FLAGS) run-all --resume
```

Alternatively, keep the block in `Makefile.orchestrator.inc` and add a
single line to the root Makefile:

```make
-include Makefile.orchestrator.inc
```

`--from-stage`, `--only`, `--drive-mode`, `--mirror-root` and `--strict-data`
remain CLI flags and are not hardcoded in the Makefile.

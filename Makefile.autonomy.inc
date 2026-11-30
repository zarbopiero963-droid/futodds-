# Autonomous orchestrator (persistent queue + supervisor).
AUTONOMY ?= python -m futodds.autonomy
AUTONOMY_WORK ?= var/autonomy
AUTONOMY_FLAGS ?= --work-dir $(AUTONOMY_WORK) --repo-root .

.PHONY: autonomy-status autonomy-seed autonomy-run-once autonomy-report autonomy-supervise

autonomy-status:
	$(AUTONOMY) $(AUTONOMY_FLAGS) status

autonomy-seed:
	$(AUTONOMY) $(AUTONOMY_FLAGS) seed

autonomy-run-once:
	$(AUTONOMY) $(AUTONOMY_FLAGS) run-once

autonomy-report:
	$(AUTONOMY) $(AUTONOMY_FLAGS) report

autonomy-supervise:
	$(AUTONOMY) $(AUTONOMY_FLAGS) --workers 1 supervise

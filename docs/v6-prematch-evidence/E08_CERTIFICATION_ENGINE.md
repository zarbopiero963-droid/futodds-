# Scientific certification controller, first application #43

The controller is ordinary Python. It reads a SHA-256-pinned, reproducibly generated CI evidence ledger and the complete owner matrix, asserts 511 distinct IDs and exactly 135 for #43, exposes per-ID gate statuses, and chooses the registered family verification covering the most IDs still unobserved on real data. The subprocess adapter list is fixed; a ledger or Issue cannot inject commands. The controller does not push, trade, access the API, or change main.

- Calculation and independent reference checks are different gates. Exact independent reference readback may pass its gate. Named FAST/HARD/regression cases and scoped archival arithmetic are recorded as observations, not a PASS of the entire gate.
- For 16 reviewed pure formula contracts, training, calibration and OOS are N/A only for the standalone formula. The reason includes the exact Git blob. Other profiles are pending review; do not infer N/A. No training or predictive runtime operated here, nor has the generic authorization bridge for those jobs been enabled.
- Owned jobs and outputs are pinned to dataset, adapter, code and package versions. The single nonblocking owner-only lock prevents competing #43 jobs. A completed family receipt commits transactionally in SQLite and an identical process restart does not rerun it. Timeout is retryable; failed checks are retained as failed executions, never promoted. A broader existing observation (ID34) prevents the duplicate Serie A pilot by default. Rows, tests, and checks cannot be summed as unique fixtures between results.
- Index CSV is a projection; full gate reason text is emitted by the CLI JSON. A populated register is not certification. To certify any ID, all applicable gates, integration, and independent final review must actually be closed. This first adapter set is E08 only (not autonomous execution coverage for all 511). Future PR policies and independent validators plug into the same inventory and receipt conventions.

## Run

Generate the exact ledger following E08_LATEST_GATE_READBACK.md. In a separate immutable extraction of the reviewed scientific candidate, put the `src/futodds` tree, the formula contracts, and the three registered real-data scripts from that candidate. The worker verifies every tracked Python source, contract and adapter against immutable Git objects before execution.

```bash
PYTHONPATH=scripts/e08_master_control python scripts/e08_master_control/certification_controller.py \
  --ledger /private/e08-ledger.json --ledger-sha256 REVIEWED_LEDGER_SHA \
  --ci-candidate REVIEWED_CI_MERGE_SHA --ci-pr-head REVIEWED_PR_HEAD_SHA \
  --owners docs/COMPONENT_OWNERSHIP.csv --owners-sha256 REVIEWED_OWNER_MATRIX_SHA \
  --git-repo . --immutable-source /private/pinned-e08-tree \
  --parquet /private/authorized.parquet --data-sha256 REVIEWED_DATA_SHA \
  --state /private/pr43-state --max-jobs 2
```

Add the reviewed manifest `--observations docs/v6-prematch-evidence/E08_EXISTING_REAL_OBSERVATIONS.json --observations-sha256 REVIEWED_MANIFEST_SHA` to route previously observed IDs. The manifest is trusted only for scoped observations, not for closing any gate. For the published run those IDs were 1, 2, 8, QR04, 20–25 and 34. Use `--max-jobs 0` for registry/readback without executing adapters.

Validation: 8 controller unit tests; real Serie A family runs in exact nominated source; independent ID34 whole-PL10 stage and 4 targeted tests. No real LIVE application or main merge. ID34 compatible scored rows have provisional local identities; recorded HT/FT, not provider event timestamps or regulation certification. Production originals and raw rows are not in the register.

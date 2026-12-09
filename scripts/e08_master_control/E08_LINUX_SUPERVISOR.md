# Offline E08 supervisor for Linux (not deployed)

This is an isolated QA wrapper, not the production worker, scheduler,
certification gate, or routine command for Agent37. Its current host may have
no service manager. An authorized system timer/service may later call the
CLI, on a separate Linux host with a persistent owner-only state volume;
this change never installs or enables one.

Supply an **already reviewed**, immutable exact-candidate offline plan,
its independently held SHA-256, and the independent SHA-256 pins of the
unchanged adjacent runner, batch, and certificate modules. A caller-supplied
digest is integrity evidence, not proof of approval or GitHub provenance.
The wrapper does not approve selectors, discover jobs, choose new work,
fetch sources, run training, contact Drive, promote evidence or claim a gate.
Use only trusted reviewed source and tests; run in a separate network-denied
and resource-bounded service if provisioned. Do not pass production state or
an unreviewed mutable checkout.

```sh
python -B scripts/e08_master_control/e08_linux_supervisor.py \
  --root "$REVIEWED_EXACT_CHECKOUT" --state "$PRIVATE_PERSISTENT_STATE" \
  --plan "$APPROVED_PLAN" --plan-sha256 "$APPROVED_PLAN_SHA" \
  --runner-sha256 "$RUNNER_SHA" --batch-sha256 "$BATCH_SHA" \
  --certificate-sha256 "$CERTIFICATE_SHA" --attempts 3 \
  --heartbeat 5 --backoff 10 --timeout 1800 --max-workers 1
```

- A second instance sees `BUSY_NO_DUPLICATE` (75); the inherited lock also
  persists if the supervisor dies while its reviewed child is active.
- `RUNNING`/`BACKOFF` heartbeat is freshness, not job progress or proof
  of service deployment. The checkpoint journal is separate from unchanged
  per-job JUnit and math evidence; restart never manufactures a result.
- Exit 0 means the **current plan is dry**: named tests completed or existing
  receipts verified. New jobs require a separately reviewed plan and its pin.
  It does not mean all #43 jobs, LIVE, or release deployment are ready.
- Interrupted runner retries are finite and use persisted delay. Scientific
  failure, invalid receipt, malformed plan or pin mismatch blocks closed.
  Exit 2 should not be restarted endlessly by an outer service. Exit 75
  does not prove a running deployment; it may indicate another allowed QA
  invocation. Fixed read-only archive integration is separate.
- A supervisor SIGKILL can leave its child temporarily running with the same
  exclusive lock; wait for its natural completion or managed cgroup stop.
  Linux process-group stopping and atomic local filesystem semantics were
  tested only in QA. Remote filesystem locking, persistent platform service
  startup after host loss, systemd and 24-hour soak are not certified.

# E08 · Continuous drain of a pinned offline plan

This phase implements a bounded executor, not an H24 deployment. It validates
the plan digest and source/test fingerprints, keeps the single #43 lock,
conservatively chooses one or two local child processes and automatically
drains the next available task as soon as a slot is free. The local run selected
one worker because memory-limit headroom was not attestable. Independent
scientific agents separately ran scoped REAL and runtime probes in parallel.
Provider or release tests are not selected here.

The first approved plan for the 13 remaining isolated IDs produced 124
offline PASS observations in three grouped tasks. Second invocation replayed
the same receipts for all three jobs, checked permanent owner-only JUnit artifact
digests, and executed no new checks. A timeout is a retryable BLOCKED outcome;
a failed test is not a certification and does not stop independent jobs.
Receipt keys include pinned source files, candidate SHA, gate selection, Python,
dependency versions and runner bytes; changed relevant inputs require new work.
Scope is named offline evidence, not proof of all mathematical/real gate closure.

Call e08_offline_gate_runner.py with --root pointing at the verified immutable
checkout, --state a private persistent directory, and --plan and --plan-sha256
referring to an independently nominated plan. No model or package calls are
necessary for ordinary scheduling. The group certification evaluator still
requires exact candidate evidence and separately supplied independent approval.
Automatic scheduling of authenticated training or predictive/OOS jobs is not
enabled in E08. No production service is installed by this patch.

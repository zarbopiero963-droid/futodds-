# PR #43: exact-CI evidence by ID
Scope: 135 distinct assigned components (99 numeric IDs, 15 QR, 10 SD, 10 SP, 1 AN). The 135 are part of the 511, not additions.
This snapshot is CI merge candidate `e1a38c1d0436f84c680b1ccf2840db5ffdc3b66d`, PR head `0fe3a1b465da0a6bae7731ce40f32c219d5ca3b3`, from [run 48291541960](https://github.com/zarbopiero963-droid/futodds-/actions/runs/48291541960). It is not proof for a later candidate.
Artifact ID 16278776070 and the expected SHA-256 are in the adjacent pin file. The download SHA-256 and embedded JUnit hashes were checked; the registry and plan were checked against Git object IDs.

| Evidence level | IDs with exact evidence in this audit | IDs not yet evidenced at this level |
|---|---:|---:|
| Named independent references (synthetic) | 135 | 0 |
| Explicit FAST reference mapping | 39 | 96 |
| Explicit HARD reference/supplement mapping | 58 | 77 |
| Explicit regression reference mapping | 135 | 0 |
| Complete per-ID gate closure | 0 | 135 |

CI suites passed: reference 804, FAST 912, HARD 805, regression 2,761; suites overlap and are not additive. The narrower mapping counts verify exact registered modules, methods and parametrization counts; they do not count unrelated or marker-only tests. They do not represent losses from earlier broader audits. Property, mutation, stress, individual real-data qualification, integration, review and applicability remain OPEN in this CI ledger; OPEN does not mean no test exists. Independent descriptive real evidence is tracked separately (IDs 1, 2, 8, QR04, 20, 21, 22 on their own pinned execution). Neither reference checks nor real arithmetic certify a prediction.

Reproduce with Python:
```bash
python tools/v6_parallel_prep/e08_gate_ledger.py \
  --registry docs/v6-prematch-evidence/FORMULA_REGISTRY.json \
  --plan docs/ROADMAP_V6_EXECUTION_PLAN.md \
  --pin docs/v6-prematch-evidence/E08_CI_PIN_e1a38c1.json \
  --artifact /path/to/authorized-workflow.zip --index /tmp/e08-index.csv
```
For another run, extract independently checked SHA/blob/artifact pins. No pre-filled PASS, no change to Git state or production. The old built-in pin still regenerates the historical ledger.

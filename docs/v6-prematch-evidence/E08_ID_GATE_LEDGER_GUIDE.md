# E08 per-ID gate ledger — exact candidate, not gate closure

Scope: #43 candidate `cd2fad5a54c91d8d042925c06c06b8cb0ca237fd`;
tree `54d494ac5d6cf0540e35191dac7f56c0b09ec0be`; PR head
`8eeab19290ae39432a5962774087fe02152a9184`.
Input: exact registry and plan Git blobs plus GitHub Actions artifact
`16192443401`, archive SHA-256 `c96d1ca606b60dc39dcffa9e27ed26cc1d2e3f5370b64bc91c87f88cc30fce56`
from [the candidate CI](https://github.com/zarbopiero963-droid/futodds-/actions/runs/48114957846).
No tests from candidate CI were re-run. Private suite evidence not available
inside this archive is not used to assign statuses.

The generator corroborates the exact test module, method, parameter
cardinality and successful named nodes in `reference.xml` for all 135
formula rows; it also checks the permanent report's per-ID proof, scope,
fingerprint and candidate SHA. **This is mathematical-reference evidence
only.** FAST, HARD and REGRESSION rows identify only exact registered
nodes observed in those records (plus the three exact HARD nodes already
anchored by the permanent crosswalk). A matching node is not a full per-ID
suite gate. Absence of a mapping does not prove a case was never run.

PROPERTY, MUTATION, STRESS, REAL DATA, integration and independent gate
review remain open per ID, as does review of tolerance, domain and
applicability. Triage reasons suggest what to review next, not automatic
`NOT_APPLICABLE` classifications. Historical labels are reproduced without
promotion: 55/122 routed to E08; 21 to E09, 26 E10, 2 E12 and 18 E15.
They are planning assignments, not evidence that the earlier verification
was executed or historical work closed. Zero complete per-ID gate closures
are asserted.

Rebuild against the exact candidate (registry + plan must come from its
pinned Git tree, and the archive from the corresponding workflow):

```bash
python tools/v6_parallel_prep/e08_gate_ledger.py \
  --registry docs/v6-prematch-evidence/FORMULA_REGISTRY.json \
  --plan docs/ROADMAP_V6_EXECUTION_PLAN.md --artifact PATH_TO_AUTHORIZED_CI_ZIP
PYTHONPATH=tools/v6_parallel_prep python -B -m unittest -v test_e08_gate_ledger
```

Add `--verify PATH_TO_LEDGER` to check a saved snapshot byte-equivalent
in JSON meaning. Neither command modifies Git or any production environment.

The compact 135-row index `E08_ID_GATE_INDEX_cd2fad5.csv` is a projection
of the exact result; per-ID named node counts can overlap. The full
canonical JSON (609,829 bytes, SHA-256
`ade8086fffca5a7b5c9fb37cd6e9d1aae4d1abce28ba61f3cef5ca856c6e182a`)
can be reproduced with the command above. Neither file closes an ID.

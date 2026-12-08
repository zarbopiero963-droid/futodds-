# FUTODDS V6 — Public-safe status projection

This read-only reporting draft reconciles all 511 catalog IDs against a pinned
scientific-status snapshot and a pinned dependency crosswalk. It does not import
the application, change any gate, execute model/oracle tests, update GitHub,
authorize any invocation, or access provider datasets.

Run the tool from a Linux checkout with Python 3.10+ and the four exact Git blobs.
For example (the crosswalk commit must be present in your local Git object store):

~~~bash
root=$(mktemp -d)
main=3d002e961d9004e39002d60457c148fca3f3bfa9
crosswalk=ac737a76efc88986317a935a31f76346d2a1a3da
git show "$main:docs/v6-prematch-evidence/SCIENCE_FIVE_STAGES.csv" > "$root/stages.csv"
git show "$crosswalk:docs/v6-prematch-evidence/E08_E21_DEPENDENCY_CROSSWALK.json" > "$root/crosswalk.json"
git show "$main:docs/v6-prematch-evidence/FORMULA_REGISTRY.json" > "$root/formulas.json"
git show "$main:tests/scientific/test_batch3b_independent_verification.py" > "$root/oracles.py"
python3 scripts/v6_public_status_projection.py \
  --stages "$root/stages.csv" --crosswalk "$root/crosswalk.json" \
  --formula-registry "$root/formulas.json" --lab-oracles "$root/oracles.py" \
  --select all
~~~

Selectors: all 511 IDs, QR/SP (25), QR/SP/SD (35), and scope-quarantine only
(I82/I83). The scientific lab decorator is a synthetic reference pointer, not a
claim that the test passed; SD02 is included in the projection without an oracle
pointer. Any row's stage status remains attributable to its pinned CSV version
rather than the current branch. In particular, work from a draft or a separate
preparation lane is not promoted, backfilled, or attributed to main.

- Implementation, unit/HARD/integration/real-data test evidence, mathematical
  evidence, predictive stages (including the recorded OOS flag), operational
  state, and Git integration status are separate. A test flag of NO is rendered
  as NOT_RECORDED, not as FAIL or proof the test was never run. Unknown and
  explicitly inapplicable values remain distinct. The projection attests no new
  per-ID scientific certification or per-ID merge.
- I82/I83 preserve their source-declared regime. The crosswalk discrepancy is
  surfaced as quarantine in both invocation lanes pending audited scope and
  point-in-time evidence. A projection row cannot enforce application behavior
  by itself.
- Input bytes are Git-blob verified, and duplicate/orphan IDs, source drift,
  unrecognized states, and a missing quarantine justification fail closed.
  Only selected status enums, IDs, phase information and pinned references are
  emitted. No formulas, unresolved free text, data, credentials or match
  metadata are emitted.
- A later revision should update the pins after verifying the exact main
  revision, reconcile any changed CSV enum consciously, and establish separate
  exact-candidate evidence gates before making a certification claim.

Tests: python3 tests/unit/test_v6_public_status_projection.py.

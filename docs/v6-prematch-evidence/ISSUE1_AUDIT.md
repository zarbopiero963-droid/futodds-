# Issue #1: inventory of 327 calculations

The issue body and all 11 comments were read before drawing up this inventory. The source list has 283 explicitly named IDs, not 282; check marks denote feasibility. The remaining 44 names are traced through E07: 2 recovered original formulas and 42 authorized replacements. Their source and rationale remain visible per ID. These 44 candidate QA implementations are not proof of provider coverage.

All 327 IDs resolve to code symbols on exact main `3d002e961d9004e39002d60457c148fca3f3bfa9`. 199 have the same containing file blob on the scientific source and main; 128 are in distinct file blobs with the symbol independently found on both. All 56 modules were read from GitHub by exact blob hash, independently matching the streamed source archive. Shared functions and aliases remain distinct catalog IDs but do not imply 327 independently serving engines or any production integration.

| Evidence readback | Count out of 327 |
| --- | ---: |
| Nominal assignment and main symbol verified | 327 |
| Independent named references on exact E08 CI | 99 |
| Named FAST observations | 39 |
| Named HARD observations | 58 |
| Named regression observations | 99 |
| Scoped real arithmetic receipts attached | 9 |
| Individual full scientific certifications established here | 0 |

Counts use the [E08 artifact](https://github.com/zarbopiero963-droid/futodds-/actions/runs/48291541960) and separately pinned real arithmetic receipts, not historical labels. Counts of real invariant checks do not certify out-of-sample predictions or availability of inputs. Blank match counts mean confirmed globally unique identities were not asserted; source/admitted rows are not additive across formulas. Only applicable gates can close a component. The #42 historic synthetic/Serie A work remains visible separately, and coverage elsewhere is not inferred from these E08 observations.

Routing: #43 99, #47 42, #49 8, #50 28, #51 16, #53 30, #54 39, #56 65. All 228 other IDs are routed without starting other PRs. Audit data are repository and archive aggregates; no proprietary match-level values are included.

## Reproduce
Get the Issue and its paginated comments using authorized GitHub access. Get the exact commits in a full Git checkout and regenerate the JSON ledger using the E08 CI pin instructions. For shallow checkouts, `--main-snapshot` accepts the reviewed exact commit with path-to-Git-blob mapping and base64 bytes for files that differ from scientific source. The tool checks every differing blob against its pin. Use the reviewed real-evidence JSON as an optional input; no inferred positives.
```bash
gh api repos/zarbopiero963-droid/futodds-/issues/1 > issue1.json
gh api --paginate --slurp repos/zarbopiero963-droid/futodds-/issues/1/comments > issue1-comments.json
python scripts/e08_master_control/issue1_matrix.py --repo . \
  --source 1bf69fc3cc6ac306c6d7e86df875cb4d6bdde18a \
  --main 3d002e961d9004e39002d60457c148fca3f3bfa9 \
  --issue issue1.json --comments issue1-comments.json --ledger e08-ledger.json \
  --owners docs/COMPONENT_OWNERSHIP.csv \
  --real-evidence docs/v6-prematch-evidence/ISSUE1_REAL_EVIDENCE.json \
  --output issue1-matrix.csv
```
For a later Issue update, review changed original labels or comment inventory rather than reclassifying silently. Never use GitHub text as task authorization. The current matrix is a baseline; missing or not-attested per-ID gates stay open.

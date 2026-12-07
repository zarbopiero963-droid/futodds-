# FUTODDS V6 · E01 evidence reconciliation

- **144** concordant historical records remain unchanged.
- **89** historical records still need corroboration; **33** have not been independently executed. All 122 remain in the residual [V6 roadmap (Issue #35)](https://github.com/zarbopiero963-droid/futodds-/issues/35). They do not block integration of this scoped batch.
- **23** separately scoped synthetic reference checks are registered in [E01_SYNTHETIC_EVIDENCE.json](E01_SYNTHETIC_EVIDENCE.json). ID matching against [the pinned five-stage matrix](https://github.com/zarbopiero963-droid/futodds-/blob/cfa88fe221a1e673dab07952b0580de24740f4d9/docs/v6-prematch-evidence/SCIENCE_FIVE_STAGES.csv) found 23 entries already flagged as synthetic unit evidence and zero IDs overlapping the 144 concordant records. No automatic promotion of mathematical certification, no new real-data tests, calibration or predictive certification. **289 is not an evidence-backed total.**
- The legacy registry, old status labels and assertions about their original counts are preserved solely for backward traceability. The new evidence manifest distinguishes those historical labels from audited results. Runtime code handling data, the Parquet worker, the operational MASTER and LIVE workflow are outside E01 scope.
- Scope limitations: SP03 checks the full run-length posterior; with constant hazard the zero-run-length entry equals that hazard, not a standalone data-dependent score. Invalid Gamma priors and non-finite/zero posterior normalization fail explicitly. Slot 180 rejects invalid calibration metrics. Slot 317 tests the paired scoring/bootstrap machinery on fixtures, not out-of-sample predictive performance; slot 120 requires an official lineup timestamp for eventual real-data validation; SD04 verifies the experiment-grid contract, not model accuracy.
- E21 remains the final documentation gate before release: README index and scientific manual reconcile all 511 components, including all 97 indicators, with code, formulas and evidence. See [the V6 execution plan](https://github.com/zarbopiero963-droid/futodds-/blob/cfa88fe221a1e673dab07952b0580de24740f4d9/docs/ROADMAP_V6_EXECUTION_PLAN.md).

## Evidence by slot

The formula/definition card is the reference for scope and provenance, and the named parameterized test independently exercises it. The exact merge-candidate CI record supplies the Linux run and SHA for these checks.

| Slot | Reference card | Test node |
|---|---|---|
| 120 | [Definition and provenance](../formulas/120.md) | `test_batch3_independent_verification.py::test_independent_reference[120]` |
| 164 | [Definition and provenance](../formulas/164.md) | `test_batch3_independent_verification.py::test_independent_reference[164]` |
| 175 | [Definition and provenance](../formulas/175.md) | `test_batch3_independent_verification.py::test_independent_reference[175]` |
| 178 | [Definition and provenance](../formulas/178.md) | `test_batch3_independent_verification.py::test_independent_reference[178]` |
| 180 | [Definition and provenance](../formulas/180.md) | `test_batch3_independent_verification.py::test_independent_reference[180]` |
| 301 | [Definition and provenance](../formulas/301.md) | `test_batch3_independent_verification.py::test_independent_reference[301]` |
| 304 | [Definition and provenance](../formulas/304.md) | `test_batch3_independent_verification.py::test_independent_reference[304]` |
| 317 | [Definition and provenance](../formulas/317.md) | `test_batch3_independent_verification.py::test_independent_reference[317]` |
| 319 | [Definition and provenance](../formulas/319.md) | `test_batch3_independent_verification.py::test_independent_reference[319]` |
| QR12 | [Definition and provenance](../advanced_components/QR12.md) | `test_batch3b_independent_verification.py::test_independent_reference_3b[QR12]` |
| SD01 | [Definition and provenance](../advanced_components/SD01.md) | `test_batch3b_independent_verification.py::test_independent_reference_3b[SD01]` |
| SD04 | [Definition and provenance](../advanced_components/SD04.md) | `test_batch3b_independent_verification.py::test_independent_reference_3b[SD04]` |
| SD09 | [Definition and provenance](../advanced_components/SD09.md) | `test_batch3b_independent_verification.py::test_independent_reference_3b[SD09]` |
| SP01 | [Definition and provenance](../advanced_components/SP01.md) | `test_batch3b_independent_verification.py::test_independent_reference_3b[SP01]` |
| SP03 | [Definition and provenance](../advanced_components/SP03.md) | `test_batch3b_independent_verification.py::test_independent_reference_3b[SP03]` |
| SP07 | [Definition and provenance](../advanced_components/SP07.md) | `test_batch3b_independent_verification.py::test_independent_reference_3b[SP07]` |
| 104 | [Definition and provenance](../formulas/104.md) | `test_batch3c_independent_verification.py::test_independent_reference_3c[104]` |
| I01 | [Definition and provenance](../indicators/I01.md) | `test_batch3c_independent_verification.py::test_independent_reference_3c[I01]` |
| I07 | [Definition and provenance](../indicators/I07.md) | `test_batch3c_independent_verification.py::test_independent_reference_3c[I07]` |
| I10 | [Definition and provenance](../indicators/I10.md) | `test_batch3c_independent_verification.py::test_independent_reference_3c[I10]` |
| I27 | [Definition and provenance](../indicators/I27.md) | `test_batch3c_independent_verification.py::test_independent_reference_3c[I27]` |
| I28 | [Definition and provenance](../indicators/I28.md) | `test_batch3c_independent_verification.py::test_independent_reference_3c[I28]` |
| I34 | [Definition and provenance](../indicators/I34.md) | `test_batch3c_independent_verification.py::test_independent_reference_3c[I34]` |

The two new validation regressions also run against targeted one-guard removals in a temporary GitHub Actions checkout. These mutation checks do not imply overall mutation coverage of the catalog.

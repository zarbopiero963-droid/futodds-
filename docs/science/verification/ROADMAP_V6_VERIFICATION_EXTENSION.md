# ROADMAP V6 extension — Master Scientific Formula Verification

Owner mandate `t443u`, documentation architecture `t445u`.
Generated 2026-11-30 Europe/Rome (UTC+1) by PL-16_BATCH1.

## Why this extension exists

A formula is not correct merely because it is implemented and a unit test
returns PASS. ROADMAP V6 already separated `IMPLEMENTED`, `TRAINED`,
`CALIBRATED` and `SCIENTIFICALLY_VALIDATED`. This extension adds a
**per-slot scientific dossier** and an **independent mathematical
verification** axis that cannot be satisfied by a circular self-oracle.

## Two certificates, never one

| Certificate | Question | Batch 1 outcome |
|---|---|---|
| Mathematical equivalence | Does the Python implementation match the published or laboratory equation, as checked against an *independent* reference? |  Executed for the pre-existing 136 slots (standard methods and documented lab identities). Discrepancies are recorded, not hidden. |
| Scientific / predictive validation | Does the component forecast well out of sample, calibrated, against independent benchmarks, on certified historical data? | **Not granted.** Nine historical OOS artefacts are `OOS_TESTED_SUPERSEDED` pending temporal recertification. `SCIENTIFICALLY_VALIDATED_OOS` remains empty. |

`UNIT_TESTED`, `HARD_TESTED` and `REAL_DATA_TESTED` are evidence *grades*,
not a scientific certificate.

## Integration into ROADMAP V6

1. **RM-PR catalog (511 slots).** This extension does not invent names or
   formulas for the 44 `UNRESOLVED` IDs and does not attribute reconstructed
   algorithms to the Futodds vendor.
2. **Implementation PRs (including Batch 2, 137 staged slots).** Newly
   implemented slots enter the registry as `NOT_YET_VERIFIED` or
   `SPEC_DOCUMENTED` until an independent math check is added. Batch 2
   symbols are listed so the later verification PR can be merged cleanly
   after PL-13 / PL-15 land; they are **not** treated as already verified.
3. **Validation PRs (RM-PR-39 / walk-forward).** Predictive OOS remains a
   separate promotion. A mathematically verified Poisson PMF can still be a
   poor predictor if λ is badly estimated.
4. **Documentation architecture (`docs/science/`).** Every slot has a card;
   the completeness validator is a merge gate.

## Verification method (mandatory)

For every applicable slot:

1. Record the original scientific source, DOI, or honestly mark
   `PENDING_LITERATURE_VERIFICATION` / `NONE_APPLICABLE`.
2. Record the full equation, variables, assumptions and domain.
3. Check equation ↔ code equivalence.
4. Use an independent reference (SciPy, sklearn-equivalent closed form,
   `mpmath` / analytic, or a from-scratch recode). **Never** generate expected
   values from the implementation under test.
5. HARD tests: edges, precision, stability, monotonicity, simplex constraints.
6. REAL DATA tests on certified CSV / Parquet — *future batches; not run here.*
7. Chronological OOS, calibration and independent benchmarks for predictive
   components — *future batches; not granted here.*
8. Distinguish standard, vendor-documented, proprietary-lab, architectural
   and unresolved provenance.
9. Re-examine previous implementations (136 in this batch; 137 Batch 2 next).
10. Persist evidence on GitHub (`docs/science/`) and Google Drive
    (`CSV_MASTER/AUDIT/SCIENTIFIC_FORMULA_REGISTRY`).

## Batch plan

| Batch | Scope |
|---|---|
| PL-16 Batch 1 (this document) | Infrastructure, 511-slot registry + cards, independent math verification of the 136 pre-existing implementations, audit findings, Drive mirror |
| Next | Independent verification of the 137 Batch 2 slots after they land on `main` |
| Later | Real-data tests, chronological OOS, calibration, literature completion for `PENDING_LITERATURE_VERIFICATION` sources |

## What this does not change

Codex MASTER, Futodds API, VPS, BETWATCH, TXODDS, MatchPilot and Pickfair
are out of scope. This work is documentation and verification only.

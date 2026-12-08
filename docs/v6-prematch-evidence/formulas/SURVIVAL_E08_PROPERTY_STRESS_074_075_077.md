# E08 — Supplemental scoped checks: 74, 75, 77

This supplements the per-ID Decimal and HARD numerical evidence; it does not duplicate or replace that evidence. Initial run: exact #43 source head `7ad572589de9b8f92b83eb7e20e8a670e162f815`, source blob `0ad34f619a316ff4b73b503243f608e47fd73b68`. Source and direct auxiliary module blobs verified; isolated Linux/Python 3.12 fixture overlay, not GitHub candidate execution.

| Slot | PROPERTY (named test) | Numerical STRESS (named test) | Targeted mutation |
|---|---|---|---|
| 74 | `test_slot_74_exponential_memoryless_and_time_unit_change`: composition of survival and event probabilities, pdf unit change | `test_slot_74_bounded_vector_hazard_stress`: 32,768 ages across 60+ binary orders, exact power-of-two change of time units | Time-squared cumulative hazard instead of linear time |
| 75 | `test_slot_75_weibull_hazard_power_and_time_unit_change`: doubling age multiplies h by 2^(k−1) and H by 2^k, unit-invariance and density scaling | `test_slot_75_bounded_vector_hazard_stress`: 32,768 ages, shape 2, yields finite/bounded CDF/survival and power-of-two scale transform | Hazard exponent k instead of k−1 |
| 77 | `test_slot_77_causes_permutation_and_split_merge`: permuting causes permutes CIF; splitting one hazard into two preserves summed mass | `test_slot_77_bounded_vector_and_cause_stress`: 32 dyadic causes × 8,192 ages, mass and monotonicity on all returned curves | Omitting total-rate normalization from cause share |

Baseline six named tests passed; the three explicitly injected faults were individually detected by the designated property. A mutant runs in a substituted in-memory module and cannot rewrite the actual source or modify the worker. That is narrow MUTATION evidence, not comprehensive mutation coverage. The vector checks are numerical stress only, not service performance, maximum data volume or H24 reliability. These identities apply to the mathematical functions; this packet contains no qualifying event/censoring history for REAL DATA, no provider/PIT/operational or predictive evidence, and no new certification or merge claim.

    PYTHONPATH=src python -B -m pytest -q -p no:cacheprovider tests/scientific/test_e08_survival_properties_stress.py
    PYTHONPATH=src python -B scripts/verify_e08_survival_property_mutants.py

The existing approved HARD/REGRESSION workflow invokes the fault injections through `test_e08_survival_targeted_mutants_rejected`. The entry point requires these three named detections as well as the [separate lifetime check for 76](SURVIVAL_E08_LIFETIME_076.md). No workflow permission, workflow byte, or security approval pin is modified.

Check candidate hashes before publishing any status; a different SHA requires rerun.

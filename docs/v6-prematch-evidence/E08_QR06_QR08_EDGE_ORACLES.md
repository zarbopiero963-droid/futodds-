# E08 — QR06–QR08: edge conditions and independent references

Scope: synthetic mathematical and numerical evidence; no historical-data validity, fitted-model promotion, PRE-MATCH integration, calibration or OOS claim.

| ID | Contract and reference | New independent evidence |
| --- | --- | --- |
| QR06 | Mixed count with a Gamma shape/rate intensity and a Poisson count over positive exposure; Greenwood & Yule (1920); Cox (1955). Do not compute rate/total by directly adding rate and exposure. | Closed rational mass for two independent geometric counts; equal extreme parameters and preserve a small representable geometric tail. |
| QR07 | Discrete-state HMM, initial, transition and emission masses must be in [0,1] and sum to one within 1e-9; accepted rounded masses are normalized before inference; symbols are integer-valued; Rabiner (1989), Viterbi (1967). Zero total sequence probability raises an explicit error. | Exact Fraction path enumeration with zero transitions/emissions allowed, a tiny but possible path whose raw probability underflows, and impossible/invalid input fixtures. |
| QR08 | Scalar linear Gaussian bootstrap particle filter; Gordon, Salmond & Smith (1993). Proposal propagation, Gaussian likelihood weights, population moments and multinomial resampling at every step. | Known two-point proposals independently solved by weighted moments and mean predictive density; extreme finite measurement variance; deterministic failure for all likelihoods collapsing. |

QR07 smoothing and Viterbi condition on the complete sequence supplied. In the future-symbol perturbation check, the posterior for the shared first symbol intentionally changes. These paths must not be used as live or PRE-MATCH point-in-time features without a separate filtering/as-of contract. QR08 yields filtered estimates, not deterministic exact Kalman outputs for arbitrary particle counts. No universal precision is claimed arbitrarily far into the tails: floating-point underflow to zero or fail-closed behavior are possible. QR06–QR08 reject complex inputs, including complex NumPy scalars and complex values held in object arrays, rather than silently dropping the imaginary part.

Existing Batch 3B references remain relevant: QR06 Gamma/Poisson integration and negative binomial match, QR07 exhaustive path check, QR08 an independent linear-Gaussian Kalman filter. New tests are complementary, not a second track of component promotion.

Targeted Linux: `PYTHONPATH=src python -m pytest -q tests/scientific/test_qr06_qr08_edge_oracles.py tests/scientific/test_batch3b_independent_verification.py tests/science/test_batch3b_unit.py tests/science/test_batch3b_hard.py -k 'QR06 or QR07 or QR08 or qr06_qr08'`. The new module also runs directly with `PYTHONPATH=src python tests/scientific/test_qr06_qr08_edge_oracles.py`. Exact-candidate CI and independent review remain separate release gates.

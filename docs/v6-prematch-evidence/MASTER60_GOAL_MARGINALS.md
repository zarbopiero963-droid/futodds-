# Automated real-data arithmetic: E08 ID24 and ID25
One column-projected Parquet pass admits the same provisional cohorts as the score-family runner. The same decoded rows supply both formulas. Each distinct rate is evaluated once per run; cached calls do not count as new comparisons. Rates are retrospective means of recorded goals, not features available before kickoff. Horizons are controlled test inputs, not claims about historical LIVE minutes. No forecasts, calibration, PIT or final certification.

ID24 verifies raw remaining-goal masses over five horizons (including zero and the cap). ID25 verifies truncated normalized marginal mass for Poisson, negative binomial and gamma-Poisson, on three support sizes. Independent Decimal recurrences do not call production probability helpers. Tests cover invalid input, zero means and two injected incorrect alternatives (temporal scaling missing and normalization missing).

```bash
PYTHONPATH=src python scripts/e08_master_control/e08_goal_marginals.py \
  --parquet /private/authorized.parquet --sha256 REVIEWED_DATA_SHA256 \
  --state /private/pr43-state
PYTHONPATH=src:scripts/e08_master_control python -m pytest -q \
  scripts/e08_master_control/test_e08_goal_marginals.py
```

The CLI checks the immutable model blobs and uses the existing owner-only workspace lock. Both results commit atomically as one receipt; an identical repeat returns REUSED. A change to input, exact formula blob, independent verifier, or cohort rules selects a different receipt; existing receipts are preserved. Recovery is at the family receipt boundary, not mid-cohort. No change to production inputs or the LOSSLESS worker.

# Team strength: local trend (41) and local level (42)

Source for the filtering framework: [Kalman, 1960, *A New Approach to Linear
Filtering and Prediction Problems*](https://doi.org/10.1115/1.3662552).
These are the repository's models, not supplier formulas. Test inputs are
finished observations in fixed chronological order, not data sources with a
point-in-time guarantee. This evidence does not certify training, calibration,
or predictive performance.

The observations satisfy (y_t = H x_t + v_t). The latent state
satisfies (x_t = F x_{t-1} + w_t). The independent errors have zero mean
and variances (R) and (Q); variance units are squared observation units.
For 42, (F=H=1) and a single process variance controls level changes.
For 41 the state contains level and per-observation slope:
(F=[[1,1],[0,1]]), (H=[1,0]) and (Q) is diagonal. NaN records
advance the model without adding an observation; infinity is not missing.

For predicted level variance (V), observation gain is (V/(V+R)),
retained prior weight is (R/(V+R)), and posterior level variance is
(VR/(V+R)). These expressions use ratios scaled by the larger variance
and avoid forming the variance sum/product or subtracting a rounded gain
from one. This matters when (V) and (R) are far apart, or their sum
would overflow while the posterior is representable. Predictive state
overflow is reported rather than silently stamping a finite result.

The independent oracle expresses the latent state and observations as
linear combinations of independent shocks, builds their entire covariance
for each short historical prefix, and conditions using an exact rational
linear solve. It does not use a Kalman recursion. Tests compare level and
variance (and the slope for 41), missingness, variance disparities and
prefix invariance. The tested tolerance is relative (3×10^{-14}), with
an absolute (10^{-15}) for means/slopes near zero and zero absolute
tolerance for reported variances. It does not guarantee every possible
extreme or full covariance precision.

Private historical smoke: pin PL-10 prepared Parquet to
`220cacece6a590d0b39e01d222a892aad09b71dba462dcbf7fb9127d1b88ebea`
and the anomaly table to
`a7c8217c7d43cc4120bff7c49b3509620c0ae8237ddab638692ab30d1f43fcf5`.
Use the E02 pilot column allowlist and eligibility filter for Italy Serie A,
order by kickoff, and assemble signed full-time goal gaps per team, one
observation from each team's perspective. All 645 admitted fixtures (1,290
observations, 25 teams) returned finite output and strictly positive level
variance in both filters. Check each team's first six observations against
the dense oracle (50 model-prefix comparisons, maximum absolute deviation
(3.331×10^{-16})). Replacing observations in each later half by values 17
higher did not change results for its earlier prefix. This is retrospective
function testing with fixed default variances, zero forecasts, no actual
publication-time provenance and no predictive or operational certification.
Aggregate JSON SHA-256:
`1fb3f29503faf9152e02bffb5c57f8d5468b106e0eecda2ffee22e0feaf3372b`.

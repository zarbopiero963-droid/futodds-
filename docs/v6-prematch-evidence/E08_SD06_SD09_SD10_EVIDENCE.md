# E08 · SD06, SD09 and SD10 numerical reference checks

**Candidate, not complete.** Local Linux synthetic evidence on the corrected
slices of PR #43 source head `fcd6d4099d3a649a26ea7c0be077840f9aa99ec5`.
No real-data, out-of-sample, fitted-model or production certificate.

- **SD06 — Variance sensitivity.** Saltelli/Jansen pick-freeze estimates
  for independent uniform inputs: first order
  `mean(fB * (fABi − fA))/V`, total
  `mean((fA − fABi)^2)/(2V)`. Centring is numerical, not a separate
  estimand. For `f(x,y,z)=x+2y` with independent U(0,1), the exact
  variance is `5/12`, both index vectors are `(1/5,4/5,0)` and the
  inert coordinate is exactly zero in the paired estimator. Relative variance
  and ratios use a common normalized response scale; returned physical variance
  is rescaled separately and must be representably positive. The 9e−162 fixture
  matches independent unit-scale ratios even though physical variance is
  subnormal. Invalid callbacks,
  nonrepresentable bounds and nonpositive/nonfinite variance fail closed.
  Monte Carlo indices are not clipped and uncertainty remains.
  Source: [Saltelli et al. (2010)](https://doi.org/10.1016/j.cpc.2009.09.018),
  as recorded in the existing SD06 registry.
- **SD09 — Fixed-cohort stress test.** Mean clipped negative log probability
  uses the caller's same labels on `X + noise * sd(X) * N(0,1)`; the
  reference is always the score on untouched `X`, even when the requested
  grid omits zero. This is a local lab method, not a supplier formula,
  general OOS test or proof of deterioration monotonicity. The independent
  test reconstructs the seeded Gaussian draw and clean log-loss separately.
  Column standard deviations use scaled moments before squaring; this preserves
  the seeded effect at feature scale 1e−200. Complex inputs are rejected rather
  than cast to a real part. Invalid class labels, probability outputs, levels and nonfinite scale or
  perturbations fail closed.
- **SD10 — Pearson grouped test.** For integer observed scores and fixed
  expected cell masses, statistic `Σ(O−E)^2/E` on accepted cells;
  `df = cells−1−fitted parameters`. Zero expected and positive observed
  is incompatible with the model specification, not a silently dropped
  cell. Sparse positive expected cells may be pooled once; the pooled
  expectation and every retained expectation must meet the specified
  lower bound, at least five. Input counts and their sum are checked exactly in
  the integer domain before binary64 expectations; 2^53+1 is rejected rather
  than rounded to 2^53. This is a conservative eligibility gate,
  not a guarantee of reference-distribution validity. No claim follows for
  data-dependent model/partition selection or exact small-sample testing.
  Hand oracle: observed `(55,35,3,7,0)`, expected `(50,40,4,3,3)`;
  after pooling the last three cells, statistic `1.125`, two degrees of
  freedom and survival `exp(-1.125/2)`.
  The former seeded Poisson `n=600` reference had pooled expected mass
  below five and is retained explicitly as a negative regression. A second
  case on the same theoretical distribution with `n=1700` has a supported
  pool and retains the independent SciPy statistic/p-value comparison.
  Source: [Pearson (1900)](https://doi.org/10.1080/14786440009463897),
  as recorded in the existing SD10 registry.

Local targeted JUnit: **51 PASS**: SD06 **16** (13 additive + 3 existing),
SD09 **22** (19 + 3), SD10 **13** (10 + 3). Complex scalar controls, including
the two seeds, are rejected before any real coercion. The modified SD10 independent
reference checks both the exact unsupported seeded case and supported
comparison within one test node.

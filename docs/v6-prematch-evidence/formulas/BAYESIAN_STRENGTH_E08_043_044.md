# Bayesian team strength and empirical pooling (E08 slots 43 and 44)

**43 — Gamma–Poisson posterior.** With pre-existing shape `a>0`, rate
`b>0`, observed nonnegative goals `g` and exposure `n`, the prior density
is proportional to `λ^(a−1) exp(−bλ)`, and the likelihood kernel is
`λ^g exp(−nλ)`. The posterior has shape `A=a+g` and rate `B=b+n`.
Its mean is `A/B`, variance `A/B²`, and the unit-exposure predictive variance
is `A/B + A/B²` by total variance. The dispersion coefficient in the
variance function `μ + αμ²` is `α=1/A`. The duration is in matches or
compatible units; noninteger effective counts use the same likelihood kernel.
The credible interval uses Gamma quantiles, checked independently for integer
shapes by inverting the finite Erlang CDF using Decimal. For finite stats that
produce unrepresentable summary values, the function raises an error rather
than returning infinity. Selected extreme rates are tested; underflow to zero
for arbitrarily tiny variances is not excluded.

**44 — pooled team rates.** A repository-specific moment estimator uses only
admitted groups (`n>=max(min_n,2)`). With at least three groups the prior
rate is their combined goals divided by combined exposure; the between-team
variance is reduced by the Poisson shot-noise estimate and the resulting
pseudo-count is bounded to [0.5, 1,000,000]. Below three admitted groups the
fallback is rate 1.2 and exposure 8. An explicit prior overrides the location,
not the estimated pooling strength. The output for team `i` is
`(goals_i+k×prior)/(n_i+k)`. With zero exposure and zero goals it inherits
the prior; its raw rate stays unobserved (NaN), not zero. The exact-rational
oracle separately computes sufficient moment sums rather than calling the
production shrinkage or method-of-moments helpers.

Sources for the statistical frameworks:
[Diaconis and Ylvisaker, 1979](https://www.cs.columbia.edu/~blei/fogm/2020F/readings/DiaconisYlvisaker1979.pdf)
and [Efron and Morris, 1975](https://doi.org/10.1080/01621459.1975.10479864).
Neither source is claimed to specify this repository's pooling floors or
fallback constants. The evidence covers numerical results and contracts,
not trained parameter quality, point-in-time availability, calibration or OOS.

## Private numerical check

Use the same pinned PL-10 and anomaly artifacts and Serie A eligibility
filter as in [slots 41 and 42](GAUSSIAN_STRENGTH_E08_041_042.md). Aggregate
signed-home/away association into unweighted per-team scored goals and fixture
counts (one appearance per team per match). On 645 matches, 25 teams and
1,290 team appearances, the maximum absolute difference in pooled rates was
`4.441e-16` against the rational sufficient-moment oracle. With fixed
Gamma(1,1) and the observed team counts, the maximum CDF error when independently
inverting the 2.5% and 97.5% bounds was `3.331e-16`. These are retrospective
aggregate numerical checks, not pre-match predictions, fitted performance,
calibration or PIT verification. No match/fixture rows published.
Aggregate SHA-256 `f91755981e672ae81cedba50fd8f27ca7f55b8e0a1a035498949bee37706b6c5`.

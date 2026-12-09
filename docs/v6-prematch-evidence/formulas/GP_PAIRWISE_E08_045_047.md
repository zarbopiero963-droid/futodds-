# E08 — 45–47: latent strength and pairwise probabilities

## 45 — Gaussian process with fixed hyperparameters

Time and length scale use the same units; prior mean and observation noise
standard deviation use rating units; kernel variance uses squared rating units.
Independent Gaussian observation errors are assumed. Latent covariance is
$K(t,u)=v\exp[-(t-u)^2/(2\ell^2)]$. The conditional Gaussian from
[Rasmussen & Williams, Algorithm 2.1](https://gaussianprocess.org/gpml/chapters/RW2.pdf)
uses the noisy training covariance $K_{tt}+\sigma^2 I$; the reported query
covariance is for the latent state, not for fresh noisy observations.

For $n$ replicated times, the reference conditions on the observation average:
posterior precision is $1/v+n/\sigma^2$, and the likelihood diagonalizes
into one common mode and $n-1$ independent contrast modes. The new tests
compare mean, covariance (including same-query off-diagonal), standard
deviation and log likelihood independently at named tolerances. The old
Batch 3 different-time reference remains; it is not counted again.
Nonfinite mean, unrepresentable noise variance and failed factorization
fail explicitly; there is no silent jitter. Conditioning is not certified
for arbitrarily ill-conditioned matrices or the full finite floating-point
range. No fitting of hyperparameters, availability cutoff, training or
predictive validity is attested here.

## 46 — Bradley–Terry pairwise probabilities

Positive strengths have common ratio-scale units. Independent exponential
races with rates $a,b$ give $P(a\text{ first})=a/(a+b)$.
See [Bradley & Terry (1952)](https://doi.org/10.2307/2334029). This is
the two-item marginal, not a simultaneous rank fit or a model of draws.
The implementation scales by the larger strength before summing and computes
both orientations directly. The Fraction oracle uses exact supplied floats,
including overflow, asymmetric tails and positive subnormal strengths.

## 47 — Thurstone Case V pairwise probabilities

If independent latent performances have equal normal noise $\sigma$ in
rating units, their difference has variance $2\sigma^2$. The win
probability is $\Phi((s_i-s_j)/(\sigma\sqrt2))$.
See [Thurstone (1927)](https://doi.org/10.1037/h0070288). The checks use
exact rational standardized differences and an erfc reference expression.
They cover overflow of the naive numerator/denominator, ties at 0.5,
complements and a nonzero Gaussian tail. They do not model match draws,
evaluate calibration, or cover accuracy over all finite floats.

## Evidence boundary

These are scoped mathematical/software checks. No target, fit, forecast,
timing provenance, or live/production applicability is promoted.

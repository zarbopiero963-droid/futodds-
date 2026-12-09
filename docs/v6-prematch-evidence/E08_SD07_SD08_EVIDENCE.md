# E08 · SD07 and SD08 independent evidence

**Candidate, not complete.** Scoped synthetic numerical checks only. Basis:
PR #43 source head `4c302b2c38a52fe546ee86414e5b8b58f83e5307`;
corrected two-function patch Git blob `644db3715ad0e91850a7d0592cb3589483f1bc8c`
and additive test blob `c9e40291856e138a26b0843e01fa590a7ccb6985`.
These are local exact-blob results, not final merged-SHA CI or certification.

## SD07 · Normal expected improvement

For minimization let the represented affine margin be
`d = best − xi − mu`. If sigma is zero the acquisition is `max(d, 0)`.
For sigma > 0 and `z = d / sigma`, it is
`d * Phi(z) + sigma * phi(z)`, where Phi and phi are standard Normal CDF
and density. The implementation evaluates the exact binary64-input margin
and standardized ratio before rounding. The negative tail uses a scaled
complementary error function and a combined log-scale product to retain
representable mass.

Independent reference: directly integrate the positive-part payoff under a
Normal density, including standardized tails through z = −40; also compare
the exact deterministic hinge and affine cancellation. This is the Normal
acquisition calculation only, not a proof of surrogate adequacy, global
convergence, outer optimizer behavior, or predictive calibration.

Source used in the existing [SD07 card](../science/advanced_components/SD07.md):
Jones, Schonlau & Welch (1998), [Efficient Global Optimization of
Expensive Black-Box Functions](https://doi.org/10.1023/A:1008306431147).

## SD08 · Local Poisson log-link Fisher diagnostic

For independent Poisson outcomes, `eta = X beta` and the negative local
log-likelihood Hessian is `I(beta) = X^T diag(exp(eta)) X`. Compute it
as the Gram of `A = diag(exp(eta/2)) X`, avoiding prior rounding of the
unweighted mean. Local numeric rank compares eigenvalues to `1e-10` times
the largest eigenvalue; conventional inverse-information standard errors
are returned only for numerically full rank. Nonrepresentable predictor,
weights or information fail closed; this is not a claim of estimability
over arbitrary scales or in a real population.

Independent references: centered finite differences of the negative
log-likelihood, a collinear exact Gram fixture, and 80-digit Decimal
one-row weight/information references where the mean alone is subnormal
or unrepresentable. No coefficient fit, global or causal identification,
or clinical/scientific inference follows.

Source used in the existing [SD08 card](../science/advanced_components/SD08.md):
McCullagh & Nelder (1989), [Generalized Linear Models, 2nd
ed.](https://doi.org/10.1007/978-1-4899-3242-6).

### Local JUnit evidence

- SD07: **11 PASS** (8 additive: hinge/finiteness 1, independent quadrature 6,
  exact affine cancellation 1; plus unit, HARD, and independent reference).
- SD08: **14 PASS** (11 additive: Hessian/collinearity 1, fail closed 5,
  finite standard error at small information 1, Decimal weighting 4; plus
  unit, HARD, and independent reference).
- The five review-specific regression cases fail on the preceding draft.
  No real-data or end-to-end gate is credited.

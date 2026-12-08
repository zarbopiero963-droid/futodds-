# E08 — QR14/QR15 independent synthetic numerical references

Scope: arithmetic and numerical-domain evidence only. No causal identification, actual data, model selection, point-in-time, predictive performance, portfolio optimization, or operational certification.

## QR14 — Hájek and optional AIPW

Let \(T_i\in\{0,1\}\), \(e_i\in(0,1)\) be the supplied propensity and \(\tilde e_i=\operatorname{clip}(e_i,c,1-c)\) with finite \(c\in[0,1/2)\). Observed probabilities must be strictly interior before clipping. With both observed groups and aligned finite one-dimensional vectors, QR14 computes the difference of the separately normalized treatment/control means with weights \(T_i/\tilde e_i\) and \((1-T_i)/(1-\tilde e_i)\). The optional outcome predictions \(\mu_{1i},\mu_{0i}\) must both be supplied and align exactly. The AIPW score and descriptive SE are
\[
\psi_i=\mu_{1i}-\mu_{0i}+\frac{T_i(Y_i-\mu_{1i})}{\tilde e_i}
-\frac{(1-T_i)(Y_i-\mu_{0i})}{1-\tilde e_i},\quad
\widehat\tau=n^{-1}\sum_i\psi_i,\quad SE=s_\psi/\sqrt n.
\]
Use that SE as an IID score calculation, not a guarantee of inference under clustering or temporal dependence. Causal interpretation additionally needs consistency/no interference, conditional exchangeability, adequate positivity, suitable nuisance estimates, and an appropriate inference design. Clipping is numerical/overlap regularization that can change the estimand and introduce bias; nothing here proves the assumptions or unconditional robustness.

An independent Fraction scalar oracle computes the two means, expands the treatment and control score terms, and derives SE with Decimal square root. Tests cover invalid input/clip, subnormal propensity contribution with a large outcome, treatment contrast at a large common outcome level, cancellation of intermediate nonrepresentable terms, and representable uncertainty at tiny or nearly equal large scores. Production forms the complement and clipping bounds in exact rational arithmetic on the supplied binary floating-point inputs, accumulates each weighted arm and the AIPW score sum with a balanced rational reduction, and rounds the final contrast/mean only once. The additional fixtures detect cancellation between large arm means, cancellation of signed AIPW scores, and the loss of a subnormal propensity contribution through a rounded complement. AIPW SE uses centered, scaled scores. It intentionally rejects nonrepresentable scores rather than silently dropping them. Exact reduction costs more than a vectorized float sum; coprime propensity numerators increase intermediate denominator size, so there is no new runtime/real-data throughput claim.

References: [Rosenbaum & Rubin (1983)](https://doi.org/10.1093/biomet/70.1.41), [Robins, Rotnitzky & Zhao (1994)](https://doi.org/10.1080/01621459.1994.10476818).

## QR15 — Euclidean simplex projection only

Minimize \(\|w-v\|^2/2\) subject to \(w_i\ge0\), \(\sum_iw_i=z>0\). For the nonempty active set \(I\), KKT gives \(\theta=(\sum_{i\in I}v_i-z)/|I|\), \(w_i=\max(v_i-\theta,0)\), and \(v_j\le\theta\) outside \(I\). The sort-and-threshold implementation works in exact rational arithmetic on the supplied binary floating-point inputs before rounding output components. The oracle enumerates all candidate active subsets for small vectors and checks complementarity and mass. Numeric coverage includes large common positive and negative offsets with differences preserved by the represented inputs, unequal extreme values, large and subnormal masses, permutation, and unrepresentable rounded mass. No ability to recover differences already lost in the inputs is claimed. This does **not** certify the separate projected-gradient fitter's convergence, step-size policy, objective, or any applied fit.

Reference: [Duchi et al. (2008)](https://doi.org/10.1145/1390156.1390191).

Reproduce: `PYTHONPATH=src python -m pytest -q tests/scientific/test_qr14_qr15_edge_oracles.py`.

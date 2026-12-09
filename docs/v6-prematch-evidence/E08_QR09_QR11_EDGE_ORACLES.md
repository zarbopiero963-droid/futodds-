# E08 — QR09–QR11 conjugacy and numerical-domain evidence

Scope: synthetic mathematical reference and bounded numerical tests only. No predictive, data, calibration, precise tail, posterior mixing, or cross-version bitwise reproducibility claim.

## QR09 and QR10: unit-exposure Poisson/Gamma

For integer counts $y_i\ge0$, $S=\sum_i y_i$, exposure one per count and a shape–rate Gamma prior $a_0,b_0>0$, the conjugate shape and rate are $a=a_0+S, b=b_0+n$. The exact mean is $a/b$; standard deviation is $\sqrt a/b$. The SMC reported `log_evidence_rel` refers only to the likelihood kernel: $\log\Gamma(a)-\log\Gamma(a_0)+a_0\log b_0-a\log b$. The fully normalized Poisson marginal log likelihood also subtracts $\sum_i\log(y_i!)$. QR10 samples `z=log(lambda)`; the Jacobian contributes $z$, giving the log target $(a_0+S)z-(b_0+n)\exp(z)$.

- QR09: reference moments and relative evidence from a factorial/rational Gamma integral at two fixed seeds, repeatability under one runtime, and rejection of an unrepresentable scale, one-particle estimate, and nonreal counts. Invalid weights or retained states fail closed, not a valid posterior. Moments and proposal spread are computed at unit scale so the tiny-rate SD is not lost by squaring. The original additive 1e-12 proposal floor remains and can dominate near a tiny scale; this is not a mixing certificate. [Del Moral, Doucet & Jasra](https://doi.org/10.1111/j.1467-9868.2006.00553.x).
- QR10: reference moments at two fixed seeds, reproducibility/no hardcoded trajectory, exact retention counts, and deterministic rejection of log-proposals whose rates overflow or round to zero. Scale-normalized posterior moments preserve representable SD for tiny rates; a finite chain with rejected proposals need not have mixed. [Hastings](https://doi.org/10.1093/biomet/57.1.97).

## QR11: centered mean-field Normal-Gamma approximation

For $k=\lambda_0+n$, let $d=\bar x-\mu_0$ and $B=b_0+\tfrac12[\sum_i(x_i-\bar x)^2+(\lambda_0 n/k)d^2]$. Location is $\mu_0+(n/k)d$. At the variational fixed point, $a_q=a_0+(n+1)/2$, $E_q[\tau]=(a_q-1/2)/B$, precision of the mean factor is $kE_q[\tau]$, and Gamma rate of the precision factor is $a_q/E_q[\tau]$. This is not a claim that the approximate marginal distributions reproduce the exact conjugate joint posterior.

Data moments are computed before combining with the prior; the weighted location and prior offset term are combined without early rounding or subtraction of a remote prior from each observation. The numerical iteration uses relative precision tolerance and rejects an exhausted budget; it returns consistent fixed-point factors only after convergence. The independent Fraction reference expands an exact joint quadratic, then checks location, rate, precision, mean/shape consistency at offsets ±10⁹ and a subnormal prior weight with material offset contribution, a far-away negligible prior, near-zero posterior mean and large representable data dispersion. Nonfinite, nonreal and unrepresentable inputs are not treated as posteriors. [Blei, Kucukelbir & McAuliffe](https://doi.org/10.1080/01621459.2017.1285773).

## Reproduction

`PYTHONPATH=src python -m pytest -q tests/scientific/test_qr09_qr11_edge_oracles.py`

Four valid baseline sampling comparisons remain compatible. The targeted cases also expose baseline failures under strict warnings, including centered/translated variational factors, exhausted CAVI budget and lost tiny-rate variation. Existing Batch 3B references remain separate checks; the new nodes do not add duplicate coverage promotions.

# E08 — QR12 and QR13 numerical fitness references

Scope: synthetic mathematical reference and bounded optimizer behavior. No global optimum, confidence intervals, tail risk, point-in-time, operational or predictive certification.

## QR12 — zero-centered RBF GP objective

With centered observations \(r=y-\bar y\), covariance \(K_{ij}=v\exp[-(t_i-t_j)^2/(2\ell^2)]+s^2\mathbf1_{i=j}\), and positive variance \(v\), length \(\ell\) and observation-noise standard deviation \(s\), the log marginal likelihood is \(-\tfrac12[r^\top K^{-1}r+\log\det K+n\log(2\pi)]\). The data-mean offset is not an independently fitted mean model. The optimizer searches a log-parameter box \([-12,12]^3\); reported values must be successful, finite, recomputed at the returned parameters, no worse than the initial objective (within numerical tolerance), and use a covariance with estimated 2-norm condition number at most \(10^{12}\). These checks are a numerical policy, not model identifiability or a global optimization guarantee. Independent checks use a dense elementwise covariance with solve/determinant, an exact rank-one spectrum at repeated times, and refused unsuccessful/ill-conditioned fixtures.

Reference: [Rasmussen & Williams, chapter 5](https://gaussianprocess.org/gpml/chapters/).

## QR13 — strict GPD exceedances, bounded local likelihood

Only observations strictly above a finite threshold \(u\) are used; \(y_i=x_i-u>0\). For scale \(\sigma>0\), shape \(\xi\), and \(1+\xi y_i/\sigma>0\), each negative log likelihood is \(\log\sigma+(1+1/\xi)\log(1+\xi y_i/\sigma)\); at zero shape use \(\log\sigma+y_i/\sigma\). The implementation uses log1p and a stable ratio near zero shape. For negative shape it checks strict endpoint support at the returned physical scale before reporting the re-evaluated likelihood. Constant/insufficient/unrepresentable data and failed or boundary fits are denied. The numerical search has a shape box \([-0.49,5]\), with log scale relative to the sample maximum bounded within 20 of the log mean of normalized excesses. The constrained local routine does not estimate parameters outside these bounds and does not infer a meaningful choice of threshold from data. Tests compare against SciPy at positive/negative/near-zero shapes, check exclusion of threshold ties, scale/likelihood equivariance, endpoint and failure.

Reference: [Pickands (1975)](https://doi.org/10.1214/aos/1176343003).

Reproduce: `PYTHONPATH=src python -m pytest -q tests/scientific/test_qr12_qr13_edge_oracles.py`.

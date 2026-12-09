# E08 — SD01 fixed-basis ranking and SD02 genetic expression arithmetic

Synthetic in-sample numerical verification only. No causal discovery,
out-of-sample, fitted-model promotion, runtime service, or stochastic-global-
optimum claim.

## SD01 — finite fixed-basis candidate library

Every candidate includes an intercept and a subset of named columns:
x, x², x³, sqrt(|x|), log(1+|x|), exp(clamp(x,-50,50)), sin(x),
and 1/(1+x²). Names of the clipped/absolute-value columns remain compatible
with the former API. For n rows and k columns, a candidate is excluded if
k >= n, the design is nonfinite, the numerical least-squares rank is below
k, the solve fails, or coefficients/RSS are not finite. Least-squares rank
uses the library's rank threshold on the original design scaling; a
numerically poorly separated design is not asserted mathematically singular.
For candidates with finite RSS, rank by n log(max(RSS/n,1e-300)) + k log(n).
The floor preserves finite reporting, but does not estimate uncertainty
and can affect nearly exact-fit comparisons. Return up to ten ranked
candidates, with the original keys, over at most eight basis terms and
5–10,000 aligned rows.

An independent Fraction Gaussian-elimination reference forms normal
equations and enumerates all tested subsets; it does not call production
least-squares or invoke its basis functions. It verifies order, coefficients,
RSS and BIC for a small well-conditioned fixture. Additional checks reject
collinear and nonfinite designs and no-valid-candidate cases. See Schwarz
(1978), [Estimating the Dimension of a Model](https://doi.org/10.1214/aos/1176344136).

## SD02 — generated expression tree and finite fitness

Leaves are x and finite real constants; internal nodes are binary +, -, *,
and /. Protected division returns the numerator when |denominator| < 1e-9,
and ordinary division at or beyond the threshold. In-sample fitness is
mean squared residual plus nonnegative penalty times the full node count.
Residuals are scaled by their maximum magnitude before averaging their
squares; this distinguishes a finite MSE from an overflowing sum or
individual square. Nonrepresentable candidates are penalized by exclusion from selection when
finite candidates exist; no finite initial candidate raises. Nonrepresentable
predictions raise. Returned expressions are replayed by an independent
scalar grammar evaluator; independently computed fitness and out-of-fit
probe arithmetic are checks of evaluator behavior only, not performance.

Initial generation, tournament selection, subtree crossover/mutation and
elitist fallback use one NumPy RNG seed. Same-runtime repeatability is
tested, not cross-version bit identity. Inputs: populations 4–512,
generations 0–120, depth 0–7 (leaves count as 0), 3–10,000 aligned training
rows and at most 10,000 prediction rows. A conservative 40-million
candidate-node-row estimate further limits fit requests; variation attempts
are bounded per generation and trees above the depth limit are rejected.
Integral scalar settings are allowed; negative/out-of-range/complex values
and nonfinite penalties fail closed. No general result about convergence
or global optimality. Reference: Koza (1992), Genetic Programming:
On the Programming of Computers by Means of Natural Selection, MIT Press.

Reproduce:
PYTHONPATH=src python -m pytest -q tests/scientific/test_sd01_sd02_edge_oracles.py

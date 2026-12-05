# Slot 006: Zero-inflated Poisson (ZIP)
Version 1.0 · PRE-MATCH · RM-PR-20 / RM-PR-39.

Let C ∼ Bernoulli(1 − π) and N ∼ Poisson(λ) be independent. The count
X = C·N has P(X=0) = π + (1 − π) exp(−λ) and, for k ≥ 1,
P(X=k) = (1 − π) exp(−λ) λ^k/k!. The zero probability includes both a
structural zero and a sampling zero. λ is the expected count in the
Poisson regime (goals per observation here), π is dimensionless, λ ≥ 0,
π ∈ [0,1] and k is a nonnegative integer. The mean is (1 − π)λ and the
variance is (1 − π)λ(1 + πλ) by conditional expectation and variance.

For λ=2 and π=0.25: P(X=0) ≈ 0.3515014624274595,
P(X=1) ≈ 0.2030029248549190, E[X]=1.5 and Var(X)=2.25.
The π=1 and λ=0 cases concentrate all mass at 0; π=0 recovers the Poisson.
A finite evaluation grid is not renormalised. NaN propagates; invalid
counts and mixture weights are rejected as tested.

Implementation: `futodds.science.distributions.zero_inflated_poisson_pmf`.
Dependency: slot 001. The independent Decimal oracle uses 80 digits and
an adjacent-probability recurrence, preserving exact binary input values
in the reference. The tested cells use relative tolerance 5e-13 with no
absolute tolerance so small masses near π=1 cannot silently disappear.
The moment test uses 128 cells at λ≤15, with negligible omitted mass and
allowance for floating-point summation.

Source: [D. Lambert, Technometrics 34 (1992), 1–14](https://doi.org/10.1080/00401706.1992.10485228).
Evidence: `tests/unit/test_v6_zip_reference.py`. Mathematical only;
not evidence of fitted parameters, calibration, out-of-sample predictive
performance or an operational certification.

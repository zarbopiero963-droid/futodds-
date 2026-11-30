# 2 — Independent Poisson Model

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
P(H = h, A = a) = \frac{\lambda_H^h e^{-\lambda_H}}{h!} \cdot \frac{\lambda_A^a e^{-\lambda_A}}{a!}
$$

## Derivation

Extends the univariate Poisson to a bivariate setting by assuming the home and away scoring processes are statistically independent. The joint probability mass function factors into the product of two marginal Poisson distributions. This independence assumption implies that the covariance Cov(H,A) = 0, which simplifies computation but ignores empirical correlations observed in low-scoring matches.

## Variables

```json
[
  {
    "name": "h",
    "meaning": "Home team goals scored",
    "unit": "dimensionless count"
  },
  {
    "name": "a",
    "meaning": "Away team goals scored",
    "unit": "dimensionless count"
  },
  {
    "name": "\\lambda_H",
    "meaning": "Expected home goals",
    "unit": "dimensionless"
  },
  {
    "name": "\\lambda_A",
    "meaning": "Expected away goals",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Estimate \lambda_H and \lambda_A using historical data or strength-difference models.
- 2. Construct a probability matrix P(h,a) for h,a ∈ {0,...,K_max}.
- 3. Compute match outcome probabilities: P(Win) = Σ_{h>a} P(h,a), P(Draw) = Σ_{h=a} P(h,a), P(Loss) = Σ_{h<a} P(h,a).
- 4. Validate against empirical frequencies using chi-square or log-loss.

## Numeric examples

```json
[
  {
    "setup": "\\lambda_H = 1.6, \\lambda_A = 1.2",
    "steps": "P(1-0) = P_H(1)·P_A(0) = (1.6e^{-1.6})·(e^{-1.2}) ≈ 0.2982 × 0.3012 ≈ 0.0898",
    "expected": "P(1-0) ≈ 0.0898"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Modeling Draw Probabilities in Soccer Matches", "authors": "Maher, M.J.", "year": 1982, "doi": "10.1080/01621459.1982.10477833", "url": "https://doi.org/10.1080/01621459", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


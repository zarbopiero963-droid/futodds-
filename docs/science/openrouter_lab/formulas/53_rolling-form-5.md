# 53 — Rolling Form 5

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`

## Equation

$$
F_t^{(5)} = \frac{1}{5} \sum_{i=1}^{5} S(Y_{t-i})
$$

## Derivation

Extending the fixed-window estimator to k=5 reduces sampling variance to \sigma^2/5 while introducing moderate lag. Under local stationarity, F_t^{(5)} remains unbiased for E[S(Y)]. The variance reduction makes this estimator more stable for ranking purposes. Mathematically, the estimator can be viewed as a convolution of the outcome sequence with a rectangular kernel K(i) = 1/5 for i \in [1,5]. In the frequency domain, this acts as a low-pass filter attenuating high-frequency noise (single-match volatility) while preserving medium-term trends. The bias-variance tradeoff improves compared to k=3, assuming no abrupt capability shifts within the five-match horizon.

## Variables

```json
[
  {
    "name": "F_t^{(5)}",
    "meaning": "Five-match rolling form score",
    "unit": "dimensionless (pts)"
  },
  {
    "name": "S(Y)",
    "meaning": "Match outcome converted to points",
    "unit": "dimensionless"
  },
  {
    "name": "k",
    "meaning": "Window length",
    "unit": "integer (count)"
  }
]
```

## Theoretical algorithm

- 1. Retrieve the five most recent completed matches.
- 2. Apply the point-scoring function to each result.
- 3. Compute the arithmetic sum of the five scores.
- 4. Divide by 5 to obtain the rolling average.
- 5. Validate that all five matches are from comparable competitive contexts; flag if cup/league mix occurs.

## Numeric examples

```json
[
  {
    "setup": "Results (oldest to newest): W, W, D, L, W.",
    "steps": "Scores: 3, 3, 1, 0, 3. Sum = 10. F_t^{(5)} = 10 / 5 = 2.0.",
    "expected": "F_t^{(5)} = 2.00 pts/match"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Sports Analytics: A Guide for Coaches, Managers, and Owners", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Rogers, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.4324/9780429499896", "doi": "10.4324/9780429499896", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Window Selection in Time Series Forecasting for Sports", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M., & Coates, R.", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Methods for Sports Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "Albert, J., & Bennett, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-46810-0", "doi": "10.1007/978-0-387-46810-0", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "F_5(t) = \\frac{\\sum_{i=1}^{5} w_i \\cdot S_i}{\\sum_{i=1}^{5} w_i}, \\quad w_i = e^{-\\lambda (5-i)}",
    "formula_name": "Rolling Form 5 (Exponentially Weighted Recent Performance)"
  }
]
```

## Divergences

```json
[
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "1.59"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


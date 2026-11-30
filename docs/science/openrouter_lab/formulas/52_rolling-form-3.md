# 52 — Rolling Form 3

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
F_t^{(3)} = \frac{1}{3} \sum_{i=1}^{3} S(Y_{t-i})
$$

## Derivation

This estimator is the sample mean over a fixed window of size k=3. Under the null hypothesis that team capability is locally stationary over three consecutive fixtures, F_t^{(3)} is an unbiased estimator of the true conditional expectation E[S(Y)|\mathcal{F}_{t-3:t-1}]. By the law of large numbers, as k \to \infty the estimator converges to the population mean; for k=3, the variance is Var(F_t^{(3)}) = \sigma^2/3, where \sigma^2 is the per-match outcome variance. The derivation relies on treating each match as an independent draw from a truncated multinomial distribution (3/1/0 outcomes). The central limit theorem provides a normal approximation for the sampling distribution of F_t^{(3)} when aggregated across teams, though individual team trajectories remain discrete and skewed.

## Variables

```json
[
  {
    "name": "F_t^{(3)}",
    "meaning": "Three-match rolling form score",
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

- 1. Identify the three most recent completed matches for the team.
- 2. Convert each result to points using the agreed scoring rule.
- 3. Sum the three point values.
- 4. Divide by 3 to compute the arithmetic mean.
- 5. Return F_t^{(3)}. If fewer than 3 matches exist, flag as undefined or fallback to available history.

## Numeric examples

```json
[
  {
    "setup": "Recent results: Loss, Draw, Win.",
    "steps": "Scores: 0, 1, 3. Sum = 4. F_t^{(3)} = 4 / 3 \\approx 1.333.",
    "expected": "F_t^{(3)} \\approx 1.33 pts/match"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Time Series Analysis: Forecasting and Control", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Box, G.E.P., Jenkins, G.M., Reinsel, G.C., & Ljung, G.M.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781118619193", "doi": "10.1002/9781118619193", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Methods for Sports Prediction: A Review", "doi": "", "status": "pending_verification"}
- {"title": "Albert, J., & Ben-David, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-92360-8", "doi": "10.1007/978-3-319-92360-8", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 61 — Regression-to-the-Mean Adjustment (Bayesian Shrinkage)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\hat{\theta}_{shrunk} = (1 - \lambda) \bar{x} + \lambda \mu_{prior}
$$

## Derivation

Regression to the mean arises when extreme observations are likely due to a combination of true ability and random variance. In Bayesian terms, if we observe sample mean $\bar{x}$ from $n$ trials with variance $\sigma^2_{obs}$, and our prior belief about population mean is $\mu_{prior}$ with variance $\sigma^2_{prior}$, the posterior mean (which minimizes squared error loss) is a weighted average. The shrinkage factor $\lambda$ is derived from the ratio of variances: $\lambda = \frac{\sigma^2_{prior}}{\sigma^2_{prior} + \frac{\sigma^2_{obs}}{n}}$. As $n \to 0$, $\lambda \to 1$ (trust prior completely). As $n \to \infty$, $\lambda \to 0$ (trust data completely). This prevents overestimation of weak teams that had lucky wins or strong teams that had unlucky losses.

## Variables

```json
[
  {
    "name": "$\\hat{\\theta}_{shrunk}$",
    "meaning": "Shrunken estimate of team strength",
    "unit": "points or probability"
  },
  {
    "name": "$\\bar{x}$",
    "meaning": "Sample mean performance (e.g., goals per game)",
    "unit": "depends on metric"
  },
  {
    "name": "$\\mu_{prior}$",
    "meaning": "Prior population mean (league average)",
    "unit": "same as $\\bar{x}$"
  },
  {
    "name": "$\\lambda$",
    "meaning": "Shrinkage intensity parameter",
    "unit": "dimensionless [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Calculate the sample mean performance $\bar{x}$ for the team over the last $n$ games.
- 2. Determine the league-wide prior mean $\mu_{prior}$ and prior variance $\sigma^2_{prior}$.
- 3. Estimate the observation variance $\sigma^2_{obs}$ from historical data.
- 4. Compute shrinkage factor $\lambda = \frac{n \sigma^2_{prior}}{n \sigma^2_{prior} + \sigma^2_{obs}}$.
- 5. Apply shrinkage: $\hat{\theta}_{shrunk} = (1 - \lambda) \bar{x} + \lambda \mu_{prior}$.

## Numeric examples

```json
[
  {
    "setup": "League avg goals ($\\mu_{prior}$) = 1.5. Team scored 3.0 goals/game in last 2 games ($\\bar{x}=3.0, n=2$). Prior variance = 0.5, Obs variance = 1.0.",
    "steps": "$\\lambda = \\frac{2 \\cdot 0.5}{2 \\cdot 0.5 + 1.0} = \\frac{1}{2} = 0.5$. $\\hat{\\theta}_{shrunk} = 0.5(3.0) + 0.5(1.5) = 1.5 + 0.75 = 2.25$.",
    "expected": "Shrunken Estimate = 2.25 goals/game. Regressed significantly from 3.0 towards 1.5."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Estimation with Justified Subjective Priorities", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "James, W.", "doi": "", "status": "pending_verification"}
- {"title": "Stein, C.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/aoms/1177704840", "doi": "10.1214/aoms/1177704840", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/journals/annals-of-mathematical-statistics/volume-32/issue-2/Estimation-with-Justified-Subjective-Priorities/10.1214/aoms/1177704840.full", "doi": "10.1214/aoms/1177704840.full", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


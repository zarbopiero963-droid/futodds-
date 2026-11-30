# 49 — Hierarchical Bayesian Shrinkage for Promotion/Relegation Dynamics

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\hat{\theta}_i = (1 - w_i) \bar{\theta} + w_i x_i, \quad w_i = \frac{\sigma^2_{group}}{\sigma^2_{group} + \sigma^2_{error,i}}
$$

## Derivation

Let $x_i$ be the observed performance metric (e.g., Elo change or win rate) for team $i$ in a promotion/relegation context. Assume $x_i \sim \mathcal{N}(\theta_i, \sigma^2_{error,i})$, where $\theta_i$ is the true latent strength parameter. We assume a hierarchical prior: $\theta_i \sim \mathcal{N}(\mu, \sigma^2_{group})$. The posterior mean of $\theta_i$ given $x_i$ under squared error loss is the weighted average of the group mean $\bar{\theta}$ (or prior mean $\mu$) and the observation $x_i$. The weight $w_i$ is derived from the ratio of the prior variance to the total variance (prior + likelihood). This minimizes the expected posterior risk. For teams with high uncertainty ($\sigma^2_{error,i}$ large), $w_i \to 0$, shrinking towards the league average. For established teams with low uncertainty, $w_i \to 1$, trusting the observation.

## Variables

```json
[
  {
    "name": "\\hat{\\theta}_i",
    "meaning": "Shrunken estimate of team i's true strength",
    "unit": "dimensionless (Elo points or probability)"
  },
  {
    "name": "x_i",
    "meaning": "Raw observed performance metric for team i",
    "unit": "Elo points or win proportion"
  },
  {
    "name": "\\bar{\\theta}",
    "meaning": "League-wide mean strength or prior mean",
    "unit": "Elo points"
  },
  {
    "name": "\\sigma^2_{group}",
    "meaning": "Variance of true strengths across the population (between-team variance)",
    "unit": "Elo^2"
  },
  {
    "name": "\\sigma^2_{error,i}",
    "meaning": "Sampling variance of the observation for team i (within-team variance)",
    "unit": "Elo^2"
  }
]
```

## Theoretical algorithm

- 1. Calculate the raw performance metric $x_i$ for each team (e.g., Elo differential over last N games).
- 2. Estimate the global variance component $\sigma^2_{group}$ using ANOVA or REML on historical data.
- 3. Determine the sampling variance $\sigma^2_{error,i}$ for each team based on sample size (number of games played).
- 4. Compute the shrinkage factor $w_i = \frac{\sigma^2_{group}}{\sigma^2_{group} + \sigma^2_{error,i}}$.
- 5. Apply the shrinkage formula: $\hat{\theta}_i = (1 - w_i) \bar{\theta} + w_i x_i$.

## Numeric examples

```json
[
  {
    "setup": "Newly promoted team A has played 5 games. Raw Elo gain $x_A = +50$. League mean $\\bar{\\theta}=0$. Estimated group variance $\\sigma^2_{group}=100$. Sampling variance for 5 games $\\sigma^2_{error,A}=200$.",
    "steps": "Calculate weight: $w_A = \\frac{100}{100+200} = \\frac{100}{300} \\approx 0.333$. Calculate shrunken value: $\\hat{\\theta}_A = (1-0.333)(0) + 0.333(50) = 16.65$.",
    "expected": "The raw signal of +50 is shrunk to +16.65, reflecting high uncertainty due to small sample size."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Estimation with partial information: The James-Stein estimator", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "James, W.; Stein, C.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/aoms/1177704840", "doi": "10.1214/aoms/1177704840", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/journals/annals-of-mathematical-statistics/volume-32/issue-2/Estimation-with-Partial-Information-The-James-Stein-Estimator/10.1214/aoms/1177704840.full", "doi": "10.1214/aoms/1177704840.full", "status": "pending_verification"}
- {"title": "Hierarchical Bayesian Analysis of Sports Data", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, A.; Hill, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.2008.10482592", "doi": "10.1080/01621459.2008.10482592", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


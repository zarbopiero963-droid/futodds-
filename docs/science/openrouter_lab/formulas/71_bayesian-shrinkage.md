# 71 — Bayesian Shrinkage

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\hat{\theta}_i = \bar{y}_i - B_i(\bar{y}_i - \mu), \quad B_i = \frac{\sigma_i^2}{\sigma_i^2 + \tau^2}
$$

## Derivation

\text{Model: } y_i\mid\theta_i\sim N(\theta_i,\sigma_i^2),\; \theta_i\sim N(\mu,\tau^2). \text{ Posterior: } \theta_i\mid y_i\sim N(\hat\theta_i, V_i) \text{ with } V_i=\left(\tfrac{1}{\sigma_i^2}+\tfrac{1}{\tau^2}\right)^{-1}. \text{ Posterior mean } \hat\theta_i=\frac{\tau^2 y_i+\sigma_i^2\mu}{\tau^2+\sigma_i^2}=y_i-B_i(y_i-\mu).

## Variables

```json
[
  {
    "name": "y_i",
    "meaning": "observed estimate for unit i",
    "unit": "same as theta"
  },
  {
    "name": "theta_i",
    "meaning": "true latent effect for unit i",
    "unit": "same as y_i"
  },
  {
    "name": "sigma_i^2",
    "meaning": "known sampling variance of y_i",
    "unit": "squared units of theta"
  },
  {
    "name": "mu",
    "meaning": "prior (population) mean",
    "unit": "same as theta"
  },
  {
    "name": "tau^2",
    "meaning": "between-unit prior variance",
    "unit": "squared units of theta"
  },
  {
    "name": "B_i",
    "meaning": "shrinkage factor in [0,1]",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Compute raw estimates y_i and sampling variances sigma_i^2.
- 2. Estimate mu and tau^2 (e.g. method of moments: tau^2 = max(0, var(y) - mean(sigma^2))).
- 3. Compute B_i = sigma_i^2/(sigma_i^2+tau^2).
- 4. Compute shrunken estimates theta_hat_i = y_i - B_i(y_i - mu).
- 5. Report posterior variance V_i = (1-B_i) sigma_i^2.

## Numeric examples

```json
[
  {
    "setup": "mu = 0, tau^2 = 4; y = 6, sigma^2 = 4.",
    "steps": "B = 4/(4+4) = 0.5; theta_hat = 6 - 0.5(6-0) = 3.",
    "expected": "Shrunken estimate 3.0, halfway between y=6 and mu=0."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Estimation with Specific Loss Functions", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Robert, C.P.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-94-009-4701-7", "doi": "10.1007/978-94-009-4701-7", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The Effectiveness of Shrinkage Estimates in Predicting Future Performance", "doi": "", "status": "pending_verification"}
- {"title": "Efron, B., & Morris, C.", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/aos/1176343263", "doi": "10.1214/aos/1176343263", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/journals/annals-of-statistics/volume-3/issue-6/The-Effectiveness-of-Shrinkage-Estimates-in-Predicting-Future/10.1214/aos/1176343263.full", "doi": "10.1214/aos/1176343263.full", "status": "pending_verification"}
- {"title": "Stein's paradox and the James-Stein estimator (Efron & Morris)", "doi": "", "status": "pending_verification"}
- {"title": "Efron, B.; Morris, C.", "doi": "", "status": "pending_verification"}
- {"title": "10.1038/scientificamerican0577-119", "doi": "10.1038/scientificamerican0577-119", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis, 3rd ed.", "doi": "", "status": "pending_verification"}
- {"title": "Gelman et al.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "https://www.routledge.com/Bayesian-Data-Analysis/Gelman-Carlin-Stern-Dunson-Vehtari-Rubin/p/book/9781439840955", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\hat{\\theta}_i^{BS} = \\left(1 - \\frac{\\sigma^2}{\\tau^2 + \\sigma^2}\\right) \\bar{x}_i + \\frac{\\tau^2}{\\tau^2 + \\sigma^2} \\mu_0",
    "formula_name": "Bayesian Shrinkage (Hierarchical Normal-Normal Model)"
  },
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\hat{\\theta}_i = \\bar{y}_i - B_i(\\bar{y}_i - \\mu), \\quad B_i = \\frac{\\sigma_i^2}{\\sigma_i^2 + \\tau^2}",
    "formula_name": "Bayesian Shrinkage"
  }
]
```

## Divergences

```json
[
  {
    "field": "equation",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "\\hat{\\theta}_i^{bs}=(1-frac{sigma^2}{\\tau^2+sigma^2})\\bar{x}_i+frac{\\tau^2}{\\tau^2+sigma^2}mu_0",
      "anthropic/claude-haiku-5.5": "\\hat{\\theta}_i=\\bar{y}_i-b_i(\\bar{y}_i-mu)\\quadb_i=frac{sigma_i^2}{sigma_i^2+\\tau^2}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\hat{\\theta}_i$",
        "$\\tau^2$",
        "$mu_0$",
        "$sigma^2$",
        "$x_i$($\\bar{x}_i$)"
      ],
      "anthropic/claude-haiku-5.5": [
        "b_i",
        "mu",
        "sigma_i^2",
        "tau^2",
        "theta_i",
        "y_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-94-009-4701-7",
        "10.1214/aos/1176343263",
        "authors",
        "doi",
        "efronb.&morrisc.",
        "estimationwithspecificlossfunctions",
        "https://link.springer.com/book/10.1007/978-94-009-4701-7",
        "https://projecteuclid.org/journals/annals-of-statistics/volume-3/issue-6/the-effectiveness-of-shrinkage-estimates-in-predicting-future/10.1214/aos/1176343263.full",
        "robertc.p.",
        "theeffectivenessofshrinkageestimatesinpredictingfutureperformance",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1038/scientificamerican0577-119",
        "authors",
        "bayesiandataanalysis3rded.",
        "doi",
        "efronb.morrisc.",
        "gelmanetal.",
        "https://doi.org/10.1038/scientificamerican0577-119",
        "https://www.routledge.com/bayesian-data-analysis/gelman-carlin-stern-dunson-vehtari-rubin/p/book/9781439840955",
        "stein'sparadoxandthejames-steinestimator(efron&morris)",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Team A estimate shrunk from 80 to 83.31 towards 85. Team B shrunk from 90 to 86.67 towards 85.",
      "anthropic/claude-haiku-5.5": "Shrunken estimate 3.0, halfway between y=6 and mu=0."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


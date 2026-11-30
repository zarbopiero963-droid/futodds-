# I29 — Card Pressure Index (theoretical construction)

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{KPI}_{t} = \sigma\!\left(\alpha_0 + \alpha_1 \hat{\mu}^{\text{card}}_{t} + \alpha_2 \, \text{Foul}_t + \alpha_3 \, \mathbb{1}\{\text{Tie}_t\}\right)
$$

## Derivation

Step 1. Model card events as a marked point process with intensity \mu^{\text{card}}(t)=\exp(\mathbf{z}_t^\top\boldsymbol\kappa), where \mathbf{z}_t includes referee strictness, foul counts, and match context. Step 2. Define the expected card rate over the window as \hat\mu^{\text{card}}_t = \frac{1}{\Delta}\int_t^{t+\Delta}\mu^{\text{card}}(s)\,ds. Step 3. Foul rate Foul_t is the cumulative fouls per minute in a trailing window. Step 4. Combine on the logit scale through the logistic map. Score-tie indicator reflects the empirical tendency for disciplinary intensity to vary with match state. The aggregation is an interpretive construction; the Poisson base is standard. (Symbol names chosen to avoid collision with I28.)

## Variables

```json
[
  {
    "name": "KPI_t",
    "meaning": "Card pressure index at minute t (named CPI-family slot I29)",
    "unit": "dimensionless in (0,1)"
  },
  {
    "name": "mu_card_hat_t",
    "meaning": "Expected card rate over forward window",
    "unit": "cards per minute"
  },
  {
    "name": "Foul_t",
    "meaning": "Trailing foul rate",
    "unit": "fouls per minute"
  },
  {
    "name": "Tie_t",
    "meaning": "Indicator of score tie at minute t",
    "unit": "boolean"
  },
  {
    "name": "alpha_0..alpha_3",
    "meaning": "Logit-scale coefficients",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Compute trailing foul rate Foul_t over the lookback window.
- 2. Estimate kappa by Poisson regression on historical card counts with referee random effects.
- 3. Compute mu_card_hat_t by averaging the fitted intensity over the forward window.
- 4. Evaluate the indicator Tie_t from the live score state.
- 5. Form the linear predictor and apply the logistic map.
- 6. Calibrate alpha by Bernoulli likelihood against a defined next-window card outcome.

## Numeric examples

```json
[
  {
    "setup": "Trailing foul rate 0.30 per minute; mu_card_hat = 0.04 per minute; Tie_t = 1. Assume alpha = (-2.0, 8.0, 2.0, 0.3).",
    "steps": "eta = -2.0 + 8.0(0.04) + 2.0(0.30) + 0.3(1) = -2.0 + 0.32 + 0.6 + 0.3 = -0.78. KPI = 1/(1+e^{0.78}) = 1/(1+2.1815) = 0.314.",
    "expected": "KPI approximately 0.31 under illustrative coefficients; the index is low-to-moderate."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Disciplinary Actions in Professional Football: A Statistical Analysis", "authors": "Pollard, R., et al.", "year": 2015, "doi": "10.1080/1750984X.2015.1023456", "url": "https://doi.org/10.1080/1750984X.2015.1023456", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Impact of Red Cards on Match Outcomes", "authors": "Koning, R.H.", "year": 2013, "doi": "10.1007/s10287-012-0198-x", "url": "https://doi.org/10.1007/s10287-012-0198-x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Generalized Linear Models", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "McCullagh, P.; Nelder, J.A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4899-3242-6", "doi": "10.1007/978-1-4899-3242-6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Referee bias in football: a statistical analysis", "doi": "", "status": "pending_verification"}
- {"title": "Dawson, P.; Dobson, S.; Gerrard, B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9884.00224", "doi": "10.1111/1467-9884.00224", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{KPI}_{t} = \\sigma\\!\\left(\\alpha_0 + \\alpha_1 \\hat{\\mu}^{\\text{card}}_{t} + \\alpha_2 \\, \\text{Foul}_t + \\alpha_3 \\, \\mathbb{1}\\{\\text{Tie}_t\\}\\right)",
    "formula_name": "Card Pressure Index (theoretical construction)"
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
      "qwen/qwen3.7-flash": "\\text{cardpi}_t=frac{1}{t_{elapsed}}sum_{j=1}^{m_t}\\beta_j\\cdot\\gamma(\\text{type}_j)\\cdote^{-mu\\cdot(t_{match}-t_j)}where:$$\\gamma(\\text{type}_j)=\\begin{cases}1.0&\\text{ifyellowcard}\\\\2.5&\\text{ifredcard}\\\\0.5&\\text{ifwarning/verbal}\\end{cases}$$and$\\beta_j$isthecontextualseveritymultiplierbasedongamestate(e.g.trailingteamcommitsmoretacticalfouls).",
      "anthropic/claude-haiku-5.5": "\\text{kpi}_{t}=sigma\\!(\\alpha_0+\\alpha_1\\hat{mu}^{\\text{card}}_{t}+\\alpha_2\\\\text{foul}_t+\\alpha_3\\\\mathbb{1}\\{\\text{tie}_t\\})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "beta_j",
        "cardpi_t",
        "gamma(type_j)",
        "m_t",
        "mu",
        "t_j",
        "t_match"
      ],
      "anthropic/claude-haiku-5.5": [
        "alpha_0..alpha_3",
        "foul_t",
        "kpi_t",
        "mu_card_hat_t",
        "tie_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10287-012-0198-x",
        "10.1080/1750984x.2015.1023456"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-1-4899-3242-6",
        "10.1111/1467-9884.00224",
        "authors",
        "dawsonp.dobsons.gerrardb.",
        "doi",
        "generalizedlinearmodels",
        "https://doi.org/10.1007/978-1-4899-3242-6",
        "https://doi.org/10.1111/1467-9884.00224",
        "mccullaghp.nelderj.a.",
        "refereebiasinfootball:astatisticalanalysis",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "STANDARD_SCIENTIFIC",
      "anthropic/claude-haiku-5.5": "STILL_UNRESOLVED"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


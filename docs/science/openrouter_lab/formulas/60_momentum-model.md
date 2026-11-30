# 60 — Momentum Model (team form / momentum as a latent, decaying performance state)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
m_{t} = \lambda\, m_{t-1} + (1-\lambda)\, s_{t}, \qquad s_{t} = \frac{\sum_{k} w_k\,(y_{t,k}-\hat{p}_{t,k})}{\sum_k w_k}, \qquad \lambda = e^{-\Delta t/\tau}
$$

## Derivation

Start from an exponentially weighted moving average (EWMA) of a per-match surprise signal. Let the observed result of match t be y_t \in \{0,\tfrac12,1\} (loss/draw/win) and let \hat{p}_t be the model-expected score (e.g. from an Elo-type expectation E_t = 1/(1+10^{-(R_A-R_B)/400})). The surprise is e_t = y_t - \hat{p}_t \in [-1,1]. Unrolling the recursion m_t = \lambda m_{t-1} + (1-\lambda)e_t gives m_t = (1-\lambda)\sum_{j\ge0}\lambda^j e_{t-j}, i.e. a geometric weight profile with effective memory N_{\text{eff}} = (1+\lambda)/(1-\lambda). Setting \lambda = e^{-\Delta t/\tau} ties memory to elapsed calendar time between matches, so long gaps decay the prior state. Weighting the surprise by a match-importance w_k (competition, home/away, minutes played) yields s_t. Initialization m_0 = 0 (neutral momentum) is standard.

## Variables

```json
[
  {
    "name": "m_t",
    "meaning": "Momentum state of team after match t (dimensionless, centred at 0)",
    "unit": "dimensionless"
  },
  {
    "name": "y_{t}",
    "meaning": "Observed match score for the team (1 win, 0.5 draw, 0 loss)",
    "unit": "dimensionless"
  },
  {
    "name": "\\hat{p}_t",
    "meaning": "Pre-match expected score from a baseline strength model",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "s_t",
    "meaning": "Importance-weighted surprise of match t",
    "unit": "dimensionless in [-1,1]"
  },
  {
    "name": "\\Delta t",
    "meaning": "Elapsed time between consecutive matches",
    "unit": "days"
  },
  {
    "name": "\\tau",
    "meaning": "Decay time constant controlling memory length",
    "unit": "days"
  },
  {
    "name": "w_k",
    "meaning": "Importance weight of contextual factor k",
    "unit": "dimensionless >0"
  }
]
```

## Theoretical algorithm

- 1. Fix a baseline expectation \hat{p}_t for each team's fixture (pre-match model, typically Elo-based).
- 2. Compute the realised surprise e_t = y_t - \hat{p}_t for each completed match in chronological order.
- 3. Compute contextual weights w_k and form the importance-weighted surprise s_t.
- 4. For each team, compute the decay factor \lambda_t = exp(-\Delta t/\tau) from the gap since its previous match.
- 5. Update the state m_t = \lambda_t m_{t-1} + (1-\lambda_t)s_t, starting from m_0 = 0.
- 6. Use m_t (pre-match value, i.e. computed before the upcoming fixture) as an additive or multiplicative adjustment to the baseline strength.
- 7. Calibrate \tau and any scaling coefficient beta on historical data by maximising out-of-sample log-likelihood of results.

## Numeric examples

```json
[
  {
    "setup": "\\tau = 60 days. Team wins a match with expectation \\hat{p}=0.5 (y=1), then draws (y=0.5, \\hat{p}=0.6). Gaps: 14 days and 21 days. Weights w=1.",
    "steps": "Match 1: e_1 = 1-0.5 = 0.5; m_0=0, \\lambda_1 = e^{-14/60}=0.792; m_1 = 0.792\\cdot0 + 0.208\\cdot0.5 = 0.104. Match 2: e_2 = 0.5-0.6 = -0.1; \\lambda_2 = e^{-21/60}=0.705; m_2 = 0.705\\cdot0.104 + 0.295\\cdot(-0.1) = 0.0733 - 0.0295 = 0.0438.",
    "expected": "Momentum after two matches is ~+0.044, a mildly positive residual form signal that decays toward zero if no further results arrive."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Forecasting Sports Outcomes Using Elo Ratings and Momentum", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Glickman, M. E.", "doi": "", "status": "pending_verification"}
- {"title": "Petrie, W.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00401706.2009.10120520", "doi": "10.1080/00401706.2009.10120520", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Dynamic Models for Time Series of Football Results / Football forecasting", "authors": "Dixon, M. J.; Coles, S. G.", "year": 1997, "doi": "10.2307/2986306", "url": "https://doi.org/10.2307/2986306", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "authors": "Dixon, M. J.; Robinson, M. E.", "year": 1998, "doi": "10.1111/1467-9876.00065", "url": "https://doi.org/10.1111/1467-9876.00065", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Forecasting Time Series with Exponential Smoothing / Exponentially weighted moving averages", "authors": "Holt, C. C.", "year": 2004, "doi": "10.1016/j.ijforecast.2003.09.015", "url": "https://doi.org/10.1016/j.ijforecast.2003.09.015", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Rating of Chess Players, Past and Present", "authors": "Elo, A. E.", "year": 1978, "doi": "UNKNOWN", "url": "UNKNOWN", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "m_{t} = \\lambda\\, m_{t-1} + (1-\\lambda)\\, s_{t}, \\qquad s_{t} = \\frac{\\sum_{k} w_k\\,(y_{t,k}-\\hat{p}_{t,k})}{\\sum_k w_k}, \\qquad \\lambda = e^{-\\Delta t/\\tau}",
    "formula_name": "Momentum Model (team form / momentum as a latent, decaying performance state)"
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
      "qwen/qwen3.7-flash": "\\hat{m}_t=\\alpha\\cdotr_t+(1-\\alpha)\\cdot\\hat{m}_{t-1}",
      "anthropic/claude-haiku-5.5": "m_{t}=lambda\\m_{t-1}+(1-lambda)\\s_{t}\\qquads_{t}=frac{sum_{k}w_k\\(y_{tk}-\\hat{p}_{tk})}{sum_kw_k}\\qquadlambda=e^{-\\deltat/\\tau}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\alpha$",
        "$\\hat{m}_t$",
        "$\\hat{m}_{t-1}$",
        "$r_t$"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\deltat",
        "\\hat{p}_t",
        "\\tau",
        "m_t",
        "s_t",
        "w_k",
        "y_{t}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/00401706.2009.10120520",
        "authors",
        "doi",
        "forecastingsportsoutcomesusingeloratingsandmomentum",
        "glickmanm.e.",
        "https://www.tandfonline.com/doi/abs/10.1080/00401706.2009.10120520",
        "petriew.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1016/j.ijforecast.2003.09.015",
        "10.1111/1467-9876.00065",
        "10.2307/2986306",
        "unknown"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "New Momentum Estimate = 8. Adjusted Strength increases by factor proportional to 8.",
      "anthropic/claude-haiku-5.5": "Momentum after two matches is ~+0.044, a mildly positive residual form signal that decays toward zero if no further results arrive."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


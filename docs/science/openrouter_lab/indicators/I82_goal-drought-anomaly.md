# I82 — Goal Drought Anomaly

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
Z_t^{(\text{drought})} = \frac{\tau_t - \hat{\mu}_{\tau}}{\hat{\sigma}_{\tau}}, \qquad \tau_t = t_{\text{now}} - t_{\text{last goal}}, \qquad \hat{\mu}_{\tau} = \mathbb{E}[\tau]\ \text{(inter-goal time, reference distribution)}
$$

## Derivation

Model the goal process for a team as a point process N(t) with intensity \lambda(t). Under a homogeneous Poisson assumption the inter-arrival time T ~ Exp(\lambda), with survival function P(T>s)=e^{-\lambda s}. The 'drought' at live time t is the elapsed time since the last goal, \tau_t = t - S_{N(t)}, which is a right-censored observation of T. The conditional survival probability of waiting at least \tau_t given no event yet is P(T > \tau_t) = e^{-\lambda \tau_t}, giving the anomaly p_t = e^{-\hat\lambda \tau_t}. Standardising against the reference law yields Z_t as a z-score; the Gamma/Exp moment match gives \hat\mu_\tau = 1/\hat\lambda, \hat\sigma_\tau = 1/\hat\lambda, so Z_t = \hat\lambda \tau_t - 1 under exponential reference.

## Variables

```json
[
  {
    "name": "t_now",
    "meaning": "current match clock time",
    "unit": "minutes"
  },
  {
    "name": "t_last goal",
    "meaning": "timestamp of most recent goal by the team (or 0 at kick-off)",
    "unit": "minutes"
  },
  {
    "name": "tau_t",
    "meaning": "goal drought: elapsed time since last goal",
    "unit": "minutes"
  },
  {
    "name": "lambda_hat",
    "meaning": "estimated goal intensity per minute",
    "unit": "goals/minute"
  },
  {
    "name": "Z_t",
    "meaning": "standardised drought anomaly",
    "unit": "dimensionless"
  },
  {
    "name": "p_t",
    "meaning": "survival probability of drought of length tau_t",
    "unit": "dimensionless in [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Record the time of the last goal for the team and the current clock, excluding stoppage handling as specified.
- 2. Compute the drought tau_t = t_now - t_last_goal.
- 3. Obtain the reference rate lambda_hat from a pre-specified reference (pre-match prior or historical average).
- 4. Compute the survival probability p_t = exp(-lambda_hat * tau_t).
- 5. Compute the standardised anomaly Z_t = (tau_t - mu_tau)/sigma_tau using the reference moments.
- 6. Map Z_t or p_t to a signal scale by a monotone function; flag when p_t falls below a chosen threshold alpha (e.g., 0.05).

## Numeric examples

```json
[
  {
    "setup": "lambda_hat = 0.0140 goals/min (about 1.26 goals per 90 min); mu_tau = 1/lambda_hat = 71.4 min; sigma_tau = 71.4 min; current minute 60, last goal at minute 10.",
    "steps": "tau_t = 60 - 10 = 50 min; p_t = exp(-0.0140*50) = exp(-0.70) = 0.497; Z_t = (50 - 71.4)/71.4 = -0.30.",
    "expected": "Drought of 50 min is typical (p_t ≈ 0.50, Z_t ≈ -0.30); no anomaly flagged at alpha = 0.05."
  },
  {
    "setup": "Same rate; current minute 85, last goal at minute 10.",
    "steps": "tau_t = 75 min; p_t = exp(-1.05) = 0.350; Z_t = (75 - 71.4)/71.4 = +0.05.",
    "expected": "Still unremarkable under the exponential reference; drought is long but not anomalous relative to the rate."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "On the Use of the Poisson Distribution in Modelling Football Scoring", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karol, K., & Raftery, A. E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11009-015-9443-6", "doi": "10.1007/s11009-015-9443-6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Regression to the Mean in Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "Vickers, J. T.", "doi": "", "status": "pending_verification"}
- {"title": "https://www.researchgate.net/publication/228389889_Regression_to_the_Mean_in_Sports_Betting", "doi": "", "status": "pending_verification"}
- {"title": "Poisson models for goals in association football", "authors": "Maher, M. J.", "year": 1982, "doi": "10.1111/j.1467-9574.1982.tb00782.x", "url": "https://doi.org/10.1111/j.1467-9574.1982.tb00782.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Dixon and Coles: Modelling association football scores and inefficiencies in the football betting market", "authors": "Dixon, M. J. and Coles, S. G.", "year": 1997, "doi": "10.1111/1467-9876.00065", "url": "https://doi.org/10.1111/1467-9876.00065", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Survival analysis (Kaplan–Meier and censoring framework)", "authors": "Kaplan, E. L. and Meier, P.", "year": 1958, "doi": "10.1080/01621459.1958.10501452", "url": "https://doi.org/10.1080/01621459.1958.10501452", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "Z_t^{(\\text{drought})} = \\frac{\\tau_t - \\hat{\\mu}_{\\tau}}{\\hat{\\sigma}_{\\tau}}, \\qquad \\tau_t = t_{\\text{now}} - t_{\\text{last goal}}, \\qquad \\hat{\\mu}_{\\tau} = \\mathbb{E}[\\tau]\\ \\text{(inter-goal time, reference distribution)}",
    "formula_name": "Goal Drought Anomaly"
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
      "qwen/qwen3.7-flash": "\\text{gda}_t=\\phi^{-1}(p(x_t\\leqk|mu_t))",
      "anthropic/claude-haiku-5.5": "z_t^{(\\text{drought})}=frac{\\tau_t-\\hat{mu}_{\\tau}}{\\hat{sigma}_{\\tau}}\\qquad\\tau_t=t_{\\text{now}}-t_{\\text{lastgoal}}\\qquad\\hat{mu}_{\\tau}=\\mathbb{e}[\\tau]\\\\text{(inter-goaltimereferencedistribution)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\phi^{-1}",
        "k",
        "lambda(t)",
        "mu_t"
      ],
      "anthropic/claude-haiku-5.5": [
        "lambda_hat",
        "p_t",
        "t_lastgoal",
        "t_now",
        "tau_t",
        "z_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11009-015-9443-6",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/s11009-015-9443-6",
        "https://www.researchgate.net/publication/228389889_regression_to_the_mean_in_sports_betting",
        "karolk.&rafterya.e.",
        "ontheuseofthepoissondistributioninmodellingfootballscoring",
        "regressiontothemeaninsportsbetting",
        "title",
        "url",
        "vickersj.t.",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1080/01621459.1958.10501452",
        "10.1111/1467-9876.00065",
        "10.1111/j.1467-9574.1982.tb00782.x"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "GDA = -1.10. Stronger drought signal.",
      "anthropic/claude-haiku-5.5": "Still unremarkable under the exponential reference; drought is long but not anomalous relative to the rate."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


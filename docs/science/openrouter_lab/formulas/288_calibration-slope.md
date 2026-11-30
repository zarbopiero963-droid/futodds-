# 288 — Calibration Slope (logistic recalibration slope, Cox–Miller calibration slope)

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{logit}\,\hat{p}_i \;=\; \alpha + \beta\,\eta_i, \qquad \eta_i = \text{logit}\,p_i^{\text{model}},\qquad \hat{\beta} = \arg\max_{\beta}\ell(\beta)\ \text{with}\ \ell(\alpha,\beta)=\sum_{i=1}^{n}\left[y_i(\alpha+\beta\eta_i)-\log\left(1+e^{\alpha+\beta\eta_i}\right)\right]
$$

## Derivation

Let y_i\in\{0,1\} be observed binary outcomes and p_i^{model} the predicted probability from a fitted prediction model. Define the linear predictor \eta_i=\text{logit}(p_i^{model}). Regressing y_i on \eta_i via logistic regression yields \hat\beta. Score equations: \partial\ell/\partial\beta=\sum_i \eta_i(y_i-\pi_i)=0 with \pi_i=\text{expit}(\alpha+\beta\eta_i). Under a well-calibrated model, the true population relation is \alpha=0,\beta=1. Expanding around this point, a Newton step gives \hat\beta\approx \beta_0 + I^{-1}U, with information I=\sum_i \pi_i(1-\pi_i)\eta_i^2 and score U. The asymptotic variance is \widehat{\text{Var}}(\hat\beta)=[\mathbf{I}^{-1}]_{\beta\beta} from the joint 2\times2 information matrix, enabling Wald intervals. A slope \hat\beta<1 indicates overfitting (predictions too extreme); \hat\beta>1 indicates underconfidence.

## Variables

```json
[
  {
    "name": "y_i",
    "meaning": "observed binary outcome for subject i",
    "unit": "dimensionless (0/1)"
  },
  {
    "name": "p_i^{model}",
    "meaning": "model-predicted probability for subject i",
    "unit": "dimensionless (0,1)"
  },
  {
    "name": "\\eta_i",
    "meaning": "linear predictor (logit of model probability)",
    "unit": "dimensionless (log-odds)"
  },
  {
    "name": "\\alpha",
    "meaning": "calibration intercept (logistic recalibration)",
    "unit": "dimensionless (log-odds)"
  },
  {
    "name": "\\beta",
    "meaning": "calibration slope",
    "unit": "dimensionless"
  },
  {
    "name": "n",
    "meaning": "sample size of validation set",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Compute predicted probabilities p_i^{model} from the fixed development model on the validation sample.
- 2. Transform to linear predictor eta_i = logit(p_i^{model}); guard boundary values away from 0 and 1.
- 3. Fit the logistic model logit P(y_i=1) = alpha + beta * eta_i by maximum likelihood (Fisher scoring / Newton-Raphson).
- 4. Extract beta-hat and its standard error from the inverse observed information matrix.
- 5. Form a Wald interval beta-hat +- z_{1-alpha/2} * SE(beta-hat).
- 6. Interpret: beta-hat < 1 indicates overfitting; beta-hat > 1 indicates underfitting of extremes.
- 7. Optionally test H0: beta = 1 with a likelihood-ratio or Wald statistic.

## Numeric examples

```json
[
  {
    "setup": "Validation sample n=500, 100 events; model outputs eta_i spanning [-3,2]; fitted logistic recalibration gives beta-hat=0.82, SE=0.09, alpha-hat=0.10.",
    "steps": "Wald 95% CI: 0.82 +- 1.96*0.09 = [0.644, 0.996]. Test H0: beta=1 gives z=(0.82-1)/0.09=-2.0, p approx 0.046.",
    "expected": "Slope below 1 with CI excluding or touching 1 indicates mild overfitting; model predictions too extreme and recalibration shrinkage of about 0.82 recommended."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "An Introduction to Calibration Analysis", "authors": "Vickers, A. J., & Elkin, E. B.", "year": 2006, "doi": "10.1002/sim.2401", "url": "https://doi.org/10.1002/sim.2401", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Calibration of Prognostic Models: Assessment of Calibration", "authors": "Steyerberg E.W., Vickers A.J., Cook N.R., et al.", "year": 2010, "doi": "10.1097/EDE.0b013e3181c30fb2", "url": "https://doi.org/10.1097/EDE.0b013e3181c30fb2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Calibration: the Achilles heel of predictive analytics", "authors": "Van Calster B., McLernon D.J., van Smeden M., et al.", "year": 2019, "doi": "10.1186/s12916-019-1466-7", "url": "https://doi.org/10.1186/s12916-019-1466-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Assessing the calibration of dichotomous outcome models", "authors": "Cox D.R.", "year": 1958, "doi": "10.2307/2983296", "url": "https://doi.org/10.2307/2983296", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Regression Modeling Strategies (2nd ed.)", "authors": "Harrell F.E.", "year": 2015, "doi": "10.1007/978-3-319-19425-7", "url": "https://doi.org/10.1007/978-3-319-19425-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{logit}\\,\\hat{p}_i \\;=\\; \\alpha + \\beta\\,\\eta_i, \\qquad \\eta_i = \\text{logit}\\,p_i^{\\text{model}},\\qquad \\hat{\\beta} = \\arg\\max_{\\beta}\\ell(\\beta)\\ \\text{with}\\ \\ell(\\alpha,\\beta)=\\sum_{i=1}^{n}\\left[y_i(\\alpha+\\beta\\eta_i)-\\log\\left(1+e^{\\alpha+\\beta\\eta_i}\\right)\\right]",
    "formula_name": "Calibration Slope (logistic recalibration slope, Cox–Miller calibration slope)"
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
      "qwen/qwen3.7-flash": "\\beta=\\arg\\min_{\\beta}sum_{m=1}^{m}w_m(a_m-sigma(\\alpha^*+\\beta\\cdotp_m))^2",
      "anthropic/claude-haiku-5.5": "\\text{logit}\\\\hat{p}_i\\=\\\\alpha+\\beta\\\\eta_i\\qquad\\eta_i=\\text{logit}\\p_i^{\\text{model}}\\qquad\\hat{\\beta}=\\arg\\max_{\\beta}\\ell(\\beta)\\\\text{with}\\\\ell(\\alpha\\beta)=sum_{i=1}^{n}[y_i(\\alpha+\\beta\\eta_i)-\\log(1+e^{\\alpha+\\beta\\eta_i})]"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha^*",
        "\\beta",
        "a_m",
        "p_m",
        "w_m"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\alpha",
        "\\beta",
        "\\eta_i",
        "n",
        "p_i^{model}",
        "y_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/sim.2401"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-3-319-19425-7",
        "10.1097/ede.0b013e3181c30fb2",
        "10.1186/s12916-019-1466-7",
        "10.2307/2983296"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "\\beta^* \\approx 0.85 (indicating mild overconfidence)",
      "anthropic/claude-haiku-5.5": "Slope below 1 with CI excluding or touching 1 indicates mild overfitting; model predictions too extreme and recalibration shrinkage of about 0.82 recommended."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


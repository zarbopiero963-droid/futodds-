# 289 — Calibration Intercept (calibration-in-the-large, logistic recalibration intercept)

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\hat\alpha = \arg\max_{\alpha}\ \sum_{i=1}^{n}\left[y_i(\alpha+\hat\beta\eta_i)-\log\left(1+e^{\alpha+\hat\beta\eta_i}\right)\right], \qquad \text{CITL: } \hat\alpha_{\text{CITL}}\ \text{with}\ \beta\equiv 1
$$

## Derivation

Fix the slope at its ideal value beta=1 (offset model): logit P(y_i=1)=eta_i+alpha. Score equation: sum_i (y_i - expit(eta_i+alpha))=0, giving sum_i pi_i(alpha) = sum_i y_i, i.e. the mean predicted probability under the recalibrated alpha equals the observed event rate. Solving via Newton iteration: alpha^{(k+1)} = alpha^{(k)} + [sum_i pi_i(1-pi_i)]^{-1} sum_i (y_i - pi_i). When the slope is estimated jointly, the intercept is obtained from the bivariate MLE; its variance is [I^{-1}]_{alpha alpha} with I = sum_i pi_i(1-pi_i) [1, eta_i; eta_i, eta_i^2]. Alpha = 0 with beta = 1 indicates perfect mean calibration; alpha > 0 signals systematic underprediction, alpha < 0 overprediction. Note: the joint-model intercept depends on the centering of eta; centering eta at its mean makes alpha the log-odds of observed vs predicted average.

## Variables

```json
[
  {
    "name": "alpha-hat",
    "meaning": "estimated calibration intercept (log-odds offset)",
    "unit": "dimensionless (log-odds)"
  },
  {
    "name": "eta_i",
    "meaning": "linear predictor (logit of model probability)",
    "unit": "dimensionless (log-odds)"
  },
  {
    "name": "beta-hat",
    "meaning": "estimated calibration slope (fixed at 1 for CITL)",
    "unit": "dimensionless"
  },
  {
    "name": "pi_i",
    "meaning": "recalibrated predicted probability expit(alpha+beta*eta_i)",
    "unit": "dimensionless (0,1)"
  },
  {
    "name": "y_i",
    "meaning": "observed binary outcome",
    "unit": "dimensionless (0/1)"
  }
]
```

## Theoretical algorithm

- 1. Compute eta_i = logit(p_i^{model}) on the validation sample.
- 2. Option A (CITL): fit logistic regression with offset eta_i, estimating alpha only.
- 3. Option B (joint): fit logit P(y)=alpha+beta*eta and read alpha-hat from the joint MLE.
- 4. Obtain SE(alpha-hat) from the inverse information matrix.
- 5. Build Wald CI alpha-hat +- z*SE and test H0: alpha=0.
- 6. Interpret sign: positive alpha means underprediction; negative means overprediction on average.

## Numeric examples

```json
[
  {
    "setup": "n=400, 60 events; mean predicted probability 0.20 while observed rate is 0.15; CITL fit yields alpha-hat = -0.38, SE = 0.11.",
    "steps": "Check: logit(0.15)-logit(0.20)=-1.735+1.386=-0.349, consistent with CITL estimate. Wald 95% CI: -0.38 +- 0.216 = [-0.596, -0.164]; z=-3.45.",
    "expected": "Negative intercept significantly different from 0: the model overpredicts risk on average; a recalibration shift of about -0.38 on the log-odds scale is indicated."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Probabilistic Outputs for Classifier Models", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "John Platt", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/3091561.3091609", "doi": "10.5555/3091561.3091609", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.cs.toronto.edu/~john/papers/platt.pdf", "doi": "", "status": "pending_verification"}
- {"title": "On the Theory of ROC Analysis", "doi": "", "status": "pending_verification"}
- {"title": "E.F. Hand", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-89483-5_1", "doi": "10.1007/978-0-387-89483-5_1", "status": "pending_verification"}
- {"title": "Calibration of Prognostic Models: Assessment of Calibration", "authors": "Steyerberg E.W., Vickers A.J., Cook N.R., et al.", "year": 2010, "doi": "10.1097/EDE.0b013e3181c30fb2", "url": "https://doi.org/10.1097/EDE.0b013e3181c30fb2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A calibration hierarchy for risk models was defined: from utopia to empirical data", "authors": "Van Calster B., Nieboer D., Vergouwe Y., et al.", "year": 2016, "doi": "10.1016/j.jclinepi.2015.12.005", "url": "https://doi.org/10.1016/j.jclinepi.2015.12.005", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Calibration: the Achilles heel of predictive analytics", "authors": "Van Calster B., McLernon D.J., van Smeden M., et al.", "year": 2019, "doi": "10.1186/s12916-019-1466-7", "url": "https://doi.org/10.1186/s12916-019-1466-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Regression Modeling Strategies (2nd ed.)", "authors": "Harrell F.E.", "year": 2015, "doi": "10.1007/978-3-319-19425-7", "url": "https://doi.org/10.1007/978-3-319-19425-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\hat\\alpha = \\arg\\max_{\\alpha}\\ \\sum_{i=1}^{n}\\left[y_i(\\alpha+\\hat\\beta\\eta_i)-\\log\\left(1+e^{\\alpha+\\hat\\beta\\eta_i}\\right)\\right], \\qquad \\text{CITL: } \\hat\\alpha_{\\text{CITL}}\\ \\text{with}\\ \\beta\\equiv 1",
    "formula_name": "Calibration Intercept (calibration-in-the-large, logistic recalibration intercept)"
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
      "qwen/qwen3.7-flash": "\\hat{p}_{cal}=sigma(\\alpha\\cdot\\logit(p_{raw})+\\beta)=frac{1}{1+e^{-(\\alpha\\ln(frac{p_{raw}}{1-p_{raw}})+\\beta)}}",
      "anthropic/claude-haiku-5.5": "\\hat\\alpha=\\arg\\max_{\\alpha}\\sum_{i=1}^{n}[y_i(\\alpha+\\hat\\beta\\eta_i)-\\log(1+e^{\\alpha+\\hat\\beta\\eta_i})]\\qquad\\text{citl:}\\hat\\alpha_{\\text{citl}}\\\\text{with}\\\\beta\\equiv1"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "alpha",
        "beta",
        "p_cal",
        "p_raw",
        "y"
      ],
      "anthropic/claude-haiku-5.5": [
        "alpha-hat",
        "beta-hat",
        "eta_i",
        "pi_i",
        "y_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-89483-5_1",
        "10.5555/3091561.3091609",
        "authors",
        "doi",
        "e.f.hand",
        "https://www.cs.toronto.edu/~john/papers/platt.pdf",
        "johnplatt",
        "onthetheoryofrocanalysis",
        "probabilisticoutputsforclassifiermodels",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-3-319-19425-7",
        "10.1016/j.jclinepi.2015.12.005",
        "10.1097/ede.0b013e3181c30fb2",
        "10.1186/s12916-019-1466-7"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Calibrated probability for input 0.5 becomes ~0.38, reflecting that half the '0.5' predictions were actually failures.",
      "anthropic/claude-haiku-5.5": "Negative intercept significantly different from 0: the model overpredicts risk on average; a recalibration shift of about -0.38 on the log-odds scale is indicated."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


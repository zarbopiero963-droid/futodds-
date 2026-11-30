# I55 — Upset Probability Index (UPI)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle UPI = \sigma\left( \alpha + \sum_{j=1}^p w_j\Delta_j + \beta\ln\frac{E_{fav}}{E_{und}} + \gamma S\right),\\
\text{where }\sigma(x)=\frac{1}{1+e^{-x}}
$$

## Derivation

1. We begin with logistic probability form for a binary outcome (upset occurs: underdog wins =1; else 0). The canonical logistic model writes
\\
\displaystyle P(Y=1|X)=\sigma(\eta),\\
\displaystyle\eta=\alpha+\mathbf{w}^T\mathbf{\Delta}+\beta\ln\frac{E_{fav}}{E_{und}}+\gamma S.
\\
Here \mathbf{\Delta}=(\Delta_1,...,\Delta_p) are standardized indicator contrasts (features) representing measurable pre-match differences (form, Elo gaps, rest days, travel, surface advantage, injuries as indicator variables). The log odds ratio term with bookmaker implied expectations E_{fav}, E_{und} models market-implied strength asymmetry; taking log-ratio centers multiplicative market effects additively on the logit scale. S is a composite contextual score (see variables) capturing upset-prone conditions (e.g., cup tie, rivalry).\\
2. The Upset Probability Index (UPI) is the model probability P(Y=1|X) scaled to [0,1]; the logistic link ensures probabilistic consistency.\\
3. Choice of features and weights w_j arises from maximum likelihood estimation under iid Bernoulli trials assumption or from Bayesian posterior estimation with priors on (\alpha,\mathbf{w},\beta,\gamma).\\
4. Alternative parametrizations: one may replace the log market ratio with odds-implied probabilities p_fav,p_und and include logit(p_und) as a covariate; equivalently include bookmaker margin adjustments.\\
5. Posterior predictive calibration or isotonic regression can be applied post-hoc to correct probability miscalibration.

## Variables

```json
[
  {
    "name": "UPI",
    "meaning": "Upset Probability Index — probability that the underdog wins",
    "unit": "unitless (0..1)"
  },
  {
    "name": "\\alpha",
    "meaning": "intercept (baseline log-odds of upset when covariates zero)",
    "unit": "log-odds"
  },
  {
    "name": "w_j",
    "meaning": "weight for j-th indicator feature \\Delta_j",
    "unit": "log-odds per feature unit"
  },
  {
    "name": "\\Delta_j",
    "meaning": "standardized j-th indicator feature (e.g., Elo difference, rest days difference, home advantage indicator)",
    "unit": "standardized units (z-score) or unit indicated per feature"
  },
  {
    "name": "E_{fav}, E_{und}",
    "meaning": "market implied expectation (price/odds-converted expectation) for favorite and underdog",
    "unit": "probability (0..1) or implied expectation in same units; if raw odds used, see text"
  },
  {
    "name": "\\beta",
    "meaning": "weight on log market ratio",
    "unit": "log-odds per log-ratio"
  },
  {
    "name": "S",
    "meaning": "contextual upset-proneness score (composite scalar)",
    "unit": "standardized score (z-score)"
  },
  {
    "name": "\\gamma",
    "meaning": "weight on contextual score S",
    "unit": "log-odds per S unit"
  }
]
```

## Theoretical algorithm

- 1. Specify indicator features \{\Delta_j\} constructed from pre-match data: convert raw metrics (Elo gaps, rest days difference, venue) into standardized variables (z-scores) or binary indicators.
- 2. Compute market log-ratio: ln(E_{fav}/E_{und}) using implied probabilities; if bookmakers provide odds o_f,o_u, convert via E=1/o adjusted for margin (see required data).
- 3. Construct contextual score S by weighted sum of upset-prone situation indicators (e.g., rivalry=1, cup match=1, away-short-travel=1) optionally standardized.
- 4. Estimate parameters (\alpha,\mathbf{w},\beta,\gamma) by maximum likelihood: maximize L=\prod_i UPI_i^{y_i}(1-UPI_i)^{1-y_i}, where UPI_i=\sigma(\eta_i). Alternatively, use Bayesian inference with priors specified above.
- 5. Validate model calibration using Brier score, reliability diagrams; apply recalibration (Platt scaling or isotonic regression) if miscalibrated.
- 6. For a new pre-match instance, compute \eta and UPI=\sigma(\eta); optionally produce uncertainty intervals via parameter covariance or posterior samples.
- 7. If live updating is allowed (not for PRE-MATCH card), incorporate live covariates (in-play events) and refit or update parameters with sequential Bayesian updating.

## Numeric examples

```json
[
  {
    "setup": "Two pre-match teams, features: Elo_diff (fav - und) = 120 (Elo fav higher), rest_days_diff = 2 (fav more rest), home_adv = 0 (underdog home), bookmaker odds: fav 1.40, und 3.80 before margin removal. Model parameters: \\alpha=-1.2, w_1 = -0.8 on standardized Elo_diff (we standardize Elo_diff by dividing by 80 -> 120/80=1.5), w_2 = -0.2 on rest_days_diff (standardized by 2 ->1.0), \\beta=0.9, \\gamma=0.5, S=1 (rivalry).",
    "steps": "1) Compute standardized features: \\Delta_1=1.5, \\Delta_2=1.0. 2) Compute implied probabilities: raw reciprocals p_f=1/1.40=0.7143, p_u=1/3.80=0.2632. Remove a simple margin by proportional scaling: sum=0.9775 -> normalized p_f=0.7307, p_u=0.2693. 3) log market ratio ln(E_f/E_u)=ln(0.7307/0.2693)=ln(2.713)=1.0 (approx). 4) Linear predictor: \\eta= -1.2 + (-0.8)*1.5 + (-0.2)*1.0 + 0.9*1.0 + 0.5*1 = -1.2 -1.2 -0.2 +0.9 +0.5 = -1.2. 5) UPI = sigma(-1.2)=1/(1+e^{1.2})=0.231.",
    "expected": "The model yields UPI ~0.23 i.e., 23% upset probability for the underdog."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Logit Model for Binary Outcomes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hosmer, D.W.", "doi": "", "status": "pending_verification"}
- {"title": "Lemeshow, S.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/0471722146", "doi": "10.1002/0471722146", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "An Introduction to Statistical Learning: with Applications in R", "authors": "Gareth James, Daniela Witten, Trevor Hastie, Robert Tibshirani", "year": 2013, "doi": "10.1007/978-1-4614-7138-7", "url": "https://doi.org/10.1007/978-1-4614-7138-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Calibration of modern neural networks", "authors": "Chuan Guo, Geoff Pleiss, Yu Sun, Kilian Q. Weinberger", "year": 2017, "doi": "10.48550/ARXIV.1706.04599", "url": "https://doi.org/10.48550/ARXIV.1706.04599", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On the evaluation of probability forecasts", "authors": "Tilmann Gneiting, Adrian E. Raftery", "year": 2007, "doi": "10.1198/016214506000001437", "url": "https://doi.org/10.1198/016214506000001437", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\text{UPI} = \\Phi\\left( \\frac{\\ln(p_{\\text{underdog}}) - \\ln(p_{\\text{favorite}})}{\\sigma_{\\text{match}}} \\right)",
    "formula_name": "Upset Probability Index (UPI)"
  },
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle UPI = \\sigma\\left( \\alpha + \\sum_{j=1}^p w_j\\Delta_j + \\beta\\ln\\frac{E_{fav}}{E_{und}} + \\gamma S\\right),\\\\\n\\text{where }\\sigma(x)=\\frac{1}{1+e^{-x}}",
    "formula_name": "Upset Probability Index (UPI)"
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
      "qwen/qwen3.7-flash": "\\text{upi}=\\phi(frac{\\ln(p_{\\text{underdog}})-\\ln(p_{\\text{favorite}})}{sigma_{\\text{match}}})",
      "openai/gpt-5-mini": "\\displaystyleupi=sigma(\\alpha+sum_{j=1}^pw_j\\delta_j+\\beta\\lnfrac{e_{fav}}{e_{und}}+\\gammas)\\\\\\text{where}sigma(x)=frac{1}{1+e^{-x}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "p_favorite",
        "p_underdog",
        "phi",
        "sigma_match"
      ],
      "openai/gpt-5-mini": [
        "\\alpha",
        "\\beta",
        "\\delta_j",
        "\\gamma",
        "e_{fav}e_{und}",
        "s",
        "upi",
        "w_j"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/0471722146",
        "authors",
        "doi",
        "hosmerd.w.",
        "https://doi.org/10.1002/0471722146",
        "lemeshows.",
        "thelogitmodelforbinaryoutcomes",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4614-7138-7",
        "10.1198/016214506000001437",
        "10.48550/arxiv.1706.04599"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "UPI = 0.11 (11% chance of upset)",
      "openai/gpt-5-mini": "The model yields UPI ~0.23 i.e., 23% upset probability for the underdog."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


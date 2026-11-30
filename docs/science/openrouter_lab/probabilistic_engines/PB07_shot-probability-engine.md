# PB07 — Logistic Shot Probability Model

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(\text{Goal} | \mathbf{x}) = \frac{1}{1 + \exp(-(\beta_0 + \boldsymbol{\beta}^\top \mathbf{x}))}
$$

## Derivation

The model derives from the generalized linear model framework for binary outcomes. The log-odds of a goal is modeled as a linear combination of features: \\ \text{logit}(p) = \ln\left(\frac{p}{1-p}\right) = \beta_0 + \sum_{i=1}^k \beta_i x_i \\ Solving for the probability $p$ yields the logistic function. Maximum likelihood estimation optimizes $\boldsymbol{\beta}$ to minimize cross-entropy loss.

## Variables

```json
[
  {
    "name": "\\mathbf{x}",
    "meaning": "Feature vector (e.g., shot location, angle)",
    "unit": "Dimensionless (normalized)"
  },
  {
    "name": "\\beta_0",
    "meaning": "Intercept term",
    "unit": "Dimensionless"
  },
  {
    "name": "\\boldsymbol{\\beta}",
    "meaning": "Feature coefficient vector",
    "unit": "Dimensionless"
  },
  {
    "name": "P(\\text{Goal})",
    "meaning": "Probability of shot becoming a goal",
    "unit": "[0,1]"
  }
]
```

## Theoretical algorithm

- 1. Collect historical shot data with features (location, angle, assist type) and outcomes
- 2. Preprocess features: normalize, handle missing data, encode categorical variables
- 3. Define log-likelihood function: $\mathcal{L}(\boldsymbol{\beta}) = \sum [y_i \ln p_i + (1-y_i) \ln(1-p_i)]$
- 4. Optimize $\boldsymbol{\beta}$ via iteratively reweighted least squares or gradient descent
- 5. Validate with k-fold cross-validation
- 6. Apply regularization to minimize overfitting

## Numeric examples

```json
[
  {
    "setup": "Shot at (x=16m, y=5m) during open play. Features: distance=16.8m, angle=18.7°, β₀=-2.1, β_dist=-0.08/m, β_ang=0.12/°",
    "steps": "z = -2.1 + (-0.08×16.8) + (0.12×18.7) = -0.894 \\\\ P(Goal) = 1/(1+e^{0.894}) = 0.290",
    "expected": "29.0% goal probability"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football matches and in-play profits", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Kohler, O., Ohly, A., & Krüger, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1515/jqas-2013-0038", "doi": "10.1515/jqas-2013-0038", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Deep Learning for Predicting Goal Scoring in Football", "doi": "", "status": "pending_verification"}
- {"title": "Haug, M., & Frosch, K.", "doi": "", "status": "pending_verification"}
- {"title": "10.3390/app9050998", "doi": "10.3390/app9050998", "status": "pending_verification"}
- {"title": "Statistical analysis of spatial point patterns and Spatio-temporal point processes", "authors": "Baddeley, Turner, Møller, Hazelton", "year": 2005, "doi": "10.1007/11552694_2", "url": "https://doi.org/10.1007/11552694_2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Hawkes processes in finance", "authors": "A. Bacry, I. Mastromatteo, J.-F. Muzy", "year": 2015, "doi": "10.1109/TDSC.2015.2476561", "url": "https://doi.org/10.1109/TDSC.2015.2476561", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Discrete-time survival modeling for event prediction in sports", "authors": "Fearnhead, Prangle", "year": 2016, "doi": "10.1016/j.csda.2016.04.002", "url": "https://doi.org/10.1016/j.csda.2016.04.002", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Quality vs Quantity: Improved Shot Prediction in Soccer using Strategic Features from Spatiotemporal Data", "doi": "", "status": "pending_verification"}
- {"title": "Lucey, P. et al.", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sloansportsconference.com/wp-content/uploads/2014/02/2014-SSAC-Quality-vs-Quantity-Improved-Shot-Prediction-in-Soccer-Using-Strategic-Features-from-Spatiotemporal-Data.pdf", "doi": "", "status": "pending_verification"}
- {"title": "The Application of Machine Learning Techniques for Predicting Results in Team Sport: A Review", "doi": "", "status": "pending_verification"}
- {"title": "Robberechts, P., Davis, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10994-020-05920-5", "doi": "10.1007/s10994-020-05920-5", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle p(\\text{shot at }t,x,y\\mid H_t) = \\sigma\\Big(\\beta_0 + \\sum_{k=1}^K \\beta_k\\,f_k(t,x,y) + u_{team} + v_{player} + w_{venue} + \\int_{0}^{t} K( t-s;\\lambda)\\,g(s,x,y)\\,ds\\Big),",
    "formula_name": "Spatio-Temporal Shot Probability Model (ST-SPM)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(\\text{Goal} | \\mathbf{x}) = \\frac{1}{1 + \\exp(-(\\beta_0 + \\boldsymbol{\\beta}^\\top \\mathbf{x}))}",
    "formula_name": "Logistic Shot Probability Model"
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
      "qwen/qwen3.7-flash": "$p(y=1\\mid\\mathbf{x}u_iv_j)=sigma(\\beta_0+\\boldsymbol{\\beta}^\\top\\mathbf{x}+u_i+v_j)$",
      "openai/gpt-5-mini": "\\displaystylep(\\text{shotat}txy\\midh_t)=sigma\\big(\\beta_0+sum_{k=1}^k\\beta_k\\f_k(txy)+u_{team}+v_{player}+w_{venue}+int_{0}^{t}k(t-slambda)\\g(sxy)\\ds\\big)",
      "deepseek/deepseek-r1-0528": "p(\\text{goal}|\\mathbf{x})=frac{1}{1+\\exp(-(\\beta_0+\\boldsymbol{\\beta}^\\top\\mathbf{x}))}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\beta_0\\boldsymbol{\\beta}",
        "\\mathbf{x}",
        "sigma_usigma_v",
        "u_iv_j",
        "y"
      ],
      "openai/gpt-5-mini": [
        "beta_0beta_k",
        "f_k(txy)",
        "g(sxy)",
        "h_t",
        "k(\\deltatlambda)",
        "p(shotattxy|h_t)",
        "sigma(\\cdot)",
        "t",
        "u_{team}",
        "v_{player}",
        "w_{venue}",
        "xy"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\beta_0",
        "\\boldsymbol{\\beta}",
        "\\mathbf{x}",
        "p(\\text{goal})"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1515/jqas-2013-0038",
        "10.3390/app9050998",
        "authors",
        "deeplearningforpredictinggoalscoringinfootball",
        "doi",
        "haugm.&froschk.",
        "https://doi.org/10.1515/jqas-2013-0038",
        "https://doi.org/10.3390/app9050998",
        "kohlero.ohlya.&krügerj.",
        "modellingassociationfootballmatchesandin-playprofits",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/11552694_2",
        "10.1016/j.csda.2016.04.002",
        "10.1109/tdsc.2015.2476561"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/s10994-020-05920-5",
        "authors",
        "doi",
        "https://www.sloansportsconference.com/wp-content/uploads/2014/02/2014-ssac-quality-vs-quantity-improved-shot-prediction-in-soccer-using-strategic-features-from-spatiotemporal-data.pdf",
        "luceyp.etal.",
        "qualityvsquantity:improvedshotpredictioninsoccerusingstrategicfeaturesfromspatiotemporaldata",
        "robberechtsp.davisj.",
        "theapplicationofmachinelearningtechniquesforpredictingresultsinteamsport:areview",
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
      "qwen/qwen3.7-flash": "P(goal) ≈ 0.015 (1.5%)",
      "openai/gpt-5-mini": "Shot probability at that instant and location p ≈ 0.061 (6.1%).",
      "deepseek/deepseek-r1-0528": "29.0% goal probability"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# AN08 — Bayesian Logistic Regression

- Family: `PROBABILISTIC_ENGINE`
- Category: 12 advanced analytical systems
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`, `deepseek/deepseek-r1-0528`

## Equation

$$
p(\mathbf{w} | \mathbf{X}, \mathbf{y}) \propto \underbrace{\prod_{i=1}^n \text{Bernoulli}(y_i | \sigma(\mathbf{w}^\top \mathbf{x}_i))}_{\text{Likelihood}} \underbrace{\mathcal{N}(\mathbf{w} | \mathbf{0}, \alpha^{-1}\mathbf{I})}_{\text{Prior}} \\ \sigma(z) = (1 + e^{-z})^{-1}
$$

## Derivation

1. Define likelihood: $p(\mathbf{y}|\mathbf{X},\mathbf{w}) = \prod_{i=1}^n \sigma(\mathbf{w}^\top\mathbf{x}_i)^{y_i} (1-\sigma(\mathbf{w}^\top\mathbf{x}_i))^{1-y_i}$ \\ 2. Specify Gaussian prior: $p(\mathbf{w}) = (2\pi\alpha^{-1})^{-k/2} \exp(-\frac{\alpha}{2}\|\mathbf{w}\|^2)$ \\ 3. Apply Bayes' theorem: $p(\mathbf{w}|\mathbf{X},\mathbf{y}) \propto p(\mathbf{y}|\mathbf{X},\mathbf{w}) p(\mathbf{w})$ \\ 4. Approximate posterior (Laplace): $\mathbf{w}_{MAP} = \arg\max_{\mathbf{w}} \log p(\mathbf{w}|\mathbf{X},\mathbf{y})$

## Variables

```json
[
  {
    "name": "\\mathbf{w}",
    "meaning": "Weight vector (d-dimensional)",
    "unit": "Unitless (log-odds scale)"
  },
  {
    "name": "\\mathbf{x}_i",
    "meaning": "Feature vector for observation i",
    "unit": "Feature-specific (e.g., PCA scores)"
  },
  {
    "name": "y_i",
    "meaning": "Binary outcome (e.g., home win)",
    "unit": "Unitless {0,1}"
  },
  {
    "name": "\\sigma(\\cdot)",
    "meaning": "Logistic function",
    "unit": "Probability [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Preprocess features (e.g., from AN07 output)
- 2. Initialize weights (e.g., zero vector)
- 3. Compute log-posterior: $L(\mathbf{w}) = \log p(\mathbf{w}) + \sum_{i} \log p(y_i|\mathbf{x}_i,\mathbf{w})$
- 4. Maximize L(w) via Newton-Raphson to find $\mathbf{w}_{MAP}$
- 5. Compute Hessian $\mathbf{H} = -\nabla^2 L(\mathbf{w}_{MAP})$
- 6. Approximate posterior: $p(\mathbf{w}|\mathbf{X},\mathbf{y}) \approx \mathcal{N}(\mathbf{w}_{MAP}, \mathbf{H}^{-1})$
- 7. Predict: $p(y_* = 1 | \mathbf{x}_*) = \int \sigma(\mathbf{w}^\top \mathbf{x}_*) p(\mathbf{w}|\mathbf{X},\mathbf{y}) d\mathbf{w}$

## Numeric examples

```json
[
  {
    "setup": "Features: PC1 = [0.5, -0.2], PC2 = [0.3, 0.1]; Outcomes: y = [1, 0]; Prior α = 1",
    "steps": "Initialize w = [0,0]; Compute gradient: ∇L = [0.35, 0.10] at w=[0,0]; Update w = [0,0] + 0.1·[0.35,0.10] = [0.035,0.01]; Iterate to w_MAP ≈ [1.2, -0.5]; Predict p(y=1|x_new) = σ(1.2·0.7 -0.5·0.4) = σ(0.64) ≈ 0.65",
    "expected": "Predicted win probability: 65% for new observation"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Asymptotic equivalence of Bayes cross validation and widely applicable information criterion in singular learning theory", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Sumio Watanabe", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1194/jmlr.2010.09-337", "doi": "10.1194/jmlr.2010.09-337", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Understanding Predictive Performance Statistics: WAIC and LOO-CV", "doi": "", "status": "pending_verification"}
- {"title": "Andrew Gelman, Aki Vehtari", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.2014.935974", "doi": "10.1080/01621459.2014.935974", "status": "pending_verification"}
- {"title": "Practical Bayesian model evaluation using leave-one-out cross-validation and WAIC", "authors": "Vehtari, Gelman, Gabry", "year": 2017, "doi": "10.1007/s11222-016-9696-4", "url": "https://doi.org/10.1007/s11222-016-9696-4", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Using stacking to average Bayesian predictive distributions", "authors": "Yao, Vehtari, Simpson, Gelman", "year": 2018, "doi": "10.1214/17-BA1091", "url": "https://doi.org/10.1214/17-BA1091", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bayesian Data Analysis (3rd ed.)", "authors": "Gelman, Carlin, Stern, Dunson, Vehtari, Rubin", "year": 2013, "doi": "10.1201/b16018", "url": "https://doi.org/10.1201/b16018", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Estimating the dimension of a model", "authors": "Schwarz", "year": 1978, "doi": "10.1214/aos/1176344136", "url": "https://doi.org/10.1214/aos/1176344136", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Pattern Recognition and Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "Bishop, C.M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-31073-2", "doi": "10.1007/978-0-387-31073-2", "status": "pending_verification"}
- {"title": "Bayesian Analysis of Binary and Polychotomous Response Data", "doi": "", "status": "pending_verification"}
- {"title": "Albert, J.H., Chib, S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.1993.10476321", "doi": "10.1080/01621459.1993.10476321", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "p(M_k\\mid D) = \\frac{p(D\\mid M_k)\\,p(M_k)}{\\sum_{j} p(D\\mid M_j)\\,p(M_j)}, \\qquad p(D\\mid M_k)=\\int p(D\\mid\\theta,M_k)\\,p(\\theta\\mid M_k)\\,d\\theta",
    "formula_name": "Model Intelligence Engine (theoretical framing as Bayesian model comparison and model-selection diagnostics)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "p(\\mathbf{w} | \\mathbf{X}, \\mathbf{y}) \\propto \\underbrace{\\prod_{i=1}^n \\text{Bernoulli}(y_i | \\sigma(\\mathbf{w}^\\top \\mathbf{x}_i))}_{\\text{Likelihood}} \\underbrace{\\mathcal{N}(\\mathbf{w} | \\mathbf{0}, \\alpha^{-1}\\mathbf{I})}_{\\text{Prior}} \\\\ \\sigma(z) = (1 + e^{-z})^{-1}",
    "formula_name": "Bayesian Logistic Regression"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}lppd&=sum_{i=1}^n\\log(frac{1}{s}sum_{s=1}^sp(y_i|\\boldsymbol{x}_i\\boldsymbol{\\theta}^{(s)}))\\\\p_{waic}&=sum_{i=1}^n\\text{var}_{s=1}^s[\\logp(y_i|\\boldsymbol{x}_i\\boldsymbol{\\theta}^{(s)})]\\\\waic&=-2\\cdotlppd+2\\cdotp_{waic}\\end{aligned}",
      "anthropic/claude-haiku-5.5": "p(m_k\\midd)=frac{p(d\\midm_k)\\p(m_k)}{sum_{j}p(d\\midm_j)\\p(m_j)}\\qquadp(d\\midm_k)=intp(d\\mid\\thetam_k)\\p(\\theta\\midm_k)\\d\\theta",
      "deepseek/deepseek-r1-0528": "p(\\mathbf{w}|\\mathbf{x}\\mathbf{y})\\propto\\underbrace{\\prod_{i=1}^n\\text{bernoulli}(y_i|sigma(\\mathbf{w}^\\top\\mathbf{x}_i))}_{\\text{likelihood}}\\underbrace{\\mathcal{n}(\\mathbf{w}|\\mathbf{0}\\alpha^{-1}\\mathbf{i})}_{\\text{prior}}\\\\sigma(z)=(1+e^{-z})^{-1}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lppd",
        "s",
        "x_i",
        "y_i",
        "θ"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\theta",
        "d",
        "d_k",
        "elpd_loo",
        "m_k",
        "p(m_k|d)"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\mathbf{w}",
        "\\mathbf{x}_i",
        "sigma(\\cdot)",
        "y_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/01621459.2014.935974",
        "10.1194/jmlr.2010.09-337",
        "andrewgelmanakivehtari",
        "asymptoticequivalenceofbayescrossvalidationandwidelyapplicableinformationcriterioninsingularlearningtheory",
        "authors",
        "doi",
        "https://doi.org/10.1080/01621459.2014.935974",
        "https://doi.org/10.1194/jmlr.2010.09-337",
        "sumiowatanabe",
        "title",
        "understandingpredictiveperformancestatistics:waicandloo-cv",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/s11222-016-9696-4",
        "10.1201/b16018",
        "10.1214/17-ba1091",
        "10.1214/aos/1176344136"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/978-0-387-31073-2",
        "10.1080/01621459.1993.10476321",
        "albertj.h.chibs.",
        "authors",
        "bayesiananalysisofbinaryandpolychotomousresponsedata",
        "bishopc.m.",
        "doi",
        "https://doi.org/10.1007/978-0-387-31073-2",
        "https://doi.org/10.1080/01621459.1993.10476321",
        "patternrecognitionandmachinelearning",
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
      "qwen/qwen3.7-flash": "WAIC≈5.04. Competing model with WAIC=5.31 is penalized more heavily; WAIC selects the lower value as superior predictive model.",
      "anthropic/claude-haiku-5.5": "M2 receives posterior probability ≈ 0.82; M1 ≈ 0.18. Moderate evidence favouring M2 on the Jeffreys scale.",
      "deepseek/deepseek-r1-0528": "Predicted win probability: 65% for new observation"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


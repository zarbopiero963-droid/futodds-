# AN06 — Gaussian Mixture Model Anomaly Scoring

- Family: `PROBABILISTIC_ENGINE`
- Category: 12 advanced analytical systems
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`, `deepseek/deepseek-r1-0528`

## Equation

$$
p(\mathbf{x}) = \sum_{k=1}^{K} \pi_k \mathcal{N}(\mathbf{x} | \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k) \\ \text{Anomaly Score: } s(\mathbf{x}) = -\log p(\mathbf{x})
$$

## Derivation

1. \text{Model data as mixture of } K \text{ Gaussians: } \mathbf{x} \sim \sum_{k=1}^K \pi_k \mathcal{N}(\boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k) \\ 2. \text{Estimate parameters via EM algorithm:} \\ \quad \text{E-step: } \gamma_{nk} = \frac{\pi_k \mathcal{N}(\mathbf{x}_n | \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k)}{\sum_j \pi_j \mathcal{N}(\mathbf{x}_n | \boldsymbol{\mu}_j, \boldsymbol{\Sigma}_j)} \\ \quad \text{M-step: } \boldsymbol{\mu}_k^{\text{new}} = \frac{1}{N_k} \sum_n \gamma_{nk} \mathbf{x}_n, \ \boldsymbol{\Sigma}_k^{\text{new}} = \frac{1}{N_k} \sum_n \gamma_{nk} (\mathbf{x}_n - \boldsymbol{\mu}_k)(\mathbf{x}_n - \boldsymbol{\mu}_k)^T, \ \pi_k^{\text{new}} = \frac{N_k}{N} \\ 3. \text{Anomaly score: Negative log-likelihood of test point}

## Variables

```json
[
  {
    "name": "\\mathbf{x}",
    "meaning": "Multivariate feature vector",
    "unit": "Context-dependent (e.g., goals: unitless, odds: ratio)"
  },
  {
    "name": "\\pi_k",
    "meaning": "Mixing coefficient for component k",
    "unit": "Unitless (probability)"
  },
  {
    "name": "\\boldsymbol{\\mu}_k",
    "meaning": "Mean vector of component k",
    "unit": "Same as \\mathbf{x}"
  },
  {
    "name": "\\boldsymbol{\\Sigma}_k",
    "meaning": "Covariance matrix of component k",
    "unit": "Squared units of \\mathbf{x}"
  },
  {
    "name": "s(\\mathbf{x})",
    "meaning": "Anomaly score",
    "unit": "Nats (information unit)"
  }
]
```

## Theoretical algorithm

- 1. Preprocess data: Normalize features, handle missing values
- 2. Initialize parameters: Random means, identity covariances, uniform weights
- 3. EM algorithm: Alternate E-step (responsibility computation) and M-step (parameter update) until convergence
- 4. Compute log-likelihood for all training points
- 5. Set anomaly threshold: 95th percentile of training scores
- 6. For new data: Compute s(\mathbf{x}) = -\log p(\mathbf{x})
- 7. Flag if s(\mathbf{x}) > threshold

## Numeric examples

```json
[
  {
    "setup": "K=2, \\mathbf{x} = [2.1, 3.3]\\T. Component 1: \\pi_1=0.6, \\boldsymbol{\\mu}_1=[1,2]\\T, \\boldsymbol{\\Sigma}_1 = \\begin{bmatrix} 1 & 0.2 \\\\ 0.2 & 0.5 \\end{bmatrix}. Component 2: \\pi_2=0.4, \\boldsymbol{\\mu}_2=[4,5]\\T, \\boldsymbol{\\Sigma}_2 = \\begin{bmatrix} 0.8 & -0.1 \\\\ -0.1 & 0.6 \\end{bmatrix}",
    "steps": "Compute \\mathcal{N}_1(\\mathbf{x}) = 0.0289, \\mathcal{N}_2(\\mathbf{x}) = 0.0012 → p(\\mathbf{x}) = 0.6*0.0289 + 0.4*0.0012 = 0.0178 → s(\\mathbf{x}) = -\\ln(0.0178) ≈ 4.03",
    "expected": "Anomaly score ≈ 4.03 nats (threshold ≈ 5.0 in typical models → not anomalous)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "On the Mahalanobis Distance", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "S. R. Jammalamadaka", "doi": "", "status": "pending_verification"}
- {"title": "A. SenGupta", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/03610920108832742", "doi": "10.1080/03610920108832742", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Novelty detection: a review", "authors": "Pimentel, Clifton, Clifton, Tarassenko", "year": 2014, "doi": "10.1016/j.sigpro.2013.12.026", "url": "https://doi.org/10.1016/j.sigpro.2013.12.026", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Isolation Forest", "authors": "Liu, Ting, Zhou", "year": 2008, "doi": "10.1109/ICDM.2008.17", "url": "https://doi.org/10.1109/ICDM.2008.17", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Estimating the support of a high-dimensional distribution", "authors": "Schölkopf, Platt, Shawe-Taylor, Smola, Williamson", "year": 2001, "doi": "10.1162/089976601750264965", "url": "https://doi.org/10.1162/089976601750264965", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Continuous Inspection Schemes", "authors": "Page, E. S.", "year": 1954, "doi": "10.1093/biomet/41.1-2.100", "url": "https://doi.org/10.1093/biomet/41.1-2.100", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Robust Statistics (2nd ed.)", "authors": "Huber, P. J., Ronchetti, E. M.", "year": 2009, "doi": "10.1002/9780470434697", "url": "https://doi.org/10.1002/9780470434697", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A well-conditioned estimator for large-dimensional covariance matrices", "authors": "Ledoit, O., Wolf, M.", "year": 2004, "doi": "10.1016/S0047-259X(03)00096-4", "url": "https://doi.org/10.1016/S0047-259X(03)00096-4", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Pattern Recognition and Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "Bishop, C.M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-31073-2", "doi": "10.1007/978-0-387-31073-2", "status": "pending_verification"}
- {"title": "Mixture Models for Anomaly Detection", "doi": "", "status": "pending_verification"}
- {"title": "Eskin, E.", "doi": "", "status": "pending_verification"}
- {"title": "https://www.cs.columbia.edu/~suman/secure/papers/eskim_anomaly.pdf", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "s(x_t) = -\\log \\hat{p}_{\\theta}(x_t \\mid \\mathcal{H}_{t}), \\qquad \\text{flag}(x_t) = \\mathbb{1}\\{ s(x_t) > \\tau_{\\alpha} \\}, \\qquad \\tau_{\\alpha} = F^{-1}_{s}\\!\\left(1-\\alpha\\right)",
    "formula_name": "Anomaly Detection Engine (probabilistic anomaly scoring via density-ratio / negative log-likelihood with robust baseline)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "p(\\mathbf{x}) = \\sum_{k=1}^{K} \\pi_k \\mathcal{N}(\\mathbf{x} | \\boldsymbol{\\mu}_k, \\boldsymbol{\\Sigma}_k) \\\\ \\text{Anomaly Score: } s(\\mathbf{x}) = -\\log p(\\mathbf{x})",
    "formula_name": "Gaussian Mixture Model Anomaly Scoring"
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
      "qwen/qwen3.7-flash": "\\mathcal{a}(\\mathbf{x})=\\sqrt{(\\mathbf{x}-\\boldsymbol{mu})^tsigma^{-1}(\\mathbf{x}-\\boldsymbol{mu})}",
      "anthropic/claude-haiku-5.5": "s(x_t)=-\\log\\hat{p}_{\\theta}(x_t\\mid\\mathcal{h}_{t})\\qquad\\text{flag}(x_t)=\\mathbb{1}\\{s(x_t)>\\tau_{\\alpha}\\}\\qquad\\tau_{\\alpha}=f^{-1}_{s}\\!(1-\\alpha)",
      "deepseek/deepseek-r1-0528": "p(\\mathbf{x})=sum_{k=1}^{k}\\pi_k\\mathcal{n}(\\mathbf{x}|\\boldsymbol{mu}_k\\boldsymbol{sigma}_k)\\\\\\text{anomalyscore:}s(\\mathbf{x})=-\\logp(\\mathbf{x})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\boldsymbol{mu}$",
        "$\\mathbf{x}$",
        "$\\mathcal{a}(\\mathbf{x})$",
        "$sigma$"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\alpha",
        "\\hat{p}_\\theta",
        "\\tau_\\alpha",
        "h_t",
        "kh",
        "s(x_t)",
        "x_t"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\boldsymbol{mu}_k",
        "\\boldsymbol{sigma}_k",
        "\\mathbf{x}",
        "\\pi_k",
        "s(\\mathbf{x})"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/03610920108832742",
        "a.sengupta",
        "authors",
        "doi",
        "https://www.tandfonline.com/doi/abs/10.1080/03610920108832742",
        "onthemahalanobisdistance",
        "s.r.jammalamadaka",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1002/9780470434697",
        "10.1016/j.sigpro.2013.12.026",
        "10.1016/s0047-259x(03)00096-4",
        "10.1093/biomet/41.1-2.100",
        "10.1109/icdm.2008.17",
        "10.1162/089976601750264965"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/978-0-387-31073-2",
        "authors",
        "bishopc.m.",
        "doi",
        "eskine.",
        "https://link.springer.com/book/10.1007/978-0-387-31073-2",
        "https://www.cs.columbia.edu/~suman/secure/papers/eskim_anomaly.pdf",
        "mixturemodelsforanomalydetection",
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
      "qwen/qwen3.7-flash": "Score ~1.90. Below typical threshold of 3.0, so not anomalous.",
      "anthropic/claude-haiku-5.5": "Alarm at the third observation, indicating a sustained rise in score.",
      "deepseek/deepseek-r1-0528": "Anomaly score ≈ 4.03 nats (threshold ≈ 5.0 in typical models → not anomalous)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


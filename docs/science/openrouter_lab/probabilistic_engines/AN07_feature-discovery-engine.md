# AN07 — Principal Component Analysis (PCA)

- Family: `PROBABILISTIC_ENGINE`
- Category: 12 advanced analytical systems
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`, `deepseek/deepseek-r1-0528`

## Equation

$$
\mathbf{T} = \mathbf{X} \mathbf{W} \\ \text{where } \mathbf{W} = [\mathbf{w}_1, \mathbf{w}_2, \dots, \mathbf{w}_k] \text{ and } \mathbf{w}_{(i)} = \arg\max_{\|\mathbf{w}\|=1} \text{Var}(\mathbf{X}\mathbf{w})
$$

## Derivation

1. Center data: $\mathbf{X}_{\text{cent}} = \mathbf{X} - \mathbf{1}\bar{\mathbf{x}}^\top$ \\ 2. Compute covariance: $\mathbf{C} = \frac{1}{n-1} \mathbf{X}_{\text{cent}}^\top \mathbf{X}_{\text{cent}}$ \\ 3. Eigen decomposition: $\mathbf{C} \mathbf{w}_i = \lambda_i \mathbf{w}_i$ \\ 4. Sort eigenvectors by $\lambda_i$ descending \\ 5. Project data: $\mathbf{T} = \mathbf{X}_{\text{cent}} \mathbf{W}$

## Variables

```json
[
  {
    "name": "\\mathbf{X}",
    "meaning": "Raw data matrix (n samples × p features)",
    "unit": "Feature-specific (e.g., goals, possession %)"
  },
  {
    "name": "\\mathbf{W}",
    "meaning": "Eigenvector matrix (p × k)",
    "unit": "Unitless (orthonormal basis)"
  },
  {
    "name": "\\mathbf{T}",
    "meaning": "Transformed feature matrix (n × k)",
    "unit": "Principal component scores"
  },
  {
    "name": "\\lambda_i",
    "meaning": "Eigenvalue of covariance matrix",
    "unit": "Squared units of original features"
  }
]
```

## Theoretical algorithm

- 1. Center data by subtracting feature means
- 2. Optionally standardize features to unit variance
- 3. Compute covariance matrix of centered data
- 4. Perform eigenvalue decomposition of covariance matrix
- 5. Sort eigenvectors by descending eigenvalues
- 6. Select top-k eigenvectors as projection matrix
- 7. Transform data via linear projection

## Numeric examples

```json
[
  {
    "setup": "Data matrix: $\\mathbf{X} = \\begin{bmatrix} 2 & 1 \\\\ 4 & 2 \\\\ 1 & 3 \\end{bmatrix}$ (Goals scored/conceded)",
    "steps": "Centered: $\\begin{bmatrix} -0.33 & -1 \\\\ 1.67 & 0 \\\\ -1.33 & 1 \\end{bmatrix}$; Covariance: $\\begin{bmatrix} 2.33 & -0.5 \\\\ -0.5 & 1 \\end{bmatrix}$; Eigenvalues: λ₁=2.5, λ₂=0.83; Eigenvector v₁=[-0.95, 0.32]^T; Projection: T₁ = [-0.33×-0.95 + (-1)×0.32, ...] ≈ [0, -1.58, 1.58]",
    "expected": "New feature: PC1 scores ≈ [0, -1.58, 1.58] (captures 75% variance)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Sparse Bayesian Learning and the Relevance Vector Machine", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Michael E. Tipping", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1162/089976601750264966", "doi": "10.1162/089976601750264966", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Simultaneous analysis of Lasso and Dantzig selector", "authors": "Bickel, Ritov, Tsybakov", "year": 2009, "doi": "10.1214/08-AOS620", "url": "https://doi.org/10.1214/08-AOS620", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Controlling the false discovery rate via knockoffs", "authors": "Barber, Candes", "year": 2015, "doi": "10.1214/15-AOS1337", "url": "https://doi.org/10.1214/15-AOS1337", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Stability selection", "authors": "Meinshausen, Buehlmann", "year": 2010, "doi": "10.1111/j.1467-9868.2010.00740.x", "url": "https://doi.org/10.1111/j.1467-9868.2010.00740.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Estimating the dimension of a model", "authors": "Schwarz", "year": 1978, "doi": "10.1214/aos/1176344136", "url": "https://doi.org/10.1214/aos/1176344136", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Principal Component Analysis", "doi": "", "status": "pending_verification"}
- {"title": "Jolliffe, I.T.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-22440-4", "doi": "10.1007/978-0-387-22440-4", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\hat{S} = \\arg\\min_{S \\subseteq \\{1,\\dots,p\\}} \\left[ -\\ell_S(\\hat{\\beta}_S) + \\lambda \\,|S| \\right], \\quad \\ell_S(\\beta)=\\sum_{i=1}^{n}\\log p(y_i\\mid x_{i,S};\\beta)",
    "formula_name": "Feature Discovery Engine (theoretical framing as a sparse-dictionary / information-theoretic feature selection problem)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\mathbf{T} = \\mathbf{X} \\mathbf{W} \\\\ \\text{where } \\mathbf{W} = [\\mathbf{w}_1, \\mathbf{w}_2, \\dots, \\mathbf{w}_k] \\text{ and } \\mathbf{w}_{(i)} = \\arg\\max_{\\|\\mathbf{w}\\|=1} \\text{Var}(\\mathbf{X}\\mathbf{w})",
    "formula_name": "Principal Component Analysis (PCA)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}p(\\boldsymbol{y}|\\boldsymbol{x}\\boldsymbol{\\beta}sigma^2)&=\\prod_{i=1}^n\\mathcal{n}(y_i\\mid\\boldsymbol{x}_i^\\top\\boldsymbol{\\beta}sigma^2)\\\\p(\\boldsymbol{\\beta}|\\boldsymbol{lambda})&=\\prod_{j=1}^p\\mathcal{n}(\\beta_j\\mid0lambda_j^{-1})\\\\p(\\boldsymbol{lambda})&=\\prod_{j=1}^p\\text{gamma}(lambda_j\\mida_0b_0)\\\\p(\\boldsymbol{\\beta}\\boldsymbol{lambda}|\\boldsymbol{y}\\boldsymbol{x})&\\proptop(\\boldsymbol{y}|\\boldsymbol{x}\\boldsymbol{\\beta}sigma^2)p(\\boldsymbol{\\beta}|\\boldsymbol{lambda})p(\\boldsymbol{lambda})\\end{aligned}",
      "anthropic/claude-haiku-5.5": "\\hat{s}=\\arg\\min_{s\\subseteq\\{1\\dotsp\\}}[-\\ell_s(\\hat{\\beta}_s)+lambda\\|s|]\\quad\\ell_s(\\beta)=sum_{i=1}^{n}\\logp(y_i\\midx_{is}\\beta)",
      "deepseek/deepseek-r1-0528": "\\mathbf{t}=\\mathbf{x}\\mathbf{w}\\\\\\text{where}\\mathbf{w}=[\\mathbf{w}_1\\mathbf{w}_2\\dots\\mathbf{w}_k]\\text{and}\\mathbf{w}_{(i)}=\\arg\\max_{\\|\\mathbf{w}\\|=1}\\text{var}(\\mathbf{x}\\mathbf{w})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda",
        "sigma2",
        "x",
        "y",
        "β"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\hat\\beta_s",
        "lambda",
        "n",
        "s",
        "x_i",
        "y_i"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\mathbf{t}",
        "\\mathbf{w}",
        "\\mathbf{x}",
        "lambda_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1162/089976601750264966",
        "authors",
        "doi",
        "https://doi.org/10.1162/089976601750264966",
        "michaele.tipping",
        "sparsebayesianlearningandtherelevancevectormachine",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/j.1467-9868.2010.00740.x",
        "10.1214/08-aos620",
        "10.1214/15-aos1337",
        "10.1214/aos/1176344136"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/978-0-387-22440-4",
        "authors",
        "doi",
        "https://doi.org/10.1007/978-0-387-22440-4",
        "jolliffei.t.",
        "principalcomponentanalysis",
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
      "qwen/qwen3.7-flash": "Feature x3 pruned. Final model uses only x1, x2 with reduced variance and higher predictive stability.",
      "anthropic/claude-haiku-5.5": "S-hat = {1,3} with high probability; the extra feature is rejected because its likelihood gain (~1 nat) is below the penalty (5.30 nats).",
      "deepseek/deepseek-r1-0528": "New feature: PC1 scores ≈ [0, -1.58, 1.58] (captures 75% variance)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


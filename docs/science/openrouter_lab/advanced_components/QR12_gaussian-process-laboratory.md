# QR12 — Gaussian Process Regression

- Family: `SCIENTIFIC_COMPONENT`
- Category: Quantitative Research
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
p(\mathbf{f}_* | \mathbf{X}, \mathbf{y}, \mathbf{X}_*) = \mathcal{N}(\mathbf{f}_* | \boldsymbol{\mu}_*, \boldsymbol{\Sigma}_*) \\ \text{where} \quad \boldsymbol{\mu}_* = \mathbf{K}_*^\top (\mathbf{K} + \sigma_n^2\mathbf{I})^{-1}\mathbf{y} \\ \boldsymbol{\Sigma}_* = \mathbf{K}_{**} - \mathbf{K}_*^\top (\mathbf{K} + \sigma_n^2\mathbf{I})^{-1}\mathbf{K}_*
$$

## Derivation

1. \text{Assume joint Gaussian prior:} \\ \begin{bmatrix} \mathbf{y} \\ \mathbf{f}_* \end{bmatrix} \sim \mathcal{N}\left( \mathbf{0}, \begin{bmatrix} \mathbf{K} + \sigma_n^2\mathbf{I} & \mathbf{K}_* \\ \mathbf{K}_*^\top & \mathbf{K}_{**} \end{bmatrix} \right) \\ 2. \text{Apply Gaussian conditioning formulas:} \\ \boldsymbol{\mu}_* = \boldsymbol{\Sigma}_{12} \boldsymbol{\Sigma}_{22}^{-1} \mathbf{y} \\ \boldsymbol{\Sigma}_* = \boldsymbol{\Sigma}_{11} - \boldsymbol{\Sigma}_{12} \boldsymbol{\Sigma}_{22}^{-1} \boldsymbol{\Sigma}_{21} \\ 3. \text{Substitute covariance blocks:} \\ \boldsymbol{\Sigma}_{12} = \mathbf{K}_*, \boldsymbol{\Sigma}_{22} = \mathbf{K} + \sigma_n^2\mathbf{I}, \boldsymbol{\Sigma}_{11} = \mathbf{K}_{**}

## Variables

```json
[
  {
    "name": "\\mathbf{X}",
    "meaning": "Training input matrix (n × d)",
    "unit": "Dimensionless"
  },
  {
    "name": "\\mathbf{y}",
    "meaning": "Training output vector (n × 1)",
    "unit": "Dimensionless"
  },
  {
    "name": "\\mathbf{X}_*",
    "meaning": "Test input matrix (m × d)",
    "unit": "Dimensionless"
  },
  {
    "name": "\\mathbf{f}_*",
    "meaning": "Predicted function values at \\mathbf{X}_*",
    "unit": "Dimensionless"
  },
  {
    "name": "\\mathbf{K}",
    "meaning": "Covariance matrix of training points (n × n)",
    "unit": "Dimensionless"
  },
  {
    "name": "\\mathbf{K}_*",
    "meaning": "Cross-covariance between training and test points (n × m)",
    "unit": "Dimensionless"
  },
  {
    "name": "\\mathbf{K}_{**}",
    "meaning": "Covariance matrix of test points (m × m)",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define covariance kernel k(·,·) with hyperparameters θ
- 2. Compute covariance matrices: K = [k(\mathbf{x}_i, \mathbf{x}_j)]_{i,j=1}^n, K_* = [k(\mathbf{x}_i, \mathbf{x}_{*,k})]_{i=1,k=1}^{n,m}, K_{**} = [k(\mathbf{x}_{*,i}, \mathbf{x}_{*,j})]_{i,j=1}^m
- 3. Formulate joint distribution of training and test points
- 4. Condition on observed data to obtain posterior p(\mathbf{f}_* | \mathbf{y})
- 5. Compute predictive mean μ_* and covariance Σ_* using matrix operations
- 6. Optimize kernel hyperparameters θ via marginal likelihood maximization

## Numeric examples

```json
[
  {
    "setup": "n=3 training points: X = [1, 2, 3]^⊤, y = [0.1, 0.3, 0.7]^⊤. Test point X_* = 4. RBF kernel k(x,x') = exp(-0.5(x-x')^2), σ_n^2 = 0.01",
    "steps": "K = [[1,0.61,0.14],[0.61,1,0.61],[0.14,0.61,1]], K_* = [0.02, 0.14, 0.61]^⊤, K_** = [1]. Solve (K + σ_n^2I)^{-1}y ≈ [0.12, 0.29, 0.70]^⊤. μ_* = K_*^⊤(K + σ_n^2I)^{-1}y ≈ 0.68",
    "expected": "f_* ∼ N(0.68, 0.38) at X_*=4"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Gaussian Processes for Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Carl Edward Rasmussen, Christopher K.I. Williams", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/1169145", "doi": "10.5555/1169145", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://gaussianprocess.org/gpml/", "doi": "", "status": "pending_verification"}
- {"title": "Advances in Neural Information Processing Systems 30 (NIPS 2017) - Sparse GPs", "doi": "", "status": "pending_verification"}
- {"title": "Huggins et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/3295222.3295338", "doi": "10.5555/3295222.3295338", "status": "pending_verification"}
- {"title": "https://proceedings.neurips.cc/paper/2017/file/...", "doi": "", "status": "pending_verification"}
- {"title": "Carl Edward Rasmussen and Christopher K. I. Williams", "doi": "", "status": "pending_verification"}
- {"title": "10.7551/mitpress/3206.001.0001", "doi": "10.7551/mitpress/3206.001.0001", "status": "pending_verification"}
- {"title": "http://www.gaussianprocess.org/gpml/", "doi": "", "status": "pending_verification"}
- {"title": "A Tutorial on Gaussian Process Regression", "doi": "", "status": "pending_verification"}
- {"title": "Kevin P. Murphy", "doi": "", "status": "pending_verification"}
- {"title": "https://www.cs.ubc.ca/~murphyk/Papers/gp-tutorial.pdf", "doi": "", "status": "pending_verification"}
- {"title": "Rasmussen, C.E., Williams, C.K.I.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "http://gaussianprocess.org/gpml/chapters/", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Learning for Neural Networks", "doi": "", "status": "pending_verification"}
- {"title": "Neal, R.M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4612-0745-0", "doi": "10.1007/978-1-4612-0745-0", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} f(\\mathbf{x}) &\\sim \\mathcal{GP}(m(\\mathbf{x}), k(\\mathbf{x}, \\mathbf{x}')) \\\\ p(\\mathbf{y} | \\mathbf{X}, \\boldsymbol{\\theta}) &= \\mathcal{N}(\\mathbf{y} | m(\\mathbf{X}), K(\\mathbf{X}, \\mathbf{X}) + \\sigma_n^2 I) \\\\ p(f_* | \\mathbf{X}, \\mathbf{y}, \\mathbf{x}_*) &= \\mathcal{N}(f_* | \\mu_*, \\Sigma_*) \\\\ \\mu_* &= k(\\mathbf{x}_*, \\mathbf{X}) (K(\\mathbf{X}, \\mathbf{X}) + \\sigma_n^2 I)^{-1} \\mathbf{y} \\\\ \\Sigma_* &= k(\\mathbf{x}_*, \\mathbf{x}_*) - k(\\mathbf{x}_*, \\mathbf{X}) (K(\\mathbf{X}, \\mathbf{X}) + \\sigma_n^2 I)^{-1} k(\\mathbf{X}, \\mathbf{x}_*)^T \\end{aligned}",
    "formula_name": "Gaussian Process Laboratory"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "p(\\mathbf{f}_* | \\mathbf{X}, \\mathbf{y}, \\mathbf{X}_*) = \\mathcal{N}(\\mathbf{f}_* | \\boldsymbol{\\mu}_*, \\boldsymbol{\\Sigma}_*) \\\\ \\text{where} \\quad \\boldsymbol{\\mu}_* = \\mathbf{K}_*^\\top (\\mathbf{K} + \\sigma_n^2\\mathbf{I})^{-1}\\mathbf{y} \\\\ \\boldsymbol{\\Sigma}_* = \\mathbf{K}_{**} - \\mathbf{K}_*^\\top (\\mathbf{K} + \\sigma_n^2\\mathbf{I})^{-1}\\mathbf{K}_*",
    "formula_name": "Gaussian Process Regression"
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
      "qwen/qwen3.7-flash": "\\hat{f}(x_*)=k_*^t(k+sigma_n^2i)^{-1}y\\quad\\text{var}(f_*)=k_{**}-k_*^t(k+sigma_n^2i)^{-1}k_*",
      "google/gemini-2.5-flash": "\\begin{aligned}f(\\mathbf{x})&\\sim\\mathcal{gp}(m(\\mathbf{x})k(\\mathbf{x}\\mathbf{x}'))\\\\p(\\mathbf{y}|\\mathbf{x}\\boldsymbol{\\theta})&=\\mathcal{n}(\\mathbf{y}|m(\\mathbf{x})k(\\mathbf{x}\\mathbf{x})+sigma_n^2i)\\\\p(f_*|\\mathbf{x}\\mathbf{y}\\mathbf{x}_*)&=\\mathcal{n}(f_*|mu_*sigma_*)\\\\mu_*&=k(\\mathbf{x}_*\\mathbf{x})(k(\\mathbf{x}\\mathbf{x})+sigma_n^2i)^{-1}\\mathbf{y}\\\\sigma_*&=k(\\mathbf{x}_*\\mathbf{x}_*)-k(\\mathbf{x}_*\\mathbf{x})(k(\\mathbf{x}\\mathbf{x})+sigma_n^2i)^{-1}k(\\mathbf{x}\\mathbf{x}_*)^t\\end{aligned}",
      "deepseek/deepseek-r1-0528": "p(\\mathbf{f}_*|\\mathbf{x}\\mathbf{y}\\mathbf{x}_*)=\\mathcal{n}(\\mathbf{f}_*|\\boldsymbol{mu}_*\\boldsymbol{sigma}_*)\\\\\\text{where}\\quad\\boldsymbol{mu}_*=\\mathbf{k}_*^\\top(\\mathbf{k}+sigma_n^2\\mathbf{i})^{-1}\\mathbf{y}\\\\\\boldsymbol{sigma}_*=\\mathbf{k}_{**}-\\mathbf{k}_*^\\top(\\mathbf{k}+sigma_n^2\\mathbf{i})^{-1}\\mathbf{k}_*"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "k",
        "k_*",
        "k_{**}",
        "sigma_n^2",
        "x",
        "x_*",
        "y"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbf{x}$",
        "$\\mathbf{x}_*$",
        "$\\mathbf{y}$",
        "$f(\\mathbf{x})$",
        "$f_*$",
        "$i$",
        "$k(\\mathbf{x}\\mathbf{x}')$",
        "$k(\\mathbf{x}\\mathbf{x})$",
        "$k(\\mathbf{x}\\mathbf{x}_*)$",
        "$m(\\mathbf{x})$",
        "$mu_*$",
        "$sigma_*$",
        "$sigma_n^2$"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\mathbf{f}_*",
        "\\mathbf{k}",
        "\\mathbf{k}_*",
        "\\mathbf{k}_{**}",
        "\\mathbf{x}",
        "\\mathbf{x}_*",
        "\\mathbf{y}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.5555/1169145",
        "10.5555/3295222.3295338",
        "advancesinneuralinformationprocessingsystems30(nips2017)-sparsegps",
        "authors",
        "carledwardrasmussenchristopherk.i.williams",
        "doi",
        "gaussianprocessesformachinelearning",
        "https://gaussianprocess.org/gpml/",
        "https://proceedings.neurips.cc/paper/2017/file/...",
        "hugginsetal.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.7551/mitpress/3206.001.0001",
        "atutorialongaussianprocessregression",
        "authors",
        "carledwardrasmussenandchristopherk.i.williams",
        "doi",
        "gaussianprocessesformachinelearning",
        "http://www.gaussianprocess.org/gpml/",
        "https://www.cs.ubc.ca/~murphyk/papers/gp-tutorial.pdf",
        "kevinp.murphy",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/978-1-4612-0745-0",
        "authors",
        "bayesianlearningforneuralnetworks",
        "doi",
        "gaussianprocessesformachinelearning",
        "http://gaussianprocess.org/gpml/chapters/",
        "nealr.m.",
        "rasmussenc.e.williamsc.k.i.",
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
      "qwen/qwen3.7-flash": "Prediction $\\hat{y}_* \\approx 0.41$, Variance $\\approx 0.59$. Note: Prediction is pulled towards 0 due to lack of data at x=2.",
      "google/gemini-2.5-flash": "The predictive mean at $x_*=0.5$ is approximately $0.5169$. The predictive variance is approximately $0.0874$. This means $f(0.5) \\sim \\mathcal{N}(0.5169, 0.0874)$. The prediction is close to the linear interpolation of the training points, with a reasonable uncertainty.",
      "deepseek/deepseek-r1-0528": "f_* ∼ N(0.68, 0.38) at X_*=4"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


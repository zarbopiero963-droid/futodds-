# 160 — SGD Classifier (Stochastic Gradient Descent for linear classifiers)

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\min_{w,b}\;\frac{1}{n}\sum_{i=1}^{n}L\!\left(y_i,\,w^{\top}x_i+b\right)+\alpha\,R(w),\qquad w_{t+1}=w_t-\eta_t\left(\nabla_w L(y_{i_t},w_t^{\top}x_{i_t}+b_t)+\alpha\nabla R(w_t)\right)
$$

## Derivation

The empirical risk minimisation objective is approximated by sampling one (or a mini-batch of) index i_t uniformly at random. Since E[\nabla_w L(y_{i_t},\cdot)]=\nabla_w \frac{1}{n}\sum_i L(\cdot), the stochastic gradient is an unbiased estimator. Robbins–Monro conditions \sum\eta_t=\infty, \sum\eta_t^2<\infty guarantee almost-sure convergence for strongly convex objectives. Common losses: hinge L=\max(0,1-y f), logistic L=\log(1+e^{-yf}), modified Huber, squared hinge, with f=w^\top x+b. Regularisers: L2 R=\tfrac12\|w\|^2, L1 R=\|w\|_1 (handled via proximal/truncated gradient), elastic net mixture. The learning-rate schedule commonly used is eta_t = eta0/(1+alpha eta0 t) (optimal in Bottou's heuristic).

## Variables

```json
[
  {
    "name": "w",
    "meaning": "weight vector in R^d",
    "unit": "feature^-1 scaled by output"
  },
  {
    "name": "b",
    "meaning": "intercept",
    "unit": "output units"
  },
  {
    "name": "x_i, y_i",
    "meaning": "sample features and label in {-1,+1} (or multiclass via OvR)",
    "unit": "feature-dependent / dimensionless"
  },
  {
    "name": "eta_t",
    "meaning": "step size at iteration t",
    "unit": "inverse curvature units"
  },
  {
    "name": "alpha",
    "meaning": "regularisation strength",
    "unit": "dimensionless (per objective scaling)"
  },
  {
    "name": "n",
    "meaning": "number of training samples",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Initialise w_0 = 0 (or small random), b_0 = 0, and set t = 0.
- 2. Sample i_t uniformly from {1,...,n} (or cycle through a shuffled permutation per epoch).
- 3. Compute margin z = y_{i_t}(w_t^T x_{i_t} + b_t) and loss derivative dL/dz.
- 4. Form stochastic gradient g = (dL/dz) y_{i_t} x_{i_t} + alpha * grad R(w_t).
- 5. Update w_{t+1} = w_t - eta_t g; update b_{t+1} = b_t - eta_t (dL/dz) y_{i_t}.
- 6. Apply proximal step for L1 penalty (soft-thresholding) if applicable.
- 7. Repeat until epoch budget or convergence tolerance on the averaged loss is reached.

## Numeric examples

```json
[
  {
    "setup": "Hinge loss, L2 with alpha=0.1, eta0=0.1 constant, one sample x=(1,2), y=+1, w_0=0, b_0=0.",
    "steps": "Margin z = y(w^T x + b)=0 < 1, so dL/dz = -1. Gradient g = (-1)(+1)(1,2) + 0.1*(0,0) = (-1,-2). Update w_1 = 0 - 0.1*(-1,-2) = (0.1, 0.2); b_1 = 0 - 0.1*(-1)(+1) = 0.1.",
    "expected": "After one step w_1=(0.1,0.2), b_1=0.1; new margin on same sample = 0.1+0.4+0.1 = 0.6, still below 1, so next step continues to push toward margin."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Optimization Methods for Large-Scale Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Johnson, R., & Zhang, T.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TIP.2013.2244814", "doi": "10.1109/TIP.2013.2244814", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/6523511", "doi": "", "status": "pending_verification"}
- {"title": "Gradient-based learning applied to document recognition", "doi": "", "status": "pending_verification"}
- {"title": "LeCun, Y., Bottou, L., Bengio, Y., & Haffner, P.", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/5.726791", "doi": "10.1109/5.726791", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/712791", "doi": "", "status": "pending_verification"}
- {"title": "Large-Scale Machine Learning with Stochastic Gradient Descent", "authors": "L. Bottou", "year": 2010, "doi": "10.1007/978-3-7908-2604-3_16", "url": "https://doi.org/10.1007/978-3-7908-2604-3_16", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Stochastic Approximation Method", "authors": "H. Robbins and S. Monro", "year": 1951, "doi": "10.1214/aoms/1177729586", "url": "https://doi.org/10.1214/aoms/1177729586", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Acceleration of Stochastic Approximation by Averaging", "authors": "B. T. Polyak and A. B. Juditsky", "year": 1992, "doi": "10.1137/0330046", "url": "https://doi.org/10.1137/0330046", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Optimization Methods for Large-Scale Machine Learning", "authors": "L. Bottou, F. E. Curtis, J. Nocedal", "year": 2018, "doi": "10.1137/16M1080173", "url": "https://doi.org/10.1137/16M1080173", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\min_{w,b}\\;\\frac{1}{n}\\sum_{i=1}^{n}L\\!\\left(y_i,\\,w^{\\top}x_i+b\\right)+\\alpha\\,R(w),\\qquad w_{t+1}=w_t-\\eta_t\\left(\\nabla_w L(y_{i_t},w_t^{\\top}x_{i_t}+b_t)+\\alpha\\nabla R(w_t)\\right)",
    "formula_name": "SGD Classifier (Stochastic Gradient Descent for linear classifiers)"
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
      "qwen/qwen3.7-flash": "\\mathcal{l}(\\mathbf{w}b\\mathcal{d})=frac{1}{n}sum_{i=1}^{n}\\ell(y_i\\hat{y}_i)+lambdar(\\mathbf{w})",
      "anthropic/claude-haiku-5.5": "\\min_{wb}\\frac{1}{n}sum_{i=1}^{n}l\\!(y_i\\w^{\\top}x_i+b)+\\alpha\\r(w)\\qquadw_{t+1}=w_t-\\eta_t(\\nabla_wl(y_{i_t}w_t^{\\top}x_{i_t}+b_t)+\\alpha\\nablar(w_t))"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\eta_t$",
        "$\\mathbf{w}$",
        "$\\mathbf{x}_i$",
        "$b$",
        "$y_i$"
      ],
      "anthropic/claude-haiku-5.5": [
        "alpha",
        "b",
        "eta_t",
        "n",
        "w",
        "x_iy_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1109/5.726791",
        "10.1109/tip.2013.2244814",
        "authors",
        "doi",
        "gradient-basedlearningappliedtodocumentrecognition",
        "https://ieeexplore.ieee.org/document/6523511",
        "https://ieeexplore.ieee.org/document/712791",
        "johnsonr.&zhangt.",
        "lecuny.bottoul.bengioy.&haffnerp.",
        "optimizationmethodsforlarge-scalemachinelearning",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-3-7908-2604-3_16",
        "10.1137/0330046",
        "10.1137/16m1080173",
        "10.1214/aoms/1177729586"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "$\\mathbf{w}_{new} \\approx [0.20, 0.30]^T$",
      "anthropic/claude-haiku-5.5": "After one step w_1=(0.1,0.2), b_1=0.1; new margin on same sample = 0.1+0.4+0.1 = 0.6, still below 1, so next step continues to push toward margin."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


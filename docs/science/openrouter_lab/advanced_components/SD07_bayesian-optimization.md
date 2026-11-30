# SD07 — Bayesian Optimization with Gaussian Process Prior

- Family: `SCIENTIFIC_COMPONENT`
- Category: Scientific Discovery
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
x_{t+1} = \arg\max_{x \in \mathcal{X}} \alpha(x; \mathcal{D}_t) \\ \text{where} \\ \alpha(x; \mathcal{D}_t) = \mu_t(x) + \kappa \sigma_t(x)
$$

## Derivation

1. \text{Place Gaussian process prior: } f \sim \mathcal{GP}(m(x), k(x, x')) \\ 2. \text{Update posterior given data } \mathcal{D}_t = \{(x_i, y_i)\}_{i=1}^t: \\ \mu_t(x) = k_t(x)^T (K_t + \sigma^2 I)^{-1} y_t \\ \sigma_t^2(x) = k(x,x) - k_t(x)^T (K_t + \sigma^2 I)^{-1} k_t(x) \\ 3. \text{Maximize acquisition function } \alpha(x) \text{ to select next query point}

## Variables

```json
[
  {
    "name": "x",
    "meaning": "Input vector in search space",
    "unit": "Dimensionless or problem-specific"
  },
  {
    "name": "y",
    "meaning": "Objective function evaluation",
    "unit": "Dimensionless or problem-specific"
  },
  {
    "name": "\\mu_t(x)",
    "meaning": "Posterior mean at x after t observations",
    "unit": "Same as y"
  },
  {
    "name": "\\sigma_t(x)",
    "meaning": "Posterior standard deviation at x",
    "unit": "Same as y"
  },
  {
    "name": "\\kappa",
    "meaning": "Exploration-exploitation tradeoff parameter",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Initialize Gaussian process prior with chosen kernel
- 2. For t = 1,2,...T:
-    a. Compute posterior mean μₜ(x) and variance σₜ²(x) given current data 𝒟ₜ
-    b. Maximize acquisition function α(x; 𝒟ₜ) to select x_{t+1}
-    c. Evaluate objective at x_{t+1} to obtain y_{t+1}
-    d. Augment data: 𝒟_{t+1} = 𝒟ₜ ∪ {(x_{t+1}, y_{t+1})}
- 3. Return best observed point after T iterations

## Numeric examples

```json
[
  {
    "setup": "Minimize f(x) = (x-2)² over [0,4] with σ²=0.01, κ=1.96, RBF kernel (l=1). Initial points: x=0, x=4.",
    "steps": "Iteration 1: Posterior mean peaks at unexplored regions. Acquisition max at x≈1.5. Evaluate f(1.5)=0.25. Iteration 2: Posterior updates; acquisition max at x≈2.3. Evaluate f(2.3)=0.09.",
    "expected": "After 5 iterations, x≈2.0 with f(x)≈0"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Gaussian Processes for Machine Learning", "authors": "Carl Edward Rasmussen, Christopher K. I. Williams", "year": 2006, "doi": "10.1007/978-3-642-05069-3", "url": "https://gaussianprocess.org/gpml/", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bayesian Optimization with Gaussian Processes", "authors": "D'Acunto, M., et al.", "year": 2015, "doi": "10.1007/s11222-015-9566-3", "url": "https://link.springer.com/article/10.1007/s11222-015-9566-3", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Practical Bayesian optimization of machine learning algorithms", "authors": "J. Snoek, H. Larochelle, R. P. Adams", "year": 2012, "doi": "10.1007/978-3-642-24478-6_20", "url": "https://doi.org/10.1007/978-3-642-24478-6_20", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Gaussian Processes for Machine Learning", "authors": "C. E. Rasmussen & C. K. I. Williams", "year": 2006, "doi": "10.7551/mitpress/3206.001.0001", "url": "https://www GaussianProcess.org/gpml/", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Gaussian process optimization in the bandit setting: no regret and experimental design", "authors": "A. Srinivas, N. Krause, S. Kakade, M. Seeger", "year": 2010, "doi": "10.1007/978-3-642-15995-9_26", "url": "https://doi.org/10.1007/978-3-642-15995-9_26", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Practical Bayesian Optimization of Machine Learning Algorithms", "authors": "Snoek, J.; Larochelle, H.; Adams, R.P.", "year": 2012, "doi": "10.48550/arXiv.1206.2944", "url": "https://arxiv.org/abs/1206.2944", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n&\\text{Surrogate: } f(\\mathbf{x})\\sim\\mathcal{GP}(m(\\mathbf{x}),k(\\mathbf{x},\\mathbf{x}'))\\\\\n&\\mu_n(\\mathbf{x}) = m(\\mathbf{x}) + k(\\mathbf{x}, X_n)K_n^{-1}(y_n - m(X_n))\\\\\n&\\sigma_n^2(\\mathbf{x}) = k(\\mathbf{x},\\mathbf{x}) - k(\\mathbf{x},X_n)K_n^{-1}k(X_n,\\mathbf{x})\\\\\n&K_n = k(X_n,X_n) + \\sigma_{\\epsilon}^2 I_n\\\\\n&\\text{Expected Improvement (EI): } EI_n(\\mathbf{x}) = (f_{\\mathrm{best}} - \\mu_n(\\mathbf{x}))\\Phi\\left(\\dfrac{f_{\\mathrm{best}}-\\mu_n(\\mathbf{x})}{\\sigma_n(\\mathbf{x})}\\right) + \\sigma_n(\\mathbf{x})\\phi\\left(\\dfrac{f_{\\mathrm{best}}-\\mu_n(\\mathbf{x})}{\\sigma_n(\\mathbf{x})}\\right)\n\\end{aligned}",
    "formula_name": "Bayesian Optimization (Gaussian Process Surrogate with Expected Improvement Acquisition)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "x_{t+1} = \\arg\\max_{x \\in \\mathcal{X}} \\alpha(x; \\mathcal{D}_t) \\\\ \\text{where} \\\\ \\alpha(x; \\mathcal{D}_t) = \\mu_t(x) + \\kappa \\sigma_t(x)",
    "formula_name": "Bayesian Optimization with Gaussian Process Prior"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{objective:}x_{t+1}=\\arg\\max_{x\\in\\mathcal{x}}u(x)\\\\&u(x)=mu_{t-1}(x)+\\beta_t^{1/2}sigma_{t-1}(x)\\\\&\\text{gpprior:}f\\sim\\mathcal{gp}(m(x)k(xx'))\\\\&mu_{t-1}(x)=\\mathbf{k}_*^t(k_{t-1}+sigma_n^2i)^{-1}\\mathbf{y}_{t-1}\\\\&sigma_{t-1}^2(x)=k(xx)-\\mathbf{k}_*^t(k_{t-1}+sigma_n^2i)^{-1}\\mathbf{k}_*\\end{aligned}",
      "openai/gpt-5-mini": "\\begin{aligned}&\\text{surrogate:}f(\\mathbf{x})\\sim\\mathcal{gp}(m(\\mathbf{x})k(\\mathbf{x}\\mathbf{x}'))\\\\&mu_n(\\mathbf{x})=m(\\mathbf{x})+k(\\mathbf{x}x_n)k_n^{-1}(y_n-m(x_n))\\\\&sigma_n^2(\\mathbf{x})=k(\\mathbf{x}\\mathbf{x})-k(\\mathbf{x}x_n)k_n^{-1}k(x_n\\mathbf{x})\\\\&k_n=k(x_nx_n)+sigma_{\\epsilon}^2i_n\\\\&\\text{expectedimprovement(ei):}ei_n(\\mathbf{x})=(f_{\\mathrm{best}}-mu_n(\\mathbf{x}))\\phi(\\dfrac{f_{\\mathrm{best}}-mu_n(\\mathbf{x})}{sigma_n(\\mathbf{x})})+sigma_n(\\mathbf{x})\\phi(\\dfrac{f_{\\mathrm{best}}-mu_n(\\mathbf{x})}{sigma_n(\\mathbf{x})})\\end{aligned}",
      "deepseek/deepseek-r1-0528": "x_{t+1}=\\arg\\max_{x\\in\\mathcal{x}}\\alpha(x\\mathcal{d}_t)\\\\\\text{where}\\\\\\alpha(x\\mathcal{d}_t)=mu_t(x)+\\kappasigma_t(x)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "f(x)",
        "k(xx')",
        "mu",
        "sigma",
        "x",
        "y",
        "β_t"
      ],
      "openai/gpt-5-mini": [
        "\\mathbf{x}",
        "\\phi(\\cdot)\\phi(\\cdot)",
        "f(\\mathbf{x})",
        "f_{\\mathrm{best}}",
        "k(\\mathbf{x}\\mathbf{x}')",
        "k_n",
        "m(\\mathbf{x})",
        "mu_n(\\mathbf{x})",
        "sigma_n(\\mathbf{x})",
        "sigma_{\\epsilon}^2",
        "x_n=[x_1\\dotsx_n]^t",
        "y_n=[y_1\\dotsy_n]^t"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\kappa",
        "mu_t(x)",
        "sigma_t(x)",
        "x",
        "y"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-642-05069-3",
        "10.1007/s11222-015-9566-3"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-642-15995-9_26",
        "10.1007/978-3-642-24478-6_20",
        "10.7551/mitpress/3206.001.0001"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.48550/arxiv.1206.2944"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Next query point x_{next} = 3.",
      "openai/gpt-5-mini": "EI is near zero at x=1.5 (little chance to beat incumbent). EI peaks near x≈2 where mean is low and/or variance high; next selected point likely near 2, refining minimum.",
      "deepseek/deepseek-r1-0528": "After 5 iterations, x≈2.0 with f(x)≈0"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


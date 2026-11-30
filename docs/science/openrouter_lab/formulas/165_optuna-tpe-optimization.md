# 165 — Tree-structured Parzen Estimator (TPE) Acquisition and Density-Ratio Optimization

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle a(x) \;=\; \frac{l(x)}{g(x)} \quad\text{where}\quad l(x)=p(x\mid y\leq y^*) ,\; g(x)=p(x\mid y> y^*)
$$

## Derivation

We begin from Bayesian decision for maximizing probability of improvement under a surrogate posterior. Let y=f(\theta)+\epsilon be objective; p(y\mid\theta) is predictive. Optuna TPE replaces modeling p(y\mid\theta) by modeling p(\theta\mid y) and p(y). By Bayes: p(\theta\mid y)=\frac{p(y\mid\theta)p(\theta)}{p(y)}. The expected improvement (or probability of improvement) criterion can be re-expressed using a density-ratio: choose \theta that maximizes \Pr(y\le y^*\mid\theta)=\int_{-\infty}^{y^*} p(y\mid\theta)\,dy. Using Bayes and dividing by p(y) gives \Pr(y\le y^*\mid\theta)\propto \int_{-\infty}^{y^*} \frac{p(\theta\mid y)p(y)}{p(\theta)}\,dy. TPE approximates this by splitting the marginal p(y) at threshold y^* into two disjoint sets: L={y\le y^*} and G={y>y^*}. Then define l(\theta)=p(\theta\mid y\in L) and g(\theta)=p(\theta\mid y\in G). The acquisition function that favors maximizing \Pr(y\in L\mid\theta) reduces to selecting \theta that maximizes l(\theta)/g(\theta), assuming p(\theta) uniform or cancels. Thus the final acquisition a(\theta)=l(\theta)/g(\theta). For continuous optimization, one often samples candidates from l(\theta) and ranks them by a(\theta). Kernel density estimators or Parzen windows are used to estimate l and g from observed (\theta,y) pairs. If we use Gaussian kernels K with bandwidth h, then for a set S_L of n_L points \{\theta_i\} in L: \displaystyle l(\theta)\approx\frac{1}{n_L}\sum_{i\in S_L} \mathcal{N}(\theta;\theta_i, h^2I). Similarly for g with S_G and n_G.

## Variables

```json
[
  {
    "name": "x or \\theta",
    "meaning": "hyperparameter vector (point in search space)",
    "unit": "dimension-dependent (unitless)"
  },
  {
    "name": "y",
    "meaning": "observed objective (loss or validation metric)",
    "unit": "task-specific (e.g., error units)"
  },
  {
    "name": "y^*",
    "meaning": "quantile threshold that splits good vs bad observations",
    "unit": "same as y"
  },
  {
    "name": "l(x)",
    "meaning": "density p(x | y \\le y^*) estimated from good observations",
    "unit": "probability density"
  },
  {
    "name": "g(x)",
    "meaning": "density p(x | y > y^*) estimated from poor observations",
    "unit": "probability density"
  },
  {
    "name": "a(x)",
    "meaning": "acquisition function (density ratio) to be maximized",
    "unit": "unitless"
  },
  {
    "name": "n_L, n_G",
    "meaning": "number of observations in L and G respectively",
    "unit": "counts"
  },
  {
    "name": "h",
    "meaning": "kernel bandwidth (Parzen window scale)",
    "unit": "same as component units of x"
  }
]
```

## Theoretical algorithm

- 1. Initialize with N_initial random evaluations \{(x_i,y_i)\}_{i=1}^{N_init} sampled from prior p(x) and evaluated on objective.
- 2. Choose quantile \gamma and compute threshold y^* as the empirical \gamma-quantile of observed y: y^*=Q_\gamma(\{y_i\}).
- 3. Partition observations into L={i: y_i\le y^*} and G={i: y_i>y^*}; record n_L,n_G.
- 4. Fit density estimators l(x) and g(x) to {x_i, i\in L} and {x_i, i\in G} respectively. For continuous dims use Parzen windows with bandwidths h_j per dimension; for categorical, use categorical frequency estimators with additive smoothing.
- 5. Draw m candidate samples \{x^{(k)}\}_{k=1}^m from l(x) (sampling from KDE or from mixture components).
- 6. For each candidate compute acquisition a(x^{(k)})=l(x^{(k)})/g(x^{(k)}). If g(x) approximately zero, use regularization to avoid infinite values (e.g., a= l/(g+\epsilon)).
- 7. Select x_next = argmax_k a(x^{(k)}). Optionally apply constraints or deterministic postprocessing (rounding categorical/log-scales).
- 8. Evaluate objective at x_next to observe y_next; append to history and repeat from step 2 until budget exhausted.

## Numeric examples

```json
[
  {
    "setup": "1D continuous search x\\in[0,1]; observed points: (x,y) = {(0.1,0.8),(0.2,0.4),(0.4,0.3),(0.7,0.6),(0.9,0.9)}. Let lower-is-better objective. Choose \\gamma=0.4 (i.e., 40% best).",
    "steps": "Compute y^* as 40%-quantile of y = sorted y: {0.3,0.4,0.6,0.8,0.9} -> y^*=0.4. L indices where y<=0.4: x=0.2 and x=0.4 (n_L=2). G are the others (n_G=3). Fit Gaussian Parzen with bandwidth h=0.05 centered at each sample. l(x)=0.5*(N(x;0.2,0.05^2)+N(x;0.4,0.05^2)). g(x)= (1/3)*(N(x;0.1,0.05^2)+N(x;0.7,0.05^2)+N(x;0.9,0.05^2)).",
    "expected": "Sample m=100 candidates from l(x) (i.e., from mixture of Gaussians at 0.2 and 0.4). For a candidate x=0.35: compute l(0.35) approx 0.5*(N(0.35;0.2,0.0025)+N(0.35;0.4,0.0025)). Evaluate numerically: N(0.35;0.2,0.0025)=exp(-((0.15)^2)/(2*0.0025))/\\sqrt{2\\pi*0.0025} ~ exp(-4.5)/0.1253 ~ 0.0111; N(0.35;0.4,0.0025)~exp(-0.5)/0.1253~ 2.42; hence l(0.35)~0.5*(0.0111+2.42)=1.2156. g(0.35) contributions are small; assume g(0.35)=0.05. Then a(0.35)=1.2156/0.05~24.31, high score, so x=0.35 likely chosen next.",
    "notes": "This concrete numeric uses approximate Gaussian evaluations to illustrate ratio behavior; in practice normalizing constants and density scales matter but ranking is what matters."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Practical Bayesian Optimization of Machine Learning Algorithms", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Jasper Snoek, Hugo Larochelle, Ryan P. Adams", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/2999134.2999290", "doi": "10.5555/2999134.2999290", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://papers.nips.cc/paper/2012/hash/3a1bd58124f4c39b07fe22cc58b6318f-Abstract.html", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Optimization with Tree-Structured Parzen Estimators", "doi": "", "status": "pending_verification"}
- {"title": "Cyrill Stork, et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/3045118.3045256", "doi": "10.5555/3045118.3045256", "status": "pending_verification"}
- {"title": "Algorithms for Hyper-Parameter Optimization", "authors": "James Bergstra, Daniel Yamins, David Cox", "year": 2011, "doi": "10.48550/arXiv.1206.2944", "url": "https://arxiv.org/abs/1206.2944", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "TPE: Sequential model-based optimization for general hyperparameter optimization", "authors": "James Bergstra, Romain Bardenet, Yoshua Bengio, Balázs Kégl", "year": 2011, "doi": "10.1007/978-3-642-25566-3_14", "url": "https://doi.org/10.1007/978-3-642-25566-3_14", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Practical Bayesian Optimization of Machine Learning Algorithms", "authors": "J. Snoek, H. Larochelle, R.P. Adams", "year": 2012, "doi": "10.1007/s11222-014-9480-7", "url": "https://doi.org/10.1007/s11222-014-9480-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\ell(x) = l(x) + \\log \\left( \\frac{l(x)}{u(x)} \\right)\n\\quad \\text{where} \\quad\nl(x) = p(y < y_{threshold} | x) \\propto \\frac{1}{h^d} \\sum_{i: y_i < y_{th}} K_h(x - x_i)\n\\quad u(x) = p(x) \\propto \\frac{1}{h^d} \\sum_{i=1}^{N} K_h(x - x_i)",
    "formula_name": "Tree-structured Parzen Estimator (TPE)"
  },
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle a(x) \\;=\\; \\frac{l(x)}{g(x)} \\quad\\text{where}\\quad l(x)=p(x\\mid y\\leq y^*) ,\\; g(x)=p(x\\mid y> y^*)",
    "formula_name": "Tree-structured Parzen Estimator (TPE) Acquisition and Density-Ratio Optimization"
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
      "qwen/qwen3.7-flash": "\\ell(x)=l(x)+\\log(frac{l(x)}{u(x)})\\quad\\text{where}\\quadl(x)=p(y<y_{threshold}|x)\\proptofrac{1}{h^d}sum_{i:y_i<y_{th}}k_h(x-x_i)\\quadu(x)=p(x)\\proptofrac{1}{h^d}sum_{i=1}^{n}k_h(x-x_i)",
      "openai/gpt-5-mini": "\\displaystylea(x)\\=\\frac{l(x)}{g(x)}\\quad\\text{where}\\quadl(x)=p(x\\midy\\leqy^*)\\g(x)=p(x\\midy>y^*)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "h",
        "k_h",
        "l(x)",
        "u(x)",
        "x",
        "y"
      ],
      "openai/gpt-5-mini": [
        "a(x)",
        "g(x)",
        "h",
        "l(x)",
        "n_ln_g",
        "xor\\theta",
        "y",
        "y^*"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.5555/2999134.2999290",
        "10.5555/3045118.3045256",
        "authors",
        "bayesianoptimizationwithtree-structuredparzenestimators",
        "cyrillstorketal.",
        "doi",
        "https://dl.acm.org/doi/10.5555/3045118.3045256",
        "https://papers.nips.cc/paper/2012/hash/3a1bd58124f4c39b07fe22cc58b6318f-abstract.html",
        "jaspersnoekhugolarochelleryanp.adams",
        "practicalbayesianoptimizationofmachinelearningalgorithms",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-642-25566-3_14",
        "10.1007/s11222-014-9480-7",
        "10.48550/arxiv.1206.2944"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Next trial focuses on lower learning rates, avoiding the region 0.05-0.09 which yielded poor results.",
      "openai/gpt-5-mini": "Sample m=100 candidates from l(x) (i.e., from mixture of Gaussians at 0.2 and 0.4). For a candidate x=0.35: compute l(0.35) approx 0.5*(N(0.35;0.2,0.0025)+N(0.35;0.4,0.0025)). Evaluate numerically: N(0.35;0.2,0.0025)=exp(-((0.15)^2)/(2*0.0025))/\\sqrt{2\\pi*0.0025} ~ exp(-4.5)/0.1253 ~ 0.0111; N(0.35;0.4,0.0025)~exp(-0.5)/0.1253~ 2.42; hence l(0.35)~0.5*(0.0111+2.42)=1.2156. g(0.35) contributions are small; assume g(0.35)=0.05. Then a(0.35)=1.2156/0.05~24.31, high score, so x=0.35 likely chosen next."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


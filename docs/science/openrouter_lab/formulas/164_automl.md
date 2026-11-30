# 164 — AutoML as Bayesian Optimization-over-Structured Search Space (SMBO formulation)

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle \text{AutoML} = \arg\min_{\theta\in\Theta} \; L( A(\theta); D_{train}, D_{valid} ) \\ \text{with surrogate } f(\theta) \approx L( A(\theta) ), \\\n\text{and acquisition } a(\theta)=\mathrm{EI}(\theta) = \mathbb{E}_{f}\left[\max(0, f_{best}-f(\theta))\right],
$$

## Derivation

AutoML is optimization in a structured, mixed (continuous, categorical, conditional) hyperparameter space \Theta of algorithm pipelines A(\theta). We formalize the black-box objective L(A(\theta)) as validation loss. Sequential Model-Based Optimization (SMBO) builds a surrogate probabilistic model f(\theta) (e.g., Gaussian Process, random forest, or Tree-structured Parzen Estimator) to predict loss and uncertainty. Acquisition functions like Expected Improvement (EI) drive exploration-exploitation. Derivation of EI under Gaussian surrogate f(\theta)~\mathcal{N}(\mu(\theta),\sigma^2(\theta)): EI(\theta) = (f_{best}-\mu)\Phi\left(\frac{f_{best}-\mu}{\sigma}\right) + \sigma \phi\left(\frac{f_{best}-\mu}{\sigma}\right), where \Phi,\phi are Gaussian cdf/pdf. Optimization loop: sequentially select \theta_t = argmax_{\theta\in\Theta} a(\theta), evaluate true L, augment dataset, refit surrogate. Convergence: under certain regularity and use of GP with appropriate kernel and acquisition that is no-regret, SMBO converges to global optimum in the limit of infinite evaluations (Srinivas et al. 2010) with appropriate assumptions on function smoothness (e.g., RKHS norm bounded).

## Variables

```json
[
  {
    "name": "\\theta",
    "meaning": "architecture/hyperparameter configuration (discrete+continuous)",
    "unit": "configuration space"
  },
  {
    "name": "\\Theta",
    "meaning": "search space of configurations",
    "unit": "set"
  },
  {
    "name": "A(\\theta)",
    "meaning": "pipeline instantiation (model + preprocessing)",
    "unit": "algorithm spec"
  },
  {
    "name": "L(\\cdot; D_{train},D_{valid})",
    "meaning": "validation loss (e.g., error rate, negative AUC) computed after training on D_{train}",
    "unit": "loss units"
  },
  {
    "name": "f(\\theta)",
    "meaning": "surrogate model predictive distribution for L",
    "unit": "loss units"
  },
  {
    "name": "\\mu(\\theta),\\sigma(\\theta)",
    "meaning": "surrogate predictive mean and standard deviation",
    "unit": "loss units"
  },
  {
    "name": "a(\\theta)",
    "meaning": "acquisition function (EI, PI, UCB)",
    "unit": "utility units"
  },
  {
    "name": "f_{best}",
    "meaning": "best (lowest) observed loss so far",
    "unit": "loss units"
  }
]
```

## Theoretical algorithm

- 1. Define pipeline search space \Theta: preprocessing choices, model families, hyperparameter ranges (mixed types, conditional structure).
- 2. Select evaluation budget and initial design size m0.
- 3. Generate initial design: sample \{\theta_i\}_{i=1}^{m0} (random or Latin hypercube / space-filling conditional sampling).
- 4. For each i=1..m0 evaluate y_i = L(A(\theta_i)) by training on D_{train} and evaluating on D_{valid}.
- 5. Fit surrogate model to data S = \{(\theta_i,y_i)\}. For GP: choose kernel k(\theta,\theta'); for RF: fit ensemble of regression trees; for TPE: model densities p(y|\theta).
- 6. Define acquisition a(\theta) (EI, UCB, PI) using surrogate predictive mean and variance (or density estimates).
- 7. Optimize acquisition over \Theta to obtain next candidate \theta_{next} = argmax a(\theta) (use multi-start or heuristics for mixed spaces).
- 8. Evaluate y_{next}=L(A(\theta_{next})), augment S, refit surrogate (or update incrementally).
- 9. Repeat 6-8 until budget exhausted or convergence criterion met (no improvement over N iterations).
- 10. Return best configuration \theta^* and corresponding trained pipeline.

## Numeric examples

```json
[
  {
    "setup": "Binary classification problem with fixed D_{train},D_{valid}. Search space Theta: logistic regression with L2 penalty parameter C \\in [1e-4, 1e4] (log-scale) and choice of solver in {lbfgs, saga}. Use GP surrogate on log C (continuous) and one-hot encode solver (categorical via kernel), initial_design_size=5, budget=20.",
    "steps": "1) Initial 5 random samples: evaluate losses y_i (example values: 0.15,0.14,0.20,0.13,0.16). 2) Fit GP with Matern kernel on (logC, solver embedding) to produce \\mu(\\theta),\\sigma(\\theta). 3) Compute EI using f_best=0.13. 4) Optimize acquisition (through grid over solver and continuous optimize logC) to get next theta, suppose next logC=-2 (C=0.135) with EI=0.01. 5) Evaluate: y=0.12, update GP and f_best=0.12. 6) Repeat until budget 20; expect improvement to ~0.11-0.12 depending on problem.",
    "expected": "Best configuration \\theta^* with validation loss ~0.11; GP posterior variance reducing near promising regions; final selected solver and C value returned."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Efficient and Robust Automated Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Feurer, M., Niesen, F., Hutter, F.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/2969442.2969536", "doi": "10.5555/2969442.2969536", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Automated Machine Learning: Methods, Systems, Challenges", "doi": "", "status": "pending_verification"}
- {"title": "Hutter, F., Kotthoff, L., Vanschoren, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-030-05318-5", "doi": "10.1007/978-3-030-05318-5", "status": "pending_verification"}
- {"title": "Algorithms for Hyper-Parameter Optimization", "authors": "J. Bergstra, D. Yamins, D. D. Cox", "year": 2011, "doi": "10.1007/978-3-642-40763-5_52", "url": "https://doi.org/10.1007/978-3-642-40763-5_52", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Practical Bayesian Optimization of Machine Learning Algorithms", "authors": "J. Snoek, H. Larochelle, R. P. Adams", "year": 2012, "doi": "10.1007/s11222-013-9406-7", "url": "https://doi.org/10.1007/s11222-013-9406-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Sequential Model-Based Optimization for General Algorithm Configuration (SMAC)", "authors": "F. Hutter, H. H. Hoos, K. Leyton-Brown", "year": 2011, "doi": "10.1145/2001576.2001579", "url": "https://doi.org/10.1145/2001576.2001579", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "BOHB: Robust and Efficient Hyperparameter Optimization at Scale", "authors": "Falkner, Klein, Hutter", "year": 2018, "doi": "10.48550/arXiv.1807.01774", "url": "https://arxiv.org/abs/1807.01774", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle \\text{AutoML} = \\arg\\min_{\\theta\\in\\Theta} \\; L( A(\\theta); D_{train}, D_{valid} ) \\\\ \\text{with surrogate } f(\\theta) \\approx L( A(\\theta) ), \\\\\\n\\text{and acquisition } a(\\theta)=\\mathrm{EI}(\\theta) = \\mathbb{E}_{f}\\left[\\max(0, f_{best}-f(\\theta))\\right],",
    "formula_name": "AutoML as Bayesian Optimization-over-Structured Search Space (SMBO formulation)"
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
      "qwen/qwen3.7-flash": "\\theta^*=\\arg\\max_{\\theta\\in\\mathcal{h}}\\mathbb{e}_{p(y|\\thetad)}[\\mathcal{l}(\\theta)]\\quad\\alpha(\\theta)=\\mathbb{e}[\\max(0y^+-y(\\theta))]",
      "openai/gpt-5-mini": "\\displaystyle\\text{automl}=\\arg\\min_{\\theta\\in\\theta}\\l(a(\\theta)d_{train}d_{valid})\\\\\\text{withsurrogate}f(\\theta)\\approxl(a(\\theta))\\\\\\n\\text{andacquisition}a(\\theta)=\\mathrm{ei}(\\theta)=\\mathbb{e}_{f}[\\max(0f_{best}-f(\\theta))]"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "f(θ)",
        "mu_θsigma_θ",
        "y^+",
        "α(θ)",
        "θ"
      ],
      "openai/gpt-5-mini": [
        "\\theta",
        "a(\\theta)",
        "f(\\theta)",
        "f_{best}",
        "l(\\cdotd_{train}d_{valid})",
        "mu(\\theta)sigma(\\theta)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-030-05318-5",
        "10.5555/2969442.2969536",
        "authors",
        "automatedmachinelearning:methodssystemschallenges",
        "doi",
        "efficientandrobustautomatedmachinelearning",
        "feurerm.niesenf.hutterf.",
        "https://doi.org/10.1007/978-3-030-05318-5",
        "https://doi.org/10.5555/2969442.2969536",
        "hutterf.kotthoffl.vanschorenj.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-642-40763-5_52",
        "10.1007/s11222-013-9406-7",
        "10.1145/2001576.2001579",
        "10.48550/arxiv.1807.01774"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "EI>0 indicates promising region; optimizer selects θ=0.6 for next evaluation",
      "openai/gpt-5-mini": "Best configuration \\theta^* with validation loss ~0.11; GP posterior variance reducing near promising regions; final selected solver and C value returned."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


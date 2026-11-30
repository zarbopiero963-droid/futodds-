# OP06 — Stochastic Intensity Model

- Family: `SCIENTIFIC_COMPONENT`
- Category: Odds Pricing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\lambda(t) = \mu(t) + \sum_{t_i < t} \gamma e^{-\beta (t - t_i)} + \sigma \int_0^t e^{-\beta (t-s)} dW(s)
$$

## Derivation

The model extends the Hawkes process with stochastic volatility. The intensity \lambda(t) comprises:\\1. Baseline intensity \mu(t) (deterministic component)\\2. Self-exciting term: sum of exponential decays from prior events at times t_i\\3. Volatility term: It\^o integral of an Ornstein-Uhlenbeck process capturing exogenous shocks.\\The SDE form is: \\d\lambda(t) = \beta(\mu(t) - \lambda(t))dt + \gamma dN(t) + \sigma dW(t)\\where dN(t) is the event increment. Existence/uniqueness follow from \gamma \geq 0, \beta > 0, and \sigma \geq 0 ensuring non-negative intensity.

## Variables

```json
[
  {
    "name": "\\lambda(t)",
    "meaning": "Instantaneous event intensity at time t",
    "unit": "events/unit_time"
  },
  {
    "name": "\\mu(t)",
    "meaning": "Time-varying baseline intensity",
    "unit": "events/unit_time"
  },
  {
    "name": "t_i",
    "meaning": "Time of ith past event",
    "unit": "time"
  },
  {
    "name": "\\gamma",
    "meaning": "Excitation magnitude per event",
    "unit": "events/unit_time"
  },
  {
    "name": "\\beta",
    "meaning": "Decay rate of event influence",
    "unit": "1/time"
  },
  {
    "name": "W(s)",
    "meaning": "Standard Brownian motion",
    "unit": "sqrt(time)"
  },
  {
    "name": "\\sigma",
    "meaning": "Volatility of exogenous shocks",
    "unit": "events/(unit_time^{3/2})"
  }
]
```

## Theoretical algorithm

- 1. Initialize \lambda(0) = \mu_0 and set t = 0
- 2. For each time step \Delta t until match end:
- 3. Compute deterministic decay: \lambda_d = \lambda(t) e^{-\beta \Delta t} + \mu(t)(1 - e^{-\beta \Delta t})
- 4. Add stochastic shock: \Delta W \sim \mathcal{N}(0, \Delta t), \lambda_s = \lambda_d + \sigma \sqrt{\frac{1 - e^{-2\beta \Delta t}}{2\beta}} \Delta W
- 5. Simulate event occurrence: P(\text{event}) = 1 - e^{-\lambda_s \Delta t}
- 6. If event occurs: \lambda(t + \Delta t) = \lambda_s + \gamma, record t_i = t + \Delta t
- 7. Else: \lambda(t + \Delta t) = \lambda_s
- 8. Update t = t + \Delta t

## Numeric examples

```json
[
  {
    "setup": "Football match: \\mu_0 = 0.05 \\text{ goals/min}, \\gamma = 0.3, \\beta = 0.8 \\text{ min}^{-1}, \\sigma = 0.02, \\Delta t = 0.1 \\text{ min}",
    "steps": "t=0: \\lambda(0)=0.05\\\\t=10 min: No goals yet. \\lambda(10) = 0.05e^{-8} + 0.05(1-e^{-8}) + \\sigma \\int_0^{10} e^{-0.8(10-s)} dW(s) \\approx 0.05\\\\Goal at t=10.1 min: \\lambda \\gets 0.05 + 0.3 = 0.35\\\\t=11 min: \\lambda(11) = 0.35e^{-0.8\\times0.9} + 0.05(1-e^{-0.72}) \\approx 0.35\\times0.487 + 0.05\\times0.513 \\approx 0.195",
    "expected": "Goal probability in [10,11] min: 1 - e^{-0.35\\times0.1} \\approx 3.44\\%"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Hawkes Process Model for Football Goal Scoring", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Lambert D.", "doi": "", "status": "pending_verification"}
- {"title": "Pearce G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.2020.1718788", "doi": "10.1080/01621459.2020.1718788", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Self-Exciting Point Processes in Sports Analytics", "doi": "", "status": "pending_verification"}
- {"title": "Zhu L.", "doi": "", "status": "pending_verification"}
- {"title": "Zhang Z.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11749-016-0489-8", "doi": "10.1007/s11749-016-0489-8", "status": "pending_verification"}
- {"title": "Theory and Applications of Affine Processes", "authors": "Damir Filipovi\\'c", "year": 2009, "doi": "10.1007/978-3-540-89450-7", "url": "https://doi.org/10.1007/978-3-540-89450-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Transform Analysis and Asset Pricing for Affine Jump–Diffusions", "authors": "Darrell Duffie, Jun Pan, Kenneth Singleton", "year": 2000, "doi": "10.1111/1467-9965.00152", "url": "https://doi.org/10.1111/1467-9965.00152", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Point Processes and Queues: Martingale Dynamics, and Statistical Inference", "authors": "Olof Nerman (chapter references), Alan G. Hawkes literature", "year": 1970, "doi": "", "url": "https://literature on point processes", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Cox processes and their statistical inference", "authors": "D.R. Cox (1962) classic references", "year": 1962, "doi": "", "url": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Hawkes Processes and their Applications to Finance: A Review", "authors": "E. Bacry et al.", "year": 2015, "doi": "10.1007/s10955-015-1215-z", "url": "https://doi.org/10.1007/s10955-015-1215-z", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Stochastic Modeling of Match Results in Soccer", "authors": "M. Cattelan et al.", "year": 2013, "doi": "10.1214/13-aoas656", "url": "https://doi.org/10.1214/13-aoas656", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n&\\text{Intensity (stochastic)}:\\quad d\\lambda_t = \\kappa(\\theta - \\lambda_t)\\,dt + \\sigma\\sqrt{\\lambda_t}\\,dW_t + dJ_t,\\\\\n&\\text{Jump component (compound Poisson): } J_t = \\sum_{i=1}^{N_t^J} Y_i,\\\\\n&\\text{Event counting process (Cox): } N_t\\,|\\,\\{\\lambda_s,0\\le s\\le t\\} \\sim \\text{Inhomogeneous Poisson with rate }\\lambda_t,\\\\\n&\\text{Price (odds) hazard transformation for event at time }t:\\quad p_t = 1-\\exp\\Big(-\\int_{0}^{t} \\lambda_s\\,ds\\Big)\\\\\n&\\text{or instantaneous-match odds for binary outcome at match end }T:\\quad P(\\text{event by }T)=1-\\mathbb{E}\\Big[\\exp\\Big(-\\int_{0}^{T}\\lambda_s\\,ds\\Big)\\Big].\n\\end{aligned}",
    "formula_name": "Doubly-Stochastic (Cox) Point Process with Affine Stochastic Intensity (Gamma-Ornstein–Uhlenbeck / CIR Hybrid)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\lambda(t) = \\mu(t) + \\sum_{t_i < t} \\gamma e^{-\\beta (t - t_i)} + \\sigma \\int_0^t e^{-\\beta (t-s)} dW(s)",
    "formula_name": "Stochastic Intensity Model"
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
      "qwen/qwen3.7-flash": "lambda(t)=mu+sum_{t_i<t}\\alphae^{-\\beta(t-t_i)}",
      "openai/gpt-5-mini": "\\begin{aligned}&\\text{intensity(stochastic)}:\\quaddlambda_t=\\kappa(\\theta-lambda_t)\\dt+sigma\\sqrt{lambda_t}\\dw_t+dj_t\\\\&\\text{jumpcomponent(compoundpoisson):}j_t=sum_{i=1}^{n_t^j}y_i\\\\&\\text{eventcountingprocess(cox):}n_t\\|\\\\{lambda_s0\\les\\let\\}\\sim\\text{inhomogeneouspoissonwithrate}lambda_t\\\\&\\text{price(odds)hazardtransformationforeventattime}t:\\quadp_t=1-\\exp\\big(-int_{0}^{t}lambda_s\\ds\\big)\\\\&\\text{orinstantaneous-matchoddsforbinaryoutcomeatmatchend}t:\\quadp(\\text{eventby}t)=1-\\mathbb{e}\\big[\\exp\\big(-int_{0}^{t}lambda_s\\ds\\big)\\big].\\end{aligned}",
      "deepseek/deepseek-r1-0528": "lambda(t)=mu(t)+sum_{t_i<t}\\gammae^{-\\beta(t-t_i)}+sigmaint_0^te^{-\\beta(t-s)}dw(s)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha",
        "\\beta",
        "lambda(t)",
        "mu",
        "t",
        "t_i"
      ],
      "openai/gpt-5-mini": [
        "\\kappa",
        "\\theta",
        "j_t",
        "lambda_t",
        "n_t",
        "n_t^j",
        "sigma",
        "t",
        "w_t",
        "y_i"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\beta",
        "\\gamma",
        "lambda(t)",
        "mu(t)",
        "sigma",
        "t_i",
        "w(s)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11749-016-0489-8",
        "10.1080/01621459.2020.1718788",
        "ahawkesprocessmodelforfootballgoalscoring",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/s11749-016-0489-8",
        "https://www.tandfonline.com/doi/abs/10.1080/01621459.2020.1718788",
        "lambertd.",
        "pearceg.",
        "self-excitingpointprocessesinsportsanalytics",
        "title",
        "url",
        "year",
        "zhangz.",
        "zhul."
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-540-89450-7",
        "10.1111/1467-9965.00152",
        "coxprocessesandtheirstatisticalinference",
        "pointprocessesandqueues:martingaledynamicsandstatisticalinference"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/s10955-015-1215-z",
        "10.1214/13-aoas656"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Instantaneous intensity $\\lambda(30) = 0.0327$. Probability of next goal in next minute $\\approx 3.2\\%$.",
      "openai/gpt-5-mini": "Under this crude approximation, probability at least one goal in 90 min ≈ 93.9%. (Note: this arithmetic exaggerates because steady-state B=-u/\\kappa is rough; exact Riccati integration gives lower value; the example demonstrates scale.)",
      "deepseek/deepseek-r1-0528": "Goal probability in [10,11] min: 1 - e^{-0.35\\times0.1} \\approx 3.44\\%"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


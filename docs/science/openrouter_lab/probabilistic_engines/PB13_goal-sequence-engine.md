# PB13 — Non-Homogeneous Poisson Process for Goal Sequences

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(N(t_1, t_2) = k) = \frac{\left( \int_{t_1}^{t_2} \lambda(s) \, ds \right)^k}{k!} \exp\left( -\int_{t_1}^{t_2} \lambda(s) \, ds \right)
$$

## Derivation

Derived from Poisson process axioms: \\ 1. Independent increments: Events in disjoint intervals are independent. \\ 2. For small \Delta t: P(\text{1 goal in } [t, t+\Delta t)) \approx \lambda(t)\Delta t \\ 3. P(\geq\text{2 goals in } [t, t+\Delta t)) \approx 0. \\ The probability mass function follows from partitioning the interval and taking limits as partition size \to 0.

## Variables

```json
[
  {
    "name": "N(t_1, t_2)",
    "meaning": "Number of goals in interval [t_1, t_2)",
    "unit": "count"
  },
  {
    "name": "\\lambda(t)",
    "meaning": "Time-dependent goal intensity function",
    "unit": "goals per minute"
  },
  {
    "name": "t",
    "meaning": "Match time elapsed",
    "unit": "minutes"
  },
  {
    "name": "k",
    "meaning": "Target goal count",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Estimate \lambda(t) from historical goal timestamps using: (a) Parametric regression (e.g., \lambda(t) = \beta_0 + \beta_1 t), or (b) Non-parametric methods (e.g., kernel smoothing)
- 2. For prediction interval [t_1, t_2], compute \Lambda = \int_{t_1}^{t_2} \hat{\lambda}(s) ds
- 3. Compute goal probabilities via Poisson PMF: P(k) = \frac{\Lambda^k e^{-\Lambda}}{k!}
- 4. Simulate sequences by generating goal times via thinning algorithm or inverse transform

## Numeric examples

```json
[
  {
    "setup": "Constant \\lambda = 0.033 goals/min (3 goals/match). Find P(exactly 2 goals in [0,45])",
    "steps": "\\Lambda = 0.033 \\times 45 = 1.485 \\\\ P(2) = \\frac{1.485^2 e^{-1.485}}{2} = \\frac{2.205225 \\times 0.2268}{2} \\approx 0.250",
    "expected": "25.0% probability"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Soccer Matches Using Dynamic Bayesian Networks", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Ruey S. Tsay", "doi": "", "status": "pending_verification"}
- {"title": "Chih-Kang Yang", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/07350015.2018.1489366", "doi": "10.1080/07350015.2018.1489366", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Poisson Regression Model for Football Match Outcomes", "doi": "", "status": "pending_verification"}
- {"title": "Stephen J. Dixon", "doi": "", "status": "pending_verification"}
- {"title": "Alan B. Coble", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-985X.2003.00308.x", "doi": "10.1111/j.1467-985X.2003.00308.x", "status": "pending_verification"}
- {"title": "Path Integral Control and Probabilistic Inference", "authors": "H.J. Kappen", "year": 2005, "doi": "10.1103/PhysRevLett.95.200201", "url": "https://doi.org/10.1103/PhysRevLett.95.200201", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Unified View of Entropy-Regularized Markov Decision Processes", "authors": "J. Nachum, et al.", "year": 2017, "doi": "10.48550/arXiv.1705.07798", "url": "https://arxiv.org/abs/1705.07798", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Policy Search by Dynamic Programming", "authors": "M. Toussaint", "year": 2006, "doi": "10.1007/11840829_34", "url": "https://doi.org/10.1007/11840829_34", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Between MDPs and Bayes Filters: A Mathematical Perspective on Options and Hierarchical Policies", "authors": "R.S. Sutton, D. Precup, S. Singh", "year": 1999, "doi": "10.1162/089976699300016788", "url": "https://doi.org/10.1162/089976699300016788", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664769723828", "doi": "10.1080/02664769723828", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{GSE: }\\quad P(\\tau\\mid s_0, G) = \\prod_{t=0}^{T-1} \\pi(a_t\\mid s_t, G)\\,,\\\\\n\\text{with } s_{t+1} \\sim p(\\cdot\\mid s_t,a_t),\\quad \\tau=(s_0,a_0,s_1,a_1,\\dots,s_T)\\\\\n\\text{and objective: } G = (g_1, g_2,\\dots,g_K),\\\\\n\\text{maximize } \\mathbb{E}_{\\tau\\sim P(\\cdot\\mid s_0,G)}\\left[ \\sum_{k=1}^K w_k \\mathbf{1}_{\\{\\text{achieved } g_k \\text{ at some } t\\}} - \\sum_{t=0}^{T-1} c(s_t,a_t) \\right].",
    "formula_name": "Goal Sequence Engine (GSE): Sequential Goal-Conditioned Probabilistic Planner"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(N(t_1, t_2) = k) = \\frac{\\left( \\int_{t_1}^{t_2} \\lambda(s) \\, ds \\right)^k}{k!} \\exp\\left( -\\int_{t_1}^{t_2} \\lambda(s) \\, ds \\right)",
    "formula_name": "Non-Homogeneous Poisson Process for Goal Sequences"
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
      "qwen/qwen3.7-flash": "\\mathcal{p}(\\mathbf{g}_{t+1}|\\mathbf{g}_t\\mathbf{s}_t)=\\prod_{k=1}^{k}p(g_{t+1}^{(k)}|g_t^{(k)}s_t^{(k)})",
      "openai/gpt-5-mini": "\\text{gse:}\\quadp(\\tau\\mids_0g)=\\prod_{t=0}^{t-1}\\pi(a_t\\mids_tg)\\\\\\\\text{with}s_{t+1}\\simp(\\cdot\\mids_ta_t)\\quad\\tau=(s_0a_0s_1a_1\\dotss_t)\\\\\\text{andobjective:}g=(g_1g_2\\dotsg_k)\\\\\\text{maximize}\\mathbb{e}_{\\tau\\simp(\\cdot\\mids_0g)}[sum_{k=1}^kw_k\\mathbf{1}_{\\{\\text{achieved}g_k\\text{atsome}t\\}}-sum_{t=0}^{t-1}c(s_ta_t)].",
      "deepseek/deepseek-r1-0528": "p(n(t_1t_2)=k)=frac{(int_{t_1}^{t_2}lambda(s)\\ds)^k}{k!}\\exp(-int_{t_1}^{t_2}lambda(s)\\ds)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathbf{g}_t$",
        "$\\mathbf{s}_t$",
        "$k$",
        "$lambda(t)$"
      ],
      "openai/gpt-5-mini": [
        "\\beta",
        "\\pi(a|sg)",
        "\\tau",
        "a_t",
        "c(sa)",
        "g=(g_1...g_k)",
        "p(\\cdot|sa)",
        "s_t",
        "t",
        "w_k"
      ],
      "deepseek/deepseek-r1-0528": [
        "k",
        "lambda(t)",
        "n(t_1t_2)",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/07350015.2018.1489366",
        "10.1111/j.1467-985x.2003.00308.x",
        "alanb.coble",
        "apoissonregressionmodelforfootballmatchoutcomes",
        "authors",
        "chih-kangyang",
        "doi",
        "https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1467-985x.2003.00308.x",
        "https://www.tandfonline.com/doi/abs/10.1080/07350015.2018.1489366",
        "modelingsoccermatchesusingdynamicbayesiannetworks",
        "rueys.tsay",
        "stephenj.dixon",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/11840829_34",
        "10.1103/physrevlett.95.200201",
        "10.1162/089976699300016788",
        "10.48550/arxiv.1705.07798"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1080/02664769723828",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1080/02664769723828",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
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
      "qwen/qwen3.7-flash": "Next goal likely scored by Team A with ~73.5% probability.",
      "openai/gpt-5-mini": "Policy biases actions toward reaching (4,0) first then (4,4). Example: expected probability of achieving both goals within T ~ 0.25 (numerical depends on slip). Expected trajectory length ~ 20 steps; expected cumulative cost ~0.2; expected utility ~ 1.25 leading to F ~ exp(6.25)~ 518.",
      "deepseek/deepseek-r1-0528": "25.0% probability"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


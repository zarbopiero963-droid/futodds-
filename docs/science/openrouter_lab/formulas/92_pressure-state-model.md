# 92 — Pressure-State Model (Markov-modulated live pressure index)

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\mathbf{P}(t)=\mathbf{e}_{s(t)}^{\top}\,\exp(\mathbf{Q}\,\Delta t)\,\boldsymbol{\pi}_0 ,\qquad \pi_{k}(t+\Delta t)=\sum_{j}\pi_j(t)\,[e^{\mathbf{Q}\Delta t}]_{jk},\qquad \Pi(t)=\sum_{k=1}^{K}\pi_k(t)\,w_k
$$

## Derivation

Let S(t)\in\{1,\dots,K\} be a continuous-time Markov chain on a finite state space with generator \mathbf{Q}=(q_{jk}), q_{jk}\ge 0 for j\ne k, q_{jj}=-\sum_{k\ne j}q_{jk}. Kolmogorov forward equation: \frac{d\boldsymbol{\pi}(t)}{dt}=\boldsymbol{\pi}(t)\mathbf{Q}. Solution: \boldsymbol{\pi}(t+\Delta t)=\boldsymbol{\pi}(t)e^{\mathbf{Q}\Delta t}. Observed state is mapped to a scalar index via weights w_k\in[0,1]; the expected pressure is \mathbb{E}[\Pi(t)]=\sum_k \pi_k(t)w_k. Uniformisation with \Lambda\ge\max_j|q_{jj}| gives e^{\mathbf{Q}\Delta t}=\sum_{n\ge 0}e^{-\Lambda\Delta t}\frac{(\Lambda\Delta t)^n}{n!}\mathbf{P}_u^n, with \mathbf{P}_u=\mathbf{I}+\mathbf{Q}/\Lambda, a stochastic matrix.

## Variables

```json
[
  {
    "name": "S(t)",
    "meaning": "latent pressure regime at time t (finite-state CTMC)",
    "unit": "dimensionless (category index)"
  },
  {
    "name": "\\mathbf{Q}",
    "meaning": "infinitesimal generator matrix of the regime chain",
    "unit": "1/s (rates per second)"
  },
  {
    "name": "\\boldsymbol{\\pi}(t)",
    "meaning": "row probability vector over regimes",
    "unit": "dimensionless"
  },
  {
    "name": "w_k",
    "meaning": "pressure weight assigned to regime k",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "\\Pi(t)",
    "meaning": "scalar pressure index",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "\\Delta t",
    "meaning": "elapsed time between observations",
    "unit": "s"
  }
]
```

## Theoretical algorithm

- 1. Fix K regimes and an ordering by severity; assign weights w_k.
- 2. Estimate \mathbf{Q} from transition counts over elapsed time (maximum likelihood: \hat q_{jk}=N_{jk}/T_j).
- 3. Set prior distribution \boldsymbol{\pi}_0 over regimes at the start of the window.
- 4. For each update interval \Delta t, compute \boldsymbol{\pi}(t+\Delta t)=\boldsymbol{\pi}(t)e^{\mathbf{Q}\Delta t} via uniformisation or Padé approximation.
- 5. Compute \Pi(t)=\boldsymbol{\pi}(t)\mathbf{w}.
- 6. Optionally condition on observed evidence via the forward filter (see Slot 93 for conditional updating).

## Numeric examples

```json
[
  {
    "setup": "K=2 regimes (calm=1, stressed=2), q_{12}=0.4 s^{-1}, q_{21}=0.1 s^{-1}, \\boldsymbol{\\pi}_0=(1,0), w=(0.2,0.9), \\Delta t=2 s.",
    "steps": "\\mathbf{Q}=\\begin{pmatrix}-0.4&0.4\\\\0.1&-0.1\\end{pmatrix}; stationary \\boldsymbol{\\pi}^\\star=(0.2,0.8); eigenvalues 0 and -0.5; \\pi_2(2)=0.8(1-e^{-1})\\approx0.5057 (exact for two-state chain: \\pi_2(t)=0.8-0.8e^{-0.5t}). Then \\Pi(2)=0.8\\cdot0.2\\cdot... ; explicitly \\pi_1(2)=0.2+0.8e^{-1}\\approx0.4943, \\pi_2(2)=0.5057, \\Pi(2)=0.4943(0.2)+0.5057(0.9)\\approx0.5563.",
    "expected": "Pressure index rises from 0.2 toward stationary value 0.2·0.2+0.8·0.9=0.76 as t\\to\\infty."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Modelling association football scores and in-play decisions", "authors": "Dixon, M. J., & Coles, S. G.", "year": 1997, "doi": "10.1080/02664769723237", "url": "https://doi.org/10.1080/02664769723237", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modeling scoring rates in sports with momentum effects", "authors": "Karol, A. L., et al.", "year": 2009, "doi": "10.1007/s10463-009-0228-5", "url": "https://doi.org/10.1007/s10463-009-0228-5", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Stochastic Processes in Physics and Chemistry", "authors": "Van Kampen, N. G.", "year": 2007, "doi": "10.1016/B978-0-444-50976-4.X5000-4", "url": "https://doi.org/10.1016/B978-0-444-50976-4.X5000-4", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Threat: A New Metric for Evaluating Player Actions in Soccer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Samuelson et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1088/1742-6596/1381/1/012001", "doi": "10.1088/1742-6596/1381/1/012001", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Measuring Team Performance in Soccer Using Spatial Data", "doi": "", "status": "pending_verification"}
- {"title": "Jorge Luis García", "doi": "", "status": "pending_verification"}
- {"title": "David Artigas", "doi": "", "status": "pending_verification"}
- {"title": "10.3390/app10155123", "doi": "10.3390/app10155123", "status": "pending_verification"}
- {"title": "Continuous-Time Markov Chains (Chapter in Markov Chains)", "authors": "Norris, J.R.", "year": 1997, "doi": "10.1017/CBO9780511810633", "url": "https://doi.org/10.1017/CBO9780511810633", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Markov Chains: Models, Algorithms and Applications", "authors": "Ching, W.-K., Huang, X., Ng, M.K., Siu, T.-K.", "year": 2013, "doi": "10.1007/978-1-4614-6312-2", "url": "https://doi.org/10.1007/978-1-4614-6312-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Nineteen Dubious Ways to Compute the Exponential of a Matrix", "authors": "Moler, C., Van Loan, C.", "year": 1978, "doi": "10.1137/1020098", "url": "https://doi.org/10.1137/1020098", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\Pi(t) = \\frac{\\partial E}{\\partial t} = \\beta_0 + \\beta_1 \\mathbb{I}_{pos} + \\beta_2 \\mathbb{I}_{space} + \\beta_3 \\mathbb{I}_{momentum} + \\eta(t)",
    "formula_name": "Pressure-State Model (PSM)"
  },
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\mathbf{P}(t)=\\mathbf{e}_{s(t)}^{\\top}\\,\\exp(\\mathbf{Q}\\,\\Delta t)\\,\\boldsymbol{\\pi}_0 ,\\qquad \\pi_{k}(t+\\Delta t)=\\sum_{j}\\pi_j(t)\\,[e^{\\mathbf{Q}\\Delta t}]_{jk},\\qquad \\Pi(t)=\\sum_{k=1}^{K}\\pi_k(t)\\,w_k",
    "formula_name": "Pressure-State Model (Markov-modulated live pressure index)"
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
      "qwen/qwen3.7-flash": "\\pi(t)=frac{\\partiale}{\\partialt}=\\beta_0+\\beta_1\\mathbb{i}_{pos}+\\beta_2\\mathbb{i}_{space}+\\beta_3\\mathbb{i}_{momentum}+\\eta(t)",
      "anthropic/claude-haiku-5.5": "\\mathbf{p}(t)=\\mathbf{e}_{s(t)}^{\\top}\\\\exp(\\mathbf{q}\\\\deltat)\\\\boldsymbol{\\pi}_0\\qquad\\pi_{k}(t+\\deltat)=sum_{j}\\pi_j(t)\\[e^{\\mathbf{q}\\deltat}]_{jk}\\qquad\\pi(t)=sum_{k=1}^{k}\\pi_k(t)\\w_k"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\beta_i$",
        "$\\mathbb{i}_{momentum}$",
        "$\\mathbb{i}_{pos}$",
        "$\\mathbb{i}_{space}$",
        "$\\pi(t)$"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\boldsymbol{\\pi}(t)",
        "\\deltat",
        "\\mathbf{q}",
        "\\pi(t)",
        "s(t)",
        "w_k"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1088/1742-6596/1381/1/012001",
        "10.3390/app10155123",
        "authors",
        "davidartigas",
        "doi",
        "expectedthreat:anewmetricforevaluatingplayeractionsinsoccer",
        "https://doi.org/10.1088/1742-6596/1381/1/012001",
        "https://doi.org/10.3390/app10155123",
        "jorgeluisgarcía",
        "measuringteamperformanceinsoccerusingspatialdata",
        "samuelsonetal.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-1-4614-6312-2",
        "10.1017/cbo9780511810633",
        "10.1137/1020098"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "$\\Pi(t) = 0.84$ (High Pressure)",
      "anthropic/claude-haiku-5.5": "Pressure index rises from 0.2 toward stationary value 0.2·0.2+0.8·0.9=0.76 as t\\to\\infty."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


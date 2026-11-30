# 41 — State-Space Team Strength (dynamic latent-strength model for team ratings)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\begin{aligned} \mathbf{s}_{t} &= \mathbf{F}\,\mathbf{s}_{t-1} + \boldsymbol{\eta}_t, \qquad \boldsymbol{\eta}_t \sim \mathcal{N}(\mathbf{0},\mathbf{Q}) \\ y_{ij,t} &= h\big(\mathbf{s}_{t},\,\mathbf{x}_{ij,t}\big) + \varepsilon_{ij,t}, \qquad \varepsilon_{ij,t}\sim\mathcal{N}(0,\sigma_\varepsilon^2) \\ h(\mathbf{s}_t,\mathbf{x}) &= \mu + (s_{i,t}-s_{j,t}) + \mathbf{b}^\top \mathbf{x}_{ij,t} \end{aligned}
$$

## Derivation

Start from a first-order Gauss–Markov evolution of latent strengths \mathbf{s}_t\in\mathbb{R}^n (one component per team). Stationary-increment assumption gives \mathbf{F}=\mathbf{I} (random walk) or \mathbf{F}=\rho\mathbf{I} with \rho\in(0,1] (mean reversion). Observation model: match outcome is a noisy function of the strength difference; for a continuous margin (goal difference) h is linear, so the joint likelihood of observed margins given states is Gaussian. Marginalising over the path \{\mathbf{s}_t\} with the Kalman recursion yields the sequential posterior p(\mathbf{s}_t\mid y_{1:t}); smoothing via Rauch–Tung–Striebel gives p(\mathbf{s}_t\mid y_{1:T}). Sparsity: each match touches only two components, so the observation row \mathbf{H}_{ij} has entries +1 at i, -1 at j, giving H H^\top structure useful for efficient updates.

## Variables

```json
[
  {
    "name": "\\mathbf{s}_t",
    "meaning": "vector of latent team strengths at match-period t",
    "unit": "goals per match (log-scale or linear, convention-dependent)"
  },
  {
    "name": "\\mathbf{F}",
    "meaning": "state transition matrix",
    "unit": "dimensionless"
  },
  {
    "name": "\\mathbf{Q}",
    "meaning": "state innovation covariance",
    "unit": "(goals)^2 per period"
  },
  {
    "name": "y_{ij,t}",
    "meaning": "observed margin (or log-ratio) of match between teams i and j",
    "unit": "goals"
  },
  {
    "name": "\\mu",
    "meaning": "home-advantage / intercept term",
    "unit": "goals"
  },
  {
    "name": "\\mathbf{x}_{ij,t}",
    "meaning": "covariates (e.g. rest days, injuries, venue)",
    "unit": "covariate-specific"
  },
  {
    "name": "\\mathbf{b}",
    "meaning": "covariate effect vector",
    "unit": "goals per covariate unit"
  },
  {
    "name": "\\sigma_\\varepsilon^2",
    "meaning": "match-level observation noise variance",
    "unit": "(goals)^2"
  }
]
```

## Theoretical algorithm

- 1. Specify state dimension n = number of teams and initial prior p(s_0).
- 2. For each period t, predict: s_{t|t-1} = F s_{t-1|t-1}, P_{t|t-1} = F P_{t-1|t-1} F^T + Q.
- 3. Form observation matrix H_t with rows e_i - e_j (plus covariates folded into intercept).
- 4. Compute innovation v_t = y_t - (H_t s_{t|t-1} + mu + b^T x_t) and its covariance S_t = H_t P_{t|t-1} H_t^T + sigma_eps^2 I.
- 5. Compute Kalman gain K_t = P_{t|t-1} H_t^T S_t^{-1} and update s_{t|t}, P_{t|t}.
- 6. Optionally run RTS smoother backwards for full-sample estimates.
- 7. Estimate hyperparameters (Q, sigma_eps, rho) by maximising the prediction-error log-likelihood sum_t log N(v_t; 0, S_t).

## Numeric examples

```json
[
  {
    "setup": "Two teams, A and B; prior s_0 = (0,0), P_0 = 0.25 I; Q = 0.01 I; sigma_eps^2 = 1.0; observed margin y = +1.0 (A beats B by 1 goal); mu = 0, no covariates.",
    "steps": "Predict: s_{1|0} = (0,0), P_{1|0} = 0.26 I. H = (1,-1). Innovation v = 1.0 - 0 = 1.0. S = H P H^T + 1 = 0.26+0.26+1 = 1.52. Gain K = P H^T / S = (0.26, -0.26)/1.52 ≈ (0.171, -0.171). Update s_{1|1} ≈ (0.171, -0.171).",
    "expected": "Team A's strength rises to ≈ +0.17 and B's falls to ≈ −0.17; posterior difference ≈ 0.34 goals, consistent with a shrunken response to a single observed margin."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Optimal Filtering", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Barry D. Anderson, John B. Moore", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4612-6398-2", "doi": "10.1007/978-1-4612-6398-2", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Dynamic Models of Team Strength", "authors": "Rue, H.; Salvesen, O.", "year": 2000, "doi": "10.1111/1467-9884.00236", "url": "https://doi.org/10.1111/1467-9884.00236", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Forecasting Football Results and the Efficiency of Fixed-Odds Betting", "authors": "Dixon, M.J.; Coles, S.G.", "year": 1997, "doi": "10.1111/1467-9876.00065", "url": "https://doi.org/10.1111/1467-9876.00065", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Statistical Model for Football Match Results", "authors": "Maher, M.J.", "year": 1982, "doi": "10.1111/j.1467-9574.1982.tb00782.x", "url": "https://doi.org/10.1111/j.1467-9574.1982.tb00782.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\begin{aligned} x_t &= F x_{t-1} + w_t, & w_t \\sim \\mathcal{N}(0, Q) \\\\ y_t &= H x_t + v_t, & v_t \\sim \\mathcal{N}(0, R) \\\\ \\hat{x}_{t|t} &= \\hat{x}_{t|t-1} + K_t (y_t - H \\hat{x}_{t|t-1}) \\end{aligned}",
    "formula_name": "State-Space Team Strength (Kalman Filter Model)"
  },
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\begin{aligned} \\mathbf{s}_{t} &= \\mathbf{F}\\,\\mathbf{s}_{t-1} + \\boldsymbol{\\eta}_t, \\qquad \\boldsymbol{\\eta}_t \\sim \\mathcal{N}(\\mathbf{0},\\mathbf{Q}) \\\\ y_{ij,t} &= h\\big(\\mathbf{s}_{t},\\,\\mathbf{x}_{ij,t}\\big) + \\varepsilon_{ij,t}, \\qquad \\varepsilon_{ij,t}\\sim\\mathcal{N}(0,\\sigma_\\varepsilon^2) \\\\ h(\\mathbf{s}_t,\\mathbf{x}) &= \\mu + (s_{i,t}-s_{j,t}) + \\mathbf{b}^\\top \\mathbf{x}_{ij,t} \\end{aligned}",
    "formula_name": "State-Space Team Strength (dynamic latent-strength model for team ratings)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}x_t&=fx_{t-1}+w_t&w_t\\sim\\mathcal{n}(0q)\\\\y_t&=hx_t+v_t&v_t\\sim\\mathcal{n}(0r)\\\\\\hat{x}_{t|t}&=\\hat{x}_{t|t-1}+k_t(y_t-h\\hat{x}_{t|t-1})\\end{aligned}",
      "anthropic/claude-haiku-5.5": "\\begin{aligned}\\mathbf{s}_{t}&=\\mathbf{f}\\\\mathbf{s}_{t-1}+\\boldsymbol{\\eta}_t\\qquad\\boldsymbol{\\eta}_t\\sim\\mathcal{n}(\\mathbf{0}\\mathbf{q})\\\\y_{ijt}&=h\\big(\\mathbf{s}_{t}\\\\mathbf{x}_{ijt}\\big)+\\varepsilon_{ijt}\\qquad\\varepsilon_{ijt}\\sim\\mathcal{n}(0sigma_\\varepsilon^2)\\\\h(\\mathbf{s}_t\\mathbf{x})&=mu+(s_{it}-s_{jt})+\\mathbf{b}^\\top\\mathbf{x}_{ijt}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$f$",
        "$h$",
        "$k_t$",
        "$q$",
        "$r$",
        "$x_t$",
        "$y_t$"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\mathbf{b}",
        "\\mathbf{f}",
        "\\mathbf{q}",
        "\\mathbf{s}_t",
        "\\mathbf{x}_{ijt}",
        "mu",
        "sigma_\\varepsilon^2",
        "y_{ijt}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4612-6398-2",
        "authors",
        "barryd.andersonjohnb.moore",
        "doi",
        "https://doi.org/10.1007/978-1-4612-6398-2",
        "optimalfiltering",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "10.1111/1467-9884.00236",
        "10.1111/j.1467-9574.1982.tb00782.x"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Updated Strength $\\approx 101.96$, Uncertainty drops significantly.",
      "anthropic/claude-haiku-5.5": "Team A's strength rises to ≈ +0.17 and B's falls to ≈ −0.17; posterior difference ≈ 0.34 goals, consistent with a shrunken response to a single observed margin."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


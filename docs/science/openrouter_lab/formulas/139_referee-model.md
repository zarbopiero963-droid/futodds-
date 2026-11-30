# 139 — Referee Influence and Bias Model (RIBM)

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Let }Y_{ijt}\text{ be the event outcome of interest (e.g. foul count for team }i\text{ vs }j\text{ at time }t).\\
\text{Model: }Y_{ijt} \sim \operatorname{Poisson}\big(\lambda_{ijt}\big)\\
\text{with }\log \lambda_{ijt} = \mu + \alpha_i + \beta_j + \gamma_{r(t)} + \delta_{v(t)} + \mathbf{x}_{ijt}^T \boldsymbol{\theta} + s(t)\\
\text{and }\gamma_{r} = b_r + u_r\\
\text{where }b_r = \beta_0 + \beta_{P}\,P_r + \beta_{H}\,H_r + \beta_{S}\,S_r.\\
\text{Hierarchical priors: }u_r \sim N(0,\sigma_u^2),\quad b_r \sim N(\beta_0 + \beta_P P_r + \beta_H H_r + \beta_S S_r,\,\sigma_b^2).
$$

## Derivation

1. Choice of outcome distribution: For counted referee-influenced events (fouls, cards) we adopt a Poisson generalized linear mixed model (GLMM). The log-link ensures positivity and multiplicative effects:
\\
\log \mathbb{E}[Y_{ijt}] = \log \lambda_{ijt}.
\\
2. Decomposition: The linear predictor decomposes into team baseline effects (\alpha_i offense, \beta_j defense), referee-specific effect \gamma_{r(t)} for the referee assigned at match t, venue/time covariates \delta_{v(t)}, match covariates x, and seasonal smoothing s(t).
\\
3. Referee effect structure: We separate observed covariates of referees P_r (professional experience, e.g. years), H_r (historical home/away bias measure), S_r (strictness index from prior seasons) into a deterministic component b_r and an idiosyncratic random effect u_r capturing unobserved heterogeneity: \gamma_r=b_r+u_r.
\\
4. Priors and regularization: Hierarchical normal priors on u_r induce shrinkage toward the regression on observed referee covariates. Variance components (\sigma_u^2, \sigma_b^2) capture between-referee variability and estimation uncertainty.
\\
5. Extensions: For overdispersion relative to Poisson, replace with Negative Binomial: Y_{ijt}\sim NB(\lambda_{ijt},\phi) with Var(Y)=\lambda+\lambda^2/\phi.


## Variables

```json
[
  {
    "name": "Y_{ijt}",
    "meaning": "Observed count of referee-influenced events for team i vs j in match t (e.g., fouls, yellow cards)",
    "unit": "counts"
  },
  {
    "name": "\\lambda_{ijt}",
    "meaning": "Poisson intensity (expected count)",
    "unit": "counts per match"
  },
  {
    "name": "\\mu",
    "meaning": "Global intercept (baseline log-rate)",
    "unit": "dimensionless (log counts)"
  },
  {
    "name": "\\alpha_i",
    "meaning": "Team i offensive baseline effect",
    "unit": "dimensionless (log multiplicative)"
  },
  {
    "name": "\\beta_j",
    "meaning": "Team j defensive baseline effect",
    "unit": "dimensionless"
  },
  {
    "name": "\\gamma_{r(t)}",
    "meaning": "Referee r assigned to match t effect (log-scale)",
    "unit": "dimensionless"
  },
  {
    "name": "\\delta_{v(t)}",
    "meaning": "Venue or environmental covariate effect for match t",
    "unit": "dimensionless"
  },
  {
    "name": "\\mathbf{x}_{ijt}",
    "meaning": "Vector of match-level covariates (e.g., minute, score differential)",
    "unit": "various"
  },
  {
    "name": "\\boldsymbol{\\theta}",
    "meaning": "Regression coefficients for covariates",
    "unit": "per covariate"
  },
  {
    "name": "s(t)",
    "meaning": "Seasonal or time-spline adjustment at time t",
    "unit": "dimensionless"
  },
  {
    "name": "b_r",
    "meaning": "Deterministic referee score from observed features",
    "unit": "dimensionless"
  },
  {
    "name": "u_r",
    "meaning": "Referee random effect residual",
    "unit": "dimensionless"
  },
  {
    "name": "P_r",
    "meaning": "Referee experience (e.g., years)",
    "unit": "years"
  },
  {
    "name": "H_r",
    "meaning": "Historical home-bias metric for referee r",
    "unit": "difference in mean calls (home-away)"
  },
  {
    "name": "S_r",
    "meaning": "Prior season strictness index (calls per match)",
    "unit": "counts per match"
  },
  {
    "name": "\\sigma_u^2,\\sigma_b^2",
    "meaning": "Variance components for random effects",
    "unit": "dimensionless (squared log-rate)"
  }
]
```

## Theoretical algorithm

- 1. Define outcome Y and collect match-level, team-level, and referee-level covariates.
- 2. Specify GLMM: choose Poisson or Negative Binomial likelihood and linear predictor as above.
- 3. Impose identifiability constraints: e.g., sum_{i}\alpha_i = 0 and sum_{j}\beta_j = 0 to avoid confounding with \mu.
- 4. Set priors/hyperpriors for regression coefficients and variance components.
- 5. Fit model via likelihood maximization (penalized GLMM) or full Bayesian inference (MCMC / variational Bayes).
- 6. Diagnose convergence and goodness-of-fit: assess residuals, posterior predictive checks, check overdispersion.
- 7. Extract posterior/posterior-mode estimates of \gamma_r = b_r + u_r; compute credible intervals for referee effects.
- 8. Translate log-scale referee effect to multiplicative factor: multiplicative bias = exp(\gamma_r).
- 9. If needed, simulate counterfactuals (swap referees) to estimate causal impact under exchangeability assumptions.

## Numeric examples

```json
[
  {
    "setup": "Estimate referee effect for referee r with P_r=8 years, H_r=0.2 (historical +0.2 more calls to home teams), S_r=3.5 calls/match. Data: match between team A and B with baseline intercept mu=-1.2, alpha_A=0.1, beta_B=0.05, theta^T x=0.0, delta_venue=0.0, s(t)=0.0. Prior regression coefficients: beta_0=0, beta_P=0.02, beta_H=0.5, beta_S=0.1. Assume u_r posterior mean = 0.08.",
    "steps": "Compute b_r = beta_0 + beta_P*P_r + beta_H*H_r + beta_S*S_r = 0 + 0.02*8 + 0.5*0.2 + 0.1*3.5 = 0.16 + 0.1 + 0.35 = 0.61. Then gamma_r = b_r + u_r = 0.61 + 0.08 = 0.69. Linear predictor log lambda = mu + alpha_A + beta_B + gamma_r = -1.2 + 0.1 + 0.05 + 0.69 = -0.36. Expected count lambda = exp(-0.36) \\approx 0.697.",
    "expected": "Predicted expected fouls = 0.697 for the team in this match under the model. Multiplicative referee bias = exp(0.69) \\approx 1.99 (referee nearly doubles baseline call rate)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Generalized Linear Mixed Models: modern concepts, methods and applications", "authors": "H. Zou, 2013", "year": 2013, "doi": "10.1201/b15396", "url": "https://doi.org/10.1201/b15396", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Random effects and Poisson models for counts with overdispersion", "authors": "A. C. Davison, D. V. Hinkley", "year": 1997, "doi": "10.1007/978-3-642-58536-5", "url": "https://doi.org/10.1007/978-3-642-58536-5", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Hierarchical models for count data", "authors": "A. Gelman, J. Hill", "year": 2007, "doi": "10.1017/CBO9780511790942", "url": "https://doi.org/10.1017/CBO9780511790942", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }Y_{ijt}\\text{ be the event outcome of interest (e.g. foul count for team }i\\text{ vs }j\\text{ at time }t).\\\\\n\\text{Model: }Y_{ijt} \\sim \\operatorname{Poisson}\\big(\\lambda_{ijt}\\big)\\\\\n\\text{with }\\log \\lambda_{ijt} = \\mu + \\alpha_i + \\beta_j + \\gamma_{r(t)} + \\delta_{v(t)} + \\mathbf{x}_{ijt}^T \\boldsymbol{\\theta} + s(t)\\\\\n\\text{and }\\gamma_{r} = b_r + u_r\\\\\n\\text{where }b_r = \\beta_0 + \\beta_{P}\\,P_r + \\beta_{H}\\,H_r + \\beta_{S}\\,S_r.\\\\\n\\text{Hierarchical priors: }u_r \\sim N(0,\\sigma_u^2),\\quad b_r \\sim N(\\beta_0 + \\beta_P P_r + \\beta_H H_r + \\beta_S S_r,\\,\\sigma_b^2).",
    "formula_name": "Referee Influence and Bias Model (RIBM)"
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
      "qwen/qwen3.7-flash": "y_{ijk}\\sim\\text{bernoulli}(\\pi_{ijk})\\quad\\text{logit}(\\pi_{ijk})=\\alpha_k+\\mathbf{x}_{ij}^\\top\\boldsymbol{\\beta}_k+u_{m(i)}+\\epsilon_{ijk}",
      "openai/gpt-5-mini": "\\text{let}y_{ijt}\\text{betheeventoutcomeofinterest(e.g.foulcountforteam}i\\text{vs}j\\text{attime}t).\\\\\\text{model:}y_{ijt}\\sim\\operatorname{poisson}\\big(lambda_{ijt}\\big)\\\\\\text{with}\\loglambda_{ijt}=mu+\\alpha_i+\\beta_j+\\gamma_{r(t)}+\\delta_{v(t)}+\\mathbf{x}_{ijt}^t\\boldsymbol{\\theta}+s(t)\\\\\\text{and}\\gamma_{r}=b_r+u_r\\\\\\text{where}b_r=\\beta_0+\\beta_{p}\\p_r+\\beta_{h}\\h_r+\\beta_{s}\\s_r.\\\\\\text{hierarchicalpriors:}u_r\\simn(0sigma_u^2)\\quadb_r\\simn(\\beta_0+\\beta_pp_r+\\beta_hh_r+\\beta_ss_r\\sigma_b^2)."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "u_{m(i)}",
        "x_{ij}",
        "y_{ijk}",
        "α_k",
        "π_{ijk}"
      ],
      "openai/gpt-5-mini": [
        "\\alpha_i",
        "\\beta_j",
        "\\boldsymbol{\\theta}",
        "\\delta_{v(t)}",
        "\\gamma_{r(t)}",
        "\\mathbf{x}_{ijt}",
        "b_r",
        "h_r",
        "lambda_{ijt}",
        "mu",
        "p_r",
        "s(t)",
        "s_r",
        "sigma_u^2sigma_b^2",
        "u_r",
        "y_{ijt}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "openai/gpt-5-mini": [
        "10.1007/978-3-642-58536-5",
        "10.1017/cbo9780511790942",
        "10.1201/b15396"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


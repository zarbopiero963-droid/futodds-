# 44 — Bayesian Hierarchical Team Model (partial pooling with hyperprior and dynamic form)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{Level 1: } y_{ij}\mid\lambda_{ij}\sim\text{Poisson}(\lambda_{ij}),\quad \log\lambda_{ij}=\beta_0+\alpha_{h(i,j)}-\delta_{a(i,j)}+\gamma\\ \text{Level 2: } \alpha_k=\mu_\alpha+\sigma_\alpha z_k,\quad \delta_k=\mu_\delta+\sigma_\delta w_k,\quad z_k,w_k\sim\mathcal N(0,1)\\ \text{Level 3: } \mu_\alpha,\mu_\delta\sim\mathcal N(0,\,s^2),\quad \sigma_\alpha,\sigma_\delta\sim\text{Half-Normal}(\tau),\quad \gamma\sim\mathcal N(0,\,s^2)\\ \text{Dynamic form: } \alpha_{k,t}=\alpha_{k,t-1}+\epsilon_{k,t},\quad \epsilon_{k,t}\sim\mathcal N(0,\tau_k^2)
$$

## Derivation

1. Log-link Poisson likelihood for goals: p(y\mid\lambda)=\lambda^y e^{-\lambda}/y!.
2. Hierarchical non-centred parameterisation (z_k,w_k) removes funnel geometry, improving posterior sampling.
3. Joint posterior p(\Theta\mid\mathbf y)\propto \prod_{ij}\text{Pois}(y_{ij}\mid\lambda_{ij})\prod_k p(\alpha_k\mid\mu_\alpha,\sigma_\alpha)p(\delta_k\mid\mu_\delta,\sigma_\delta)\,p(\text{hyper}).
4. Partial pooling: posterior mean of a team's strength shrinks toward \mu_\alpha with factor \sigma_\alpha^2/(\sigma_\alpha^2+\text{SE}_k^2), where SE_k^2 is the sampling variance of that team's estimate.
5. Dynamic extension: random-walk prior links consecutive periods, so the Kalman-type filter gives forward-filtered form estimates; predictive intensity log\lambda_{ij,T+1}=\beta_0+\alpha_{h,T}-\delta_{a,T}+\gamma.

## Variables

```json
[
  {
    "name": "y_ij",
    "meaning": "Goals scored by home team in match ij",
    "unit": "goals (count)"
  },
  {
    "name": "lambda_ij",
    "meaning": "Expected goal intensity for home team",
    "unit": "goals per match"
  },
  {
    "name": "alpha_k",
    "meaning": "Attacking strength of team k",
    "unit": "log-scale"
  },
  {
    "name": "delta_k",
    "meaning": "Defensive weakness of team k",
    "unit": "log-scale"
  },
  {
    "name": "gamma",
    "meaning": "Home advantage on log-scale",
    "unit": "log-scale"
  },
  {
    "name": "sigma_alpha, sigma_delta",
    "meaning": "Between-team standard deviations",
    "unit": "log-scale"
  },
  {
    "name": "tau_k",
    "meaning": "Innovation standard deviation of dynamic form",
    "unit": "log-scale per period"
  }
]
```

## Theoretical algorithm

- 1. Specify the hierarchical priors and the non-centred parameterisation.
- 2. Obtain the joint posterior p(Theta | y) by Bayes' rule over all match goal counts.
- 3. Approximate the posterior via Markov chain Monte Carlo (e.g., Hamiltonian Monte Carlo) or variational Bayes.
- 4. Check convergence with R-hat near 1 and adequate effective sample size.
- 5. Propagate posterior draws of alpha_h, delta_a, gamma through the log-link to obtain match-level score distributions and outcome probabilities.

## Numeric examples

```json
[
  {
    "setup": "lambda_home = exp(0.10 + 0.25 - (-0.15) + 0.25) with beta_0=0.10, alpha_h=0.25, delta_a=-0.15, gamma=0.25.",
    "steps": "Exponent = 0.10 + 0.25 + 0.15 + 0.25 = 0.75; lambda_home = exp(0.75) ≈ 2.12 goals; away analogous with reversed sign gives lambda_away ≈ 1.20.",
    "expected": "Predicted home win probability roughly 0.55 under independent Poisson approximation, with draw ~0.24 and away win ~0.21 (computed from the bivariate Poisson sum)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Soccer: A Review", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karol, J., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10651-020-00459-8", "doi": "10.1007/s10651-020-00459-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Hierarchical Modeling of Soccer Matches", "doi": "", "status": "pending_verification"}
- {"title": "Gustafsson, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00031305.2019.1630035", "doi": "10.1080/00031305.2019.1630035", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "authors": "Dixon, Coles", "year": 1997, "doi": "10.1111/1467-9876.00065", "url": "https://doi.org/10.1111/1467-9876.00065", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bayesian Data Analysis, 3rd ed.", "authors": "Gelman, Carlin, Stern, Dunson, Vehtari, Rubin", "year": 2013, "doi": "10.1201/b16018", "url": "https://doi.org/10.1201/b16018", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Stan: A Probabilistic Programming Language", "authors": "Carpenter, Gelman, Hoffman, Lee, Goodrich, Betancourt, Brubaker, Guo, Li, Riddell", "year": 2017, "doi": "10.18637/jss.v076.i01", "url": "https://doi.org/10.18637/jss.v076.i01", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bayesian Hierarchical Modelling of Football Results (Baio & Blangiardo)", "authors": "Baio, Blangiardo", "year": 2010, "doi": "10.1111/j.1467-9876.2009.00699.x", "url": "https://doi.org/10.1111/j.1467-9876.2009.00699.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Level 1: } y_{ij}\\mid\\lambda_{ij}\\sim\\text{Poisson}(\\lambda_{ij}),\\quad \\log\\lambda_{ij}=\\beta_0+\\alpha_{h(i,j)}-\\delta_{a(i,j)}+\\gamma\\\\ \\text{Level 2: } \\alpha_k=\\mu_\\alpha+\\sigma_\\alpha z_k,\\quad \\delta_k=\\mu_\\delta+\\sigma_\\delta w_k,\\quad z_k,w_k\\sim\\mathcal N(0,1)\\\\ \\text{Level 3: } \\mu_\\alpha,\\mu_\\delta\\sim\\mathcal N(0,\\,s^2),\\quad \\sigma_\\alpha,\\sigma_\\delta\\sim\\text{Half-Normal}(\\tau),\\quad \\gamma\\sim\\mathcal N(0,\\,s^2)\\\\ \\text{Dynamic form: } \\alpha_{k,t}=\\alpha_{k,t-1}+\\epsilon_{k,t},\\quad \\epsilon_{k,t}\\sim\\mathcal N(0,\\tau_k^2)",
    "formula_name": "Bayesian Hierarchical Team Model (partial pooling with hyperprior and dynamic form)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}lambda_{ijt}&=\\exp(\\alpha_i+\\beta_j+\\gamma_t)\\\\\\alpha_i&\\sim\\mathcal{n}(mu_\\alphasigma^2_\\alpha)\\\\\\beta_j&\\sim\\mathcal{n}(mu_\\betasigma^2_\\beta)\\\\\\gamma_t&\\sim\\mathcal{n}(0sigma^2_\\gamma)\\\\y_{match}&\\sim\\text{poisson}(lambda_{ijt})\\quad\\text{or}\\quad\\text{negativebinomial}(lambda_{ijt}\\kappa)\\end{aligned}",
      "anthropic/claude-haiku-5.5": "\\text{level1:}y_{ij}\\midlambda_{ij}\\sim\\text{poisson}(lambda_{ij})\\quad\\loglambda_{ij}=\\beta_0+\\alpha_{h(ij)}-\\delta_{a(ij)}+\\gamma\\\\\\text{level2:}\\alpha_k=mu_\\alpha+sigma_\\alphaz_k\\quad\\delta_k=mu_\\delta+sigma_\\deltaw_k\\quadz_kw_k\\sim\\mathcaln(01)\\\\\\text{level3:}mu_\\alphamu_\\delta\\sim\\mathcaln(0\\s^2)\\quadsigma_\\alphasigma_\\delta\\sim\\text{half-normal}(\\tau)\\quad\\gamma\\sim\\mathcaln(0\\s^2)\\\\\\text{dynamicform:}\\alpha_{kt}=\\alpha_{kt-1}+\\epsilon_{kt}\\quad\\epsilon_{kt}\\sim\\mathcaln(0\\tau_k^2)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\alpha_i$",
        "$\\beta_j$",
        "$\\gamma_t$",
        "$lambda_{ijt}$",
        "$y_{match}$"
      ],
      "anthropic/claude-haiku-5.5": [
        "alpha_k",
        "delta_k",
        "gamma",
        "lambda_ij",
        "sigma_alphasigma_delta",
        "tau_k",
        "y_ij"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10651-020-00459-8",
        "10.1080/00031305.2019.1630035",
        "authors",
        "bayesianhierarchicalmodelingofsoccermatches",
        "doi",
        "gustafssonm.",
        "https://link.springer.com/article/10.1007/s10651-020-00459-8",
        "https://www.tandfonline.com/doi/full/10.1080/00031305.2019.1630035",
        "karolj.etal.",
        "statisticalmodelsforsoccer:areview",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "10.1111/j.1467-9876.2009.00699.x",
        "10.1201/b16018",
        "10.18637/jss.v076.i01"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Expected goals for Team A is ~2.72. If Team B's offense is modeled separately, adjust accordingly.",
      "anthropic/claude-haiku-5.5": "Predicted home win probability roughly 0.55 under independent Poisson approximation, with draw ~0.24 and away win ~0.21 (computed from the bivariate Poisson sum)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


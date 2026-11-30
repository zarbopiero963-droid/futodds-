# 278 — Team Strength Uncertainty — Bayesian hierarchical Elo-like Poisson model with latent strengths

- Family: `MATH_CALCULATION`
- Category: Incertezza matematica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Model for match between team }i\text{ and }j:\\
G_{i}\mid\mu_i,\,\gamma_{ij}\sim\mathrm{Poisson}\big(\lambda_{i\to j}\big),\quad
G_{j}\mid\mu_j,\,\gamma_{ji}\sim\mathrm{Poisson}\big(\lambda_{j\to i}\big),\\
\text{log rates: }\; \log\lambda_{i\to j} = \log t + \mu_i - \mu_j + H\cdot I_{\{\text{home}=i\}} + \epsilon_{ij},\\
\text{Latent strengths prior: }\; \mu_k\sim\mathcal{N}(m_0,\sigma_\mu^2),\quad k\in\{1,\dots,K\},\\
\epsilon_{ij}\sim\mathcal{N}(0,\sigma_\epsilon^2) \;\text{(match-specific randomness)},\\
\text{Hierarchical priors: }\; m_0\sim\mathcal{N}(0,\tau^2),\quad \sigma_\mu\sim\mathrm{Half\!\text{-}Cauchy}(0,s),\\
\text{Posterior uncertainty: }\; p(\{\mu_k\}\mid \text{data})\propto \prod_{matches} \mathrm{Poisson}(G\mid\lambda) \cdot \prod_k \mathcal{N}(\mu_k\mid m_0,\sigma_\mu^2).
$$

## Derivation

1. Goal: represent team-specific latent offensive/defensive strengths and quantify uncertainty. Use Poisson scoring model with log-linear latent strengths.\\
2. Define for match m between teams i and j with exposure t_m (typically t_m=1):
\\
\quad \log\lambda_{i\to j}^{(m)} = \log t_m + o_i - d_j + H\cdot h_{m} + \epsilon_m,\\
\quad \log\lambda_{j\to i}^{(m)} = \log t_m + o_j - d_i + H\cdot (1-h_{m}) + \epsilon'_m,
\\
where o_i is offensive strength and d_j defensive strength. For identifiability set constraints (e.g., sum(o)=0, sum(d)=0 or o=-d reducing to single strength \mu).\\
3. Collapsing offensive and defensive into single strength \mu_k (difference captures net effect): \mu_k = o_k - d_k. Then log-rate simplifies to \log\lambda_{i\to j}^{(m)} = \log t_m + \mu_i - \mu_j + H h_m + \epsilon_m.\\
4. Write joint likelihood: product over matches of Poisson probabilities for observed goals G_{i}^{(m)},G_{j}^{(m)} given rates. Multiply by Gaussian priors on \mu_k to obtain posterior.\\
5. Posterior is not conjugate due to log link; inference via Laplace approximation, variational Bayes, or MCMC provides posterior distributions for all \mu_k and hyperparameters. Posterior covariance quantifies team strength uncertainty.\\
6. For predictive match outcome probabilities, integrate over posterior for \mu_i,\mu_j: p(G_{i}^{new},G_{j}^{new}\mid data)=\iint p(G_{i}^{new},G_{j}^{new}\mid\mu_i,\mu_j) p(\mu_i,\mu_j\mid data)d\mu_id\mu_j.

## Variables

```json
[
  {
    "name": "G_i",
    "meaning": "goals scored by team i in a match",
    "unit": "goals (counts)"
  },
  {
    "name": "G_j",
    "meaning": "goals scored by team j",
    "unit": "goals (counts)"
  },
  {
    "name": "\\lambda_{i\\to j}",
    "meaning": "expected goals for i against j in a match",
    "unit": "goals per match"
  },
  {
    "name": "\\mu_k",
    "meaning": "latent strength of team k (log-scale net strength)",
    "unit": "dimensionless (log-goals)"
  },
  {
    "name": "H",
    "meaning": "home advantage additive on log-rate",
    "unit": "dimensionless (log multiplier)"
  },
  {
    "name": "h_m",
    "meaning": "indicator 1 if team i is home in match m else 0",
    "unit": "dimensionless"
  },
  {
    "name": "\\epsilon_m",
    "meaning": "match-specific noise in log-rate",
    "unit": "dimensionless"
  },
  {
    "name": "t_m",
    "meaning": "exposure (match length scaling)",
    "unit": "match-equivalent (usually 1)"
  }
]
```

## Theoretical algorithm

- 1. Collect match-level data: goals for both teams, home indicator, match exposures.
- 2. Specify model: log-linear Poisson with latent strengths and priors as above; impose identifiability (e.g., \sum_k \mu_k = 0).
- 3. Choose hyperpriors for m_0, \sigma_\mu, \sigma_\epsilon and H based on domain knowledge or weakly informative choices.
- 4. Compute joint posterior p(\{\mu_k\},H,\sigma_\mu,\sigma_\epsilon\mid data) using Laplace approximation (MAP + Hessian) or full MCMC to obtain posterior samples/covariance.
- 5. Summarize posterior: posterior means, credible intervals, and posterior covariance matrix for strengths to quantify uncertainty.
- 6. Predictive inference: for a future match between teams i and j, integrate predictive Poisson rates over posterior samples of \mu_i,\mu_j (Monte Carlo integration using posterior draws).
- 7. Decision metrics: compute win/draw/loss probabilities by simulating paired Poissons for each posterior draw and aggregating across draws to respect parameter uncertainty.

## Numeric examples

```json
[
  {
    "setup": "Small league with K=4 teams. Observed matches produce data summarized; for illustration assume posterior approximation yields for teams A,B: posterior means \\mu_A=0.2, \\mu_B=-0.1 with posterior variances Var(\\mu_A)=0.04, Var(\\mu_B)=0.03, covariance Cov(\\mu_A,\\mu_B)=0.0. Home advantage H=0.15. Predict match A(home) vs B.",
    "steps": "1) Compute log-rate expectation: E[log\\lambda_{A\\to B}] = log t (0) + 0.2 - (-0.1) + 0.15 = 0.45. So E[\\lambda_{A\\to B}] ≈ exp(0.45)=1.571. 2) For B vs A: log-rate = -0.1 - 0.2 + 0 + 0 = -0.3 => E[\\lambda_{B\\to A}] ≈ exp(-0.3)=0.741. 3) To reflect uncertainty, approximate variance on log-rate = Var(\\mu_A)+Var(\\mu_B) = 0.04+0.03=0.07. So log-rate sd ≈ sqrt(0.07)=0.264. 4) Using log-normal correction, marginal mean of \\lambda accounting for parameter uncertainty ≈ exp(mean_log + 0.5*var_log) = exp(0.45 + 0.035)=exp(0.485)=1.624. Similarly for B: exp(-0.3 + 0.035)=exp(-0.265)=0.767. 5) Simulated paired Poisson using these marginal means yields probabilities: P(A scores 0) = e^{-1.624}=0.197, P(B scores 0)=e^{-0.767}=0.464. Joint distribution gives rough win probability via summing P(G_A>G_B)≈ use numeric convolution (not computed here) but expected goals ratio indicates A favored.",
    "expected": "Marginal expected goals: A ≈1.62, B ≈0.77. Uncertainty on strengths increases expected rates slightly via log-normal correction; predictive match win probability for A > 0.6 in rough estimate given mean ratio ~2.1."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Soccer Match Results", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s001800300153", "doi": "10.1007/s001800300153", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Hierarchical Bayesian Models for Football", "doi": "", "status": "pending_verification"}
- {"title": "Baio, G., & Blangiardo, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/sim.3836", "doi": "10.1002/sim.3836", "status": "pending_verification"}
- {"title": "A statistical model for association football scores", "authors": "Dixon, M.J.; Coles, S.G.", "year": 1997, "doi": "10.1016/S0167-7152(97)00006-2", "url": "https://doi.org/10.1016/S0167-7152(97)00006-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling football scores and forecasting: Bayesian hierarchical models and dynamic updating", "authors": "Stern, R.; Faraway, J.J.", "year": 2012, "doi": "10.1007/s11222-012-9325-3", "url": "https://doi.org/10.1007/s11222-012-9325-3", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bradley–Terry models in sports and paired comparisons", "authors": "Ford, J.", "year": 1957, "doi": "", "url": "classical paired-comparison theory; see academic surveys for modern Bayesian extensions", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Model for match between team }i\\text{ and }j:\\\\\nG_{i}\\mid\\mu_i,\\,\\gamma_{ij}\\sim\\mathrm{Poisson}\\big(\\lambda_{i\\to j}\\big),\\quad\nG_{j}\\mid\\mu_j,\\,\\gamma_{ji}\\sim\\mathrm{Poisson}\\big(\\lambda_{j\\to i}\\big),\\\\\n\\text{log rates: }\\; \\log\\lambda_{i\\to j} = \\log t + \\mu_i - \\mu_j + H\\cdot I_{\\{\\text{home}=i\\}} + \\epsilon_{ij},\\\\\n\\text{Latent strengths prior: }\\; \\mu_k\\sim\\mathcal{N}(m_0,\\sigma_\\mu^2),\\quad k\\in\\{1,\\dots,K\\},\\\\\n\\epsilon_{ij}\\sim\\mathcal{N}(0,\\sigma_\\epsilon^2) \\;\\text{(match-specific randomness)},\\\\\n\\text{Hierarchical priors: }\\; m_0\\sim\\mathcal{N}(0,\\tau^2),\\quad \\sigma_\\mu\\sim\\mathrm{Half\\!\\text{-}Cauchy}(0,s),\\\\\n\\text{Posterior uncertainty: }\\; p(\\{\\mu_k\\}\\mid \\text{data})\\propto \\prod_{matches} \\mathrm{Poisson}(G\\mid\\lambda) \\cdot \\prod_k \\mathcal{N}(\\mu_k\\mid m_0,\\sigma_\\mu^2).",
    "formula_name": "Team Strength Uncertainty — Bayesian hierarchical Elo-like Poisson model with latent strengths"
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
      "qwen/qwen3.7-flash": "\\text{var}(\\theta_i\\mid\\mathbf{y})\\approx[\\mathbf{j}(\\hat{\\boldsymbol{\\theta}})+\\mathbf{sigma}_0^{-1}]_{ii}^{-1}",
      "openai/gpt-5-mini": "\\text{modelformatchbetweenteam}i\\text{and}j:\\\\g_{i}\\midmu_i\\\\gamma_{ij}\\sim\\mathrm{poisson}\\big(lambda_{i\\toj}\\big)\\quadg_{j}\\midmu_j\\\\gamma_{ji}\\sim\\mathrm{poisson}\\big(lambda_{j\\toi}\\big)\\\\\\text{logrates:}\\\\loglambda_{i\\toj}=\\logt+mu_i-mu_j+h\\cdoti_{\\{\\text{home}=i\\}}+\\epsilon_{ij}\\\\\\text{latentstrengthsprior:}\\mu_k\\sim\\mathcal{n}(m_0sigma_mu^2)\\quadk\\in\\{1\\dotsk\\}\\\\\\epsilon_{ij}\\sim\\mathcal{n}(0sigma_\\epsilon^2)\\\\text{(match-specificrandomness)}\\\\\\text{hierarchicalpriors:}\\m_0\\sim\\mathcal{n}(0\\tau^2)\\quadsigma_mu\\sim\\mathrm{half\\!\\text{-}cauchy}(0s)\\\\\\text{posterioruncertainty:}\\p(\\{mu_k\\}\\mid\\text{data})\\propto\\prod_{matches}\\mathrm{poisson}(g\\midlambda)\\cdot\\prod_k\\mathcal{n}(mu_k\\midm_0sigma_mu^2)."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "sigma0",
        "ym",
        "δk",
        "θi"
      ],
      "openai/gpt-5-mini": [
        "\\epsilon_m",
        "g_i",
        "g_j",
        "h",
        "h_m",
        "lambda_{i\\toj}",
        "mu_k",
        "t_m"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/sim.3836",
        "10.1007/s001800300153",
        "authors",
        "baiog.&blangiardom.",
        "doi",
        "hierarchicalbayesianmodelsforfootball",
        "https://doi.org/10.1002/sim.3836",
        "https://doi.org/10.1007/s001800300153",
        "karlisd.&ntzoufrasi.",
        "statisticalmodelsforsoccermatchresults",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/s11222-012-9325-3",
        "10.1016/s0167-7152(97)00006-2",
        "bradley-terrymodelsinsportsandpairedcomparisons"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Posterior variances ∈ [0.24, 0.29]; strongest team shows lowest uncertainty due to higher scoring volume",
      "openai/gpt-5-mini": "Marginal expected goals: A ≈1.62, B ≈0.77. Uncertainty on strengths increases expected rates slightly via log-normal correction; predictive match win probability for A > 0.6 in rough estimate given mean ratio ~2.1."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 43 — Bayesian Team Strength (conjugate-normal rating with Gaussian likelihood on match margins)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{Model: } y_{ij} = \alpha_{h(i,j)} - \alpha_{a(i,j)} + \eta + \varepsilon_{ij},\quad \varepsilon_{ij}\sim\mathcal{N}(0,\sigma^2)\qquad \alpha_k\mid\mu_0,\tau_0^2 \sim \mathcal{N}(\mu_0,\tau_0^2)\\ \text{Posterior: } \boldsymbol{\alpha}\mid\mathbf{y}\sim\mathcal{N}\big(\mathbf{m}_n,\mathbf{V}_n\big),\quad \mathbf{V}_n^{-1}=\mathbf{V}_0^{-1}+\sigma^{-2}\mathbf{X}^\top\mathbf{X}\\ \mathbf{m}_n=\mathbf{V}_n\big(\mathbf{V}_0^{-1}\boldsymbol{\mu}_0+\sigma^{-2}\mathbf{X}^\top\mathbf{y}\big)
$$

## Derivation

1. Stack match outcomes into design matrix \mathbf{X}\in\{-1,0,1\}^{N\times K} (+1 home team, -1 away team, 0 otherwise).
2. Likelihood: \mathbf{y}\mid\boldsymbol{\alpha},\eta,\sigma^2\sim\mathcal{N}(\mathbf{X}\boldsymbol{\alpha}+\eta\mathbf{1},\sigma^2\mathbf{I}).
3. Prior \boldsymbol{\alpha}\sim\mathcal{N}(\boldsymbol{\mu}_0,\mathbf{V}_0). Multiply densities; complete the square in \boldsymbol{\alpha}:
   -\tfrac12[(\boldsymbol\alpha-\mathbf m_n)^\top\mathbf V_n^{-1}(\boldsymbol\alpha-\mathbf m_n)] + \text{const}.
4. Hence the conjugate update in the equations above (for fixed \sigma^2,\eta). Marginal likelihood p(\mathbf y)=\mathcal N(\mathbf y;\mathbf X\boldsymbol\mu_0+\eta\mathbf 1,\sigma^2\mathbf I+\mathbf X\mathbf V_0\mathbf X^\top) is used for hyperparameter selection.
5. Posterior predictive for a future match (h,a): \hat y\sim\mathcal N(m_h-m_a+\eta,\;v_h+v_a-2c_{ha}+\sigma^2).

## Variables

```json
[
  {
    "name": "y_ij",
    "meaning": "Observed goal margin (home minus away) in match ij",
    "unit": "goals"
  },
  {
    "name": "alpha_k",
    "meaning": "Latent attacking/overall strength of team k on the margin scale",
    "unit": "goals"
  },
  {
    "name": "eta",
    "meaning": "Home-advantage offset",
    "unit": "goals"
  },
  {
    "name": "sigma^2",
    "meaning": "Residual variance of match margin",
    "unit": "goals^2"
  },
  {
    "name": "mu_0, tau_0^2",
    "meaning": "Prior mean and variance of team strength",
    "unit": "goals, goals^2"
  },
  {
    "name": "X",
    "meaning": "Design matrix encoding fixtures",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Encode fixtures into X and the margin vector y over a fixed window.
- 2. Fix or estimate sigma^2 and eta by maximising the marginal likelihood p(y).
- 3. Compute posterior mean m_n and covariance V_n via the closed-form update.
- 4. For a target match, form the predictive normal distribution from m_n and V_n.
- 5. Convert predictive margin distribution to outcome probabilities via the normal CDF at 0 and +/- draw band.

## Numeric examples

```json
[
  {
    "setup": "Prior tau_0=0.5, sigma=1.4, eta=0.3; team A has 10 matches with mean margin +0.9 goals (ignoring opponent adjustment for illustration).",
    "steps": "Approximate precision per team: n/sigma^2 = 10/1.96 = 5.10. Prior precision 1/tau_0^2 = 4.00. Posterior variance ~ 1/(5.10+4.00)=0.110. Posterior mean ~ (5.10*0.9)/(9.10)=0.504.",
    "expected": "Posterior strength ~ +0.50 goals, sd ~ 0.33; predicted margin vs. an average team ~ +0.80 with predictive sd ~ sqrt(0.110+1.96)=1.44."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Soccer Matches: A Review", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10463-008-0199-9", "doi": "10.1007/s10463-008-0199-9", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Hierarchical Modeling of Soccer Results", "doi": "", "status": "pending_verification"}
- {"title": "McDonald, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/10691898.2014.11889668", "doi": "10.1080/10691898.2014.11889668", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis, 3rd ed.", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, Carlin, Stern, Dunson, Vehtari, Rubin", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b16018", "doi": "10.1201/b16018", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market (Dixon-Coles)", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, Coles", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Model: } y_{ij} = \\alpha_{h(i,j)} - \\alpha_{a(i,j)} + \\eta + \\varepsilon_{ij},\\quad \\varepsilon_{ij}\\sim\\mathcal{N}(0,\\sigma^2)\\qquad \\alpha_k\\mid\\mu_0,\\tau_0^2 \\sim \\mathcal{N}(\\mu_0,\\tau_0^2)\\\\ \\text{Posterior: } \\boldsymbol{\\alpha}\\mid\\mathbf{y}\\sim\\mathcal{N}\\big(\\mathbf{m}_n,\\mathbf{V}_n\\big),\\quad \\mathbf{V}_n^{-1}=\\mathbf{V}_0^{-1}+\\sigma^{-2}\\mathbf{X}^\\top\\mathbf{X}\\\\ \\mathbf{m}_n=\\mathbf{V}_n\\big(\\mathbf{V}_0^{-1}\\boldsymbol{\\mu}_0+\\sigma^{-2}\\mathbf{X}^\\top\\mathbf{y}\\big)",
    "formula_name": "Bayesian Team Strength (conjugate-normal rating with Gaussian likelihood on match margins)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\textbf{likelihood:}\\quady_{ij}|\\theta_i\\theta_jh\\sim\\text{poisson}(lambda_{ij})\\\\&\\quadlambda_{ij}=\\exp(\\theta_i^{att}+\\theta_j^{def}+h\\cdoti_{home})\\\\&\\textbf{priors:}\\quad\\theta_k\\sim\\mathcal{n}(0\\tau^2)\\\\&\\textbf{posterior:}\\quadp(\\boldsymbol{\\theta}|\\mathcal{d})\\proptop(\\mathcal{d}|\\boldsymbol{\\theta})p(\\boldsymbol{\\theta})\\end{aligned}",
      "anthropic/claude-haiku-5.5": "\\text{model:}y_{ij}=\\alpha_{h(ij)}-\\alpha_{a(ij)}+\\eta+\\varepsilon_{ij}\\quad\\varepsilon_{ij}\\sim\\mathcal{n}(0sigma^2)\\qquad\\alpha_k\\midmu_0\\tau_0^2\\sim\\mathcal{n}(mu_0\\tau_0^2)\\\\\\text{posterior:}\\boldsymbol{\\alpha}\\mid\\mathbf{y}\\sim\\mathcal{n}\\big(\\mathbf{m}_n\\mathbf{v}_n\\big)\\quad\\mathbf{v}_n^{-1}=\\mathbf{v}_0^{-1}+sigma^{-2}\\mathbf{x}^\\top\\mathbf{x}\\\\\\mathbf{m}_n=\\mathbf{v}_n\\big(\\mathbf{v}_0^{-1}\\boldsymbol{mu}_0+sigma^{-2}\\mathbf{x}^\\top\\mathbf{y}\\big)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\tau^2$",
        "$\\theta_i^{att}$",
        "$\\theta_j^{def}$",
        "$h$",
        "$y_{ij}$"
      ],
      "anthropic/claude-haiku-5.5": [
        "alpha_k",
        "eta",
        "mu_0tau_0^2",
        "sigma^2",
        "x",
        "y_ij"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10463-008-0199-9",
        "10.1080/10691898.2014.11889668",
        "authors",
        "bayesianhierarchicalmodelingofsoccerresults",
        "doi",
        "https://doi.org/10.1007/s10463-008-0199-9",
        "https://doi.org/10.1080/10691898.2014.11889668",
        "karlisd.&ntzoufrasi.",
        "mcdonaldj.",
        "statisticalmodelsforsoccermatches:areview",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "10.1201/b16018",
        "authors",
        "bayesiandataanalysis3rded.",
        "dixoncoles",
        "doi",
        "gelmancarlinsterndunsonvehtarirubin",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://doi.org/10.1201/b16018",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket(dixon-coles)",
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
      "qwen/qwen3.7-flash": "Point estimate for A's attack increases, but less than a maximum likelihood estimate would, due to shrinkage.",
      "anthropic/claude-haiku-5.5": "Posterior strength ~ +0.50 goals, sd ~ 0.33; predicted margin vs. an average team ~ +0.80 with predictive sd ~ sqrt(0.110+1.96)=1.44."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


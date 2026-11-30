# AN02 — League Parameter Hierarchical Model

- Family: `PROBABILISTIC_ENGINE`
- Category: 12 advanced analytical systems
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`, `deepseek/deepseek-r1-0528`

## Equation

$$
\begin{aligned} &\mu \sim \mathcal{N}(0, \sigma_\mu^2), \quad \gamma \sim \mathcal{N}(0, \sigma_\gamma^2) \\ &\sigma_\alpha \sim \text{HalfNormal}(\tau_\alpha), \quad \sigma_\beta \sim \text{HalfNormal}(\tau_\beta) \\ &\text{Team model identical to AN01} \end{aligned}
$$

## Derivation

League parameters govern the population distribution of team strengths. Baseline \mu sets average scoring, \gamma captures systemic home advantage, while \sigma_\alpha and \sigma_\beta quantify competitive balance. Hyperpriors enforce regularization, with Half-Normals constraining variance parameters to positive values. Estimation integrates over team-level uncertainties via marginal likelihood, using league-wide match data to infer shared characteristics.

## Variables

```json
[
  {
    "name": "\\mu",
    "meaning": "Baseline log-goal rate for league",
    "unit": "dimensionless"
  },
  {
    "name": "\\gamma",
    "meaning": "Home advantage effect size",
    "unit": "dimensionless"
  },
  {
    "name": "\\sigma_\\alpha",
    "meaning": "Std. dev. of attack strengths",
    "unit": "dimensionless"
  },
  {
    "name": "\\sigma_\\beta",
    "meaning": "Std. dev. of defense weaknesses",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Aggregate match data across all teams in league
- 2. Specify hyperpriors (\tau_\alpha, \tau_\beta) and fixed priors (\sigma_\mu, \sigma_\gamma)
- 3. Integrate likelihood over team-specific parameters
- 4. Compute posterior of league parameters via MCMC or Laplace approximation
- 5. Report posterior distributions for \mu, \gamma, \sigma_\alpha, \sigma_\beta

## Numeric examples

```json
[
  {
    "setup": "Mini-league: 10 teams, 45 matches. Goals data: avg=2.5/home, 1.2/away",
    "steps": "Estimate with priors: \\sigma_\\mu=10, \\sigma_\\gamma=0.5, \\tau_\\alpha=\\tau_\\beta=0.5",
    "expected": "Posterior: \\mu \\approx \\ln(1.85) \\approx 0.61, \\gamma \\approx 0.42, \\sigma_\\alpha \\approx 0.28, \\sigma_\\beta \\approx 0.31"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Matches and In-play Data", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karol J. Langford", "doi": "", "status": "pending_verification"}
- {"title": "Tony O'Hagan", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11009-018-9638-8", "doi": "10.1007/s11009-018-9638-8", "status": "pending_verification"}
- {"title": "A Markov Model to Predict Individual Men's Tennis Matches", "doi": "", "status": "pending_verification"}
- {"title": "Michael R. Hill", "doi": "", "status": "pending_verification"}
- {"title": "David J. Hand", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664769624890", "doi": "10.1080/02664769624890", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis (3rd ed.)", "doi": "", "status": "pending_verification"}
- {"title": "A. Gelman, J. Carlin, H. Stern, D. Dunson, A. Vehtari, D. Rubin", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b16018", "doi": "10.1201/b16018", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Stein's paradox and shrinkage estimation", "doi": "", "status": "pending_verification"}
- {"title": "B. Efron, C. Morris", "doi": "", "status": "pending_verification"}
- {"title": "10.1038/scientificamerican0577-119", "doi": "10.1038/scientificamerican0577-119", "status": "pending_verification"}
- {"title": "Modelling association football scores and inefficiencies in the football betting market", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\lambda_{i,j}^{home} = \\exp\\left( \\mu + \\alpha_i + \\beta_j + \\gamma_{L(i)} \\right) \\\\ \\lambda_{j,i}^{away} = \\exp\\left( \\mu + \\alpha_j + \\beta_i - \\gamma_{L(j)} \\right) \\\\ p_{win} = \\sum_{k=0}^{\\infty} \\sum_{l=0}^{k} \\frac{e^{-\\lambda_{i,j}^{home}} (\\lambda_{i,j}^{home})^k}{k!} \\frac{e^{-\\lambda_{j,i}^{away}} (\\lambda_{j,i}^{away})^l}{l!}",
    "formula_name": "League DNA Engine (Hierarchical Bayesian Poisson Regression)"
  },
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Unresolved: no documentary original formula has been supplied for the Futodds League DNA Engine. Generic analogue for orientation only (hierarchical pooling of team profiles): } \\mathbf{z}_{t,j}=\\boldsymbol{\\mu}_{L(j)}+\\boldsymbol{\\delta}_{j}+\\boldsymbol{\\epsilon}_{t,j},\\quad \\boldsymbol{\\mu}_{L}\\sim\\mathcal{N}(\\boldsymbol{\\mu}_0,\\boldsymbol{\\Sigma}_{\\mu}),\\quad \\boldsymbol{\\delta}_j\\sim\\mathcal{N}(\\mathbf{0},\\boldsymbol{\\Sigma}_{\\delta})",
    "formula_name": "League DNA Engine (league-level aggregate profile model)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\begin{aligned} &\\mu \\sim \\mathcal{N}(0, \\sigma_\\mu^2), \\quad \\gamma \\sim \\mathcal{N}(0, \\sigma_\\gamma^2) \\\\ &\\sigma_\\alpha \\sim \\text{HalfNormal}(\\tau_\\alpha), \\quad \\sigma_\\beta \\sim \\text{HalfNormal}(\\tau_\\beta) \\\\ &\\text{Team model identical to AN01} \\end{aligned}",
    "formula_name": "League Parameter Hierarchical Model"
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
      "qwen/qwen3.7-flash": "lambda_{ij}^{home}=\\exp(mu+\\alpha_i+\\beta_j+\\gamma_{l(i)})\\\\lambda_{ji}^{away}=\\exp(mu+\\alpha_j+\\beta_i-\\gamma_{l(j)})\\\\p_{win}=sum_{k=0}^{\\infty}sum_{l=0}^{k}frac{e^{-lambda_{ij}^{home}}(lambda_{ij}^{home})^k}{k!}frac{e^{-lambda_{ji}^{away}}(lambda_{ji}^{away})^l}{l!}",
      "anthropic/claude-haiku-5.5": "\\text{unresolved:nodocumentaryoriginalformulahasbeensuppliedforthefutoddsleaguednaengine.genericanaloguefororientationonly(hierarchicalpoolingofteamprofiles):}\\mathbf{z}_{tj}=\\boldsymbol{mu}_{l(j)}+\\boldsymbol{\\delta}_{j}+\\boldsymbol{\\epsilon}_{tj}\\quad\\boldsymbol{mu}_{l}\\sim\\mathcal{n}(\\boldsymbol{mu}_0\\boldsymbol{sigma}_{mu})\\quad\\boldsymbol{\\delta}_j\\sim\\mathcal{n}(\\mathbf{0}\\boldsymbol{sigma}_{\\delta})",
      "deepseek/deepseek-r1-0528": "\\begin{aligned}&mu\\sim\\mathcal{n}(0sigma_mu^2)\\quad\\gamma\\sim\\mathcal{n}(0sigma_\\gamma^2)\\\\&sigma_\\alpha\\sim\\text{halfnormal}(\\tau_\\alpha)\\quadsigma_\\beta\\sim\\text{halfnormal}(\\tau_\\beta)\\\\&\\text{teammodelidenticaltoan01}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\alpha_i$",
        "$\\beta_j$",
        "$\\gamma_{l}$",
        "$lambda_{ij}^{home}$",
        "$lambda_{ji}^{away}$",
        "$mu$"
      ],
      "anthropic/claude-haiku-5.5": [
        "mu_l",
        "n_j",
        "z_{tj}",
        "δ_j"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\gamma",
        "mu",
        "sigma_\\alpha",
        "sigma_\\beta"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11009-018-9638-8",
        "10.1080/02664769624890",
        "amarkovmodeltopredictindividualmen'stennismatches",
        "authors",
        "davidj.hand",
        "doi",
        "karolj.langford",
        "michaelr.hill",
        "modellingassociationfootballmatchesandin-playdata",
        "title",
        "tonyo'hagan",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1038/scientificamerican0577-119",
        "10.1201/b16018",
        "a.gelmanj.carlinh.sternd.dunsona.vehtarid.rubin",
        "authors",
        "b.efronc.morris",
        "bayesiandataanalysis(3rded.)",
        "doi",
        "https://doi.org/10.1038/scientificamerican0577-119",
        "https://doi.org/10.1201/b16018",
        "stein'sparadoxandshrinkageestimation",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1111/1467-9876.00065",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1111/1467-9876.00065",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "STANDARD_SCIENTIFIC",
      "anthropic/claude-haiku-5.5": "STILL_UNRESOLVED",
      "deepseek/deepseek-r1-0528": "STANDARD_SCIENTIFIC"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Man City expected goals: 2.73. Chelsea expected goals: 1.11. Win probability approx 65-70%.",
      "anthropic/claude-haiku-5.5": "Shrunken profile ≈1.07, pulled toward league mean; illustrative only.",
      "deepseek/deepseek-r1-0528": "Posterior: \\mu \\approx \\ln(1.85) \\approx 0.61, \\gamma \\approx 0.42, \\sigma_\\alpha \\approx 0.28, \\sigma_\\beta \\approx 0.31"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# AN01 — Hierarchical Bayesian Team Strength Model

- Family: `PROBABILISTIC_ENGINE`
- Category: 12 advanced analytical systems
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`, `deepseek/deepseek-r1-0528`

## Equation

$$
\begin{aligned} &y_{ij}^{\text{home}} \sim \text{Poisson}(\lambda_{ij}), \quad y_{ij}^{\text{away}} \sim \text{Poisson}(\lambda_{ji}) \\ &\lambda_{ij} = \exp(\mu + \alpha_i - \beta_j + \gamma), \quad \lambda_{ji} = \exp(\mu + \alpha_j - \beta_i) \\ &\alpha_i \sim \mathcal{N}(0, \sigma_\alpha^2), \quad \beta_i \sim \mathcal{N}(0, \sigma_\beta^2) \end{aligned}
$$

## Derivation

The model extends generalized linear models to hierarchical Bayesian frameworks. Goals follow Poisson distributions where log-rates decompose into: (1) League baseline \mu, (2) Team i's attack strength \alpha_i, (3) Opponent j's defense weakness \beta_j, and (4) Home advantage \gamma. Team parameters share information through Normal priors with league-level variances \sigma_\alpha^2, \sigma_\beta^2. This structure enables partial pooling, balancing team-specific estimates with population-level trends.

## Variables

```json
[
  {
    "name": "y_{ij}^{\\text{home}}",
    "meaning": "Goals scored by home team i against away team j",
    "unit": "count"
  },
  {
    "name": "y_{ij}^{\\text{away}}",
    "meaning": "Goals scored by away team j against home team i",
    "unit": "count"
  },
  {
    "name": "\\lambda_{ij}",
    "meaning": "Expected goals for home team i",
    "unit": "goals/match"
  },
  {
    "name": "\\alpha_i",
    "meaning": "Attack strength of team i (log-scale deviation)",
    "unit": "dimensionless"
  },
  {
    "name": "\\beta_i",
    "meaning": "Defense weakness of team i (log-scale deviation)",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Compile historical match data: home/away team IDs, goals scored
- 2. Specify priors for league parameters (\mu, \gamma, \sigma_\alpha, \sigma_\beta)
- 3. Construct hierarchical likelihood with team-level random effects
- 4. Use MCMC or variational inference to sample from joint posterior
- 5. Extract posterior distributions of \alpha_i, \beta_i for all teams

## Numeric examples

```json
[
  {
    "setup": "Team A (home) vs Team B: 2-1. League parameters fixed: \\mu=0.1, \\gamma=0.2, \\sigma_\\alpha=\\sigma_\\beta=0.3",
    "steps": "Solve: 2 ∼ Poisson(exp(0.1 + \\alpha_A - \\beta_B + 0.2)), 1 ∼ Poisson(exp(0.1 + \\alpha_B - \\beta_A)) with priors \\alpha_i, \\beta_i ∼ N(0, 0.09)",
    "expected": "Posterior estimates: \\alpha_A ≈ 0.15, \\beta_A ≈ -0.05, \\alpha_B ≈ -0.10, \\beta_B ≈ 0.10 (weaker attack/defense for B)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian hierarchical model for the prediction of football results", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Baio, M., & Blangiardo, M.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1740-9713.2010.00433.x", "doi": "10.1111/j.1740-9713.2010.00433.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Analysis of sports data by using bivariate Poisson models", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-9876.2003.00273.x", "doi": "10.1111/j.1467-9876.2003.00273.x", "status": "pending_verification"}
- {"title": "Football match result prediction by ranking", "doi": "", "status": "pending_verification"}
- {"title": "McHale, I. G., & De Schutter, O.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10463-016-0563-6", "doi": "10.1007/s10463-016-0563-6", "status": "pending_verification"}
- {"title": "Principal Component Analysis", "doi": "", "status": "pending_verification"}
- {"title": "I. T. Jolliffe", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/b98835", "doi": "10.1007/b98835", "status": "pending_verification"}
- {"title": "Factor analysis (overview)", "doi": "", "status": "pending_verification"}
- {"title": "C. Spearman", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/1412107", "doi": "10.2307/1412107", "status": "pending_verification"}
- {"title": "Baio, G., Blangiardo, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664760802684177", "doi": "10.1080/02664760802684177", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Unresolved: no documentary original formula has been supplied for the internal definition of the Futodds Team DNA Engine. The following is a generic, clearly labelled STANDARD_SCIENTIFIC analogue for orientation only, not a claim about the Futodds implementation: } \\mathbf{z}_t = \\mathbf{W}\\,\\mathbf{x}_t + \\boldsymbol{\\epsilon}_t,\\quad \\mathbf{x}_t=\\big[\\text{tempo},\\ \\text{xG-for},\\ \\text{xG-against},\\ \\text{pressing intensity},\\ \\dots\\big]^\\top",
    "formula_name": "Team DNA Engine (team-level latent style/profile vector model)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\begin{aligned} &y_{ij}^{\\text{home}} \\sim \\text{Poisson}(\\lambda_{ij}), \\quad y_{ij}^{\\text{away}} \\sim \\text{Poisson}(\\lambda_{ji}) \\\\ &\\lambda_{ij} = \\exp(\\mu + \\alpha_i - \\beta_j + \\gamma), \\quad \\lambda_{ji} = \\exp(\\mu + \\alpha_j - \\beta_i) \\\\ &\\alpha_i \\sim \\mathcal{N}(0, \\sigma_\\alpha^2), \\quad \\beta_i \\sim \\mathcal{N}(0, \\sigma_\\beta^2) \\end{aligned}",
    "formula_name": "Hierarchical Bayesian Team Strength Model"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{observationmodel:}y_{ijt}\\sim\\text{poisson}(lambda_{ijt})\\quad\\loglambda_{ijt}=\\alpha_i(t)-\\alpha_j(t)+\\gamma_{\\text{home}}\\\\&\\text{stateevolution:}\\mathbf{s}_{it}=\\mathbf{s}_{it-1}+\\boldsymbol{\\eta}_{it}\\quad\\boldsymbol{\\eta}_{it}\\sim\\mathcal{n}(\\mathbf{0}sigma_\\eta)\\\\&\\text{latentdecomposition:}\\alpha_i(t)=\\mathbf{w}^\\top\\mathbf{s}_{it}\\quad\\mathbf{s}_{it}\\in\\mathbb{r}^d\\\\&\\text{posteriorfilter:}p(\\mathbf{s}_{it}\\mid\\mathcal{d}_t)\\proptop(y_{ijt}\\mid\\mathbf{s}_{it}\\mathbf{s}_{jt})\\cdotp(\\mathbf{s}_{it}\\mid\\mathcal{d}_{t-1})\\end{aligned}",
      "anthropic/claude-haiku-5.5": "\\text{unresolved:nodocumentaryoriginalformulahasbeensuppliedfortheinternaldefinitionofthefutoddsteamdnaengine.thefollowingisagenericclearlylabelledstandard_scientificanaloguefororientationonlynotaclaimaboutthefutoddsimplementation:}\\mathbf{z}_t=\\mathbf{w}\\\\mathbf{x}_t+\\boldsymbol{\\epsilon}_t\\quad\\mathbf{x}_t=\\big[\\text{tempo}\\\\text{xg-for}\\\\text{xg-against}\\\\text{pressingintensity}\\\\dots\\big]^\\top",
      "deepseek/deepseek-r1-0528": "\\begin{aligned}&y_{ij}^{\\text{home}}\\sim\\text{poisson}(lambda_{ij})\\quady_{ij}^{\\text{away}}\\sim\\text{poisson}(lambda_{ji})\\\\&lambda_{ij}=\\exp(mu+\\alpha_i-\\beta_j+\\gamma)\\quadlambda_{ji}=\\exp(mu+\\alpha_j-\\beta_i)\\\\&\\alpha_i\\sim\\mathcal{n}(0sigma_\\alpha^2)\\quad\\beta_i\\sim\\mathcal{n}(0sigma_\\beta^2)\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\gamma_{\\text{home}}",
        "\\mathbf{s}_{it}",
        "\\mathbf{w}",
        "lambda_{ijt}",
        "sigma_\\eta",
        "y_{ijt}"
      ],
      "anthropic/claude-haiku-5.5": [
        "w",
        "x_t",
        "z_t"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\alpha_i",
        "\\beta_i",
        "lambda_{ij}",
        "y_{ij}^{\\text{away}}",
        "y_{ij}^{\\text{home}}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10463-016-0563-6",
        "10.1111/j.1467-9876.2003.00273.x",
        "10.1111/j.1740-9713.2010.00433.x",
        "analysisofsportsdatabyusingbivariatepoissonmodels",
        "authors",
        "baiom.&blangiardom.",
        "bayesianhierarchicalmodelforthepredictionoffootballresults",
        "doi",
        "footballmatchresultpredictionbyranking",
        "https://doi.org/10.1007/s10463-016-0563-6",
        "https://doi.org/10.1111/j.1467-9876.2003.00273.x",
        "https://doi.org/10.1111/j.1740-9713.2010.00433.x",
        "karlisd.&ntzoufrasi.",
        "mchalei.g.&deschuttero.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/b98835",
        "10.2307/1412107",
        "authors",
        "c.spearman",
        "doi",
        "factoranalysis(overview)",
        "https://doi.org/10.1007/b98835",
        "https://doi.org/10.2307/1412107",
        "i.t.jolliffe",
        "principalcomponentanalysis",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1080/02664760802684177",
        "authors",
        "baiog.blangiardom.",
        "bayesianhierarchicalmodelforthepredictionoffootballresults",
        "doi",
        "https://doi.org/10.1080/02664760802684177",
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
      "qwen/qwen3.7-flash": "Team A DNA increases to 0.509, Team B decreases to 0.191. Posterior uncertainty rises slightly due to evolution noise.",
      "anthropic/claude-haiku-5.5": "Two-dimensional latent profile; not a Futodds output.",
      "deepseek/deepseek-r1-0528": "Posterior estimates: \\alpha_A ≈ 0.15, \\beta_A ≈ -0.05, \\alpha_B ≈ -0.10, \\beta_B ≈ 0.10 (weaker attack/defense for B)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


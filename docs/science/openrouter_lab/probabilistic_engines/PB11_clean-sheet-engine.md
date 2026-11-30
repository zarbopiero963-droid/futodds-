# PB11 — Defensive Strength Poisson Model

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(\text{clean sheet}) = \exp\left(-\mu\right) \quad \text{where} \quad \mu = \exp\left(\beta_0 + \beta_1 x_1 + \cdots + \beta_k x_k\right)
$$

## Derivation

1. \text{Let } Y \sim \text{Poisson}(\mu) \text{ be goals conceded}\\2. \text{Clean sheet iff } Y=0\\3. \text{Model } \mu = \exp(\mathbf{\beta}^T \mathbf{x}) \\4. \text{Estimate } \mathbf{\beta} \text{ via MLE: } L(\mathbf{\beta}) = \prod_{i=1}^n \frac{e^{-\mu_i} \mu_i^{y_i}}{y_i!}\\5. \text{Clean sheet prob: } P(Y=0) = e^{-\mu}

## Variables

```json
[
  {
    "name": "\\mu",
    "meaning": "Expected goals conceded",
    "unit": "goals"
  },
  {
    "name": "\\mathbf{\\beta}",
    "meaning": "Regression coefficients",
    "unit": "dimensionless"
  },
  {
    "name": "\\mathbf{x}",
    "meaning": "Feature vector (defensive strength, opponent attack, etc.)",
    "unit": "varies"
  }
]
```

## Theoretical algorithm

- 1. Collect historical clean sheet data with features
- 2. Fit Poisson regression: argmax_β L(β)
- 3. Compute μ = exp(βᵀx) for new match
- 4. P(clean sheet) = exp(-μ)

## Numeric examples

```json
[
  {
    "setup": "Team A: def_rating = -0.4, Team B: off_rating = 0.3, β_def = -0.5, β_off = 0.6",
    "steps": "μ = exp(-0.5*(-0.4) + 0.6*0.3) = exp(0.2 + 0.18) = exp(0.38) ≈ 1.46",
    "expected": "P(clean sheet) = exp(-1.46) ≈ 0.232"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Draw Probabilities in Football Matches", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.", "doi": "", "status": "pending_verification"}
- {"title": "Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9884.00087", "doi": "10.1111/1467-9884.00087", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling football match scores and results", "authors": "D. Dixon, S. Coles", "year": 1997, "doi": "10.1111/1467-9868.00178", "url": "https://doi.org/10.1111/1467-9868.00178", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Frailty models in survival analysis", "authors": "H. Wienke", "year": 2011, "doi": "10.1007/978-0-85729-095-2", "url": "https://doi.org/10.1007/978-0-85729-095-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Cox model and partial likelihood", "authors": "D. R. Cox", "year": 1972, "doi": "10.1002/sim.4780110902", "url": "https://doi.org/10.1002/sim.4780110902", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Predicting bookmaker odds and efficiency for UK football", "doi": "", "status": "pending_verification"}
- {"title": "Goddard, Asimakopoulos", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/1350486042000186973", "doi": "10.1080/1350486042000186973", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Model the time-to-first-conceded-goal for each team as a survival/competing-risk problem.} \\\\ \n\\text{Let }T_A=\\inf\\{t\\ge0:\\,\\Delta G^B_t=1\\}\\text{ be time until A concedes.} \\\\ \n\\text{Hazard for A conceding at time }t:\\quad h_A(t|\\mathcal{H}_t)=h_{0}(t)\\exp\\big(\\alpha^\\top z_A(t)+b_A\\big), \\\\ \n\\text{where }h_0(t)\\text{ is baseline hazard (e.g. piecewise constant), }z_A(t)\\text{ are covariates, }b_A\\sim\\mathcal{N}(0,\\tau^2)\\text{ is team-level frailty.} \\\\ \n\\text{Survival function }S_A(t)=\\exp\\Big(-\\int_0^t h_A(u)du\\Big). \\\\ \n\\text{Clean-sheet probability for whole match (duration }T_{match}=90):\\\\ \nP(\\text{A keeps clean sheet})=S_A(T_{match})=\\exp\\Big(-\\int_0^{90}h_0(u)\\exp(\\alpha^\\top z_A(u)+b_A)du\\Big). \\\\ \n\\text{Marginalizing over }b_A:\\quad P_{CS}=\\int \\exp\\Big(-\\int_0^{90} h_0(u)e^{\\alpha^\\top z_A(u)+b}du\\Big)\\phi(b;0,\\tau^2)db.",
    "formula_name": "Clean Sheet Engine — Survival-Competition Cox Model with Team-Level Random Effects"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(\\text{clean sheet}) = \\exp\\left(-\\mu\\right) \\quad \\text{where} \\quad \\mu = \\exp\\left(\\beta_0 + \\beta_1 x_1 + \\cdots + \\beta_k x_k\\right)",
    "formula_name": "Defensive Strength Poisson Model"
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
      "qwen/qwen3.7-flash": "p(\\text{cleansheet}_a)=p(x_a=0)=e^{-mu_a}\\quadmu_a=\\alpha_a\\cdot\\beta_b^{-1}\\cdot\\bar{x}",
      "openai/gpt-5-mini": "\\text{modelthetime-to-first-conceded-goalforeachteamasasurvival/competing-riskproblem.}\\\\\\text{let}t_a=\\inf\\{t\\ge0:\\\\deltag^b_t=1\\}\\text{betimeuntilaconcedes.}\\\\\\text{hazardforaconcedingattime}t:\\quadh_a(t|\\mathcal{h}_t)=h_{0}(t)\\exp\\big(\\alpha^\\topz_a(t)+b_a\\big)\\\\\\text{where}h_0(t)\\text{isbaselinehazard(e.g.piecewiseconstant)}z_a(t)\\text{arecovariates}b_a\\sim\\mathcal{n}(0\\tau^2)\\text{isteam-levelfrailty.}\\\\\\text{survivalfunction}s_a(t)=\\exp\\big(-int_0^th_a(u)du\\big).\\\\\\text{clean-sheetprobabilityforwholematch(duration}t_{match}=90):\\\\p(\\text{akeepscleansheet})=s_a(t_{match})=\\exp\\big(-int_0^{90}h_0(u)\\exp(\\alpha^\\topz_a(u)+b_a)du\\big).\\\\\\text{marginalizingover}b_a:\\quadp_{cs}=int\\exp\\big(-int_0^{90}h_0(u)e^{\\alpha^\\topz_a(u)+b}du\\big)\\phi(b0\\tau^2)db.",
      "deepseek/deepseek-r1-0528": "p(\\text{cleansheet})=\\exp(-mu)\\quad\\text{where}\\quadmu=\\exp(\\beta_0+\\beta_1x_1+\\cdots+\\beta_kx_k)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha_a",
        "\\bar{x}",
        "\\beta_b",
        "mu_a",
        "x_a"
      ],
      "openai/gpt-5-mini": [
        "\\alpha",
        "\\tau^2",
        "b_a",
        "h_0(t)",
        "h_a(t|\\mathcal{h}_t)",
        "s_a(t)",
        "t_a",
        "z_a(t)"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\mathbf{\\beta}",
        "\\mathbf{x}",
        "mu"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1111/1467-9884.00087",
        "authors",
        "coless.g.",
        "dixonm.j.",
        "doi",
        "https://doi.org/10.1111/1467-9884.00087",
        "modellingdrawprobabilitiesinfootballmatches",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/sim.4780110902",
        "10.1007/978-0-85729-095-2",
        "10.1111/1467-9868.00178"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1080/1350486042000186973",
        "authors",
        "doi",
        "goddardasimakopoulos",
        "https://doi.org/10.1080/1350486042000186973",
        "predictingbookmakeroddsandefficiencyforukfootball",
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
      "qwen/qwen3.7-flash": "Clean sheet probability $\\approx 3.1\\%$.",
      "openai/gpt-5-mini": "A baseline team with these covariates has ~21.3% probability to keep a clean sheet. Marginalizing over Gaussian b with variance 0.25 reduces this probability slightly via Jensen's inequality; numerically P_CS_marginal=\\int e^{-A e^{b}}\\phi(b;0,0.25)db ≈0.19 (approx).",
      "deepseek/deepseek-r1-0528": "P(clean sheet) = exp(-1.46) ≈ 0.232"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


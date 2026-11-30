# OP03 — Implied Intensity Extraction from In-Play Odds

- Family: `SCIENTIFIC_COMPONENT`
- Category: Odds Pricing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\lambda(t) = -\frac{\ln(1 - P(t, \Delta t))}{\Delta t} \quad \text{where} \quad P(t, \Delta t) = \frac{1}{O(t, \Delta t)} \cdot \phi(t)
$$

## Derivation

Derivation follows from survival analysis of non-homogeneous Poisson processes:\\1. Probability of no event in $[t, t+\Delta t)$ is $S(t+\Delta t)/S(t) = \exp(-\int_t^{t+\Delta t} \lambda(s) ds)$\\2. Implied probability of event: $P(t, \Delta t) = 1 - \exp(-\int_t^{t+\Delta t} \lambda(s) ds)$\\3. Assuming constant $\lambda(t)$ over small $\Delta t$: $P(t, \Delta t) \approx 1 - e^{-\lambda(t) \Delta t}$\\4. Solve for $\lambda(t)$: $\lambda(t) = -\frac{\ln(1 - P(t, \Delta t))}{\Delta t}$\\5. Adjust $P(t, \Delta t)$ using overround factor $\phi(t)$ to correct bookmaker margin.

## Variables

```json
[
  {
    "name": "\\lambda(t)",
    "meaning": "Time-dependent event intensity (e.g., goals per minute)",
    "unit": "events/unit_time"
  },
  {
    "name": "t",
    "meaning": "Current match time elapsed",
    "unit": "minutes"
  },
  {
    "name": "\\Delta t",
    "meaning": "Prediction interval for next event",
    "unit": "minutes"
  },
  {
    "name": "O(t, \\Delta t)",
    "meaning": "Decimal odds for event in next \\Delta t",
    "unit": "dimensionless"
  },
  {
    "name": "P(t, \\Delta t)",
    "meaning": "True event probability adjusted for overround",
    "unit": "dimensionless"
  },
  {
    "name": "\\phi(t)",
    "meaning": "Overround correction factor",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Obtain decimal odds $O(t, \Delta t)$ for event occurrence in next $\Delta t$ at current time $t$
- 2. Compute raw implied probability: $P_{\text{raw}} = 1 / O(t, \Delta t)$
- 3. Estimate overround factor $\phi(t)$ using concurrent market data (e.g., via normalization of complementary events)
- 4. Calculate true probability: $P(t, \Delta t) = P_{\text{raw}} \cdot \phi(t)$
- 5. Compute intensity: $\lambda(t) = -\ln(1 - P(t, \Delta t)) / \Delta t$
- 6. Apply smoothing: $\lambda_{\text{smoothed}}(t) = \alpha \lambda(t) + (1-\alpha)\lambda(t-1)$ (if temporal data available)

## Numeric examples

```json
[
  {
    "setup": "Soccer match at t=30min, odds for next goal in 5min: O=6.0, overround ϕ=0.98",
    "steps": "$P_{\\text{raw}} = 1/6.0 \\approx 0.1667$; $P = 0.1667 \\times 0.98 = 0.1633$; $\\lambda = -\\ln(1-0.1633)/5 = 0.0356$ goals/min",
    "expected": "Implied intensity: 0.0356 goals/min ≈ 1 goal every 28.1 minutes"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Methods for Sports Prediction", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Feldman, G., & Rosenthal, J. S.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/07-STS238", "doi": "10.1214/07-STS238", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/journals/statistical-science/volume-22/issue-3/Statistical-Methods-for-Sports-Prediction/10.1214/07-STS238.full", "doi": "10.1214/07-STS238.full", "status": "pending_verification"}
- {"title": "Hazard Rate Estimation for Sports Events", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10985-009-9108-4", "doi": "10.1007/s10985-009-9108-4", "status": "pending_verification"}
- {"title": "Pricing corporate securities: Default risk and coupons", "authors": "Darrell Duffie and Kenneth J. Singleton", "year": 1999, "doi": "10.2307/3532850", "url": "https://doi.org/10.2307/3532850", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Intensity-based models of credit risk and valued claims: A review", "authors": "Damiano Brigo and Fabio Mercurio", "year": 2001, "doi": "10.1007/978-3-0348-7817-5_10", "url": "https://doi.org/10.1007/978-3-0348-7817-5_10", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The term structure of credit spreads in the presence of stochastic interest rates", "authors": "Lando, David", "year": 1998, "doi": "10.1111/1468-0262.00027", "url": "https://doi.org/10.1111/1468-0262.00027", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Nonparametric estimation of the integrated hazard and related functionals", "authors": "Aalen, O.O., Borgan, Ø., Gjessing, H.K.", "year": 2008, "doi": "10.1007/978-0-387-68562-5", "url": "https://doi.org/10.1007/978-0-387-68562-5", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling the Occurrence of Goals in Football Matches", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Robinson, M.E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664769823107", "doi": "10.1080/02664769823107", "status": "pending_verification"}
- {"title": "A State-Space Model for National Football League Scores", "doi": "", "status": "pending_verification"}
- {"title": "Glickman, M.E.; Stern, H.S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.1998.10473784", "doi": "10.1080/01621459.1998.10473784", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Price}(t) \\;=\\; \\mathbb{E}^{\\mathbb{Q}}\\Big[ e^{-\\int_t^T r_s ds}\\,\\mathbf{1}_{\\tau> T}\\,X\\; +\\; \\int_t^{T} e^{-\\int_t^u r_s ds}\\,\\mathbf{1}_{\\tau> u^-}\\,L_u\\,dM_u\\Big\\mid\\mathcal{F}_t\\Big],\\\\\n\\\\\n\\text{with }\\; \\mathbb{Q}-\\text{intensity }\\lambda_t \\text{ given implicitly by market odds } O_t: \\\\\n\\\\\nO_t = \\frac{1-p_t}{p_t} ,\\quad p_t = \\mathbb{Q}(\\tau\\le T\\mid\\mathcal{F}_t) = 1 - \\mathbb{E}^{\\mathbb{Q}}[e^{-\\int_t^T \\lambda_s ds}\\mid\\mathcal{F}_t],\\\\\n\\\\\n\\text{or in the deterministic-intensity mark: } p_t = 1- e^{-\\int_t^T \\lambda_s ds} \\Rightarrow \\lambda_t = -\\frac{d}{dt}\\log(1-p_t).",
    "formula_name": "Implied Intensity Engine (Markov Cox Hazard-Implied Pricing)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\lambda(t) = -\\frac{\\ln(1 - P(t, \\Delta t))}{\\Delta t} \\quad \\text{where} \\quad P(t, \\Delta t) = \\frac{1}{O(t, \\Delta t)} \\cdot \\phi(t)",
    "formula_name": "Implied Intensity Extraction from In-Play Odds"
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
      "qwen/qwen3.7-flash": "lambda(t)=\\alpha+\\beta_1x_t+\\beta_2frac{d}{dt}\\lnp(\\text{noeventbefore}t)+\\epsilon(t)",
      "openai/gpt-5-mini": "\\text{price}(t)\\=\\\\mathbb{e}^{\\mathbb{q}}\\big[e^{-int_t^tr_sds}\\\\mathbf{1}_{\\tau>t}\\x\\+\\int_t^{t}e^{-int_t^ur_sds}\\\\mathbf{1}_{\\tau>u^-}\\l_u\\dm_u\\big\\mid\\mathcal{f}_t\\big]\\\\\\\\\\text{with}\\\\mathbb{q}-\\text{intensity}lambda_t\\text{givenimplicitlybymarketodds}o_t:\\\\\\\\o_t=frac{1-p_t}{p_t}\\quadp_t=\\mathbb{q}(\\tau\\let\\mid\\mathcal{f}_t)=1-\\mathbb{e}^{\\mathbb{q}}[e^{-int_t^tlambda_sds}\\mid\\mathcal{f}_t]\\\\\\\\\\text{orinthedeterministic-intensitymark:}p_t=1-e^{-int_t^tlambda_sds}arrowlambda_t=-frac{d}{dt}\\log(1-p_t).",
      "deepseek/deepseek-r1-0528": "lambda(t)=-frac{\\ln(1-p(t\\deltat))}{\\deltat}\\quad\\text{where}\\quadp(t\\deltat)=frac{1}{o(t\\deltat)}\\cdot\\phi(t)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\alpha$",
        "$\\beta_i$",
        "$lambda(t)$",
        "$s(t)$",
        "$x_t$"
      ],
      "openai/gpt-5-mini": [
        "\\tau",
        "lambda_t",
        "m_t",
        "o_t",
        "p(tt)",
        "r_t",
        "r_u",
        "t",
        "x"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\deltat",
        "\\phi(t)",
        "lambda(t)",
        "o(t\\deltat)",
        "p(t\\deltat)",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10985-009-9108-4",
        "10.1214/07-sts238",
        "authors",
        "doi",
        "feldmang.&rosenthalj.s.",
        "hazardrateestimationforsportsevents",
        "https://link.springer.com/article/10.1007/s10985-009-9108-4",
        "https://projecteuclid.org/journals/statistical-science/volume-22/issue-3/statistical-methods-for-sports-prediction/10.1214/07-sts238.full",
        "karlisd.&ntzoufrasi.",
        "statisticalmethodsforsportsprediction",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-0-387-68562-5",
        "10.1007/978-3-0348-7817-5_10",
        "10.1111/1468-0262.00027",
        "10.2307/3532850"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1080/01621459.1998.10473784",
        "10.1080/02664769823107",
        "astate-spacemodelfornationalfootballleaguescores",
        "authors",
        "dixonm.j.robinsonm.e.",
        "doi",
        "glickmanm.e.sternh.s.",
        "https://doi.org/10.1080/01621459.1998.10473784",
        "https://doi.org/10.1080/02664769823107",
        "modellingtheoccurrenceofgoalsinfootballmatches",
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
      "qwen/qwen3.7-flash": "Implied Intensity $\\lambda \\approx 1.3$ goals/hour.",
      "openai/gpt-5-mini": "Piecewise implied intensities ~1.505%/day on first week, ~1.4205%/day thereafter. Survival to 30d: exp(-H2)=0.65 consistent with market.",
      "deepseek/deepseek-r1-0528": "Implied intensity: 0.0356 goals/min ≈ 1 goal every 28.1 minutes"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


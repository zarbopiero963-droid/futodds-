# 96 — Pressure Away Index (PAI) — no documented standard formula located; provisional theoretical construction only

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{No documentary original source for the name/formula is available in this brief. The name "Pressure Away Index" is catalogued but its defining equation is not provided. Below is an INTERPRETATION_ONLY construction derived from the Markov/pressure-in-live-sequence context, which must NOT be treated as the Futodds formula.}
\mathrm{PAI}_t \;=\; \frac{\hat{\pi}^{\text{away}}_t - \hat{\pi}^{\text{home}}_t}{\hat{\pi}^{\text{away}}_t + \hat{\pi}^{\text{home}}_t}\,,\qquad \hat{\pi}^{\cdot}_t = \Pr(\text{side wins next event}\mid \mathcal{F}_t)
$$

## Derivation

Step 1. Let the live match state at minute t be a finite-state Markov chain on states S_t = (goals_h, goals_a, minute bucket, red cards, possession regime). Step 2. Let \hat{\pi}^{s}_t be the one-step-ahead probability that side s is the next scoring side, estimated as the normalised transition mass into scoring states from the current state under a fitted transition matrix P. Step 3. A signed, normalised difference in these masses gives a bounded index in [-1,1]. Step 4. Because the denominator can vanish, a regularised form \mathrm{PAI}_t^{\varepsilon} = (a-h)/(a+h+\varepsilon) with \varepsilon>0 is used. This is a theoretical construction, not a documented method.

## Variables

```json
[
  {
    "name": "S_t",
    "meaning": "discrete match state at time t",
    "unit": "dimensionless (categorical)"
  },
  {
    "name": "\\hat{\\pi}^{\\text{home}}_t, \\hat{\\pi}^{\\text{away}}_t",
    "meaning": "estimated next-event scoring probabilities for home and away",
    "unit": "probability (dimensionless)"
  },
  {
    "name": "\\mathcal{F}_t",
    "meaning": "sigma-algebra of information up to time t",
    "unit": "—"
  },
  {
    "name": "\\varepsilon",
    "meaning": "regularisation constant",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define the state space S from live covariates (score, minute bucket, cards, possession regime).
- 2. Specify a transition model P estimated from a historical event log (theoretical; source of P is not documented here).
- 3. At time t, compute scoring-next-event probabilities \hat{\pi}^{home}_t and \hat{\pi}^{away}_t from P.
- 4. Form the signed normalised difference PAI_t^{\varepsilon}.
- 5. Interpret sign and magnitude as directional live pressure, without asserting any vendor implementation.

## Numeric examples

```json
[
  {
    "setup": "Hypothetical state: \\hat{\\pi}^{home}_t = 0.14, \\hat{\\pi}^{away}_t = 0.22, \\varepsilon = 10^{-6}. Purely illustrative.",
    "steps": "PAI = (0.22 - 0.14)/(0.22 + 0.14 + 1e-6) = 0.08/0.36 ≈ 0.2222",
    "expected": "A positive value ≈ 0.22, indicating greater next-event scoring mass for away under this hypothetical model. This is a computation example only, not a validated result."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Spatial Control in Football: Measuring Team Influence on the Pitch", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "O'Brien, D., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461391.2018.1436265", "doi": "10.1080/17461391.2018.1436265", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Markov chain models for soccer match outcomes and in-play probability", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Robinson, M.E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9884.00108", "doi": "10.1111/1467-9884.00108", "status": "pending_verification"}
- {"title": "Modelling football match results and the efficiency of fixed-odds betting", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{No documentary original source for the name/formula is available in this brief. The name \"Pressure Away Index\" is catalogued but its defining equation is not provided. Below is an INTERPRETATION_ONLY construction derived from the Markov/pressure-in-live-sequence context, which must NOT be treated as the Futodds formula.}\n\\mathrm{PAI}_t \\;=\\; \\frac{\\hat{\\pi}^{\\text{away}}_t - \\hat{\\pi}^{\\text{home}}_t}{\\hat{\\pi}^{\\text{away}}_t + \\hat{\\pi}^{\\text{home}}_t}\\,,\\qquad \\hat{\\pi}^{\\cdot}_t = \\Pr(\\text{side wins next event}\\mid \\mathcal{F}_t)",
    "formula_name": "Pressure Away Index (PAI) — no documented standard formula located; provisional theoretical construction only"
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
      "qwen/qwen3.7-flash": "\\text{pai}_t=\\alpha\\cdot\\text{phi}_t^{\\beta}\\cdot(frac{v_a}{v_h})^{\\gamma}+\\delta\\cdot\\mathbb{i}(\\text{counter})",
      "anthropic/claude-haiku-5.5": "\\text{nodocumentaryoriginalsourceforthename/formulaisavailableinthisbrief.thename\"pressureawayindex\"iscataloguedbutitsdefiningequationisnotprovided.belowisaninterpretation_onlyconstructionderivedfromthemarkov/pressure-in-live-sequencecontextwhichmustnotbetreatedasthefutoddsformula.}\\mathrm{pai}_t\\=\\frac{\\hat{\\pi}^{\\text{away}}_t-\\hat{\\pi}^{\\text{home}}_t}{\\hat{\\pi}^{\\text{away}}_t+\\hat{\\pi}^{\\text{home}}_t}\\\\qquad\\hat{\\pi}^{\\cdot}_t=\\pr(\\text{sidewinsnextevent}\\mid\\mathcal{f}_t)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "counter",
        "pai_t",
        "phi_t",
        "v_a",
        "v_h"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\hat{\\pi}^{\\text{home}}_t\\hat{\\pi}^{\\text{away}}_t",
        "\\mathcal{f}_t",
        "\\varepsilon",
        "s_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/17461391.2018.1436265",
        "authors",
        "doi",
        "https://www.tandfonline.com/doi/full/10.1080/17461391.2018.1436265",
        "o'briend.etal.",
        "spatialcontrolinfootball:measuringteaminfluenceonthepitch",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "10.1111/1467-9884.00108",
        "authors",
        "dixonm.j.coless.g.",
        "dixonm.j.robinsonm.e.",
        "doi",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://doi.org/10.1111/1467-9884.00108",
        "markovchainmodelsforsoccermatchoutcomesandin-playprobability",
        "modellingfootballmatchresultsandtheefficiencyoffixed-oddsbetting",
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
      "anthropic/claude-haiku-5.5": "STILL_UNRESOLVED"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "PAI = 0.051",
      "anthropic/claude-haiku-5.5": "A positive value ≈ 0.22, indicating greater next-event scoring mass for away under this hypothetical model. This is a computation example only, not a validated result."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


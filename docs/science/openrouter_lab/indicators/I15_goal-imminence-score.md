# I15 — Goal Imminence Score (no documented standard or documentary original formula located)

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{UNRESOLVED: no documentary original formula for the name ``Goal Imminence Score'' has been identified. The only defensible content is the generic interpretation below, which is INTERPRETATION_ONLY and must not be read as the Futodds formula.}
$$

## Derivation

\text{No derivation is asserted, because the defining equation is absent. A documented-possibility scaffold (not a fact) is: let } \lambda_t(\tau) \text{ denote the instantaneous scoring intensity of a team at match time } t, \text{ with remaining time } \tau = T - t. \text{ Under a standard non-homogeneous Poisson goal model, the probability of at least one goal in } [t, T] \text{ is } P(N_{[t,T]} \ge 1) = 1 - \exp\!\left(-\int_t^T \lambda(s)\,ds\right). \text{ One candidate ``imminence'' reading is this quantity, but it is not confirmed as the Goal Imminence Score.}

## Variables

```json
[
  {
    "name": "\\lambda_t(\\tau)",
    "meaning": "Instantaneous goal-scoring intensity at match time t (scaffold only)",
    "unit": "goals per minute"
  },
  {
    "name": "\\tau",
    "meaning": "Remaining match time T - t",
    "unit": "minutes"
  },
  {
    "name": "T",
    "meaning": "Regulation match length (nominally 90 plus stoppage time)",
    "unit": "minutes"
  },
  {
    "name": "P",
    "meaning": "Probability of at least one goal over [t,T]",
    "unit": "dimensionless in [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Record the Futodds documentary definition of 'Goal Imminence Score'. Currently not available: status STILL_UNRESOLVED.
- 2. Only if a documentary definition is supplied, map its inputs onto the scaffold intensity lambda_t and remaining time tau.
- 3. Evaluate the integral of lambda over [t,T] analytically (constant lambda) or numerically (time-varying lambda).
- 4. Convert the integral to a probability via P = 1 - exp(-integral).
- 5. Report the result with its interval uncertainty and its documented provenance.

## Numeric examples

```json
[
  {
    "setup": "Scaffold only: constant lambda = 0.03 goals/min, tau = 15 min remaining.",
    "steps": "Integral = 0.03 x 15 = 0.45. P = 1 - exp(-0.45) = 1 - 0.6376 = 0.3624.",
    "expected": "Scaffold probability approx. 0.36 of at least one goal in the remaining 15 minutes. This illustrates the scaffold arithmetic only and does not validate any Futodds score."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling football outcomes using a bivariate Poisson distribution with applications", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.jspi.2007.10.006", "doi": "10.1016/j.jspi.2007.10.006", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: A Statistical Method for Evaluating Soccer Performance", "doi": "", "status": "pending_verification"}
- {"title": "Bruce, J.", "doi": "", "status": "pending_verification"}
- {"title": "https://www.statsbomb.com/article/expected-goals-a-statistical-method-for-evaluating-soccer-performance/", "doi": "", "status": "pending_verification"}
- {"title": "Dixon and Coles: Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J. and Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Modelling football match results and the efficiency of fixed-odds betting", "doi": "", "status": "pending_verification"}
- {"title": "Goddard, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664760500079373", "doi": "10.1080/02664760500079373", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{UNRESOLVED: no documentary original formula for the name ``Goal Imminence Score'' has been identified. The only defensible content is the generic interpretation below, which is INTERPRETATION_ONLY and must not be read as the Futodds formula.}",
    "formula_name": "Goal Imminence Score (no documented standard or documentary original formula located)"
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
      "qwen/qwen3.7-flash": "\\text{gis}(t)=frac{lambda\\cdot\\mathbb{e}[g_{\\deltat}|\\mathcal{h}_t]}{sigma_g^2+\\epsilon}",
      "anthropic/claude-haiku-5.5": "\\text{unresolved:nodocumentaryoriginalformulaforthename``goalimminencescore''hasbeenidentified.theonlydefensiblecontentisthegenericinterpretationbelowwhichisinterpretation_onlyandmustnotbereadasthefutoddsformula.}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\epsilon",
        "\\mathbb{e}[g_{\\deltat}]",
        "\\mathcal{h}_t",
        "gis(t)",
        "lambda",
        "sigma_g^2"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\tau",
        "lambda_t(\\tau)",
        "p",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.jspi.2007.10.006",
        "authors",
        "brucej.",
        "doi",
        "expectedgoals:astatisticalmethodforevaluatingsoccerperformance",
        "https://doi.org/10.1016/j.jspi.2007.10.006",
        "https://www.statsbomb.com/article/expected-goals-a-statistical-method-for-evaluating-soccer-performance/",
        "karlisd.&ntzoufrasi.",
        "modellingfootballoutcomesusingabivariatepoissondistributionwithapplications",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1080/02664760500079373",
        "10.1111/1467-9876.00065",
        "authors",
        "dixonandcoles:modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "dixonm.j.andcoless.g.",
        "doi",
        "goddardj.",
        "https://doi.org/10.1080/02664760500079373",
        "https://doi.org/10.1111/1467-9876.00065",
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
      "qwen/qwen3.7-flash": "GIS = 3.2",
      "anthropic/claude-haiku-5.5": "Scaffold probability approx. 0.36 of at least one goal in the remaining 15 minutes. This illustrates the scaffold arithmetic only and does not validate any Futodds score."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


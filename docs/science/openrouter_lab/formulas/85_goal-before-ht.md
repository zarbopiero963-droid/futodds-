# 85 — Goal Before HT (first-goal-before-half-time event probability, Poisson-process formulation)

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
P(N_{[0,45]}^{A}+N_{[0,45]}^{B}\geq 1)=1-\exp\!\left(-\int_{0}^{45}\left[\lambda_{A}(t)+\lambda_{B}(t)\right]dt\right)
$$

## Derivation

Model each team's goal arrivals on the interval [0,T] as an inhomogeneous Poisson process with intensity \lambda_{X}(t)\ge 0 (goals per minute), X\in\{A,B\}. Independence of the two processes gives a superposed process with intensity \lambda(t)=\lambda_A(t)+\lambda_B(t). Let \Lambda(T)=\int_0^T\lambda(s)\,ds. The count N(T) is Poisson(\Lambda(T)), so P(N(T)=0)=e^{-\Lambda(T)} and therefore P(N(T)\geq1)=1-e^{-\Lambda(T)}. With T=45 (first half, excluding stoppage time unless modelled explicitly), this is the Goal-Before-HT probability. Conditioning on the current score is not needed here because the event is defined on the unconditional process from kickoff.

## Variables

```json
[
  {
    "name": "N_{[0,45]}^{X}",
    "meaning": "number of goals scored by team X in minutes 0 to 45",
    "unit": "count"
  },
  {
    "name": "\\lambda_X(t)",
    "meaning": "instantaneous goal intensity of team X at minute t",
    "unit": "goals per minute"
  },
  {
    "name": "\\Lambda",
    "meaning": "cumulative intensity (integrated hazard) over the first half",
    "unit": "dimensionless (expected goals)"
  }
]
```

## Theoretical algorithm

- 1. Specify a model for the expected goals of each team over the full match, e.g. from attack and defence strengths.
- 2. Allocate the full-match expectation into time segments via a profile reflecting the first-half share \alpha.
- 3. Compute \Lambda_{[0,45]}=\int_0^{45}(\lambda_A(t)+\lambda_B(t))\,dt by summing segment contributions.
- 4. Evaluate P(\text{Goal Before HT})=1-\exp(-\Lambda_{[0,45]}).
- 5. Optionally integrate over parameter uncertainty by averaging the probability over the posterior of the strength parameters.

## Numeric examples

```json
[
  {
    "setup": "Team A expects 1.5 goals, team B expects 1.1 goals over 90 minutes. First-half share \\alpha=0.43.",
    "steps": "Total expectation 2.6. First-half integral \\Lambda=0.43\\times2.6=1.118. Probability of at least one goal =1-e^{-1.118}.",
    "expected": "1-0.3270 = 0.673 (about 67.3%)."
  },
  {
    "setup": "Same teams, \\alpha=0.40.",
    "steps": "\\Lambda=0.40\\times2.6=1.04; P=1-e^{-1.04}=1-0.3535.",
    "expected": "About 64.6%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian forecasting of football match outcomes using time-dependent covariates", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664760701838855", "doi": "10.1080/02664760701838855", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Temporal patterns in football goal scoring: A survival analysis perspective", "doi": "", "status": "pending_verification"}
- {"title": "Carlin, B. P., & Louis, T. A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4939-2864-4", "doi": "10.1007/978-1-4939-2864-4", "status": "pending_verification"}
- {"title": "Dixon and Coles: Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J. and Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Poisson Regression Models for Soccer Goals", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M.J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-9574.1982.tb00782.x", "doi": "10.1111/j.1467-9574.1982.tb00782.x", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "P(N_{[0,45]}^{A}+N_{[0,45]}^{B}\\geq 1)=1-\\exp\\!\\left(-\\int_{0}^{45}\\left[\\lambda_{A}(t)+\\lambda_{B}(t)\\right]dt\\right)",
    "formula_name": "Goal Before HT (first-goal-before-half-time event probability, Poisson-process formulation)"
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
      "qwen/qwen3.7-flash": "p(\\text{goal}_{[t45]})=1-\\exp(-int_{t}^{45}lambda(s\\mid\\mathbf{x}_s)\\ds)",
      "anthropic/claude-haiku-5.5": "p(n_{[045]}^{a}+n_{[045]}^{b}\\geq1)=1-\\exp\\!(-int_{0}^{45}[lambda_{a}(t)+lambda_{b}(t)]dt)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "h(s)",
        "p",
        "t",
        "t_{ht}"
      ],
      "anthropic/claude-haiku-5.5": [
        "lambda",
        "lambda_x(t)",
        "n_{[045]}^{x}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4939-2864-4",
        "10.1080/02664760701838855",
        "authors",
        "bayesianforecastingoffootballmatchoutcomesusingtime-dependentcovariates",
        "carlinb.p.&louist.a.",
        "doi",
        "https://doi.org/10.1007/978-1-4939-2864-4",
        "https://doi.org/10.1080/02664760701838855",
        "pollardg.",
        "temporalpatternsinfootballgoalscoring:asurvivalanalysisperspective",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "10.1111/j.1467-9574.1982.tb00782.x",
        "authors",
        "dixonandcoles:modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "dixonm.j.andcoless.g.",
        "doi",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://doi.org/10.1111/j.1467-9574.1982.tb00782.x",
        "maherm.j.",
        "poissonregressionmodelsforsoccergoals",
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
      "qwen/qwen3.7-flash": "P(Goal Before HT) ≈ 0.301",
      "anthropic/claude-haiku-5.5": "About 64.6%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


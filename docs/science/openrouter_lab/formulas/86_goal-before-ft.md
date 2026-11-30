# 86 — Goal Before FT (at-least-one-goal-in-full-match probability, Poisson-process formulation)

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
P(N_{[0,90]}^{A}+N_{[0,90]}^{B}\geq 1)=1-\exp\!\left(-\int_{0}^{90}\left[\lambda_{A}(t)+\lambda_{B}(t)\right]dt\right)=1-\exp(-(\bar\lambda_A+\bar\lambda_B))
$$

## Derivation

The construction is identical to Slot 85 with the integration horizon extended to T=90 (plus stoppage time \delta if modelled). Let \Lambda_{\rm FT}=\int_0^{90}\lambda(t)\,dt. Since N(90)\sim\text{Poisson}(\Lambda_{\rm FT}), P(N(90)\geq1)=1-e^{-\Lambda_{\rm FT}}. If intensities are constant over the match, \Lambda_{\rm FT}=90(\lambda_A+\lambda_B), and the expression reduces to the familiar form using full-match expected goals. The separation between Slot 85 and Slot 86 is therefore a restriction of the integration domain, not a new distributional assumption.

## Variables

```json
[
  {
    "name": "N_{[0,90]}^{X}",
    "meaning": "goals scored by team X over regulation time",
    "unit": "count"
  },
  {
    "name": "\\lambda_X(t)",
    "meaning": "instantaneous goal intensity of team X",
    "unit": "goals per minute"
  },
  {
    "name": "\\Lambda_{\\rm FT}",
    "meaning": "full-match cumulative intensity",
    "unit": "dimensionless (expected goals)"
  }
]
```

## Theoretical algorithm

- 1. Obtain full-match expected goals \bar\lambda_A, \bar\lambda_B from strength model.
- 2. Determine the time profile and verify it integrates to the full-match expectation.
- 3. Compute \Lambda_{\rm FT} over [0,90+\delta].
- 4. Return P=1-\exp(-\Lambda_{\rm FT}).
- 5. Average over parameter posterior for robust estimates.

## Numeric examples

```json
[
  {
    "setup": "\\bar\\lambda_A=1.5, \\bar\\lambda_B=1.1, \\delta=0.",
    "steps": "\\Lambda_{\\rm FT}=2.6; P=1-e^{-2.6}=1-0.0743.",
    "expected": "About 92.6%."
  },
  {
    "setup": "Same, with late multiplier 1.1 applied to minutes 75-90 (15/90 of time share with uniform base rate).",
    "steps": "Base contribution over 0-75: 2.6\\times75/90=2.1667. Late contribution: 2.6\\times15/90\\times1.1=0.4767. Total \\Lambda=2.6433; P=1-e^{-2.6433}.",
    "expected": "About 92.9%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical assessment of English Premier League soccer data", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "R. Karlsson", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11009-010-9191-9", "doi": "10.1007/s11009-010-9191-9", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football scores and inferences at betting exchanges", "doi": "", "status": "pending_verification"}
- {"title": "J. Lee", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF00059419", "doi": "10.1007/BF00059419", "status": "pending_verification"}
- {"title": "Dixon and Coles: Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J. and Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Poisson Regression Models for Soccer Goals", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M.J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-9574.1982.tb00782.x", "doi": "10.1111/j.1467-9574.1982.tb00782.x", "status": "pending_verification"}
- {"title": "Bivariate Poisson Regression Models for Soccer Scores", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D. and Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9884.00353", "doi": "10.1111/1467-9884.00353", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\hat{G}_{home} = \\exp\\left( \\mu_{home} + \\beta_{attack, home} + \\beta_{defense, away} + \\ln(L_{home}) \\right)",
    "formula_name": "Bayesian Poisson Goal Expectation (Pre-Match)"
  },
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "P(N_{[0,90]}^{A}+N_{[0,90]}^{B}\\geq 1)=1-\\exp\\!\\left(-\\int_{0}^{90}\\left[\\lambda_{A}(t)+\\lambda_{B}(t)\\right]dt\\right)=1-\\exp(-(\\bar\\lambda_A+\\bar\\lambda_B))",
    "formula_name": "Goal Before FT (at-least-one-goal-in-full-match probability, Poisson-process formulation)"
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
      "qwen/qwen3.7-flash": "\\hat{g}_{home}=\\exp(mu_{home}+\\beta_{attackhome}+\\beta_{defenseaway}+\\ln(l_{home}))",
      "anthropic/claude-haiku-5.5": "p(n_{[090]}^{a}+n_{[090]}^{b}\\geq1)=1-\\exp\\!(-int_{0}^{90}[lambda_{a}(t)+lambda_{b}(t)]dt)=1-\\exp(-(\\barlambda_a+\\barlambda_b))"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "g",
        "l_home",
        "lambda",
        "mu_home",
        "β_attack",
        "β_defense"
      ],
      "anthropic/claude-haiku-5.5": [
        "lambda_x(t)",
        "lambda_{\\rmft}",
        "n_{[090]}^{x}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/bf00059419",
        "10.1007/s11009-010-9191-9",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/bf00059419",
        "https://link.springer.com/article/10.1007/s11009-010-9191-9",
        "j.lee",
        "modellingassociationfootballscoresandinferencesatbettingexchanges",
        "r.karlsson",
        "statisticalassessmentofenglishpremierleaguesoccerdata",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "10.1111/1467-9884.00353",
        "10.1111/j.1467-9574.1982.tb00782.x",
        "authors",
        "bivariatepoissonregressionmodelsforsoccerscores",
        "dixonandcoles:modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "dixonm.j.andcoless.g.",
        "doi",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://doi.org/10.1111/1467-9884.00353",
        "https://doi.org/10.1111/j.1467-9574.1982.tb00782.x",
        "karlisd.andntzoufrasi.",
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
      "qwen/qwen3.7-flash": "Expected goals for Team A = 1.69.",
      "anthropic/claude-haiku-5.5": "About 92.9%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


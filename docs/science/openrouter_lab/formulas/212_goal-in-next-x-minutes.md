# 212 — Goal in Next X Minutes — Exponential Waiting Time / NHPP Hazard Model

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Let }N(t)\text{ be a goal-counting process. For interval }[t_0,t_0+\tau],\\
\text{probability of at least one goal in next }\tau\text{ minutes: }P_{\ge1}(\tau)=1-\exp\left(-\int_{t_0}^{t_0+\tau}\lambda(u)\,du\right).\\
\text{For constant rate }\lambda:\;P_{\ge1}(\tau)=1-e^{-\lambda\tau}.\\
\text{If focusing on a particular team (e.g., home), with intensity }\lambda_H(u),\;P_{\text{home}\ge1}(\tau)=1-\exp\left(-\int_{t_0}^{t_0+\tau}\lambda_H(u)\,du\right).
$$

## Derivation

1. Using properties of the Poisson process, the number of events in an interval of length \tau has Poisson distribution with mean \mu=\int_{t_0}^{t_0+\tau}\lambda(u)du.\\
2. Probability of zero events is e^{-\mu}; probability of at least one is 1-e^{-\mu}.\\
3. For constant \lambda across the short horizon \tau, \mu=\lambda\tau so P_{\ge1}(\tau)=1-e^{-\lambda\tau}.\\
4. For multiple teams or mutually exclusive 'team scores next' markets one can compute probabilities for each team using their team-specific intensities and adjust for ordering (first event). If modelling team intensities as independent Poisson processes, the probability that team H scores before team A within \tau is:
\\
P(\text{H scores first in }\tau)=\int_{0}^{\tau} \lambda_H(s)\exp\left(-\int_{t_0}^{t_0+s}(\lambda_H(u)+\lambda_A(u))du\right)\,ds.
\\
For constant rates this reduces to: P=\frac{\lambda_H}{\lambda_H+\lambda_A}\left(1-e^{-(\lambda_H+\lambda_A)\tau}\right).

## Variables

```json
[
  {
    "name": "t_0",
    "meaning": "current match time",
    "unit": "minutes"
  },
  {
    "name": "\\tau",
    "meaning": "forecast horizon (length of next-X-minutes)",
    "unit": "minutes"
  },
  {
    "name": "\\lambda(u)",
    "meaning": "instantaneous combined goal intensity at time u",
    "unit": "goals/minute"
  },
  {
    "name": "\\lambda_H(u),\\lambda_A(u)",
    "meaning": "team-specific instantaneous intensities",
    "unit": "goals/minute"
  },
  {
    "name": "P_{\\ge1}(\\tau)",
    "meaning": "probability of at least one goal in next \\tau minutes",
    "unit": "probability [0,1]"
  },
  {
    "name": "N(t)",
    "meaning": "goal-counting process",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. Define horizon \tau and obtain current time t_0.
- 2. Select model for intensities: constant over [t_0,t_0+\tau] or time-varying \lambda(u).
- 3. If required, decompose into team intensities \lambda_H(u),\lambda_A(u).
- 4. Compute cumulative intensity(s): \mu=\int_{t_0}^{t_0+\tau}\lambda(u)du and/or \mu_H,\mu_A for teams.
- 5. Compute P_{\ge1}(\tau)=1-e^{-\mu} (combined) or P_{H\ge1}=1-e^{-\mu_H} for team-specific at-least-one (note these are not mutually exclusive).
- 6. For 'team scores next (first) within \tau', compute integral for first-event density: P_H^{\mathrm{first}}=\int_{0}^{\tau}\lambda_H(s) e^{-\int_{t_0}^{t_0+s}(\lambda_H(u)+\lambda_A(u))du} ds. For constant rates, use closed form.
- 7. Update intensities for live game events and recompute per step 4–6 as new information arrives.

## Numeric examples

```json
[
  {
    "setup": "Match at 82' (t_0=82). Forecast horizon \\tau=8 minutes (to 90'). Combined constant intensity estimate \\lambda=0.02 goals/min (1.8 goals/90).",
    "steps": "Compute \\mu=\\lambda\\tau=0.02*8=0.16. P_{\\ge1}=1-e^{-0.16}=1-0.85214379=0.1478562 ≈14.79%.",
    "expected": "Probability at least one goal in next 8 minutes ≈14.8%."
  },
  {
    "setup": "Same but team-specific rates: \\lambda_H=0.012, \\lambda_A=0.008 (sum 0.02). Probability home scores next within 8' (first-event formula, constant rates): P_H^{first}= (\\lambda_H/(\\lambda_H+\\lambda_A))*(1-e^{-(\\lambda_H+\\lambda_A)\\tau}) = (0.012/0.02)*(1-e^{-0.16})=0.6*0.1478562=0.0887137 ≈8.87%.",
    "steps": "Similarly away: 0.4*0.1478562=0.0591425 ≈5.91%.",
    "expected": "Probability 'home scores next within 8 minutes' ≈8.87%; 'away scores next' ≈5.91%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Football Goals Using the Negative Binomial Distribution", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/0266476021000016559", "doi": "10.1080/0266476021000016559", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Markov Chain Model for Football Match Outcomes", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coates, S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664763.2012.719331", "doi": "10.1080/02664763.2012.719331", "status": "pending_verification"}
- {"title": "A Poisson-Gamma model for predicting association football match outcomes", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/sim.1625", "doi": "10.1002/sim.1625", "status": "pending_verification"}
- {"title": "A model for temporal patterns of scoring in basketball and football", "doi": "", "status": "pending_verification"}
- {"title": "Reep, C., Benjamin, B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664766800000022", "doi": "10.1080/02664766800000022", "status": "pending_verification"}
- {"title": "Modeling goals in football: rules of thumb and the Poisson model", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.1997.10474013", "doi": "10.1080/01621459.1997.10474013", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }N(t)\\text{ be a goal-counting process. For interval }[t_0,t_0+\\tau],\\\\\n\\text{probability of at least one goal in next }\\tau\\text{ minutes: }P_{\\ge1}(\\tau)=1-\\exp\\left(-\\int_{t_0}^{t_0+\\tau}\\lambda(u)\\,du\\right).\\\\\n\\text{For constant rate }\\lambda:\\;P_{\\ge1}(\\tau)=1-e^{-\\lambda\\tau}.\\\\\n\\text{If focusing on a particular team (e.g., home), with intensity }\\lambda_H(u),\\;P_{\\text{home}\\ge1}(\\tau)=1-\\exp\\left(-\\int_{t_0}^{t_0+\\tau}\\lambda_H(u)\\,du\\right).",
    "formula_name": "Goal in Next X Minutes — Exponential Waiting Time / NHPP Hazard Model"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{let}lambda(t)=lambda_0\\cdotg(t\\alpha\\beta)\\text{betheinstantaneousgoalrate.}\\\\p(n(t)\\geq1)&=1-\\exp(-int_0^tlambda(t)\\dt)\\\\\\text{where}g(t)&=frac{\\beta^{\\alpha}}{\\gamma(\\alpha)}t^{\\alpha-1}e^{-\\betat}\\quad\\text{(gammapdfshapeforintensitymodulation)}\\end{aligned}",
      "openai/gpt-5-mini": "\\text{let}n(t)\\text{beagoal-countingprocess.forinterval}[t_0t_0+\\tau]\\\\\\text{probabilityofatleastonegoalinnext}\\tau\\text{minutes:}p_{\\ge1}(\\tau)=1-\\exp(-int_{t_0}^{t_0+\\tau}lambda(u)\\du).\\\\\\text{forconstantrate}lambda:\\p_{\\ge1}(\\tau)=1-e^{-lambda\\tau}.\\\\\\text{iffocusingonaparticularteam(e.g.home)withintensity}lambda_h(u)\\p_{\\text{home}\\ge1}(\\tau)=1-\\exp(-int_{t_0}^{t_0+\\tau}lambda_h(u)\\du)."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "t",
        "u03b1",
        "u03b2",
        "u03bb_0"
      ],
      "openai/gpt-5-mini": [
        "\\tau",
        "lambda(u)",
        "lambda_h(u)lambda_a(u)",
        "n(t)",
        "p_{\\ge1}(\\tau)",
        "t_0"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/0266476021000016559",
        "10.1080/02664763.2012.719331",
        "amarkovchainmodelforfootballmatchoutcomes",
        "authors",
        "dixonm.j.&coatess.",
        "doi",
        "https://doi.org/10.1080/0266476021000016559",
        "https://doi.org/10.1080/02664763.2012.719331",
        "modelingfootballgoalsusingthenegativebinomialdistribution",
        "pollardg.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/sim.1625",
        "10.1080/01621459.1997.10474013",
        "10.1080/02664766800000022",
        "amodelfortemporalpatternsofscoringinbasketballandfootball",
        "apoisson-gammamodelforpredictingassociationfootballmatchoutcomes",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1002/sim.1625",
        "https://doi.org/10.1080/01621459.1997.10474013",
        "https://doi.org/10.1080/02664766800000022(historicalcontext)",
        "karlisd.ntzoufrasi.",
        "modelinggoalsinfootball:rulesofthumbandthepoissonmodel",
        "reepc.benjaminb.",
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
      "qwen/qwen3.7-flash": "Approximately 18.1% chance of a goal in the next 10 minutes.",
      "openai/gpt-5-mini": "Probability 'home scores next within 8 minutes' ≈8.87%; 'away scores next' ≈5.91%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


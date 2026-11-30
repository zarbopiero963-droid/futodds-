# 211 — No More Goals Market — Poisson/Nonhomogeneous Poisson Survival Model

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Let }N(t)\text{ be the number of goals scored in the remainder of the match (from current time }t_0\text{ to full time }T).\\
\text{Assume a (possibly time-inhomogeneous) Poisson process with intensity }\lambda(u),\;u\in[t_0,T].\\
\text{Then }P(\text{No more goals in }[t_0,T])=P\{N(T)-N(t_0)=0\}=\exp\left(-\int_{t_0}^{T} \lambda(u)\,du\right).\\
\text{If we model constant instantaneous rate }\lambda\text{ over remaining time }\Delta=t_R=T-t_0:\\
P_{\mathrm{no\;goal}}=\exp\left(-\lambda\,\Delta\right).
$$

## Derivation

1. For a Poisson process with cumulative intensity (compensator) \Lambda(t)=\int_{0}^{t}\lambda(u)\,du, the increment N(T)-N(t_0) is Poisson distributed with mean \Lambda(T)-\Lambda(t_0)=\int_{t_0}^{T}\lambda(u)\,du.\\
2. The probability of zero events in that interval is the mass at zero of a Poisson(\mu) random variable with \mu=\int_{t_0}^{T}\lambda(u)\,du, hence P\{0\}=e^{-\mu}.\\
3. For constant \lambda over the remainder, \mu=\lambda\Delta and P_{\mathrm{no\;goal}}=e^{-\lambda\Delta}.\\
4. If goals for each team are modelled as independent Poisson processes with intensities \lambda_H(u),\lambda_A(u), the combined intensity is \lambda(u)=\lambda_H(u)+\lambda_A(u), and the same formula applies.

## Variables

```json
[
  {
    "name": "t_0",
    "meaning": "current match time (time since match start)",
    "unit": "minutes"
  },
  {
    "name": "T",
    "meaning": "end of match time (e.g., 90+ stoppage)",
    "unit": "minutes"
  },
  {
    "name": "t_R",
    "meaning": "remaining time T - t_0",
    "unit": "minutes"
  },
  {
    "name": "\\lambda(u)",
    "meaning": "instantaneous goal intensity at time u (combined both teams)",
    "unit": "goals per minute"
  },
  {
    "name": "\\lambda",
    "meaning": "constant approximate intensity over remaining time",
    "unit": "goals per minute"
  },
  {
    "name": "\\Delta",
    "meaning": "remaining time = T - t_0",
    "unit": "minutes"
  },
  {
    "name": "N(t)",
    "meaning": "count of goals scored up to time t",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. Acquire current match time t_0 and set T (90 or including estimated stoppage time).
- 2. Choose intensity model form: constant \lambda, piecewise-constant, parametric time trend, or nonparametric (splines).
- 3. If using pre-match/team priors, combine pre-match expected goals (xG) into prior for \lambda_H(u),\lambda_A(u) and sum to get \lambda(u).
- 4. Compute the cumulative intensity over remaining time: \mu=\int_{t_0}^{T}\lambda(u)\,du. For constant \lambda, \mu=\lambda\Delta.
- 5. Evaluate probability of no goals: P_no = exp(-\mu).
- 6. If market-implied odds exist, calibrate \lambda or prior hyperparameters by minimizing discrepancy (e.g., likelihood or scoring rule) between implied and model probabilities.
- 7. For live application, update \lambda(u) to incorporate in-match events (red cards, substitutions) via multiplicative factors or updated covariates and recompute.

## Numeric examples

```json
[
  {
    "setup": "Match at 75' (t_0=75), T=90, remaining \\Delta=15 min. Pre-match calibrated combined intensity \\lambda=0.012 goals/min (≈1.08 goals/90min).",
    "steps": "Compute \\mu=\\lambda\\Delta=0.012*15=0.18. Then P_no=exp(-0.18)=0.835270... ≈ 0.8353 (83.53%).",
    "expected": "Probability of no more goals ≈ 0.8353. Implied fair decimal odds = 1 / 0.8353 ≈ 1.197."
  },
  {
    "setup": "Same match but a red card increases intensity by 50% for remaining time: \\lambda'=1.5*0.012=0.018.",
    "steps": "\\mu'=0.018*15=0.27. P_no'=exp(-0.27)=0.7634 ≈76.34%.",
    "expected": "P_no drops to ~0.7634; odds ≈1.31."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Soccer Match Results", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Carling A, Williams A", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461390701255585", "doi": "10.1080/17461390701255585", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "In-play betting markets for association football", "doi": "", "status": "pending_verification"}
- {"title": "Fershtman D, Guttman J", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11123-011-0245-8", "doi": "10.1007/s11123-011-0245-8", "status": "pending_verification"}
- {"title": "On the use of Poisson models for the occurrence of football goals", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J. and Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.1997.10474013", "doi": "10.1080/01621459.1997.10474013", "status": "pending_verification"}
- {"title": "Statistical Modelling of Association Football Match Scores: an Extended Model and an Evaluation", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/sim.1625", "doi": "10.1002/sim.1625", "status": "pending_verification"}
- {"title": "Hawkes processes in finance: A review", "doi": "", "status": "pending_verification"}
- {"title": "Bacry, E., Mastromatteo, I., Muzy, J.-F.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.physa.2015.02.008", "doi": "10.1016/j.physa.2015.02.008", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\begin{aligned}\n&\\text{Let } S(t) \\text{ be the survival function (probability of no further goals) at time } t. \\\\\n&\\text{Given current score } (h, a) \\text{ at time } t, \\text{ and remaining time } \\tau = T_{total} - t. \\\\\n&\\text{Assume goal rates } \\lambda_h(\\tau) \\text{ and } \\lambda_a(\\tau) \\text{ depend on remaining time and score difference.} \\\\\n&P(\\text{NMG} | h, a, t) = \\exp\\left( - \\int_{t}^{T_{total}} (\\lambda_h(u) + \\lambda_a(u)) du \\right) \\\\\n&\\text{Simplified Constant Rate Model:} \\\\\n&P(\\text{NMG}) = e^{-(\\lambda_h + \\lambda_a)(T_{total} - t)}\n\\end{aligned}",
    "formula_name": "No More Goals (NMG) Survival Function"
  },
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }N(t)\\text{ be the number of goals scored in the remainder of the match (from current time }t_0\\text{ to full time }T).\\\\\n\\text{Assume a (possibly time-inhomogeneous) Poisson process with intensity }\\lambda(u),\\;u\\in[t_0,T].\\\\\n\\text{Then }P(\\text{No more goals in }[t_0,T])=P\\{N(T)-N(t_0)=0\\}=\\exp\\left(-\\int_{t_0}^{T} \\lambda(u)\\,du\\right).\\\\\n\\text{If we model constant instantaneous rate }\\lambda\\text{ over remaining time }\\Delta=t_R=T-t_0:\\\\\nP_{\\mathrm{no\\;goal}}=\\exp\\left(-\\lambda\\,\\Delta\\right).",
    "formula_name": "No More Goals Market — Poisson/Nonhomogeneous Poisson Survival Model"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{let}s(t)\\text{bethesurvivalfunction(probabilityofnofurthergoals)attime}t.\\\\&\\text{givencurrentscore}(ha)\\text{attime}t\\text{andremainingtime}\\tau=t_{total}-t.\\\\&\\text{assumegoalrates}lambda_h(\\tau)\\text{and}lambda_a(\\tau)\\text{dependonremainingtimeandscoredifference.}\\\\&p(\\text{nmg}|hat)=\\exp(-int_{t}^{t_{total}}(lambda_h(u)+lambda_a(u))du)\\\\&\\text{simplifiedconstantratemodel:}\\\\&p(\\text{nmg})=e^{-(lambda_h+lambda_a)(t_{total}-t)}\\end{aligned}",
      "openai/gpt-5-mini": "\\text{let}n(t)\\text{bethenumberofgoalsscoredintheremainderofthematch(fromcurrenttime}t_0\\text{tofulltime}t).\\\\\\text{assumea(possiblytime-inhomogeneous)poissonprocesswithintensity}lambda(u)\\u\\in[t_0t].\\\\\\text{then}p(\\text{nomoregoalsin}[t_0t])=p\\{n(t)-n(t_0)=0\\}=\\exp(-int_{t_0}^{t}lambda(u)\\du).\\\\\\text{ifwemodelconstantinstantaneousrate}lambda\\text{overremainingtime}\\delta=t_r=t-t_0:\\\\p_{\\mathrm{no\\goal}}=\\exp(-lambda\\\\delta)."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\tau$",
        "$lambda$",
        "$lambda_hlambda_a$",
        "$t$",
        "$t_{total}$"
      ],
      "openai/gpt-5-mini": [
        "\\delta",
        "lambda",
        "lambda(u)",
        "n(t)",
        "t",
        "t_0",
        "t_r"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11123-011-0245-8",
        "10.1080/17461390701255585",
        "authors",
        "carlingawilliamsa",
        "doi",
        "fershtmandguttmanj",
        "https://link.springer.com/article/10.1007/s11123-011-0245-8",
        "https://www.tandfonline.com/doi/abs/10.1080/17461390701255585",
        "in-playbettingmarketsforassociationfootball",
        "statisticalmodelsforsoccermatchresults",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/sim.1625",
        "10.1016/j.physa.2015.02.008",
        "10.1080/01621459.1997.10474013",
        "authors",
        "bacrye.mastromatteoi.muzyj.-f.",
        "dixonm.j.andcoless.g.",
        "doi",
        "hawkesprocessesinfinance:areview",
        "https://doi.org/10.1002/sim.1625",
        "https://doi.org/10.1016/j.physa.2015.02.008",
        "https://doi.org/10.1080/01621459.1997.10474013",
        "karlisd.ntzoufrasi.",
        "ontheuseofpoissonmodelsfortheoccurrenceoffootballgoals",
        "statisticalmodellingofassociationfootballmatchscores:anextendedmodelandanevaluation",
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
      "qwen/qwen3.7-flash": "0.3679 (36.8% chance of no more goals)",
      "openai/gpt-5-mini": "P_no drops to ~0.7634; odds ≈1.31."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


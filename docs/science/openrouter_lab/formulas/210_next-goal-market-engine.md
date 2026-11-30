# 210 — Next Goal Market Engine (Conditional Hazard Model from Point Process)

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Let }T^+\text{ be time of next goal after current time }t_0.\\
\text{Conditional hazard for team }i:\quad h_i(u\mid\mathcal{F}_{t_0})=\lambda_i(t_0+u\mid\mathcal{F}_{t_0}),\;u>0.\\
\text{Survival for no goal in }(t_0,t_0+u):\quad S(u)=\exp\Big(-\sum_{i\in\{H,A\}}\int_0^u \lambda_i(t_0+s)\,ds\Big).\\
\text{Density of next-goal occurring at }t_0+u\text{ by team }i: 
 f_i(u)=h_i(u)S(u).\\
\text{Probability next goal is by team }i:\quad P_i=\int_0^{T_{rem}} f_i(u)\,du=\int_0^{T_{rem}} \lambda_i(t_0+u)\exp\Big(-\sum_j\int_0^u \lambda_j(t_0+s)ds\Big) du.\\
\text{If rates are approximately constant over small window }\delta:\quad P_i\approx \frac{\lambda_i(t_0)}{\lambda_H(t_0)+\lambda_A(t_0)}\cdot\big(1-\exp(-\delta(\lambda_H+\lambda_A))\big),\\ \text{and conditional on a goal happening before full-time, }P_i^{\mathrm{cond}}\approx \frac{\lambda_i(t_0)}{\lambda_H(t_0)+\lambda_A(t_0)}.
$$

## Derivation

1. Start from two competing NHPPs for teams H and A with instantaneous intensities \lambda_H(t),\lambda_A(t). After time t_0, the next event time of either process is the minimum of the two point processes.\\
2. For competing hazards, the joint survival that no team scores in (t_0,t_0+u) is S(u)=exp(-\int_0^u (\lambda_H(t_0+s)+\lambda_A(t_0+s)) ds).\\
3. The cause-specific density for team i is f_i(u)=\lambda_i(t_0+u)S(u). Integrating f_i over u in [0,T_rem] yields the unconditional probability that team i scores next before match end.\\
4. When the time until next goal is conditioned on the event "a goal occurs before T_rem", normalize by the total probability of at least one goal: P_i^{cond}=P_i / (1-S(T_rem)).\\
5. Under small-window constant-rate approximation, competing exponential clocks give memoryless property and direct ratio of instantaneous rates as the probability of being the next scorer conditional on an imminent goal, producing the simplified formula in equation_latex.

## Variables

```json
[
  {
    "name": "t_0",
    "meaning": "current elapsed match time",
    "unit": "minutes"
  },
  {
    "name": "T_{rem}",
    "meaning": "remaining time until match end (T-t_0)",
    "unit": "minutes"
  },
  {
    "name": "u",
    "meaning": "horizon after t_0 till potential next goal",
    "unit": "minutes"
  },
  {
    "name": "\\lambda_i(t)",
    "meaning": "instantaneous goal intensity for team i at absolute time t",
    "unit": "goals per minute"
  },
  {
    "name": "h_i(u|\\mathcal{F}_{t_0})",
    "meaning": "cause-specific hazard for team i at delay u given history",
    "unit": "per minute"
  },
  {
    "name": "S(u)",
    "meaning": "survival probability of no goals in (t_0,t_0+u)",
    "unit": "dimensionless"
  },
  {
    "name": "f_i(u)",
    "meaning": "density of next goal at t_0+u by team i",
    "unit": "per minute"
  },
  {
    "name": "P_i",
    "meaning": "probability team i scores next before full-time (unconditional)",
    "unit": "dimensionless"
  },
  {
    "name": "P_i^{cond}",
    "meaning": "probability team i is next scorer, conditional that a goal occurs before full-time",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. At current time t_0, estimate instantaneous rates \lambda_H(t_0) and \lambda_A(t_0) using the Goal Probability Engine updating for live covariates (slot 209).
- 2. Choose integration grid u_1...u_M over [0,T_rem] (adaptive spacing near zero), with step sizes small enough to capture rate variations.
- 3. For each grid point u_k compute total cumulative intensity C(u_k)=\sum_j\int_0^{u_k} \lambda_j(t_0+s) ds (numerical quadrature).
- 4. Compute S(u_k)=exp(-C(u_k)) and f_i(u_k)=\lambda_i(t_0+u_k) S(u_k).
- 5. Integrate f_i over u to obtain P_i via numerical integration (trapezoid or Simpson).
- 6. Optionally compute conditional probability P_i^{cond}=P_i/(1-S(T_rem)).
- 7. Map P_i to market probabilities for "next goal team" and prices; apply calibration if required.
- 8. Recompute as live time advances or significant events (cards, substitutions) update \lambda_i(t).

## Numeric examples

```json
[
  {
    "setup": "Live at t_0=70' with 20' remaining. Instantaneous rates estimated: \\lambda_H(70)=0.015 goals/min, \\lambda_A(70)=0.010 goals/min. Assume constant rates over remaining time for approximation.",
    "steps": "1. Total rate = 0.025/min. 2. Probability at least one goal before full-time: 1 - exp(-0.025*20)=1 - exp(-0.5)=1 - 0.60653 = 0.39347. 3. Unconditional probability next goal by home: P_H = \\int_0^{20} 0.015 e^{-0.025 u} du = 0.015*(1 - e^{-0.5})/0.025 = 0.015*(0.39347)/0.025 = 0.23608. 4. Similarly P_A = 0.010*(0.39347)/0.025 = 0.15739. 5. Conditional on a goal happening before full-time, P_H^{cond}=0.23608/0.39347=0.6, P_A^{cond}=0.4.",
    "expected": "Unconditional next-goal probabilities: Home ~0.236, Away ~0.157. Conditional on a goal occurring: Home 0.6, Away 0.4."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Using Statistical Learning to Forecast Goals in Soccer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Raftery, A. E., Goulet, K., & May, H.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/09332480.2012.697698", "doi": "10.1080/09332480.2012.697698", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Competing risks and cause-specific hazards in point processes", "authors": "Aalen, Øksendal, others (general theory)", "year": 2008, "doi": "10.1007/978-0-387-75905-7", "url": "https://doi.org/10.1007/978-0-387-75905-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A dynamic model for the 'next goal' problem in soccer", "authors": "L. Constantini, F. Vuono (example literature applying hazard models to next-event prediction)", "year": 2016, "doi": "", "url": "(see related work using hazard rates in sports analytics)", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Self-exciting point processes in the analysis of football matches", "authors": "A. Mohler et al.", "year": 2015, "doi": "10.1016/j.ssp.2014.12.012", "url": "https://doi.org/10.1016/j.ssp.2014.12.012", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }T^+\\text{ be time of next goal after current time }t_0.\\\\\n\\text{Conditional hazard for team }i:\\quad h_i(u\\mid\\mathcal{F}_{t_0})=\\lambda_i(t_0+u\\mid\\mathcal{F}_{t_0}),\\;u>0.\\\\\n\\text{Survival for no goal in }(t_0,t_0+u):\\quad S(u)=\\exp\\Big(-\\sum_{i\\in\\{H,A\\}}\\int_0^u \\lambda_i(t_0+s)\\,ds\\Big).\\\\\n\\text{Density of next-goal occurring at }t_0+u\\text{ by team }i: \n f_i(u)=h_i(u)S(u).\\\\\n\\text{Probability next goal is by team }i:\\quad P_i=\\int_0^{T_{rem}} f_i(u)\\,du=\\int_0^{T_{rem}} \\lambda_i(t_0+u)\\exp\\Big(-\\sum_j\\int_0^u \\lambda_j(t_0+s)ds\\Big) du.\\\\\n\\text{If rates are approximately constant over small window }\\delta:\\quad P_i\\approx \\frac{\\lambda_i(t_0)}{\\lambda_H(t_0)+\\lambda_A(t_0)}\\cdot\\big(1-\\exp(-\\delta(\\lambda_H+\\lambda_A))\\big),\\\\ \\text{and conditional on a goal happening before full-time, }P_i^{\\mathrm{cond}}\\approx \\frac{\\lambda_i(t_0)}{\\lambda_H(t_0)+\\lambda_A(t_0)}.",
    "formula_name": "Next Goal Market Engine (Conditional Hazard Model from Point Process)"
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
      "qwen/qwen3.7-flash": "p(\\text{next}=h\\midt)=frac{lambda_h(t)}{lambda_h(t)+lambda_a(t)}",
      "openai/gpt-5-mini": "\\text{let}t^+\\text{betimeofnextgoalaftercurrenttime}t_0.\\\\\\text{conditionalhazardforteam}i:\\quadh_i(u\\mid\\mathcal{f}_{t_0})=lambda_i(t_0+u\\mid\\mathcal{f}_{t_0})\\u>0.\\\\\\text{survivalfornogoalin}(t_0t_0+u):\\quads(u)=\\exp\\big(-sum_{i\\in\\{ha\\}}int_0^ulambda_i(t_0+s)\\ds\\big).\\\\\\text{densityofnext-goaloccurringat}t_0+u\\text{byteam}i:f_i(u)=h_i(u)s(u).\\\\\\text{probabilitynextgoalisbyteam}i:\\quadp_i=int_0^{t_{rem}}f_i(u)\\du=int_0^{t_{rem}}lambda_i(t_0+u)\\exp\\big(-sum_jint_0^ulambda_j(t_0+s)ds\\big)du.\\\\\\text{ifratesareapproximatelyconstantoversmallwindow}\\delta:\\quadp_i\\approxfrac{lambda_i(t_0)}{lambda_h(t_0)+lambda_a(t_0)}\\cdot\\big(1-\\exp(-\\delta(lambda_h+lambda_a))\\big)\\\\\\text{andconditionalonagoalhappeningbeforefull-time}p_i^{\\mathrm{cond}}\\approxfrac{lambda_i(t_0)}{lambda_h(t_0)+lambda_a(t_0)}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda_a(t)",
        "lambda_h(t)",
        "t"
      ],
      "openai/gpt-5-mini": [
        "f_i(u)",
        "h_i(u|\\mathcal{f}_{t_0})",
        "lambda_i(t)",
        "p_i",
        "p_i^{cond}",
        "s(u)",
        "t_0",
        "t_{rem}",
        "u"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/09332480.2012.697698",
        "authors",
        "doi",
        "https://doi.org/10.1080/09332480.2012.697698",
        "rafterya.e.gouletk.&mayh.",
        "title",
        "url",
        "usingstatisticallearningtoforecastgoalsinsoccer",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-0-387-75905-7",
        "10.1016/j.ssp.2014.12.012",
        "adynamicmodelforthe'nextgoal'probleminsoccer"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "≈ 61.7% probability home team scores next.",
      "openai/gpt-5-mini": "Unconditional next-goal probabilities: Home ~0.236, Away ~0.157. Conditional on a goal occurring: Home 0.6, Away 0.4."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 209 — Goal Probability Engine (Poisson–Heterogeneous Intensity Model with Covariates)

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{For team }i\in\{H,A\}:\quad N_i(t)\sim\text{NHPP}(\Lambda_i(0,t])\quad\text{with}\quad \lambda_i(t)=\mu_i(t)\,=\exp\big(\beta_{0,i}+\mathbf{x}_i(t)^T\boldsymbol{\beta}+\gamma_i g(t)\big),\\ 
\Lambda_i(0,t]=\int_0^t\lambda_i(u)\,du,\\ 
\Pr\{\text{exactly }k\text{ goals by team }i\text{ in }[0,T]\}=\frac{\Lambda_i(0,T)^k e^{-\Lambda_i(0,T)}}{k!}. 

\text{Match-level joint model (conditional independence given covariates): } 
\Pr\{N_H(T)=k_H,N_A(T)=k_A\}=\prod_{i\in\{H,A\}}\frac{\Lambda_i(0,T)^{k_i}e^{-\Lambda_i(0,T)}}{k_i!}.
$$

## Derivation

1. Start from the definition of a nonhomogeneous Poisson process (NHPP): increments on disjoint intervals are independent and for small dt, \Pr(N_i(t+dt)-N_i(t)=1)\approx\lambda_i(t)dt.\\
2. Model goal arrival intensity as a log-linear function of time-varying covariates and a baseline: \lambda_i(t)=\exp(\beta_{0,i}+\mathbf{x}_i(t)^T\boldsymbol{\beta}+\gamma_i g(t)). This ensures positivity and multiplicative effects.\\
3. The cumulative intensity over [0,T] is \Lambda_i(0,T)=\int_0^T\lambda_i(u)du. For NHPP, the count distribution is Poisson with mean \Lambda_i(0,T), giving the closed form in equation_latex.\\
4. For joint scores we assume conditional independence of team processes given covariates. This yields product of marginals. Correlation can be introduced via shared frailty Z: \lambda_i(t|Z)=Z\lambda_i(t), with Z>0 (e.g. Gamma), leading to bivariate negative binomial margins and covariance.\\
5. For market probabilities of match outcomes (1X2), sum over (k_H,k_A) with appropriate event indicator: e.g., \Pr(\text{Home win})=\sum_{k_H>k_A} \Pr(N_H=k_H,N_A=k_A). Approximate via numerical truncation.

## Variables

```json
[
  "name",
  "N_i(t)",
  "meaning",
  "count of goals scored by team i up to time t",
  "unit",
  "goals",
  "name",
  "i",
  "meaning",
  "team index (H=home, A=away)",
  "unit",
  "index",
  "name",
  "t",
  "meaning",
  "time since match start",
  "unit",
  "minutes or seconds",
  "name",
  "\\lambda_i(t)",
  "meaning",
  "instantaneous goal arrival intensity for team i",
  "unit",
  "goals per minute",
  "name",
  "\\Lambda_i(0,t)",
  "meaning",
  "cumulative intensity over [0,t]",
  "unit",
  "goals",
  "name",
  ", ",
  "name",
  "mathbf{x}_i(t)",
  "meaning",
  "vector of covariates (time-varying or static) for team i",
  "unit",
  "various",
  "name",
  "boldsymbol{beta}",
  "meaning",
  "coefficients for covariates",
  "unit",
  "per unit of covariate",
  "name",
  "gamma_i",
  "meaning",
  "coefficient for deterministic time feature g(t)",
  "unit",
  "per unit of g(t)",
  "name",
  "g(t)",
  "meaning",
  "deterministic time function (e.g., minute effect)",
  "unit",
  "dimensionless",
  "name",
  "Z",
  "meaning",
  "shared frailty (latent multiplicative factor)",
  "unit",
  "dimensionless"
]
```

## Theoretical algorithm

- 1. At current time t_0, estimate instantaneous rates lambda_H(t_0) and lambda_A(t_0) using the Goal Probability Engine updating for live covariates (slot 209).
- 2. Choose integration grid u_1...u_M over [0,T_rem] (adaptive spacing near zero), with step sizes small enough to capture rate variations.
- 3. For each grid point u_k compute total cumulative intensity C(u_k)=sum_jint_0^{u_k} lambda_j(t_0+s) ds (numerical quadrature).
- 4. Compute S(u_k)=exp(-C(u_k)) and f_i(u_k)=lambda_i(t_0+u_k) S(u_k).
- 5. Integrate f_i over u to obtain P_i via numerical integration (trapezoid or Simpson).
- 6. Optionally compute conditional probability P_i^{cond}=P_i/(1-S(T_rem)).
- 7. Map P_i to market probabilities for 
- next goal team" and prices; apply calibration if required.
- 8. Recompute as live time advances or significant events (cards, substitutions) update lambda_i(t).

## Numeric examples

```json
[
  {
    "setup": "Live at t_0=70' with 20' remaining. Instantaneous rates estimated: lambda_H(70)=0.015 goals/min, lambda_A(70)=0.010 goals/min. Assume constant rates over remaining time for approximation.",
    "steps": "1. Total rate = 0.025/min. 2. Probability at least one goal before full-time: 1 - exp(-0.025*20)=1 - exp(-0.5)=1 - 0.60653 = 0.39347. 3. Unconditional probability next goal by home: P_H = int_0^{20} 0.015 e^{-0.025 u} du = 0.015*(1 - e^{-0.5})/0.025 = 0.015*(0.39347)/0.025 = 0.23608. 4. Similarly P_A = 0.010*(0.39347)/0.025 = 0.15739. 5. Conditional on a goal happening before full-time, P_H^{cond}=0.23608/0.39347=0.6, P_A^{cond}=0.4.",
    "expected": "Unconditional next-goal probabilities: Home ~0.236, Away ~0.157. Conditional on a goal occurring: Home 0.6, Away 0.4."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Effect of Defensive Correlations on the Poisson Distribution of Football Goals", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9884.00066", "doi": "10.1111/1467-9884.00066", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Competing risks and cause-specific hazards in point processes", "doi": "", "status": "pending_verification"}
- {"title": "Aalen, Øksendal, others (general theory)", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-75905-7", "doi": "10.1007/978-0-387-75905-7", "status": "pending_verification"}
- {"title": "A dynamic model for the 'next goal' problem in soccer", "doi": "", "status": "pending_verification"}
- {"title": "L. Constantini, F. Vuono (example literature applying hazard models to next-event prediction)", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "(see related work using hazard rates in sports analytics)", "doi": "", "status": "pending_verification"}
- {"title": "Self-exciting point processes in the analysis of football matches", "doi": "", "status": "pending_verification"}
- {"title": "A. Mohler et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.ssp.2014.12.012", "doi": "10.1016/j.ssp.2014.12.012", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{For team }i\\in\\{H,A\\}:\\quad N_i(t)\\sim\\text{NHPP}(\\Lambda_i(0,t])\\quad\\text{with}\\quad \\lambda_i(t)=\\mu_i(t)\\,=\\exp\\big(\\beta_{0,i}+\\mathbf{x}_i(t)^T\\boldsymbol{\\beta}+\\gamma_i g(t)\\big),\\\\ \n\\Lambda_i(0,t]=\\int_0^t\\lambda_i(u)\\,du,\\\\ \n\\Pr\\{\\text{exactly }k\\text{ goals by team }i\\text{ in }[0,T]\\}=\\frac{\\Lambda_i(0,T)^k e^{-\\Lambda_i(0,T)}}{k!}. \n\n\\text{Match-level joint model (conditional independence given covariates): } \n\\Pr\\{N_H(T)=k_H,N_A(T)=k_A\\}=\\prod_{i\\in\\{H,A\\}}\\frac{\\Lambda_i(0,T)^{k_i}e^{-\\Lambda_i(0,T)}}{k_i!}.",
    "formula_name": "Goal Probability Engine (Poisson–Heterogeneous Intensity Model with Covariates)"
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
      "qwen/qwen3.7-flash": "p(x=iy=j)=frac{\\alpha^{|i-j|}\\cdotfrac{e^{-lambda_h}lambda_h^i}{i!}\\cdotfrac{e^{-lambda_a}lambda_a^j}{j!}}{z}",
      "openai/gpt-5-mini": "\\text{forteam}i\\in\\{ha\\}:\\quadn_i(t)\\sim\\text{nhpp}(lambda_i(0t])\\quad\\text{with}\\quadlambda_i(t)=mu_i(t)\\=\\exp\\big(\\beta_{0i}+\\mathbf{x}_i(t)^t\\boldsymbol{\\beta}+\\gamma_ig(t)\\big)\\\\lambda_i(0t]=int_0^tlambda_i(u)\\du\\\\\\pr\\{\\text{exactly}k\\text{goalsbyteam}i\\text{in}[0t]\\}=frac{lambda_i(0t)^ke^{-lambda_i(0t)}}{k!}.\\text{match-leveljointmodel(conditionalindependencegivencovariates):}\\pr\\{n_h(t)=k_hn_a(t)=k_a\\}=\\prod_{i\\in\\{ha\\}}frac{lambda_i(0t)^{k_i}e^{-lambda_i(0t)}}{k_i!}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda_a",
        "lambda_h",
        "z",
        "α"
      ],
      "openai/gpt-5-mini": [
        "",
        "boldsymbol{beta}",
        "coefficientfordeterministictimefeatureg(t)",
        "coefficientsforcovariates",
        "countofgoalsscoredbyteamiuptotimet",
        "cumulativeintensityover[0t]",
        "deterministictimefunction(e.g.minuteeffect)",
        "dimensionless",
        "g(t)",
        "gamma_i",
        "goals",
        "goalsperminute",
        "i",
        "index",
        "instantaneousgoalarrivalintensityforteami",
        "lambda_i(0t)",
        "lambda_i(t)",
        "mathbf{x}_i(t)",
        "meaning",
        "minutesorseconds",
        "n_i(t)",
        "name",
        "perunitofcovariate",
        "perunitofg(t)",
        "sharedfrailty(latentmultiplicativefactor)",
        "t",
        "teamindex(h=homea=away)",
        "timesincematchstart",
        "unit",
        "various",
        "vectorofcovariates(time-varyingorstatic)forteami",
        "z"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1111/1467-9884.00066",
        "authors",
        "dixonm.j.&coless.g.",
        "doi",
        "https://doi.org/10.1111/1467-9884.00066",
        "theeffectofdefensivecorrelationsonthepoissondistributionoffootballgoals",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "(seerelatedworkusinghazardratesinsportsanalytics)",
        "10.1007/978-0-387-75905-7",
        "10.1016/j.ssp.2014.12.012",
        "a.mohleretal.",
        "aalenøksendalothers(generaltheory)",
        "adynamicmodelforthe'nextgoal'probleminsoccer",
        "authors",
        "competingrisksandcause-specifichazardsinpointprocesses",
        "doi",
        "https://doi.org/10.1007/978-0-387-75905-7",
        "https://doi.org/10.1016/j.ssp.2014.12.012",
        "l.constantinif.vuono(exampleliteratureapplyinghazardmodelstonext-eventprediction)",
        "self-excitingpointprocessesintheanalysisoffootballmatches",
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
      "qwen/qwen3.7-flash": "≈ 8.5% probability for exact 2-1 scoreline.",
      "openai/gpt-5-mini": "Unconditional next-goal probabilities: Home ~0.236, Away ~0.157. Conditional on a goal occurring: Home 0.6, Away 0.4."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


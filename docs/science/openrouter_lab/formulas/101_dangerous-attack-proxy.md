# 101 — Dangerous Attack Proxy (DAP) — Markov Pressure Index

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{DAP}(t) = \sum_{s\in S} w_s(t)\,\Pr\big(A_{s}(t)\mid H(t)\big) \; ,\\
\Pr\big(A_{s}(t)\mid H(t)\big) = 1 - \prod_{k=0}^{K_s-1} \big(1 - p_{s,k}(t)\big) \\
\text{with } p_{s,k}(t) = \sigma\Big(\alpha_s + \beta_s\,x_{s,k}(t) + \gamma_s\,\Delta x_{s,k}(t)\Big) \\
\sigma(u) = \frac{1}{1+e^{-u}} 

$$

## Derivation

1. Objective: construct a scalar index DAP(t) representing instantaneous "dangerous attack" pressure from all attacking states/regions S, using a Markovian decomposition of attacking sequences.\\
2. Let S be a finite set of tactical states (e.g. zone+phase). Each state s emits a sequence of K_s independent attempt slots indexed k=0..K_s-1 within a short time window around t. We model the event A_s(t) = "at least one dangerous attempt from state s within window" as the complement of no-attempt across its K_s slots:\\
\Pr(A_s(t)\mid H(t)) = 1 - \prod_{k=0}^{K_s-1} [1 - p_{s,k}(t)].\\
3. The slot probability p_{s,k}(t) is parameterised by a logistic link of covariates x_{s,k}(t) (intensity features) and their short-term differences \Delta x_{s,k}(t) to capture momentum; leading to p_{s,k}(t)=\sigma(\alpha_s+\beta_s x_{s,k}(t)+\gamma_s\Delta x_{s,k}(t)).\\
4. The overall DAP(t) aggregates per-state probabilities with weights w_s(t) reflecting value of an attack from s (e.g. expected goal probability, positional vulnerability), yielding DAP(t)=\sum_s w_s(t)\Pr(A_s(t)\mid H(t)).\\
5. This construction is Markovian in the sense that covariates x_{s,k}(t) and their increments are computed from a Markov state H(t) summarising match state at time t (possession, location, recent events), and the conditional independence across short attempt slots is a simplifying Markovian locality assumption.


## Variables

```json
[
  {
    "name": "DAP(t)",
    "meaning": "Dangerous Attack Proxy index at time t (scalar)",
    "unit": "unitless (probability-weighted score)"
  },
  {
    "name": "S",
    "meaning": "finite set of attacking states or zones",
    "unit": "categorical set"
  },
  {
    "name": "w_s(t)",
    "meaning": "weight for state s at time t (value of an attack from s)",
    "unit": "unitless (probability or expected scoring contribution)"
  },
  {
    "name": "A_s(t)",
    "meaning": "event \"at least one dangerous attempt from state s in time window around t\"",
    "unit": "boolean/event"
  },
  {
    "name": "K_s",
    "meaning": "number of micro-attempt slots modelled for state s within the window",
    "unit": "count"
  },
  {
    "name": "p_{s,k}(t)",
    "meaning": "probability of a dangerous attempt in micro-slot k for state s at time t",
    "unit": "probability [0,1]"
  },
  {
    "name": "x_{s,k}(t)",
    "meaning": "covariate vector (or scalar) for slot k of state s at time t (e.g. distance, pressure, possession time)",
    "unit": "depends on covariate (m, s, counts)"
  },
  {
    "name": "\\Delta x_{s,k}(t)",
    "meaning": "short-term change (momentum) of covariate: x_{s,k}(t)-x_{s,k-1}(t)",
    "unit": "same as x"
  },
  {
    "name": "\\alpha_s,\\beta_s,\\gamma_s",
    "meaning": "state-specific logistic parameters (intercept, covariate weight, momentum weight)",
    "unit": "unitless"
  },
  {
    "name": "\\sigma(\\cdot)",
    "meaning": "logistic sigmoid link function",
    "unit": "maps real->(0,1)"
  },
  {
    "name": "H(t)",
    "meaning": "history / Markovian summary of match up to time t used to compute covariates",
    "unit": "structured data (categorical, continuous)"
  }
]
```

## Theoretical algorithm

- 1. Define state space S (e.g. pitch zones × possession team × phase).
- 2. Choose temporal window length \tau and micro-slot count K_s for each s (K_s corresponds to temporal discretisation inside \tau).
- 3. Define covariates x_{s,k}(t) and compute momentum \Delta x_{s,k}(t) from H(t).
- 4. Estimate parameters (\alpha_s,\beta_s,\gamma_s) from historical labelled events (dangerous attempts) using maximum likelihood or Bayesian estimation with regularisation; if data scarce, pool across similar s via hierarchical priors.
- 5. Choose or estimate weights w_s(t) (e.g. expected goal value e(s) from historical shot maps; normalise if required).
- 6. For each state s compute p_{s,k}(t)=\sigma(\alpha_s+\beta_s x_{s,k}(t)+\gamma_s\Delta x_{s,k}(t)) for k=0..K_s-1.
- 7. Compute \Pr(A_s(t)\mid H(t)) = 1 - \prod_{k=0}^{K_s-1} (1-p_{s,k}(t)).
- 8. Aggregate DAP(t)=\sum_s w_s(t)\Pr(A_s(t)\mid H(t)).
- 9. Calibrate scale (optional): map DAP(t) to desired range (e.g. 0..1) using monotone transform fitted to historical frequency of dangerous events.
- 10. Monitor and re-estimate parameters periodically; for LIVE use online updating (e.g. Bayesian sequential updating).

## Numeric examples

```json
[
  {
    "setup": "Two-state simplified pitch: S={s1,s2}. For t, choose K_{s1}=3, K_{s2}=2. Weights w_{s1}=0.6, w_{s2}=0.4. Parameters: \\alpha_{s1}=-2, \\beta_{s1}=1.5, \\gamma_{s1}=0.8; \\alpha_{s2}=-1, \\beta_{s2}=1.0, \\gamma_{s2}=0.2. Covariate scalars for slots: x_{s1} = [0.5,0.6,0.8]; \\Delta x_{s1} = [0.1,0.0,0.2]; x_{s2}=[0.4,0.7]; \\Delta x_{s2}=[0.0,0.3].",
    "steps": "Compute linear predictors and p's:\nFor s1,k0: u=-2 +1.5*0.5 +0.8*0.1 = -2 +0.75 +0.08 = -1.17 => p=\\sigma(-1.17)=0.237\nk1: u=-2 +1.5*0.6 +0.8*0.0 = -2 +0.9 +0 = -1.1 => p=0.249\nk2: u=-2 +1.5*0.8 +0.8*0.2 = -2 +1.2 +0.16 = -0.64 => p=0.346\nPr(A_{s1}) = 1 - (1-0.237)(1-0.249)(1-0.346) = 1 - 0.763*0.751*0.654 = 1 - 0.374 = 0.626\nFor s2,k0: u=-1 +1.0*0.4 +0.2*0.0 = -1 +0.4 = -0.6 => p=0.354\nk1: u=-1 +1.0*0.7 +0.2*0.3 = -1 +0.7 +0.06 = -0.24 => p=0.440\nPr(A_{s2}) = 1 - (1-0.354)(1-0.440) = 1 - 0.646*0.560 = 1 - 0.362 = 0.638\nAggregate: DAP = 0.6*0.626 + 0.4*0.638 = 0.3756 + 0.2552 = 0.6308.",
    "expected": "DAP(t) ≈ 0.631 (unitless)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Soccer Match Dynamics Using Markov Chains", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Bazargan, N.", "doi": "", "status": "pending_verification"}
- {"title": "Zhang, Y.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.2019.1583888", "doi": "10.1080/01621459.2019.1583888", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Predicting dangerous play using event and tracking data in football", "authors": "Representative composite of methods (methodological lineage)", "year": 2018, "doi": "", "url": "NOTE: No single canonical DOI; combine hazard/probability modelling literature below", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Statistical models in sports: a review", "authors": "M. G. Nevill, et al.", "year": 2017, "doi": "10.1007/s00184-017-0645-6", "url": "https://doi.org/10.1007/s00184-017-0645-6", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Point processes for events in sport with applications to football", "authors": "R. Muller, et al.", "year": 2017, "doi": "10.1080/01621459.2017.1281499", "url": "https://doi.org/10.1080/01621459.2017.1281499", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On modelling multivariate binary data using Ising models", "authors": "A. P. D. van den Broek", "year": 2015, "doi": "10.1214/15-STS526", "url": "https://doi.org/10.1214/15-STS526", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Regression models and life-tables", "authors": "D. R. Cox", "year": 1972, "doi": "10.2307/2985181", "url": "https://doi.org/10.2307/2985181", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{DAP}(t) = \\sum_{s\\in S} w_s(t)\\,\\Pr\\big(A_{s}(t)\\mid H(t)\\big) \\; ,\\\\\n\\Pr\\big(A_{s}(t)\\mid H(t)\\big) = 1 - \\prod_{k=0}^{K_s-1} \\big(1 - p_{s,k}(t)\\big) \\\\\n\\text{with } p_{s,k}(t) = \\sigma\\Big(\\alpha_s + \\beta_s\\,x_{s,k}(t) + \\gamma_s\\,\\Delta x_{s,k}(t)\\Big) \\\\\n\\sigma(u) = \\frac{1}{1+e^{-u}} \n",
    "formula_name": "Dangerous Attack Proxy (DAP) — Markov Pressure Index"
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
      "qwen/qwen3.7-flash": "\\mathcal{a}_t=frac{lambda_t}{mu_t+\\gamma}\\cdot(1-e^{-\\beta\\cdotv_t})\\cdot\\phi_{\\text{pressure}}(t)",
      "openai/gpt-5-mini": "\\text{dap}(t)=sum_{s\\ins}w_s(t)\\\\pr\\big(a_{s}(t)\\midh(t)\\big)\\\\\\\\pr\\big(a_{s}(t)\\midh(t)\\big)=1-\\prod_{k=0}^{k_s-1}\\big(1-p_{sk}(t)\\big)\\\\\\text{with}p_{sk}(t)=sigma\\big(\\alpha_s+\\beta_s\\x_{sk}(t)+\\gamma_s\\\\deltax_{sk}(t)\\big)\\\\sigma(u)=frac{1}{1+e^{-u}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\beta$",
        "$\\gamma$",
        "$\\mathcal{a}_t$",
        "$\\phi_{\\text{pressure}}(t)$",
        "$lambda_t$",
        "$mu_t$",
        "$v_t$"
      ],
      "openai/gpt-5-mini": [
        "\\alpha_s\\beta_s\\gamma_s",
        "\\deltax_{sk}(t)",
        "a_s(t)",
        "dap(t)",
        "h(t)",
        "k_s",
        "p_{sk}(t)",
        "s",
        "sigma(\\cdot)",
        "w_s(t)",
        "x_{sk}(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/01621459.2019.1583888",
        "authors",
        "bazargann.",
        "doi",
        "https://doi.org/10.1080/01621459.2019.1583888",
        "modelingsoccermatchdynamicsusingmarkovchains",
        "title",
        "url",
        "year",
        "zhangy."
      ],
      "openai/gpt-5-mini": [
        "10.1007/s00184-017-0645-6",
        "10.1080/01621459.2017.1281499",
        "10.1214/15-sts526",
        "10.2307/2985181",
        "predictingdangerousplayusingeventandtrackingdatainfootball"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "0.67",
      "openai/gpt-5-mini": "DAP(t) ≈ 0.631 (unitless)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


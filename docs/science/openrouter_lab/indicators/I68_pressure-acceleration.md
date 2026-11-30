# I68 — Pressure Acceleration (PA)

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\mathrm{PA}_t \;=\; \frac{P_t - P_{t-1}}{\Delta t} \;=\; \frac{1}{\Delta t}\Big(\;\frac{\sum_{i\in S_t} w_{i,t} \cdot b_{i,t}}{\sum_{i\in S_t} w_{i,t}} \; - \; \frac{\sum_{i\in S_{t-1}} w_{i,t-1} \cdot b_{i,t-1}}{\sum_{i\in S_{t-1}} w_{i,t-1}}\Big),
$$

## Derivation

1. Define instantaneous pressure proxy P_t as a weighted mean of basic pressure signals b_{i,t}:\\
\quad P_t = \frac{\sum_{i\in S_t} w_{i,t} b_{i,t}}{\sum_{i\in S_t} w_{i,t}}.\\
2. Pressure acceleration is the time derivative (finite difference) of P_t:\\
\quad \mathrm{PA}_t = \frac{P_t - P_{t-1}}{\Delta t}.\\
3. Substitute P_t and P_{t-1} gives the explicit expression above.\\
4. For continuous-time modelling, with P(t)=E_w[b(t)], PA(t)=dP/dt = E_w[db/dt]+Cov_w\left(b, d(\log w)/dt\right), where E_w[\cdot] is a weight-normalized expectation and Cov_w is the weight-normalized covariance. This follows by differentiating P(t)=\frac{\int w(t)x(t)\,d\mu}{\int w(t)\,d\mu} and using quotient rule.

## Variables

```json
[
  {
    "name": "PA_t",
    "meaning": "Pressure acceleration at time t (time-normalized change of proxy)",
    "unit": "units of pressure per second (or per unit \\Delta t)"
  },
  {
    "name": "P_t",
    "meaning": "Aggregate pressure proxy at time t (weighted average of basic pressure signals)",
    "unit": "same as b_{i,t}"
  },
  {
    "name": "b_{i,t}",
    "meaning": "Basic pressure signal from component i at time t (e.g., pressure estimate from sensor/market microstructure feature)",
    "unit": "pressure units (instrument-specific)"
  },
  {
    "name": "w_{i,t}",
    "meaning": "Nonnegative weight for component i at time t (importance, reliability, liquidity, volume)",
    "unit": "dimensionless"
  },
  {
    "name": "S_t",
    "meaning": "Index set of active components at time t",
    "unit": "index set"
  },
  {
    "name": "\\Delta t",
    "meaning": "Time interval between t-1 and t",
    "unit": "seconds (or minutes)"
  },
  {
    "name": "\\mu",
    "meaning": "Underlying measure for continuous components (if applicable)",
    "unit": "measure"
  }
]
```

## Theoretical algorithm

- 1. Choose basic components S_t and decide b_{i,t} definitions (sensors, microstructure signals, model outputs).
- 2. Determine weights w_{i,t} (e.g., volume, inverse variance, recency exponential). Normalize or ensure denominator > \epsilon.
- 3. Compute weighted aggregate P_t = \sum_i w_{i,t} b_{i,t} / \sum_i w_{i,t}.
- 4. Optionally apply temporal smoothing to P_t (e.g., exponential moving average with half-life h) to reduce noise.
- 5. Compute finite-difference PA_t = (P_t - P_{t-1})/\Delta t. For live streams choose \Delta t consistent with sampling cadence.
- 6. For statistical interpretation compute confidence intervals for PA_t by propagating variance of b_{i,t}, using Var(P_t) = \sum_i (w_i/\sum w)^2 Var(b_i) + cross-terms if correlated.
- 7. For decision rules, threshold PA_t against significance levels obtained from the variance or historical quantiles.
- 8. Log PA_t with component contributions for explainability; optionally backtest on labeled events.

## Numeric examples

```json
[
  {
    "setup": "Three components S={1,2,3}; \\Delta t=1s. At t-1: b_{1}=2.0, b_{2}=1.5, b_{3}=3.0; w_{1}=10, w_{2}=5, w_{3}=0 (inactive). At t: b_{1}=2.4, b_{2}=1.45, b_{3}=3.1; w_{1}=9, w_{2}=6, w_{3}=1.",
    "steps": "Compute P_{t-1} = (10*2.0 + 5*1.5 + 0*3.0)/(10+5+0)= (20+7.5)/15 = 27.5/15 = 1.8333. P_t = (9*2.4 + 6*1.45 + 1*3.1)/(9+6+1) = (21.6 + 8.7 + 3.1)/16 = 33.4/16 = 2.0875. Then PA_t = (2.0875 - 1.8333)/1s = 0.25417 (pressure units per second).",
    "expected": "PA_t \\approx 0.2542 units/s, indicating accelerating pressure upwards."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Nonparametric Estimation of Intensity Functions for Point Processes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Rabinowitz, N.C.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/ss/1009210528", "doi": "10.1214/ss/1009210528", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/euclid.ss/1009210528", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Football Match Outcomes with Real-Time In-Play Data", "doi": "", "status": "pending_verification"}
- {"title": "Avenhaus, M., Bornkamp, B., & Hothorn, L.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10463-020-00778-5", "doi": "10.1007/s10463-020-00778-5", "status": "pending_verification"}
- {"title": "Weighted averages and their derivatives in time", "authors": "Standard mathematical analysis texts (derivation follows quotient rule)", "year": 1965, "doi": "", "url": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Signal Differencing, Noise Amplification and Smoothing", "authors": "J. W. Tukey (classical concepts)", "year": 1977, "doi": "", "url": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "On the propagation of variance in weighted means", "authors": "Various; applied statistics references", "year": 1990, "doi": "", "url": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\mathrm{PA}_t \\;=\\; \\frac{P_t - P_{t-1}}{\\Delta t} \\;=\\; \\frac{1}{\\Delta t}\\Big(\\;\\frac{\\sum_{i\\in S_t} w_{i,t} \\cdot b_{i,t}}{\\sum_{i\\in S_t} w_{i,t}} \\; - \\; \\frac{\\sum_{i\\in S_{t-1}} w_{i,t-1} \\cdot b_{i,t-1}}{\\sum_{i\\in S_{t-1}} w_{i,t-1}}\\Big),",
    "formula_name": "Pressure Acceleration (PA)"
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
      "qwen/qwen3.7-flash": "a_p(t)=frac{d}{dt}lambda(t)\\approxfrac{lambda(t_k)-lambda(t_{k-1})}{\\deltat}\\quadlambda(t)=sum_{i:t_i\\leqt}k_h(t-t_i)",
      "openai/gpt-5-mini": "\\mathrm{pa}_t\\=\\frac{p_t-p_{t-1}}{\\deltat}\\=\\frac{1}{\\deltat}\\big(\\frac{sum_{i\\ins_t}w_{it}\\cdotb_{it}}{sum_{i\\ins_t}w_{it}}\\-\\frac{sum_{i\\ins_{t-1}}w_{it-1}\\cdotb_{it-1}}{sum_{i\\ins_{t-1}}w_{it-1}}\\big)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "a_p(t)",
        "h",
        "k(\\cdot)",
        "lambda(t)",
        "t"
      ],
      "openai/gpt-5-mini": [
        "\\deltat",
        "b_{it}",
        "mu",
        "p_t",
        "pa_t",
        "s_t",
        "w_{it}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10463-020-00778-5",
        "10.1214/ss/1009210528",
        "authors",
        "avenhausm.bornkampb.&hothornl.",
        "doi",
        "https://link.springer.com/article/10.1007/s10463-020-00778-5",
        "https://projecteuclid.org/euclid.ss/1009210528",
        "modellingfootballmatchoutcomeswithreal-timein-playdata",
        "nonparametricestimationofintensityfunctionsforpointprocesses",
        "rabinowitzn.c.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "onthepropagationofvarianceinweightedmeans",
        "signaldifferencingnoiseamplificationandsmoothing",
        "weightedaveragesandtheirderivativesintime"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "A_P \\approx 0.0156 events/min^2, indicating steady pressure buildup.",
      "openai/gpt-5-mini": "PA_t \\approx 0.2542 units/s, indicating accelerating pressure upwards."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


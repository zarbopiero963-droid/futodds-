# I01 — Pressure Index (PI)

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle PI_t = \frac{\sum_{i=1}^{N_t} w_i \cdot x_{i,t}}{\sum_{i=1}^{N_t} w_i} = \frac{\mathbf{w}_t^\top \mathbf{x}_t}{\mathbf{1}^\top \mathbf{w}_t},
$$

## Derivation

The Pressure Index (PI) is derived as a normalized weighted sum of instantaneous pressure-contributing quantities on a per-time basis. Let x_{i,t} be the i-th pressure-contributing raw feature at time t, and w_i its weight reflecting magnitude and relative importance. The normalized sum ensures PI_t is a convex combination when weights are nonnegative. Starting point: \n\n1) Unnormalized pressure: P^{(raw)}_t = \sum_{i=1}^{N_t} w_i x_{i,t}. \n2) Normalization by total weight: PI_t = P^{(raw)}_t / \sum_{i=1}^{N_t} w_i. \n\nIf weights are time-varying and may include a decay kernel K(\tau) to incorporate recency, generalize: \n\displaystyle PI_t = \frac{\sum_{i=1}^{N} \sum_{\tau=0}^{T-1} w_{i,\tau} x_{i,t-\tau}}{\sum_{i=1}^{N} \sum_{\tau=0}^{T-1} w_{i,\tau}} , \quad w_{i,\tau} = \alpha_i K(\tau;\lambda_i), where K(\tau;\lambda)=e^{-\lambda \tau}.\n\nThis yields the time-decayed weighted average form used in continuous monitoring.

## Variables

```json
[
  "name",
  "PI_t",
  "meaning",
  "Pressure Index at time t (normalized scalar)",
  "unit",
  "dimensionless",
  "name",
  "x_{i,t}",
  "meaning",
  "i-th pressure-contributing raw variable at time t",
  "unit",
  "variable-specific (e.g., goals per minute, shot attempts per minute)",
  "name",
  "w_i",
  "meaning",
  "static weight for feature i reflecting importance and scale",
  "unit",
  "same as 1/x units to make numerator dimensionless, typically dimensionless scaling factor",
  "name",
  "N_t",
  "meaning",
  "number of active features at time t",
  "unit",
  "count",
  "name",
  "\\mathbf{w}_t",
  "meaning",
  "vector of weights at time t (if time-varying)",
  "unit",
  "dimensionless",
  "name",
  "K(\\tau;\\lambda)",
  "meaning",
  "decay kernel with parameter \\lambda applied to lag \\tau",
  "unit",
  "dimensionless",
  "name",
  "alpha_i",
  "meaning",
  "base amplitude scaling for feature i when using kernel",
  "unit",
  "dimensionless",
  "}\n      ],\n      ",
  "name",
  "T",
  "role",
  "lookback window length (integer)",
  "typical_range",
  "5 to 300 time-steps depending on granularity",
  "name",
  "K(tau)",
  "role",
  "kernel shape",
  "typical_range",
  "exponential, gaussian, or rectangular; parameterized by lambda or sigma",
  "name",
  "scaling constants",
  "role",
  "to nonlinearly transform raw features (e.g., log, sqrt)",
  "typical_range",
  "positive real; chosen per feature"
]
```

## Theoretical algorithm

- 1. Select raw features {x_{i,t}} that represent pressure (e.g., shot attempts, entries, possession time near goal).
- 2. Preprocess each feature: transform to comparable scale (z-score, min–max, or domain-specific scaling).
- 3. Choose weights w_i based on domain knowledge or estimate via supervised learning (see dependencies). If time decay is desired, choose kernel K(tau;lambda_i) and compute w_{i,tau}=alpha_i K(tau;lambda_i).
- 4. For each time t, compute numerator S_t = sum_{i,tau} w_{i,tau} x_{i,t-tau} over the chosen lookback T.
- 5. Compute normalization Z_t = sum_{i,tau} w_{i,tau}. If Z_t=0, apply fallback (e.g., PI_t=0 or previous PI).
- 6. Compute PI_t = S_t / Z_t.
- 7. Optionally map PI_t through a nonlinear monotonic link (e.g., logistic) for bounded interpretation.
- 8. Quantify uncertainty: propagate measurement variances via Var(PI_t)=frac{sum w_{i,tau}^2 Var(x_{i,t-tau})}{(sum w_{i,tau})^2} under independent-noise assumption.

## Numeric examples

```json
[
  {
    "setup": "3 features sampled per minute: x1=shots_on_target/min, x2=final-third_entries/min, x3=possession_in_scoring_zone_fraction. Choose static weights w=[2,1,1]. No decay, T=1.",
    "steps": "At time t the observed x_t=[0.1, 0.5, 0.3]. Compute numerator S=2*0.1+1*0.5+1*0.3=0.2+0.5+0.3=1.0. Z=2+1+1=4. PI=1.0/4=0.25.",
    "expected": "PI_t = 0.25 (dimensionless). If transform to 0-100 scale, PI=25."
  },
  {
    "setup": "Same features with exponential decay over T=3 minutes, lambda=1 per minute, alpha_i=w_i. Past values x_{t-1}=[0.05,0.4,0.2], x_{t-2}=[0.0,0.6,0.1].",
    "steps": "Compute K(0)=1, K(1)=e^{-1}=0.3679, K(2)=e^{-2}=0.1353. Weighted numerator S=sum_i alpha_i( K(0)x_{i,t}+K(1)x_{i,t-1}+K(2)x_{i,t-2}). For i=1:2*(1*0.1+0.3679*0.05+0.1353*0)=2*(0.1+0.018395+0)=0.23679. i=2:1*(0.5+0.3679*0.4+0.1353*0.6)=0.5+0.14716+0.08118=0.72834. i=3:1*(0.3+0.3679*0.2+0.1353*0.1)=0.3+0.07358+0.01353=0.38711. Total S=0.23679+0.72834+0.38711=1.35224. Z=sum_i alpha_i(1+K(1)+K(2))= (2+1+1)*(1+0.3679+0.1353) but weights differ: for i=1 Z1=2*(1+0.3679+0.1353)=2*1.5032=3.0064; for i=2,3 Z2=Z3=1.5032. Total Z=3.0064+1.5032+1.5032=6.0128. PI=1.35224/6.0128=0.2249.",
    "expected": "PI_t approx 0.225."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals and the Measurement of Soccer Performance", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Bartlett, M., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/24704067.2017.1380325", "doi": "10.1080/24704067.2017.1380325", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "On combining expert opinions", "doi": "", "status": "pending_verification"}
- {"title": "H. Raiffa and R. Schlaifer", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "classic subjective probability literature; weight aggregation background", "doi": "", "status": "pending_verification"}
- {"title": "Weighted averages for combining forecasts", "doi": "", "status": "pending_verification"}
- {"title": "A. Timmermann", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0167-2789(06)23002-9", "doi": "10.1016/S0167-2789(06)23002-9", "status": "pending_verification"}
- {"title": "Exponential smoothing: Some recent developments", "doi": "", "status": "pending_verification"}
- {"title": "R. J. Hyndman et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/wics.54", "doi": "10.1002/wics.54", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle PI_t = \\frac{\\sum_{i=1}^{N_t} w_i \\cdot x_{i,t}}{\\sum_{i=1}^{N_t} w_i} = \\frac{\\mathbf{w}_t^\\top \\mathbf{x}_t}{\\mathbf{1}^\\top \\mathbf{w}_t},",
    "formula_name": "Pressure Index (PI)"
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
      "qwen/qwen3.7-flash": "pi_t=frac{sum_{k=0}^{k}w_k\\cdot(g_{t-k}-ga_{t-k})}{\\sqrt{sum_{k=0}^{k}w_k^2\\cdotsigma^2_{diff}}}",
      "openai/gpt-5-mini": "\\displaystylepi_t=frac{sum_{i=1}^{n_t}w_i\\cdotx_{it}}{sum_{i=1}^{n_t}w_i}=frac{\\mathbf{w}_t^\\top\\mathbf{x}_t}{\\mathbf{1}^\\top\\mathbf{w}_t}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "g_{t-k}",
        "ga_{t-k}",
        "pi_t",
        "sigma_{diff}",
        "w_k"
      ],
      "openai/gpt-5-mini": [
        "5to300time-stepsdependingongranularity",
        "\\mathbf{w}_t",
        "alpha_i",
        "baseamplitudescalingforfeatureiwhenusingkernel",
        "count",
        "decaykernelwithparameterlambdaappliedtolag\\tau",
        "dimensionless",
        "exponentialgaussianorrectangularparameterizedbylambdaorsigma",
        "i-thpressure-contributingrawvariableattimet",
        "k(\\taulambda)",
        "k(tau)",
        "kernelshape",
        "lookbackwindowlength(integer)",
        "meaning",
        "n_t",
        "name",
        "numberofactivefeaturesattimet",
        "pi_t",
        "positiverealchosenperfeature",
        "pressureindexattimet(normalizedscalar)",
        "role",
        "sameas1/xunitstomakenumeratordimensionlesstypicallydimensionlessscalingfactor",
        "scalingconstants",
        "staticweightforfeatureireflectingimportanceandscale",
        "t",
        "tononlinearlytransformrawfeatures(e.g.logsqrt)",
        "typical_range",
        "unit",
        "variable-specific(e.g.goalsperminuteshotattemptsperminute)",
        "vectorofweightsattimet(iftime-varying)",
        "w_i",
        "x_{it}",
        "}]"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/24704067.2017.1380325",
        "authors",
        "bartlettm.etal.",
        "doi",
        "expectedgoalsandthemeasurementofsoccerperformance",
        "https://www.tandfonline.com/doi/full/10.1080/24704067.2017.1380325",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/wics.54",
        "10.1016/s0167-2789(06)23002-9",
        "a.timmermann",
        "authors",
        "classicsubjectiveprobabilityliteratureweightaggregationbackground",
        "doi",
        "exponentialsmoothing:somerecentdevelopments",
        "h.raiffaandr.schlaifer",
        "https://doi.org/10.1002/wics.54",
        "https://doi.org/10.1016/s0167-2789(06)23002-9",
        "oncombiningexpertopinions",
        "r.j.hyndmanetal.",
        "title",
        "url",
        "weightedaveragesforcombiningforecasts",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "PI_t \\approx 1.02 (moderate positive pressure)",
      "openai/gpt-5-mini": "PI_t approx 0.225."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


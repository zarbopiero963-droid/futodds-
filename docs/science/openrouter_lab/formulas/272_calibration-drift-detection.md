# 272 — Calibration Drift Detection via Sequential Brier Score and CUSUM on Reliability Diagrams

- Family: `MATH_CALCULATION`
- Category: Calibrazione delle probabilità
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{For each forecast instance }i:\quad b_i = (p_i - y_i)^2. \\
\text{Compute rolling mean Brier score over window }W:\quad \bar{B}_t = \frac{1}{W}\sum_{i=t-W+1}^t b_i. \\
\text{Reference (baseline) Brier }B_0\text{ and variance }\sigma_{B}^2\text{ estimated from calibration period.} \\
\text{CUSUM statistic (one-sided for deterioration): } S_t = \max\left(0, S_{t-1} + \frac{\bar{B}_t - (B_0 + k)}{\sigma_B}\right), \quad S_0=0. \\
\text{Signal alarm if } S_t \geq h. \\
\text{Equivalently, apply CUSUM to reliability bias within probability bins }j:\quad r_{j,t} = \hat{y}_{j,t} - \bar{p}_{j,t}, \text{ and } S_{j,t}=\max\left(0,S_{j,t-1}+\frac{r_{j,t}-(r_{j,0}+k_j)}{\sigma_{r_j}}\right).
$$

## Derivation

1. Define forecast p_i\in[0,1] and observed outcome y_i\in\{0,1\}. Brier score per-instance: b_i=(p_i-y_i)^2. (Squared error proper scoring rule; see references.) \\
2. Over a sliding window W, the empirical mean Brier approximates expected calibration+refinement: \bar{B}_t=\tfrac{1}{W}\sum_{i=t-W+1}^t b_i. Under stationarity (no drift) E[\bar{B}_t]=B_0 and Var(\bar{B}_t)=\sigma_B^2/W_{\mathrm{eff}} where W_{\mathrm{eff}} accounts for serial dependence. \\
3. To detect upward drift (worse calibration or sharpness), employ one-sided standardized CUSUM: S_t=max(0,S_{t-1}+ (\bar{B}_t-(B_0+k))/\sigma_B ). This is the discrete form of Page's CUSUM where increments are standardized log-likelihood ratios approximated by normalized differences for Gaussian approx. Threshold h is selected to control average run length (ARL) to false alarm via established CUSUM ARL approximations (see sources).\\
4. When calibration drift is localized in probability-space, partition forecasts into J bins (reliability diagram). For bin j at time t, with n_{j,t} samples in window, empirical reliability \hat{y}_{j,t}=\frac{1}{n_{j,t}}\sum y_i and mean forecast \bar{p}_{j,t}=\frac{1}{n_{j,t}}\sum p_i. Define bin bias r_{j,t}=\hat{y}_{j,t}-\bar{p}_{j,t}. Use CUSUM on r_{j,t} with normalization by estimated standard deviation \sigma_{r_j}=\sqrt{\frac{\hat{p}_{j,t}(1-\hat{p}_{j,t})}{n_{j,t}}+\epsilon}\ to detect systematic deviations. \\
5. Relationship between Brier and bin-level biases: Brier decomposes as \mathbb{E}\left[(p-y)^2\right]=\mathbb{E}[(p-\mathbb{E}[y\mid p])^2]+\mathbb{E}[\mathbb{V}(y\mid p)], showing bias (miscalibration) contributes to Brier. Hence increases in \bar{B}_t driven by r_{j,t} across bins. \\
6. Control parameters (k,h) chosen from desired ARL_{0} and detection delay properties using CUSUM design equations: for Gaussian increments with mean shift \delta, approximate ARL and ADD formulas in Page (1954) and subsequent work (see sources).

## Variables

```json
[
  {
    "name": "p_i",
    "meaning": "Predicted probability for instance i",
    "unit": "dimensionless (0..1)"
  },
  {
    "name": "y_i",
    "meaning": "Observed binary outcome for instance i",
    "unit": "binary {0,1}"
  },
  {
    "name": "b_i",
    "meaning": "Per-instance Brier score (squared error)",
    "unit": "dimensionless"
  },
  {
    "name": "\\bar{B}_t",
    "meaning": "Rolling mean Brier score at time t over window W",
    "unit": "dimensionless"
  },
  {
    "name": "B_0",
    "meaning": "Reference (baseline) expected Brier score estimated from calibration period",
    "unit": "dimensionless"
  },
  {
    "name": "\\sigma_B",
    "meaning": "Standard deviation of \\bar{B}_t under no-drift",
    "unit": "dimensionless"
  },
  {
    "name": "S_t",
    "meaning": "CUSUM statistic at time t (one-sided for upward shifts)",
    "unit": "dimensionless"
  },
  {
    "name": "W",
    "meaning": "Window length (number of instances) for rolling statistics",
    "unit": "instances"
  },
  {
    "name": "J",
    "meaning": "Number of bins for reliability diagram",
    "unit": "integer"
  },
  {
    "name": "n_{j,t}",
    "meaning": "Number of instances in bin j within window at time t",
    "unit": "instances"
  },
  {
    "name": "\\hat{y}_{j,t}",
    "meaning": "Empirical event rate in bin j at time t",
    "unit": "dimensionless (0..1)"
  },
  {
    "name": "\\bar{p}_{j,t}",
    "meaning": "Mean predicted probability in bin j at time t",
    "unit": "dimensionless (0..1)"
  },
  {
    "name": "r_{j,t}",
    "meaning": "Bin bias (reliability) for bin j",
    "unit": "dimensionless"
  },
  {
    "name": "k, k_j",
    "meaning": "Allowance / reference value (drift detectable size) in normalized units for CUSUM",
    "unit": "dimensionless"
  },
  {
    "name": "h",
    "meaning": "CUSUM alarm threshold",
    "unit": "dimensionless"
  },
  {
    "name": "\\epsilon",
    "meaning": "Small regularizer to avoid zero variance",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Select baseline (calibration) period of length N_0 where model is assumed well-calibrated. Compute B_0 = \frac{1}{N_0}\sum_{i=1}^{N_0}(p_i-y_i)^2 and estimate variance Var_B via sample variance or time-series corrected estimator.
- 2. Choose window length W, bin count J, and CUSUM parameters k and h based on desired ARL (false alarm rate) and expected detectable shift size.
- 3. For each new instance i arriving in time order, compute b_i=(p_i-y_i)^2 and update rolling mean \bar{B}_t over last W instances (or use exponential weighting variant).
- 4. Standardize increment: d_t = (\bar{B}_t-(B_0+k))/\sigma_B. Update CUSUM: S_t = max(0, S_{t-1}+d_t).
- 5. If S_t >= h, raise calibration drift alarm; optionally record t_alarm and reset S_t to 0 or use headstart policies for continuous surveillance.
- 6. Concurrently, aggregate instances in current window into J bins. For each bin j compute n_{j,t}, \bar{p}_{j,t}, \hat{y}_{j,t}, r_{j,t}=\hat{y}_{j,t}-\bar{p}_{j,t}, and estimated standard error \sigma_{r_j}=\sqrt{\hat{p}_{j,t}(1-\hat{p}_{j,t})/n_{j,t}+\epsilon}.
- 7. For each bin j, update bin-level CUSUM S_{j,t} = max(0, S_{j,t-1} + (r_{j,t}-(r_{j,0}+k_j))/\sigma_{r_j}). Raise localized alarm if S_{j,t} >= h_j to identify where miscalibration occurs.
- 8. On alarm, perform diagnostic: inspect reliability diagram evolution, run bootstrap to estimate significance, and if confirmed, trigger recalibration (e.g., isotonic regression, Platt scaling) or model update.
- 9. Re-estimate baseline B_0 and \sigma_B periodically or after confirmed distributional shift to avoid model starvation.

## Numeric examples

```json
[
  {
    "setup": "Baseline: N_0=5000 instances; compute B_0=0.16 and sample std of per-instance b_i is s_b=0.40. Use W=200, approximate \\sigma_B = s_b/\\sqrt{W}=0.40/\\sqrt{200}=0.0283. Choose k=0.5*0.05=0.025 (detect a 0.05 absolute increase in Brier), so k expressed in same units as \\bar{B}_t is 0.025. Set h=5 (standardized units).",
    "steps": "At time t, compute \\bar{B}_t over last W=200. Suppose at some t, \\bar{B}_t=0.195 (increase of 0.035 above B_0). Compute d_t=(0.195-(0.16+0.025))/0.0283 = (0.195-0.185)/0.0283 = 0.010/0.0283=0.353. If prior S_{t-1}=4.8, then S_t = max(0,4.8+0.353)=5.153 >= h, so alarm triggered.",
    "expected": "Alarm indicates Brier increased by about 0.035; CUSUM detected sustained increase given chosen k/h. Bin-level checks should be performed to localize miscalibration."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Process Control for Monitoring Quality Improvement", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Montgomery DC", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781119476498", "doi": "10.1002/9781119476498", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Monitoring the Performance of Prediction Models", "doi": "", "status": "pending_verification"}
- {"title": "Steyerberg EW", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-91397-8", "doi": "10.1007/978-3-319-91397-8", "status": "pending_verification"}
- {"title": "Detection of Abrupt Changes: Theory and Application", "authors": "E. S. Page", "year": 1954, "doi": "", "url": "classic reference; Page, E. S. (1954) 'Continuous Inspection Schemes', Biometrika 41(1/2):100-115", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "On the decomposition of the Brier score", "authors": "J. T. Murphy", "year": 1973, "doi": "10.1175/1520-0450(1973)012", "url": "https://doi.org/10.1175/1520-0450(1973)012<0277:OTDOTB>2.0.CO;2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Statistical Process Control and the CUSUM", "authors": "A. Montgomery", "year": 2009, "doi": "", "url": "see Montgomery, D. C. (2009) 'Introduction to Statistical Quality Control', Chapter on CUSUM", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "A Bayesian Online Changepoint Detection", "authors": "R. P. Adams, D. J. C. MacKay", "year": 2007, "doi": "10.1142/S1793524507000136", "url": "https://doi.org/10.1142/S1793524507000136", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Monitoring the Calibration of Probabilistic Forecasts", "authors": "Gneiting, Raftery", "year": 2007, "doi": "10.1080/00031305.2007.10478980", "url": "https://doi.org/10.1080/00031305.2007.10478980", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{For each forecast instance }i:\\quad b_i = (p_i - y_i)^2. \\\\\n\\text{Compute rolling mean Brier score over window }W:\\quad \\bar{B}_t = \\frac{1}{W}\\sum_{i=t-W+1}^t b_i. \\\\\n\\text{Reference (baseline) Brier }B_0\\text{ and variance }\\sigma_{B}^2\\text{ estimated from calibration period.} \\\\\n\\text{CUSUM statistic (one-sided for deterioration): } S_t = \\max\\left(0, S_{t-1} + \\frac{\\bar{B}_t - (B_0 + k)}{\\sigma_B}\\right), \\quad S_0=0. \\\\\n\\text{Signal alarm if } S_t \\geq h. \\\\\n\\text{Equivalently, apply CUSUM to reliability bias within probability bins }j:\\quad r_{j,t} = \\hat{y}_{j,t} - \\bar{p}_{j,t}, \\text{ and } S_{j,t}=\\max\\left(0,S_{j,t-1}+\\frac{r_{j,t}-(r_{j,0}+k_j)}{\\sigma_{r_j}}\\right).",
    "formula_name": "Calibration Drift Detection via Sequential Brier Score and CUSUM on Reliability Diagrams"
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
      "qwen/qwen3.7-flash": "s_t=\\max(0s_{t-1}+x_t-k)",
      "openai/gpt-5-mini": "\\text{foreachforecastinstance}i:\\quadb_i=(p_i-y_i)^2.\\\\\\text{computerollingmeanbrierscoreoverwindow}w:\\quad\\bar{b}_t=frac{1}{w}sum_{i=t-w+1}^tb_i.\\\\\\text{reference(baseline)brier}b_0\\text{andvariance}sigma_{b}^2\\text{estimatedfromcalibrationperiod.}\\\\\\text{cusumstatistic(one-sidedfordeterioration):}s_t=\\max(0s_{t-1}+frac{\\bar{b}_t-(b_0+k)}{sigma_b})\\quads_0=0.\\\\\\text{signalalarmif}s_t\\geqh.\\\\\\text{equivalentlyapplycusumtoreliabilitybiaswithinprobabilitybins}j:\\quadr_{jt}=\\hat{y}_{jt}-\\bar{p}_{jt}\\text{and}s_{jt}=\\max(0s_{jt-1}+frac{r_{jt}-(r_{j0}+k_j)}{sigma_{r_j}})."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$h$",
        "$k$",
        "$mu_0$",
        "$s_t$",
        "$x_t$"
      ],
      "openai/gpt-5-mini": [
        "\\bar{b}_t",
        "\\bar{p}_{jt}",
        "\\epsilon",
        "\\hat{y}_{jt}",
        "b_0",
        "b_i",
        "h",
        "j",
        "kk_j",
        "n_{jt}",
        "p_i",
        "r_{jt}",
        "s_t",
        "sigma_b",
        "w",
        "y_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/9781119476498",
        "10.1007/978-3-319-91397-8",
        "authors",
        "doi",
        "https://doi.org/10.1002/9781119476498",
        "https://doi.org/10.1007/978-3-319-91397-8",
        "monitoringtheperformanceofpredictionmodels",
        "montgomerydc",
        "statisticalprocesscontrolformonitoringqualityimprovement",
        "steyerbergew",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1080/00031305.2007.10478980",
        "10.1142/s1793524507000136",
        "10.1175/1520-0450(1973)012<0277:otdotb>2.0.co2",
        "detectionofabruptchanges:theoryandapplication",
        "statisticalprocesscontrolandthecusum"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Accumulation continues until sum exceeds h.",
      "openai/gpt-5-mini": "Alarm indicates Brier increased by about 0.035; CUSUM detected sustained increase given chosen k/h. Bin-level checks should be performed to localize miscalibration."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


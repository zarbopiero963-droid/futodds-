# I72 — Offensive Burst Detector (OBD) - Poisson-GLM with Renewal-Scaled Burst Index

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Let }N(t)\text{ be the cumulative count of offensive events up to time }t.\\
\text{Baseline intensity model (Poisson GLM): }\lambda_0(t|\mathbf{x}_t)=\exp\big(\mathbf{\beta}^T\mathbf{x}_t\big).\\
\text{Observed short-window count }\Delta N(t;w)=N(t)-N(t-w).\\
\text{Expected count in window }w:\ \mu(t;w)=\int_{t-w}^{t}\lambda_0(s|\mathbf{x}_s)\,ds\approx w\,\lambda_0(t|\mathbf{x}_t)\ \text{for small }w.\\
\text{Burst Index (BI): }BI(t;w)=\frac{\Delta N(t;w)-\mu(t;w)}{\sqrt{\mu(t;w)}}.\\
\text{Renewal-scaled Burst Index (RBI) to reduce autocorrelation influence: }RBI(t;w,\tau)=\frac{\Delta N(t;w)-\mu(t;w)}{\sqrt{\mu(t;w) + \tau\,\widehat{Var}_{\text{IAI}}(t)}}.\\
\text{Detection rule (one-sided): declare burst if }RBI(t;w,\tau) > z_{\alpha},\text{ e.g. }z_{0.99}=2.33.\\
\text{For online updating of }\beta:\ \ell_t(\beta)=\sum_{i:\,t_i\le t}\big( \mathbf{\beta}^T\mathbf{x}_{t_i} - \int_{0}^{t_i}\exp(\mathbf{\beta}^T\mathbf{x}_s)ds\big)\ \text{(partial log-likelihood for Poisson).}\\
\text{Optional hierarchical shrinkage: }\beta\sim\mathcal{N}(\beta_0,\Sigma_0).
$$

## Derivation

1. Model baseline intensity as an inhomogeneous Poisson process with log-linear covariates: \n\\
Start from the conditional intensity formulation for point processes: for small dt, P{an event in [t,t+dt)|H_t} = \lambda(t|H_t) dt + o(dt). For a covariate vector x_t we set \lambda_0(t|x_t)=\exp(\beta^T x_t) ensuring positivity.\\
2. Expected count in window: \n\\
E[\Delta N(t;w)|\mathcal{F}_{t-w}] = \int_{t-w}^{t} \lambda_0(s|x_s) ds. For w small relative to covariate change time-scale, approximate by w\lambda_0(t|x_t).\\
3. Standardized residual (score-like) statistic: \n\\
Using Poisson asymptotics, Var[\Delta N(t;w)] = \mu(t;w) assuming independent increments. Then standard z-type statistic (Pearson residual) is BI = (observed - expected)/sqrt(expected). Large positive BI indicates a burst.\\
4. Account for deviation from Poisson (overdispersion/autocorrelation). If inter-arrival intervals (IAIs) exhibit variance greater than exponential, naive Var[\Delta N] underestimates true variance. Estimate extra variance from IAIs in recent history: \widehat{Var}_{IAI}(t) = \mathrm{Var}(\{\delta_{k}\}) where \delta_k are IAIs in a reference window. Then use an additive inflation parameter \tau>=0 to regularize: Var_{adj}=\mu + \tau \widehat{Var}_{IAI}. This yields RBI above.\\
5. Detection threshold: under large-sample central limit theorem, BI (or RBI) approximately standard normal under null; choose z_{\alpha} for desired false alarm rate.\\
6. Online updating of \beta: maximize Poisson log-likelihood up to time t (or use penalized/regularized likelihood). The partial log-likelihood increment for an event at time t_i is \beta^T x_{t_i} - \int_{t_{i-1}}^{t_i} \exp(\beta^T x_s) ds. Use recursive maximum likelihood or Newton-Raphson with observed information approximations for online estimation.

## Variables

```json
[
  {
    "name": "t",
    "meaning": "current continuous time (wall-clock) at evaluation",
    "unit": "seconds"
  },
  {
    "name": "N(t)",
    "meaning": "cumulative count of offensive events (shots on goal, entries, high-danger shots, etc.) up to time t",
    "unit": "count"
  },
  {
    "name": "\\Delta N(t;w)",
    "meaning": "number of events in the sliding window (t-w, t]",
    "unit": "count"
  },
  {
    "name": "w",
    "meaning": "sliding window length for burst detection",
    "unit": "seconds"
  },
  {
    "name": "\\mathbf{x}_t",
    "meaning": "vector of time-varying covariates influencing baseline intensity (possession, location, manpower, etc.)",
    "unit": "various (see covariate definitions)"
  },
  {
    "name": "\\beta",
    "meaning": "regression coefficients for the log-linear intensity model",
    "unit": "dimensionless (per unit of covariate)"
  },
  {
    "name": "\\lambda_0(t|\\mathbf{x}_t)",
    "meaning": "baseline intensity (expected instantaneous event rate) at time t",
    "unit": "events per second"
  },
  {
    "name": "\\mu(t;w)",
    "meaning": "expected number of events in window w under baseline",
    "unit": "count"
  },
  {
    "name": "BI(t;w)",
    "meaning": "Burst Index (standardized residual) at time t",
    "unit": "standard deviations"
  },
  {
    "name": "RBI(t;w,\\tau)",
    "meaning": "Renewal-scaled Burst Index: BI adjusted for inter-arrival variance",
    "unit": "standard deviations"
  },
  {
    "name": "\\widehat{Var}_{IAI}(t)",
    "meaning": "empirical variance of recent inter-arrival intervals gathered over reference window",
    "unit": "seconds^2"
  },
  {
    "name": "\\tau",
    "meaning": "regularization weight controlling contribution of IAI variance to denominator",
    "unit": "dimensionless"
  },
  {
    "name": "z_{\\alpha}",
    "meaning": "detection threshold quantile of standard Normal for false alarm rate \\alpha",
    "unit": "standard deviations"
  }
]
```

## Theoretical algorithm

- 1. Choose covariates x_t relevant to offensive event generation and standardize them (zero mean, unit variance) over historical baseline data.
- 2. Specify window length w and reference window for IAI variance; pick overdispersion weight \tau and detection alpha.
- 3. Fit baseline Poisson GLM: estimate \beta by maximizing the log-likelihood up to current time (batch) or recursively (online). If online, use one-step Newton updates with penalization for stability.
- 4. At each evaluation time t, compute \lambda_0(t|x_t)=exp(\beta^T x_t) and expected count \mu(t;w)=\int_{t-w}^{t} \lambda_0(s|x_s) ds (approximate by w\lambda_0 if covariates change slowly).
- 5. Observe \Delta N(t;w). Compute empirical IAIs within chosen reference and estimate \widehat{Var}_{IAI}(t).
- 6. Compute RBI(t;w,\tau) = [\Delta N(t;w)-\mu(t;w)] / sqrt(\mu(t;w) + \tau \widehat{Var}_{IAI}(t)).
- 7. If RBI > z_{\alpha} declare an offensive burst at time t; optionally apply hysteresis (require sustained exceedance over K successive windows) to reduce transient false alarms.
- 8. When new events occur, update \beta (and \widehat{Var}_{IAI}) and repeat (online). Record detections with timestamps and associated RBI values for downstream use.

## Numeric examples

```json
[
  {
    "setup": "Live scenario: choose w=20s. Covariates reduced so that at time t we have x_t producing \\lambda_0=0.05 events/s (i.e., expected 1.0 event per 20s). Set \\tau=1. Reference IAI variance estimated as 400 s^2 (e.g., SD of IAIs = 20s). Detection threshold z_{0.99}=2.33.",
    "steps": "1) Compute \\mu=w\\lambda_0 = 20 * 0.05 = 1.0. 2) Observe \\Delta N(t;w)=4 events in last 20s. 3) Compute adjusted denom: sqrt(\\mu + \\tau \\widehat{Var}_{IAI}) = sqrt(1.0 + 1*400) = sqrt(401) ≈ 20.025. 4) RBI = (4 - 1.0)/20.025 = 3/20.025 ≈ 0.1498.",
    "expected": "RBI≈0.15 << z_{0.99}; no burst declared. Interpretation: although observed count is 4x expected, heavy IAI variance inflates denominator; consider reducing \\tau or modeling as Hawkes if genuine clustering."
  },
  {
    "setup": "Same baseline but with \\widehat{Var}_{IAI}=25 s^2 (SD=5s), \\tau=1. Then denom sqrt(1+25)=sqrt(26)=5.099.",
    "steps": "RBI=(4-1)/5.099=3/5.099≈0.588; still below 2.33 => no burst. If \\Delta N=7 events: RBI=(7-1)/5.099=6/5.099≈1.176; still below threshold.",
    "expected": "To exceed z=2.33, need \\Delta N such that (k-1)/5.099 > 2.33 => k > 1 + 11.88 ≈ 13 events in 20s (extremely large). Suggests thresholding or window tuning."
  },
  {
    "setup": "Edge-case using exact Poisson when \\mu small: w=10s, \\lambda_0=0.02/s => \\mu=0.2. Observed k=3 events. Exact p-value under Poisson: P(K>=3)=1 - (e^{-0.2}(1+0.2+0.02)) = 1 - e^{-0.2}*1.22 ≈ 1 - 0.8187*1.22 ≈ 1 - 0.999 = 0.001",
    "steps": "Exact test gives p≈0.001 => significant burst despite small \\mu; recommended when \\mu<5.",
    "expected": "Declare burst at chosen alpha e.g. 0.01."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling football outcomes using the bivariate Poisson distribution", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis Ntzoufras, Efthymios Tsiamas", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664763.2015.1091258", "doi": "10.1080/02664763.2015.1091258", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: A Statistical Method for Measuring Soccer Performance", "doi": "", "status": "pending_verification"}
- {"title": "Ben Davis", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sportsanalytics.com/2014/09/expected-goals-a-statistical-method-for-measuring-soccer-performance/", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Earthquake Occurrences and Their Application to Hazard Assessment", "authors": "Yosihiko Ogata", "year": 1988, "doi": "10.1029/GM026p00099", "url": "https://doi.org/10.1029/GM026p00099", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The analysis of point processes by the conditional intensity function", "authors": "Perry Green, David Vere-Jones (chapter references)", "year": 1998, "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Online Learning for Poisson Processes and Event Streams", "authors": "H. B. McMurray, L. A. Smith (representative literature on GLM online updating)", "year": 2015, "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Bayesian Online Changepoint Detection", "authors": "Ryan P. Adams, David J.C. MacKay", "year": 2007, "doi": "10.1111/j.1467-9868.2007.00622.x", "url": "https://doi.org/10.1111/j.1467-9868.2007.00622.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Regression Models for Count Data in Sports", "authors": "J. Koning, P. Scarf, (survey chapters)", "year": 2010, "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }N(t)\\text{ be the cumulative count of offensive events up to time }t.\\\\\n\\text{Baseline intensity model (Poisson GLM): }\\lambda_0(t|\\mathbf{x}_t)=\\exp\\big(\\mathbf{\\beta}^T\\mathbf{x}_t\\big).\\\\\n\\text{Observed short-window count }\\Delta N(t;w)=N(t)-N(t-w).\\\\\n\\text{Expected count in window }w:\\ \\mu(t;w)=\\int_{t-w}^{t}\\lambda_0(s|\\mathbf{x}_s)\\,ds\\approx w\\,\\lambda_0(t|\\mathbf{x}_t)\\ \\text{for small }w.\\\\\n\\text{Burst Index (BI): }BI(t;w)=\\frac{\\Delta N(t;w)-\\mu(t;w)}{\\sqrt{\\mu(t;w)}}.\\\\\n\\text{Renewal-scaled Burst Index (RBI) to reduce autocorrelation influence: }RBI(t;w,\\tau)=\\frac{\\Delta N(t;w)-\\mu(t;w)}{\\sqrt{\\mu(t;w) + \\tau\\,\\widehat{Var}_{\\text{IAI}}(t)}}.\\\\\n\\text{Detection rule (one-sided): declare burst if }RBI(t;w,\\tau) > z_{\\alpha},\\text{ e.g. }z_{0.99}=2.33.\\\\\n\\text{For online updating of }\\beta:\\ \\ell_t(\\beta)=\\sum_{i:\\,t_i\\le t}\\big( \\mathbf{\\beta}^T\\mathbf{x}_{t_i} - \\int_{0}^{t_i}\\exp(\\mathbf{\\beta}^T\\mathbf{x}_s)ds\\big)\\ \\text{(partial log-likelihood for Poisson).}\\\\\n\\text{Optional hierarchical shrinkage: }\\beta\\sim\\mathcal{N}(\\beta_0,\\Sigma_0).",
    "formula_name": "Offensive Burst Detector (OBD) - Poisson-GLM with Renewal-Scaled Burst Index"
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
      "qwen/qwen3.7-flash": "\\text{obd}_t=frac{1}{\\deltat}int_{t-\\deltat}^{t}lambda(\\tau)\\d\\tau-\\bar{lambda}_{\\text{base}}",
      "openai/gpt-5-mini": "\\text{let}n(t)\\text{bethecumulativecountofoffensiveeventsuptotime}t.\\\\\\text{baselineintensitymodel(poissonglm):}lambda_0(t|\\mathbf{x}_t)=\\exp\\big(\\mathbf{\\beta}^t\\mathbf{x}_t\\big).\\\\\\text{observedshort-windowcount}\\deltan(tw)=n(t)-n(t-w).\\\\\\text{expectedcountinwindow}w:\\mu(tw)=int_{t-w}^{t}lambda_0(s|\\mathbf{x}_s)\\ds\\approxw\\lambda_0(t|\\mathbf{x}_t)\\\\text{forsmall}w.\\\\\\text{burstindex(bi):}bi(tw)=frac{\\deltan(tw)-mu(tw)}{\\sqrt{mu(tw)}}.\\\\\\text{renewal-scaledburstindex(rbi)toreduceautocorrelationinfluence:}rbi(tw\\tau)=frac{\\deltan(tw)-mu(tw)}{\\sqrt{mu(tw)+\\tau\\\\widehat{var}_{\\text{iai}}(t)}}.\\\\\\text{detectionrule(one-sided):declareburstif}rbi(tw\\tau)>z_{\\alpha}\\text{e.g.}z_{0.99}=2.33.\\\\\\text{foronlineupdatingof}\\beta:\\\\ell_t(\\beta)=sum_{i:\\t_i\\let}\\big(\\mathbf{\\beta}^t\\mathbf{x}_{t_i}-int_{0}^{t_i}\\exp(\\mathbf{\\beta}^t\\mathbf{x}_s)ds\\big)\\\\text{(partiallog-likelihoodforpoisson).}\\\\\\text{optionalhierarchicalshrinkage:}\\beta\\sim\\mathcal{n}(\\beta_0sigma_0)."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\bar{lambda}_{\\text{base}}",
        "\\deltat",
        "lambda(t)",
        "n(t)",
        "obd_t"
      ],
      "openai/gpt-5-mini": [
        "\\beta",
        "\\deltan(tw)",
        "\\mathbf{x}_t",
        "\\tau",
        "\\widehat{var}_{iai}(t)",
        "bi(tw)",
        "lambda_0(t|\\mathbf{x}_t)",
        "mu(tw)",
        "n(t)",
        "rbi(tw\\tau)",
        "t",
        "w",
        "z_{\\alpha}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/02664763.2015.1091258",
        "authors",
        "bendavis",
        "doi",
        "expectedgoals:astatisticalmethodformeasuringsoccerperformance",
        "https://doi.org/10.1080/02664763.2015.1091258",
        "https://www.sportsanalytics.com/2014/09/expected-goals-a-statistical-method-for-measuring-soccer-performance/",
        "karlisntzoufrasefthymiostsiamas",
        "modellingfootballoutcomesusingthebivariatepoissondistribution",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1029/gm026p00099",
        "10.1111/j.1467-9868.2007.00622.x",
        "onlinelearningforpoissonprocessesandeventstreams",
        "regressionmodelsforcountdatainsports",
        "theanalysisofpointprocessesbytheconditionalintensityfunction"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "OBD_40 = 0.2",
      "openai/gpt-5-mini": "Declare burst at chosen alpha e.g. 0.01."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


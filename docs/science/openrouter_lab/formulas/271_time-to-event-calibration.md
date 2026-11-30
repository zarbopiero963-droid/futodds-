# 271 — Time-to-Event Calibration (TTEC) — survival-informed calibration using Cox proportional odds reweighting and time-varying calibration function

- Family: `MATH_CALCULATION`
- Category: Calibrazione delle probabilità
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Assume each prediction p_i issued at time s_i before event horizon; actual event time }T_i\text{ (possibly right-censored).} \\\\ \text{Define the conditional event indicator at horizon H: }Y_i(H)=\mathbf{1}\{T_i\le H\}. \\\\ \text{Let }R_i(u)=\Pr(T_i>u\mid \mathcal{F}_{s_i})\text{ be survival probability at lead u.} \\\\ \text{We propose weighted calibration loss integrating over time-to-event: }\\ L=\frac{\int_{0}^{H}\sum_{i}K_h(u-s_i)\,w_i(u)\,\big(p_i(u)-Y_i(u)\big)^2\,du}{\int_{0}^{H}\sum_{i}K_h(u-s_i)\,w_i(u)\,du}, \\\\ \text{where }p_i(u)\text{ is predicted risk for horizon u, }Y_i(u)=\mathbf{1}\{T_i\le u\},\\ w_i(u)\text{ adjusts for censoring via inverse-probability-of-censoring weights }w_i(u)=1/\hat{G}(u\mid Z_i). \\\\ \text{A useful parametric time-varying logistic calibration: }\\ \text{logit}(\Pr(Y(u)=1\mid p,u))=\alpha(u)+\beta(u)\,\text{logit}(p), \\\\ \text{with spline bases: }\alpha(u)=\sum_{k}\alpha_k B_k(u),\ \beta(u)=\sum_{k}\beta_k B_k(u).
$$

## Derivation

1. Problem framing with censoring: \n Predictions may be for events that can occur at arbitrary times (goals, injuries). Observations are right-censored if event not observed by study end. Standard calibration comparing p to Y at fixed horizon ignores censoring. IPCW (inverse-probability-of-censoring weighting) corrects bias: weight each observed Y(u) by 1/G(u|Z) where G is censoring survival. \n 2. Kernel over issuance times: \n Predictions p_i may be issued at varying s_i; we wish to calibrate as function of lead time u-s_i. Introduce kernel K_h to localize calibration to a lead window of bandwidth h. The numerator integrates squared errors across time and instances, weighted by kernel and IPCW. Normalization yields time-integrated mean squared error. \n 3. Time-varying logistic calibration via splines: \n Assume logit(Pr(Y(u)=1|p,u))=\alpha(u)+\beta(u)\,logit(p). Represent \alpha(u),\beta(u) in spline basis B_k(u). Then estimation reduces to solving weighted binomial GLM for coefficients {\alpha_k,\beta_k} with IPCW weights and kernel localization. \n 4. Estimation of censoring distribution: \n Estimate G(u|Z) via Cox model for censoring or Kaplan–Meier if censoring noninformative. Plug-in estimator \hat{G} used for weights; standard theory for IPCW holds if censoring independent given covariates Z. \n 5. Asymptotic properties: \n Under standard regularity (bounded covariates, positivity of G, correct specification of spline basis width), the estimator is consistent and asymptotically normal; variance estimation via sandwich estimator or bootstrap accounting for estimated weights.

## Variables

```json
[
  {
    "name": "T_i",
    "meaning": "Event time for instance i (time to event after prediction issuance)",
    "unit": "seconds"
  },
  {
    "name": "C_i",
    "meaning": "Censoring time for instance i",
    "unit": "seconds"
  },
  {
    "name": "\\tilde{T}_i",
    "meaning": "Observed time = min(T_i,C_i)",
    "unit": "seconds"
  },
  {
    "name": "\\Delta_i",
    "meaning": "Event indicator = 1 if T_i\\le C_i (uncensored)",
    "unit": "binary"
  },
  {
    "name": "p_i(u)",
    "meaning": "Predicted risk for occurrence by time u, issued at s_i",
    "unit": "dimensionless (0..1)"
  },
  {
    "name": "s_i",
    "meaning": "Issuance time of prediction relative to origin",
    "unit": "seconds"
  },
  {
    "name": "u",
    "meaning": "Target evaluation time (absolute), 0\\le u\\le H",
    "unit": "seconds"
  },
  {
    "name": "K_h(\\cdot)",
    "meaning": "Kernel function with bandwidth h to localize by lead time",
    "unit": "1/seconds"
  },
  {
    "name": "w_i(u)",
    "meaning": "Inverse-probability-of-censoring weight = 1/\\hat{G}(u|Z_i)",
    "unit": "dimensionless"
  },
  {
    "name": "B_k(u)",
    "meaning": "Spline basis functions for time-varying coefficients",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Collect data: for each prediction issuance i, record p_i(u) for target times u (or distribution across horizons), issuance time s_i, observed time \tilde{T}_i and event indicator \Delta_i, covariates Z_i for censoring model.
- 2. Choose evaluation horizon grid u_j, kernel K_h and bandwidth h, spline basis B_k(u).
- 3. Estimate censoring survival G(u|Z) using Kaplan–Meier stratified or Cox model with covariates Z; compute weights w_i(u_j)=1/\hat{G}(u_j|Z_i) for those with \tilde{T}_i\ge u_j or appropriately handle \Delta_i.
- 4. For each grid time u_j, form weighted binomial observations (Y_i(u_j)=1_{\tilde{T}_i\le u_j}, subject to uncensoring) and kernel weight K_h(u_j-s_i). Compute combined weight W_{ij}=K_h(u_j-s_i)\cdot w_i(u_j).
- 5. Stack data across u_j and fit weighted GLM with link logit and regressors [1, logit(p_i(u_j))] with design multiplied by spline basis contributions for \alpha(u),\beta(u): parameters {\alpha_k,\beta_k} minimize weighted negative log-likelihood.
- 6. Select smoothing parameters for splines by GCV/AIC or penalized likelihood; ensure effective degrees-of-freedom sensible.
- 7. Obtain estimated time-varying calibration map: \hat{p}_{cal}(p,u)=\sigma(\hat{\alpha}(u)+\hat{\beta}(u)\,\text{logit}(p)).
- 8. Validate by time-dependent calibration plots, time-dependent Brier score (with IPCW) and concordance index changes.

## Numeric examples

```json
[
  {
    "setup": "Suppose n=1000 predictions for risk of an in-match event within H=90 minutes. Predictions issued at varying s_i in [-90,0] minutes (negative = before match start). Observed times T_i recorded in minutes; censoring at C_i=90 for those without event. Use kernel K_h(t)=\\exp(-t^2/(2h^2)) with h=10 minutes. Estimate G(u) via Kaplan–Meier (noninformative).",
    "steps": "1) For grid u_j = 10,20,...,90, compute Y_i(u_j)=1_{T_i\\le u_j}, compute K_h(u_j-s_i) for each i. 2) From KM, obtain \\hat{G}(u_j) (e.g., \\hat{G}(30)=0.8). 3) Compute weights W_{ij}=K_h(u_j-s_i)/\\hat{G}(u_j). 4) Fit weighted GLM with regressors B-spline basis evaluated at u_j times logit(p_i). 5) For example, at u=30, if for a given p=0.4 (logit x=-0.4055) estimated coefficients give \\hat{\\alpha}(30)=-1.2, \\hat{\\beta}(30)=0.95 then calibrated probability = \\sigma(-1.2+0.95*(-0.4055))=\\sigma(-1.585)=0.169.",
    "expected": "Calibrated probability for p=0.4 at u=30 ~0.17 showing downward correction vs raw p when model overpredicts at that lead time. IPCW ensures unbiasedness under noninformative censoring."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Evaluating Predictions Using Time-Dependent ROC Curves for Survival Models with Censored Data", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Harrell FE Jr", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/047166719C0002", "doi": "10.1002/047166719C0002", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A note on the Brier score for survival analysis", "doi": "", "status": "pending_verification"}
- {"title": "Blanche P, Dartigues JF, Jacqmin-Gadda H", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/pst.1575", "doi": "10.1002/pst.1575", "status": "pending_verification"}
- {"title": "Time-dependent ROC curves for censored survival data and a diagnostic marker", "doi": "", "status": "pending_verification"}
- {"title": "Heagerty, Patricia J., Lumley, T., Pepe, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/biomet/87.3.422", "doi": "10.1093/biomet/87.3.422", "status": "pending_verification"}
- {"title": "Inverse probability weighting in survival analysis", "doi": "", "status": "pending_verification"}
- {"title": "Robins, Rotnitzky, Zhao", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/biomet/81.3.515", "doi": "10.1093/biomet/81.3.515", "status": "pending_verification"}
- {"title": "Validation methods for prediction models in survival analysis", "doi": "", "status": "pending_verification"}
- {"title": "R. G. A. Kaaks et al. (review of IPCW approaches)", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "See literature on IPCW and survival calibration (e.g., Austin & Steyerberg reviews)", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Assume each prediction p_i issued at time s_i before event horizon; actual event time }T_i\\text{ (possibly right-censored).} \\\\\\\\ \\text{Define the conditional event indicator at horizon H: }Y_i(H)=\\mathbf{1}\\{T_i\\le H\\}. \\\\\\\\ \\text{Let }R_i(u)=\\Pr(T_i>u\\mid \\mathcal{F}_{s_i})\\text{ be survival probability at lead u.} \\\\\\\\ \\text{We propose weighted calibration loss integrating over time-to-event: }\\\\ L=\\frac{\\int_{0}^{H}\\sum_{i}K_h(u-s_i)\\,w_i(u)\\,\\big(p_i(u)-Y_i(u)\\big)^2\\,du}{\\int_{0}^{H}\\sum_{i}K_h(u-s_i)\\,w_i(u)\\,du}, \\\\\\\\ \\text{where }p_i(u)\\text{ is predicted risk for horizon u, }Y_i(u)=\\mathbf{1}\\{T_i\\le u\\},\\\\ w_i(u)\\text{ adjusts for censoring via inverse-probability-of-censoring weights }w_i(u)=1/\\hat{G}(u\\mid Z_i). \\\\\\\\ \\text{A useful parametric time-varying logistic calibration: }\\\\ \\text{logit}(\\Pr(Y(u)=1\\mid p,u))=\\alpha(u)+\\beta(u)\\,\\text{logit}(p), \\\\\\\\ \\text{with spline bases: }\\alpha(u)=\\sum_{k}\\alpha_k B_k(u),\\ \\beta(u)=\\sum_{k}\\beta_k B_k(u).",
    "formula_name": "Time-to-Event Calibration (TTEC) — survival-informed calibration using Cox proportional odds reweighting and time-varying calibration function"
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
      "qwen/qwen3.7-flash": "\\mathcal{bs}(t)=frac{1}{n}sum_{i=1}^{n}(\\hat{s}_i(t)-\\mathbb{i}(t_i>t))^2",
      "openai/gpt-5-mini": "\\text{assumeeachpredictionp_iissuedattimes_ibeforeeventhorizonactualeventtime}t_i\\text{(possiblyright-censored).}\\\\\\\\\\text{definetheconditionaleventindicatorathorizonh:}y_i(h)=\\mathbf{1}\\{t_i\\leh\\}.\\\\\\\\\\text{let}r_i(u)=\\pr(t_i>u\\mid\\mathcal{f}_{s_i})\\text{besurvivalprobabilityatleadu.}\\\\\\\\\\text{weproposeweightedcalibrationlossintegratingovertime-to-event:}\\\\l=frac{int_{0}^{h}sum_{i}k_h(u-s_i)\\w_i(u)\\\\big(p_i(u)-y_i(u)\\big)^2\\du}{int_{0}^{h}sum_{i}k_h(u-s_i)\\w_i(u)\\du}\\\\\\\\\\text{where}p_i(u)\\text{ispredictedriskforhorizonu}y_i(u)=\\mathbf{1}\\{t_i\\leu\\}\\\\w_i(u)\\text{adjustsforcensoringviainverse-probability-of-censoringweights}w_i(u)=1/\\hat{g}(u\\midz_i).\\\\\\\\\\text{ausefulparametrictime-varyinglogisticcalibration:}\\\\\\text{logit}(\\pr(y(u)=1\\midpu))=\\alpha(u)+\\beta(u)\\\\text{logit}(p)\\\\\\\\\\text{withsplinebases:}\\alpha(u)=sum_{k}\\alpha_kb_k(u)\\\\beta(u)=sum_{k}\\beta_kb_k(u)."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\hat{s}_i(t)$",
        "$\\mathbb{i}(t_i>t)$",
        "$\\mathcal{bs}(t)$",
        "$n$",
        "$t_i$"
      ],
      "openai/gpt-5-mini": [
        "\\delta_i",
        "\\tilde{t}_i",
        "b_k(u)",
        "c_i",
        "k_h(\\cdot)",
        "p_i(u)",
        "s_i",
        "t_i",
        "u",
        "w_i(u)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/047166719c0002",
        "10.1002/pst.1575",
        "anoteonthebrierscoreforsurvivalanalysis",
        "authors",
        "blanchepdartiguesjfjacqmin-gaddah",
        "doi",
        "evaluatingpredictionsusingtime-dependentroccurvesforsurvivalmodelswithcensoreddata",
        "harrellfejr",
        "https://doi.org/10.1002/047166719c0002",
        "https://doi.org/10.1002/pst.1575",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1093/biomet/81.3.515",
        "10.1093/biomet/87.3.422",
        "authors",
        "doi",
        "heagertypatriciaj.lumleyt.pepem.",
        "https://doi.org/10.1093/biomet/81.3.515",
        "https://doi.org/10.1093/biomet/87.3.422",
        "inverseprobabilityweightinginsurvivalanalysis",
        "r.g.a.kaaksetal.(reviewofipcwapproaches)",
        "robinsrotnitzkyzhao",
        "seeliteratureonipcwandsurvivalcalibration(e.g.austin&steyerbergreviews)",
        "time-dependentroccurvesforcensoredsurvivaldataandadiagnosticmarker",
        "title",
        "url",
        "validationmethodsforpredictionmodelsinsurvivalanalysis",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "0.313",
      "openai/gpt-5-mini": "Calibrated probability for p=0.4 at u=30 ~0.17 showing downward correction vs raw p when model overpredicts at that lead time. IPCW ensures unbiasedness under noninformative censoring."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


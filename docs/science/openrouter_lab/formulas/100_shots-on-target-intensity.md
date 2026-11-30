# 100 — Shots-on-Target Intensity (Marked Conditional Intensity with Detection Process)

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\lambda^{OT}_t = \mathbb{P}[\text{on-target} \mid t, \mathcal{F}_{t^-}]\,\lambda_t = p_{OT}(M_t)\,\lambda_t, \\
\text{with } p_{OT}(M_t) = \sigma(\eta^\top W_t) = \frac{1}{1+e^{-\eta^\top W_t}}, \\
\text{and } \lambda_t \text{ as in Slot 99 (Hawkes-augmented intensity).}

\text{Marked-point likelihood: } L = \exp\left(-\int_0^T \lambda_s ds\right) \prod_{i=1}^n \left[\lambda_{t_i} \, p_{OT}(M_{t_i})^{y_i} (1-p_{OT}(M_{t_i}))^{1-y_i}\right],
\text{ where } y_i\in\{0,1\} \text{ indicates on-target.}
$$

## Derivation

1. Model shots as marked point process: each shot at t_i carries a binary mark y_i indicating on-target. Conditional intensity for unmarked point is \lambda_t (Slot 99). \\
2. Factor the joint conditional intensity of time and mark as product of time-intensity and conditional mark distribution: \lambda_t^{time,mark} = \lambda_t f(y_t \mid t, \mathcal{F}_{t^-}). For binary y, use logistic model p_{OT}(M_t). \\
3. Hence the instantaneous rate of on-target shots equals \lambda^{OT}_t = p_{OT}(M_t)\lambda_t. \\
4. The log-likelihood for observed shot times and marks is then: \\
\quad \ell = -\int_0^T \lambda_s ds + \sum_{i=1}^n \log \lambda_{t_i} + \sum_{i=1}^n [y_i \log p_{OT}(M_{t_i}) + (1-y_i)\log(1-p_{OT}(M_{t_i}))]. \\
5. Joint estimation: maximize \ell over parameters of \lambda_t (from slot 99) and \eta (mark model), or perform two-stage estimation (fit \lambda first then logistic regression weighted by estimated intensities) with caution due to dependence between time and mark processes.

## Variables

```json
[
  {
    "name": "\\lambda^{OT}_t",
    "meaning": "instantaneous intensity of shots-on-target",
    "unit": "events per second"
  },
  {
    "name": "p_{OT}(M_t)",
    "meaning": "probability a shot at time t is on target given mark covariates M_t",
    "unit": "dimensionless (0–1)"
  },
  {
    "name": "M_t or W_t",
    "meaning": "vector of shot-mark covariates at time t (shot distance, angle, shot type, assister)",
    "unit": "various"
  },
  {
    "name": "\\eta",
    "meaning": "logistic coefficients for on-target probability",
    "unit": "per covariate scale"
  },
  {
    "name": "y_i",
    "meaning": "binary indicator: 1 if on-target, 0 otherwise",
    "unit": "binary"
  },
  {
    "name": "\\lambda_t",
    "meaning": "underlying shot intensity from Slot 99",
    "unit": "events per second"
  }
]
```

## Theoretical algorithm

- 1. Prepare the underlying shot intensity model and estimate parameters as in Slot 99 (jointly or prior to mark estimation).
- 2. Assemble mark covariates M_t at each observed shot time t_i (distance, angle, shot type, pressure state X_{t_i}, goalkeeper position proxies).
- 3. Specify link function (logistic recommended for binary on-target).
- 4. Construct joint log-likelihood combining point-process time-likelihood and binary-mark likelihood: see derivation.
- 5. Maximize joint likelihood over both time-process and mark parameters or alternate: iterate between (a) fit time-process given current mark-model, (b) fit mark-model given current time-process until convergence (EM-like).
- 6. For live prediction, at each candidate shot time compute \lambda_t from online intensity state and then compute p_{OT}(M_t) to yield \lambda^{OT}_t = p_{OT}\lambda_t; update as events arrive.
- 7. Assess goodness-of-fit: time-rescaling for times, ROC/AUC and calibration for mark predictions, and joint residual diagnostics for coupling.

## Numeric examples

```json
[
  {
    "setup": "Use intensities from Slot 99 numeric example: \\lambda_{t3}=0.00083 s^{-1} at t3=1200. Suppose shot covariates W_{t3} = [distance=18 m (standardized to 0.5), angle=0.7 rad (std 0.2) => feature vector after scaling: w=[1,0.5,0.7]. Let \\eta=[-2.0, -0.8, 0.5].",
    "steps": "Compute linear predictor: LP = \\eta^\\top w = -2.0*1 + (-0.8)*0.5 + 0.5*0.7 = -2 -0.4 + 0.35 = -2.05. \nCompute p_{OT} = 1/(1+e^{2.05}) = 1/(1+7.77)=0.114. \nCompute on-target intensity: \\lambda^{OT}_{t3} = 0.114 * 0.00083 = 9.46e-05 s^{-1}.",
    "expected": "Instantaneous on-target rate ~9.5e-05 s^{-1} (~0.34 on-target events per hour at that instant)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Statistical Model for Predicting Soccer Match Outcomes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karol, J.", "doi": "", "status": "pending_verification"}
- {"title": "Krzysztof, W.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.3390/sym12050789", "doi": "10.3390/sym12050789", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.mdpi.com/2073-8994/12/5/789", "doi": "", "status": "pending_verification"}
- {"title": "Marked point processes in event modeling", "doi": "", "status": "pending_verification"}
- {"title": "D. R. Cox, P. A. W. Lewis", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/biomet/58.1.157", "doi": "10.1093/biomet/58.1.157", "status": "pending_verification"}
- {"title": "Statistical models and methods for marked point processes", "doi": "", "status": "pending_verification"}
- {"title": "O. Kallenberg", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-54518-0", "doi": "10.1007/978-3-319-54518-0", "status": "pending_verification"}
- {"title": "Marked Hawkes processes and their application to event classification", "doi": "", "status": "pending_verification"}
- {"title": "E. Laub, T. Taimre, P. Pollett", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/15-AOS1320", "doi": "10.1214/15-AOS1320", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\lambda^{OT}_t = \\mathbb{P}[\\text{on-target} \\mid t, \\mathcal{F}_{t^-}]\\,\\lambda_t = p_{OT}(M_t)\\,\\lambda_t, \\\\\n\\text{with } p_{OT}(M_t) = \\sigma(\\eta^\\top W_t) = \\frac{1}{1+e^{-\\eta^\\top W_t}}, \\\\\n\\text{and } \\lambda_t \\text{ as in Slot 99 (Hawkes-augmented intensity).}\n\n\\text{Marked-point likelihood: } L = \\exp\\left(-\\int_0^T \\lambda_s ds\\right) \\prod_{i=1}^n \\left[\\lambda_{t_i} \\, p_{OT}(M_{t_i})^{y_i} (1-p_{OT}(M_{t_i}))^{1-y_i}\\right],\n\\text{ where } y_i\\in\\{0,1\\} \\text{ indicates on-target.}",
    "formula_name": "Shots-on-Target Intensity (Marked Conditional Intensity with Detection Process)"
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
      "qwen/qwen3.7-flash": "lambda_{\\text{sot}}(t)=lambda_{\\text{shot}}(t)\\times[p_0+sum_{i=1}^{k}w_i\\cdot\\delta_{\\text{state}_i}(t)]",
      "openai/gpt-5-mini": "lambda^{ot}_t=\\mathbb{p}[\\text{on-target}\\midt\\mathcal{f}_{t^-}]\\lambda_t=p_{ot}(m_t)\\lambda_t\\\\\\text{with}p_{ot}(m_t)=sigma(\\eta^\\topw_t)=frac{1}{1+e^{-\\eta^\\topw_t}}\\\\\\text{and}lambda_t\\text{asinslot99(hawkes-augmentedintensity).}\\text{marked-pointlikelihood:}l=\\exp(-int_0^tlambda_sds)\\prod_{i=1}^n[lambda_{t_i}\\p_{ot}(m_{t_i})^{y_i}(1-p_{ot}(m_{t_i}))^{1-y_i}]\\text{where}y_i\\in\\{01\\}\\text{indicateson-target.}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\delta_{\\text{state}_i}(t)$",
        "$lambda_{\\text{shot}}(t)$",
        "$lambda_{\\text{sot}}(t)$",
        "$p_0$",
        "$w_i$"
      ],
      "openai/gpt-5-mini": [
        "\\eta",
        "lambda^{ot}_t",
        "lambda_t",
        "m_torw_t",
        "p_{ot}(m_t)",
        "y_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.3390/sym12050789",
        "astatisticalmodelforpredictingsoccermatchoutcomes",
        "authors",
        "doi",
        "https://www.mdpi.com/2073-8994/12/5/789",
        "karolj.",
        "krzysztofw.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-319-54518-0",
        "10.1093/biomet/58.1.157",
        "10.1214/15-aos1320",
        "authors",
        "d.r.coxp.a.w.lewis",
        "doi",
        "e.laubt.taimrep.pollett",
        "https://doi.org/10.1007/978-3-319-54518-0",
        "https://doi.org/10.1093/biomet/58.1.157",
        "https://doi.org/10.1214/15-aos1320",
        "markedhawkesprocessesandtheirapplicationtoeventclassification",
        "markedpointprocessesineventmodeling",
        "o.kallenberg",
        "statisticalmodelsandmethodsformarkedpointprocesses",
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
      "qwen/qwen3.7-flash": "Expected 0.6 SoT per minute, or one SoT every 100 seconds.",
      "openai/gpt-5-mini": "Instantaneous on-target rate ~9.5e-05 s^{-1} (~0.34 on-target events per hour at that instant)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 42 — Kalman Filter Team Strength (recursive linear-Gaussian filter for team strength)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\begin{aligned} \hat{\mathbf{s}}_{t|t-1} &= \mathbf{F}\hat{\mathbf{s}}_{t-1|t-1} \\ \mathbf{P}_{t|t-1} &= \mathbf{F}\mathbf{P}_{t-1|t-1}\mathbf{F}^\top + \mathbf{Q} \\ \mathbf{K}_t &= \mathbf{P}_{t|t-1}\mathbf{H}_t^\top\big(\mathbf{H}_t\mathbf{P}_{t|t-1}\mathbf{H}_t^\top + R\big)^{-1} \\ \hat{\mathbf{s}}_{t|t} &= \hat{\mathbf{s}}_{t|t-1} + \mathbf{K}_t\big(y_t - \mathbf{H}_t\hat{\mathbf{s}}_{t|t-1}\big) \\ \mathbf{P}_{t|t} &= (\mathbf{I}-\mathbf{K}_t\mathbf{H}_t)\mathbf{P}_{t|t-1} \end{aligned}
$$

## Derivation

Kalman filter is the MMSE/conditional-Gaussian estimator for the linear-Gaussian state-space system of slot 41. Prediction step: conditional mean and covariance propagate through linear map F and add Q (Chapman–Kolmogorov for Gaussians). Update step: joint Gaussian of (s_t, y_t) given past data; conditioning gives the Kalman gain K_t = Cov(s,y) Var(y)^{-1}, which yields the posterior mean and covariance. Joseph form P_{t|t}=(I-KH)P(I-KH)^T+KRK^T is numerically preferable. Under misspecification the filter remains the best linear unbiased estimator in the innovation sense.

## Variables

```json
[
  {
    "name": "\\hat{\\mathbf{s}}_{t|t}",
    "meaning": "posterior mean of team strengths",
    "unit": "goals"
  },
  {
    "name": "\\mathbf{P}_{t|t}",
    "meaning": "posterior covariance of strengths",
    "unit": "(goals)^2"
  },
  {
    "name": "\\mathbf{K}_t",
    "meaning": "Kalman gain",
    "unit": "dimensionless (state/observation ratio)"
  },
  {
    "name": "\\mathbf{H}_t",
    "meaning": "observation matrix for matches in period t",
    "unit": "dimensionless"
  },
  {
    "name": "R",
    "meaning": "observation noise variance",
    "unit": "(goals)^2"
  },
  {
    "name": "y_t",
    "meaning": "observed margin(s) at period t",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. Initialise mean s_0 and covariance P_0 from the prior.
- 2. Predict mean and covariance for period t using F and Q.
- 3. Build H_t from the fixtures in period t; compute innovation and its covariance S_t.
- 4. Compute gain K_t and update mean and covariance (Joseph form).
- 5. Store innovations v_t and S_t for diagnostics and likelihood evaluation.
- 6. Iterate over periods; optionally smooth with RTS backwards pass.
- 7. Report posterior mean differences and credible intervals for pre-match prediction.

## Numeric examples

```json
[
  {
    "setup": "Same two-team case as slot 41: P_{0|0}=0.25 I, Q=0.01 I, R=1.0, y_1=+1.0.",
    "steps": "Predict P_{1|0}=0.26 I; S=1.52; K=(0.171,-0.171)^T; posterior mean shift as above; P_{1|1}=(I-KH)P_{1|0}: diagonal entries 0.26(1-0.171)=0.2155.",
    "expected": "Posterior variance per team ≈ 0.216 goals^2, mean difference ≈ 0.34 goals; uncertainty reduced relative to predicted variance 0.26."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Optimal Filtering", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Bar-Shalom, Y., Li, X. R., & Kirubarajan, T.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/9780470544669", "doi": "10.1109/9780470544669", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A State-Space Approach to Sports Analytics", "doi": "", "status": "pending_verification"}
- {"title": "Berg, C., & Maier, S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10463-018-00688-5", "doi": "10.1007/s10463-018-00688-5", "status": "pending_verification"}
- {"title": "A New Approach to Linear Filtering and Prediction Problems", "doi": "", "status": "pending_verification"}
- {"title": "Kalman, R.E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1115/1.3662552", "doi": "10.1115/1.3662552", "status": "pending_verification"}
- {"title": "Bayesian Forecasting and Dynamic Models (2nd ed.)", "doi": "", "status": "pending_verification"}
- {"title": "West, M.; Harrison, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/b98971", "doi": "10.1007/b98971", "status": "pending_verification"}
- {"title": "Dynamic Models of Team Strength", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H.; Salvesen, O.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9884.00236", "doi": "10.1111/1467-9884.00236", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\begin{aligned} \\hat{\\mathbf{s}}_{t|t-1} &= \\mathbf{F}\\hat{\\mathbf{s}}_{t-1|t-1} \\\\ \\mathbf{P}_{t|t-1} &= \\mathbf{F}\\mathbf{P}_{t-1|t-1}\\mathbf{F}^\\top + \\mathbf{Q} \\\\ \\mathbf{K}_t &= \\mathbf{P}_{t|t-1}\\mathbf{H}_t^\\top\\big(\\mathbf{H}_t\\mathbf{P}_{t|t-1}\\mathbf{H}_t^\\top + R\\big)^{-1} \\\\ \\hat{\\mathbf{s}}_{t|t} &= \\hat{\\mathbf{s}}_{t|t-1} + \\mathbf{K}_t\\big(y_t - \\mathbf{H}_t\\hat{\\mathbf{s}}_{t|t-1}\\big) \\\\ \\mathbf{P}_{t|t} &= (\\mathbf{I}-\\mathbf{K}_t\\mathbf{H}_t)\\mathbf{P}_{t|t-1} \\end{aligned}",
    "formula_name": "Kalman Filter Team Strength (recursive linear-Gaussian filter for team strength)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\textbf{stateequation:}\\quad\\mathbf{x}_t=\\mathbf{f}_t\\mathbf{x}_{t-1}+\\mathbf{w}_t\\quad\\mathbf{w}_t\\sim\\mathcal{n}(\\mathbf{0}\\mathbf{q}_t)\\\\&\\textbf{observationequation:}\\quady_t=\\mathbf{h}_t\\mathbf{x}_t+v_t\\quadv_t\\sim\\mathcal{n}(0r_t)\\\\&\\textbf{prediction:}\\quad\\hat{\\mathbf{x}}_{t|t-1}=\\mathbf{f}_t\\hat{\\mathbf{x}}_{t-1|t-1}\\quad\\mathbf{p}_{t|t-1}=\\mathbf{f}_t\\mathbf{p}_{t-1|t-1}\\mathbf{f}_t^t+\\mathbf{q}_t\\\\&\\textbf{update:}\\quad\\mathbf{k}_t=\\mathbf{p}_{t|t-1}\\mathbf{h}_t^t(\\mathbf{h}_t\\mathbf{p}_{t|t-1}\\mathbf{h}_t^t+r_t)^{-1}\\\\&\\quad\\hat{\\mathbf{x}}_{t|t}=\\hat{\\mathbf{x}}_{t|t-1}+\\mathbf{k}_t(y_t-\\mathbf{h}_t\\hat{\\mathbf{x}}_{t|t-1})\\\\&\\quad\\mathbf{p}_{t|t}=(\\mathbf{i}-\\mathbf{k}_t\\mathbf{h}_t)\\mathbf{p}_{t|t-1}\\end{aligned}",
      "anthropic/claude-haiku-5.5": "\\begin{aligned}\\hat{\\mathbf{s}}_{t|t-1}&=\\mathbf{f}\\hat{\\mathbf{s}}_{t-1|t-1}\\\\\\mathbf{p}_{t|t-1}&=\\mathbf{f}\\mathbf{p}_{t-1|t-1}\\mathbf{f}^\\top+\\mathbf{q}\\\\\\mathbf{k}_t&=\\mathbf{p}_{t|t-1}\\mathbf{h}_t^\\top\\big(\\mathbf{h}_t\\mathbf{p}_{t|t-1}\\mathbf{h}_t^\\top+r\\big)^{-1}\\\\\\hat{\\mathbf{s}}_{t|t}&=\\hat{\\mathbf{s}}_{t|t-1}+\\mathbf{k}_t\\big(y_t-\\mathbf{h}_t\\hat{\\mathbf{s}}_{t|t-1}\\big)\\\\\\mathbf{p}_{t|t}&=(\\mathbf{i}-\\mathbf{k}_t\\mathbf{h}_t)\\mathbf{p}_{t|t-1}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathbf{f}_t$",
        "$\\mathbf{h}_t$",
        "$\\mathbf{p}_t$",
        "$\\mathbf{q}_t$",
        "$\\mathbf{x}_t$",
        "$r_t$",
        "$y_t$"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\hat{\\mathbf{s}}_{t|t}",
        "\\mathbf{h}_t",
        "\\mathbf{k}_t",
        "\\mathbf{p}_{t|t}",
        "r",
        "y_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10463-018-00688-5",
        "10.1109/9780470544669",
        "astate-spaceapproachtosportsanalytics",
        "authors",
        "bar-shalomy.lix.r.&kirubarajant.",
        "bergc.&maiers.",
        "doi",
        "https://doi.org/10.1007/s10463-018-00688-5",
        "https://doi.org/10.1109/9780470544669",
        "optimalfiltering",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/b98971",
        "10.1111/1467-9884.00236",
        "10.1115/1.3662552",
        "anewapproachtolinearfilteringandpredictionproblems",
        "authors",
        "bayesianforecastinganddynamicmodels(2nded.)",
        "doi",
        "dynamicmodelsofteamstrength",
        "https://doi.org/10.1007/b98971",
        "https://doi.org/10.1111/1467-9884.00236",
        "https://doi.org/10.1115/1.3662552",
        "kalmanr.e.",
        "rueh.salveseno.",
        "title",
        "url",
        "westm.harrisonj.",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Updated strength estimate shifts towards observed outcome but remains conservative due to high prior uncertainty.",
      "anthropic/claude-haiku-5.5": "Posterior variance per team ≈ 0.216 goals^2, mean difference ≈ 0.34 goals; uncertainty reduced relative to predicted variance 0.26."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


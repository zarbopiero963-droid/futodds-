# 307 — Walk-Forward Validation

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\bar{\mathcal{S}}_{WF} = \frac{1}{N} \sum_{k=1}^{N} \mathcal{L}\left(y_{t_k+1:t_k+h}, \hat{y}_{t_k+1:t_k+h}^{(k)}\right), \quad N = \left\lfloor \frac{T - t_0 - h}{\Delta} \right\rfloor
$$

## Derivation

\text{Let } \mathcal{D} = \{(x_t, y_t)\}_{t=1}^T \text{ be a sequentially indexed dataset. Define initial training endpoint } t_0, \text{ forecast horizon } h, \text{ and advancement step } \Delta.\\\text{For each fold } k=1,\dots,N:\\ 1. \text{ Train } f_k \text{ on } \mathcal{D}_{[1:t_k]}, \text{ where } t_k = t_0 + (k-1)\Delta.\\ 2. \text{ Generate predictions } \hat{y}_{t_k+1:t_k+h} = f_k(x_{t_k+1:t_k+h}).\\ 3. \text{ Compute score } \mathcal{S}_k = \mathcal{L}(y_{t_k+1:t_k+h}, \hat{y}_{t_k+1:t_k+h}).\\\text{By the ergodic theorem, under stationarity and mixing conditions, }\\ \bar{\mathcal{S}}_{WF} \xrightarrow{p} \mathbb{E}[\mathcal{L}(Y_{t+h} | \mathcal{F}_t)] \text{ as } N \to \infty.\\\text{This estimator minimizes temporal bias by continuously updating the posterior prior, yielding a consistent approximation of out-of-sample predictive risk.}

## Variables

```json
[
  {
    "name": "T",
    "meaning": "Total number of temporal observations",
    "unit": "count"
  },
  {
    "name": "t_0",
    "meaning": "Initial training endpoint index",
    "unit": "time step"
  },
  {
    "name": "h",
    "meaning": "Forecast horizon length",
    "unit": "time steps"
  },
  {
    "name": "\\Delta",
    "meaning": "Advancement step between folds",
    "unit": "time steps"
  },
  {
    "name": "N",
    "meaning": "Number of validation folds",
    "unit": "count"
  },
  {
    "name": "\\mathcal{L}",
    "meaning": "Scoring or loss function",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define total timeline length T and select minimum training size t_0.
- 2. Specify forecast horizon h and advancement step \Delta.
- 3. Initialize fold counter k = 1 and current endpoint t_k = t_0.
- 4. Extract training subset \mathcal{D}_{train} = \{(x_i, y_i)\}_{i=1}^{t_k}.
- 5. Fit model f_k on \mathcal{D}_{train} using the chosen learning algorithm.
- 6. Generate predictions \hat{y}_{t_k+1:t_k+h} for the next h periods.
- 7. Compute fold score \mathcal{S}_k = \mathcal{L}(y_{t_k+1:t_k+h}, \hat{y}_{t_k+1:t_k+h}).
- 8. Update t_{k+1} = t_k + \Delta. If t_{k+1} + h \leq T, increment k and repeat step 4; else terminate.
- 9. Calculate aggregate score \bar{\mathcal{S}}_{WF} = \frac{1}{N}\sum_{k=1}^N \mathcal{S}_k.

## Numeric examples

```json
[
  {
    "setup": "T=120, t_0=20, h=5, \\Delta=1. Loss=RMSE.",
    "steps": "Folds run at t_k=20,21,...,115. N=96. Fold 1 trains on 20 obs, tests 21-25 (RMSE=2.14). Fold 2 trains on 21 obs, tests 22-26 (RMSE=2.08). ... Fold 96 trains on 115 obs, tests 116-120 (RMSE=1.92).",
    "expected": "\\bar{\\mathcal{S}}_{WF} \\approx 2.01 \\pm 0.18. Trend shows convergence as training size increases."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Forecasting: Principles and Practice", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hyndman, R.J. & Athanasopoulos, G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.5281/zenodo.5747639", "doi": "10.5281/zenodo.5747639", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://otexts.com/fpp3/", "doi": "", "status": "pending_verification"}
- {"title": "A note on the utility of cross-validation for time series forecasting", "doi": "", "status": "pending_verification"}
- {"title": "Bergmeir, C., Hyndman, R.J. & Benítez, J.M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.neunet.2018.01.001", "doi": "10.1016/j.neunet.2018.01.001", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


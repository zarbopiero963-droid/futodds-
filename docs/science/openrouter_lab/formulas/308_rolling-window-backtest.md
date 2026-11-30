# 308 — Rolling Window Backtest

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`

## Equation

$$
\bar{\mathcal{S}}_{RW} = \frac{1}{M} \sum_{m=1}^{M} \mathcal{L}\left(y_{t_m+1:t_m+h}, \hat{y}_{t_m+1:t_m+h}^{(m)}\right), \quad M = T - w - h + 1
$$

## Derivation

\text{Define fixed window size } w. \text{ At each roll } m, \text{ training set is } \mathcal{D}_{train}^{(m)} = \{(x_i, y_i)\}_{i=t_m-w+1}^{t_m}.\\\text{The estimator assumes local stationarity: } P(Y_{t+h}|X_t) \approx P(Y_{t

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Time Series Analysis: Forecasting and Control", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Box, G. E. P., Jenkins, G. M., & Reinsel, G. C.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781118619193", "doi": "10.1002/9781118619193", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Evaluating Predictive Accuracy of Sports Betting Markets", "doi": "", "status": "pending_verification"}
- {"title": "Friedman, L., & Szymanski, S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10997-010-9130-6", "doi": "10.1007/s10997-010-9130-6", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\mathcal{L}_{RW}(\\theta) = \\frac{1}{N_{windows}} \\sum_{k=1}^{N_{windows}} \\ell\\left( y_{t_k}, \\hat{y}_{t_k}(\\theta_k) \\right) \\quad \\text{s.t.} \\quad \\theta_k = \\arg\\min_{\\theta} \\sum_{i=t_k-w+1}^{t_k} \\ell\\left( y_i, f(x_i; \\theta) \\right)",
    "formula_name": "Rolling Window Backtest (Fixed-Width)"
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


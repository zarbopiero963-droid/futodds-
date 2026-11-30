# 318 — Historical Model Version Comparison

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`

## Equation

$$
S_t = \beta_0 + \beta_1 t + \rho S_{t-1} + \varepsilon_t, \quad \varepsilon_t \sim \text{i.i.d.}(0, \sigma^2_\varepsilon), \quad H_0: \beta_1 = 0, \quad t_{\beta_1} = \frac{\hat{\beta}_1}{\widehat{SE}(\hat{\beta}_1)}
$$

## Derivation

Model version comparison over time reduces

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A new look at the statistical model identification", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Akaike, H.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TAC.1974.1100705", "doi": "10.1109/TAC.1974.1100705", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/1100705", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\Delta \\text{AIC}_{i,j} = \\text{AIC}_i - \\text{AIC}_j = 2(k_i - k_j) - 2(\\ln L_i - \\ln L_j)",
    "formula_name": "Historical Model Version Comparison via Information Criteria Delta"
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


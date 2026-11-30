# 306 — Market Predictability Score (Proper Scoring Normalization)

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`

## Equation

$$
\mathcal{M} = \frac{\mathbb{E}\big[S(P_{\text{base}}, Y)\big] - \mathbb{E}\big[S(P_{\text{mkt}}, Y)\big]}{\mathbb{E}\big[S(P_{\text{base}}, Y)\big] - \mathbb{E}\
$$

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Applied Logistic Regression", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hosmer DW, Lemeshow S, Sturdivant RX", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781118548387", "doi": "10.1002/9781118548387", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Methods for Sports: Prediction Models", "doi": "", "status": "pending_verification"}
- {"title": "Koning R", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-90-481-3477-2", "doi": "10.1007/978-90-481-3477-2", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\mathcal{P}(y_i=1 | \\mathbf{x}_i) = \\sigma(\\beta_0 + \\boldsymbol{\\beta}^T \\mathbf{x}_i) = \\frac{1}{1 + e^{-(\\beta_0 + \\sum_{j=1}^{k} \\beta_j x_{ij})}}",
    "formula_name": "Market Predictability Model (Logit-Regression Framework)"
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


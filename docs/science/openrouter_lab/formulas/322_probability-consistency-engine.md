# 322 — Probability Consistency Engine

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `INTERPRETATION_ONLY`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`

## Equation

$$
\hat{q} = \arg\min_{q \in \Delta^{K-1}} \left[ \frac{1}{N}\sum_{i=1}^{N} \|q(x_i) - y_i\|_2^2 + \lambda \|q\|_{TV} \right]
$$

## Derivation

1. Define Brier score as strictly proper scoring rule: B(q,y) = \|q-y\|_2^2.\n2. Minimization over probability simplex \Delta^{K-1}

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Calibration of Predictive Probability Estimates", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Niculescu-Mizil, A.", "doi": "", "status": "pending_verification"}
- {"title": "Caruana, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1145/1081870.1081945", "doi": "10.1145/1081870.1081945", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\mathcal{L}_{\\text{cons}}(\\mathbf{p}) = \\sum_{i=1}^{N} \\left( p_i - \\hat{p}_i(\\boldsymbol{\\theta}) \\right)^2 + \\lambda \\cdot \\max\\left(0, \\sum_{i=1}^{N} p_i - 1\\right)^2",
    "formula_name": "Probability Consistency Engine (PCE)"
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


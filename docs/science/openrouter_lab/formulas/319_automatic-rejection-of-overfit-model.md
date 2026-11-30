# 319 — Automatic Rejection of Overfit Model via Generalization Gap Threshold

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\mathcal{G} = \hat{L}_{train} - \hat{L}_{val}; \quad \text{Reject if } \mathcal{G} > \tau_{gap}
$$

## Derivation

Overfitting occurs when a model learns noise specific to the training set, leading to poor generalization. The generalization gap $\mathcal{G}$ measures the discrepancy between empirical risk on training data ($\hat{L}_{train}$) and expected risk on validation data ($\hat{L}_{val}$). In PAC learning theory, this gap is bounded by terms involving the VC dimension or Rademacher complexity. A simple heuristic rejection rule triggers when the gap exceeds a threshold $\tau_{gap}$, indicating that the model's capacity has exceeded the information content of the data. This is often accompanied by monitoring the ratio $\rho = \frac{\hat{L}_{val}}{\hat{L}_{train}}$. If $\rho \gg 1$, the model is rejected.

## Variables

```json
[
  {
    "name": "$\\hat{L}_{train}$",
    "meaning": "Average loss on training set",
    "unit": "loss units (e.g., log-loss)"
  },
  {
    "name": "$\\hat{L}_{val}$",
    "meaning": "Average loss on validation set",
    "unit": "loss units"
  },
  {
    "name": "$\\mathcal{G}$",
    "meaning": "Generalization gap",
    "unit": "loss units"
  },
  {
    "name": "$\\tau_{gap}$",
    "meaning": "Threshold for acceptable generalization error",
    "unit": "loss units"
  }
]
```

## Theoretical algorithm

- 1. Train model $M$ on dataset $D_{train}$ until convergence.
- 2. Evaluate loss $\hat{L}_{train}$ on $D_{train}$.
- 3. Evaluate loss $\hat{L}_{val}$ on held-out dataset $D_{val}$.
- 4. Compute gap $\mathcal{G} = \hat{L}_{val} - \hat{L}_{train}$ (note: usually positive if val loss > train loss, so define gap as absolute difference or signed based on convention). Let's use $\mathcal{G} = \hat{L}_{val} - \hat{L}_{train}$.
- 5. Compare $\mathcal{G}$ against pre-defined threshold $\tau_{gap}$.
- 6. If $\mathcal{G} > \tau_{gap}$, flag model as overfitted and reject; else, accept.

## Numeric examples

```json
[
  {
    "setup": "Binary Classification Log-Loss. Train Loss = 0.10. Val Loss = 0.35. Threshold $\\tau_{gap} = 0.15$.",
    "steps": "$\\mathcal{G} = 0.35 - 0.10 = 0.25$. Since $0.25 > 0.15$, condition met.",
    "expected": "Model rejected due to excessive overfitting."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Understanding Deep Learning Requires Rethinking Generalization", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Zhang, C., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.1611.03530", "doi": "10.48550/arXiv.1611.03530", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1611.03530", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 47 — Ordinal Ranking Model

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`

## Equation

$$
P(\mathbf{r}) = \int_{\mathbb{R}^n} \mathbb{I}\big(\text{sort}(\mathbf{s}) = \mathbf{r}\big) \prod_{i=1}^n \frac{1}{\sqrt{2\pi\sigma^2}} \exp\left(-\frac{(s_i - \mu_i)^2}{2\sigma^2}\right) d\mathbf{s}
$$

## Derivation

1. Assume each team i possesses a latent ability s_i drawn from N(\mu_i, \sigma^2).\n2. The observed ranking \mathbf{r} corresponds to a specific orthant in \mathbb{R}^n defined by inequalities s_{r^{-1}(1)} > s_{r^{-1}(2)} > ... > s_{r^{-1}(n)}.\n3. By the law of total probability, the likelihood is the integral of the joint Gaussian density over this orthant.\n4. This formulation arises from Thurstone's Case V psychometric model, where ordinal outcomes emerge from threshold-crossing of continuous latent utilities.\n5. The integral lacks a closed form for n>2; it is evaluated via Genz-Hachtig quadrature or Monte Carlo

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A General Theory of Preference Judgment", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Luce RD", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1037/h10006", "doi": "10.1037/h10006", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Ranking Teams by Playing Against Each Other", "doi": "", "status": "pending_verification"}
- {"title": "Zwillinger D", "doi": "", "status": "pending_verification"}
- {"title": "https://www.math.wpi.edu/CourseMaterials/MAPF06/Rankings.pdf", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\lambda_{ij} = \\frac{\\exp(\\theta_i - \\theta_j)}{1 + \\exp(\\theta_i - \\theta_j)}",
    "formula_name": "Ordinal Ranking Model (Bradley-Terry-Luce Extension)"
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


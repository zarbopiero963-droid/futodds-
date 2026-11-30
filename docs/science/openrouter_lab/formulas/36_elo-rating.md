# 36 — Elo Rating

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`

## Equation

$$
R_{A}^{\prime} = R_{A} + K \left( S_{A} - \frac{1}{1 + 10^{(R_{B} - R_{A})/400}} \right)
$$

## Derivation

The Elo framework originates from the Bradley-Terry model, which posits that the probability of team A defeating team B is $P(A>B) = \frac{e^{R_A}}{e^{R_A} + e^{R_B}}$. Converting to base-10 logarithmic scaling yields the logistic expectation $E_A = \frac{1}{1 + 10^{(R_B - R_A)/400}}$. The update rule is derived by minimizing the squared error between the observed score $S_A \in \{0, 0.5, 1\}$ and the expected score $E_A$ under a fixed learning rate $K$. Formally, $R_{A}^{\prime} = R_{A} + K \nabla_{R_A} \mathcal{L}(S_A, E_A)$, where $\mathcal{L}$ is a quadratic loss. Under ergodic match conditions and $\sum K^2 < \infty$, the estimator converges almost surely to the true log-odds ratio of underlying skill.

## Variables

```json
[
  {
    "name": "R_A, R_B",
    "meaning": "Current Elo ratings of teams A and B",
    "unit": "dimensionless points"
  },
  {
    "name": "K",
    "meaning": "K-factor (learning rate/match volatility coefficient)",
    "unit": "dimensionless"
  },
  {
    "name": "S_A",
    "meaning": "Actual match score (1=win, 0.5=draw, 0=loss)",
    "unit": "dimensionless"
  },
  {
    "name": "E_A",
    "meaning": "Expected win probability derived from rating difference",
    "unit": "[0, 1]"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Rating of Chess Players, Past and Present", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Arpad E. Elo", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-98858-9", "doi": "10.1007/978-0-387-98858-9", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\begin{aligned}\nE_A &= \\frac{1}{1 + 10^{(R_B - R_A)/400}} \\\\\nR_A' &= R_A + K(S_A - E_A)\n\\end{aligned}",
    "formula_name": "Standard Elo Rating System"
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


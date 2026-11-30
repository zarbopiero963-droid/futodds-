# 12 — Defence Strength Model

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\lambda_{j,i}^{\text{goals}} = \exp\left(\mu + \alpha_j + \delta_i + \gamma \cdot \mathbb{I}(j=\text{home})\right)
$$

## Derivation

The defence strength parameter $\delta_i$ quantifies team $i$'s ability to suppress opponent scoring. It emerges symmetrically in the Poisson GLM framework. Given the joint likelihood $L(\alpha, \delta) = \prod_{m} P(K_{i_m,j_m} | \mu, \alpha_{i_m}, \delta_{j_m}, \gamma)$, the score equation for $\delta_i$ is $\sum_{m: j_m=i} k_m = \sum_{m: j_m=i} \exp(\mu + \alpha_{i_m} + \delta_i + \gamma h_{i_m})$. Unlike attack strength, defence is inherently relational: a team's defensive record is confounded by the attacking quality of opponents. To isolate $\delta_i$, we solve the coupled system simultaneously. Under the constraint $\sum_i \delta_i = 0$, the estimator satisfies $\hat{\delta}_i = \ln\left(\frac{\text{Goals Conceded}_i}{N_i}\right) - \mu - \overline{\alpha}_{\text{opp}}$, where $\overline{\alpha}_{\text{opp}}$ is the average attack strength of opponents faced. This reveals the structural dependency: defence strength is not an absolute metric but a residual after accounting for opponent offensive potency and league baseline.

## Variables

```json
[
  {
    "name": "\\lambda_{j,i}",
    "meaning": "Expected goals scored by team j against team i",
    "unit": "goals/match"
  },
  {
    "name": "\\delta_i",
    "meaning": "Defence strength parameter for team i",
    "unit": "dimensionless (log scale)"
  },
  {
    "name": "\\overline{\\alpha}_{\\text{opp}}",
    "meaning": "Mean attack strength of opponents faced by team i",
    "unit": "dimensionless (log scale)"
  },
  {
    "name": "N_i",
    "meaning": "Number of matches played by team i",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Compute preliminary attack strengths $\hat{\alpha}_i$ using iterative proportional fitting or GLM solver.
- 2. For each team $i$, calculate total goals conceded $C_i$ and matches played $N_i$.
- 3. Estimate raw defensive rate $r_i = C_i / N_i$.
- 4. Adjust for opponent quality: $\tilde{\delta}_i = \ln(r_i) - \mu - \frac{1}{N_i}\sum_{m: j_m=i} \hat{\alpha}_{i_m}$.
- 5. Apply sum-to-zero constraint: $\hat{\delta}_i = \tilde{\delta}_i - \frac{1}{T}\sum_{k=1}^T \tilde{\delta}_k$.
- 6. Iterate jointly with attack estimation until convergence of $\|\hat{\alpha} - \hat{\alpha}^{(t-1)}\|$ and $\|\hat{\delta} - \hat{\delta}^{(t-1)}\|$ below tolerance.

## Numeric examples

```json
[
  {
    "setup": "Team B concedes 18 goals in 20 matches. League avg $\\mu=0.262$. Average opponent attack strength faced $\\overline{\\alpha}_{\\text{opp}}=0.05$.",
    "steps": "Raw rate $r_B = 18/20 = 0.90$. Log-rate $\\ln(0.90) \\approx -0.105$. Adjusted: $\\tilde{\\delta}_B = -0.105 - 0.262 - 0.05 = -0.417$. Normalize: assume league mean $\\tilde{\\delta}=0$, so $\\hat{\\delta}_B \\approx -0.417$. Exponentiate: $\\exp(-0.417) \\approx 0.659$.",
    "expected": "Defence strength multiplier $\\approx 0.66$, indicating 34% below-league-average vulnerability suppression."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football scores and in-play markets", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9884.t01-1-00069", "doi": "10.1111/1467-9884.t01-1-00069", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Poisson regression model for predicting football match outcomes", "doi": "", "status": "pending_verification"}
- {"title": "Kyriazis, C.", "doi": "", "status": "pending_verification"}
- {"title": "10.3233/JSA-180312", "doi": "10.3233/JSA-180312", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 16 — Away Defence Strength

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
D_{\text{away}}^{(j)} = \frac{\displaystyle \frac{G_{\text{conceded},j}^{\text{away}}}{M_j^{\text{away}}}}{\bar{g}_{\text{league}}} \quad \text{or in log-linear GLM:} \quad \log(\lambda_{A}^{(j)}) = \mu + \alpha_{\text{home}} + \beta_{\text{away}}^{(j)}
$$

## Derivation

1. Begin with observed away goals conceded by team $j$: $G_{\text{conceded},j}^{\text{away}}$.\n2. Divide by number of away matches $M_j^{\text{away}}$ to obtain raw concession rate $r_j$.\n3. Normalize against league-wide mean goals conceded per match $\bar{g}_{\text{league}}$ to yield a dimensionless strength index.\n4. In a GLM framework, assume goal counts follow Poisson($\lambda$) with log-link: $\log(\lambda) = \eta$. The design matrix includes an intercept $\mu$, home attack indicators, and away defence coefficients $\beta_{\text{away}}^{(j)}$.\n5. Maximum likelihood estimation (MLE) or penalized likelihood (ridge/Laplace) solves $\max_\beta \sum_{m} \left[ y_m \eta_m - e^{\eta_m} - \log(y_m!) \right] - \lambda_p \|\beta\|^2$, yielding regularised defence strengths.

## Variables

```json
[
  {
    "name": "G_conceded,j^away",
    "meaning": "Total goals conceded by team j in away fixtures",
    "unit": "count"
  },
  {
    "name": "M_j^away",
    "meaning": "Number of away matches played by team j",
    "unit": "matches"
  },
  {
    "name": "\\bar{g}_league",
    "meaning": "League-average goals conceded per match",
    "unit": "goals/match"
  },
  {
    "name": "\\beta_away^(j)",
    "meaning": "Log-scale away defence coefficient for team j",
    "unit": "dimensionless (log-rate)"
  },
  {
    "name": "\\mu",
    "meaning": "Global intercept (baseline log-goal rate)",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Aggregate historical match results, partitioning into home/away fixtures per team.
- 2. Compute raw concession rates $r_j = G_{\text{conceded},j}^{\text{away}} / M_j^{\text{away}}$.
- 3. Calculate league baseline $\bar{g}_{\text{league}} = \frac{1}{N}\sum_{m} (G_{H,m} + G_{A,m}) / N$.
- 4. Formulate log-linear system with constraints $\sum_j \beta_{\text{away}}^{(j)} = 0$ for identifiability.
- 5. Solve penalised likelihood or Bayesian posterior to obtain regularised $\hat{\beta}_{\text{away}}^{(j)}$.
- 6. Exponentiate to recover multiplicative strength indices $\hat{D}_{\text{away}}^{(j)} = \exp(\hat{\beta}_{\text{away}}^{(j)})$.

## Numeric examples

```json
[
  {
    "setup": "League avg conceded = 1.20 goals/match. Team X conceded 14 goals in 19 away matches.",
    "steps": "Raw rate r_X = 14/19 = 0.7368. D_away^X = 0.7368 / 1.20 = 0.614. With ridge penalty λ_p=0.1 and prior mean 1.0, shrinkage pulls estimate toward 0.82.",
    "expected": "Regularised Away Defence Strength ≈ 0.82 (dimensionless multiplier)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football scores", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/(SICI)1099-1417(199709)16:3<205::AID-SIM669>3.0.CO;2-L", "doi": "10.1002/(SICI)1099-1417(199709)16:3", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian hierarchical model for predicting soccer outcome", "doi": "", "status": "pending_verification"}
- {"title": "Baio, G., Blangiardo, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-985X.2010.00644.x", "doi": "10.1111/j.1467-985X.2010.00644.x", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 3 — Dixon-Coles Model

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\begin{aligned} \lambda_{i,j} &= \exp(\alpha_i + \beta_j) \\ \rho(x, y) &= \begin{cases} 1 - \exp(-\xi \lambda_{i,j}) & \text{if } x = y = 0 \\ 1 - \exp(-\xi \lambda_{i,j} (1 - \frac{1}{x})(1 - \frac{1}{y})) & \text{if } x > 0, y > 0 \\ 1 & \text{otherwise} \end{cases} \\ P(X=x, Y=y) &= \rho(x,y) \cdot \frac{e^{-\lambda_{i,j}} \lambda_{i,j}^{x+y}}{x! y!} \end{aligned}
$$

## Derivation

The standard independent Poisson model assumes $P(X=x, Y=y) = \frac{e^{-\lambda_H}\lambda_H^x}{x!} \frac{e^{-\lambda_A}\lambda_A^y}{y!}$. Dixon and Coles (1997) observed that low-scoring outcomes (especially 0-0, 1-0, 0-1, 1-1) are underrepresented in real football data compared to the independent Poisson prediction. They introduce a multiplicative correction factor $\rho(x,y)$ to the joint probability mass function. The parameter $\xi$ controls the magnitude of this adjustment. For high scores ($x,y \geq 2$), $\rho \to 1$, recovering the independent Poisson assumption. The expected goals $\lambda_{i,j}$ are modeled via log-linear regression on team attack/defense strengths.

## Variables

```json
[
  {
    "name": "$\\lambda_{i,j}$",
    "meaning": "Expected total goals for match between team i (home) and j (away)",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$\\alpha_i$",
    "meaning": "Home advantage and attack strength parameter for team i",
    "unit": "log-goals"
  },
  {
    "name": "$\\beta_j$",
    "meaning": "Defense strength parameter for team j",
    "unit": "log-goals"
  },
  {
    "name": "$\\xi$",
    "meaning": "Dependence parameter controlling the weight of low-score draws",
    "unit": "dimensionless"
  },
  {
    "name": "$X, Y$",
    "meaning": "Observed goals for home and away teams respectively",
    "unit": "integer count"
  }
]
```

## Theoretical algorithm

- 1. Construct the design matrix for team attack and defense parameters including a home advantage term.
- 2. Define the log-likelihood function incorporating the $\rho(x,y)$ correction factor for all observed matches.
- 3. Maximize the likelihood function using Newton-Raphson or BFGS optimization to estimate $\alpha, \beta, \xi$.
- 4. Compute predicted probabilities $P(X=x, Y=y)$ for any scoreline using the estimated parameters.
- 5. Aggregate probabilities to derive market odds (Win/Draw/Loss, Over/Under).

## Numeric examples

```json
[
  {
    "setup": "Home Expected Goals $\\lambda_H = 1.5$, Away Expected Goals $\\lambda_A = 1.0$. $\\xi = 0.15$. Calculate $P(0,0)$.",
    "steps": "Standard Poisson $P(0,0) = e^{-1.5}e^{-1.0} \\approx 0.223$. Correction factor $\\rho(0,0) = 1 - \\exp(-0.15 \\times 1.5) \\approx 1 - 0.7985 = 0.2015$. Adjusted Prob $= 0.223 \\times 0.2015 \\approx 0.045$.",
    "expected": "Approximately 0.045 (significantly lower than independent Poisson due to negative correlation at 0-0)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Draw Probability in Professional Football", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664769723300", "doi": "10.1080/02664769723300", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


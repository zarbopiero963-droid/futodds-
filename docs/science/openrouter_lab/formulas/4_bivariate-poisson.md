# 4 — Bivariate Poisson Distribution

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\begin{aligned} P(X=x, Y=y) &= \sum_{k=0}^{\min(x,y)} \frac{e^{-\lambda_1 - \lambda_3}(\lambda_1)^{x-k}}{(x-k)!} \frac{e^{-\lambda_2 - \lambda_3}(\lambda_2)^{y-k}}{(y-k)!} \frac{e^{-\lambda_3}(\lambda_3)^k}{k!} \\ &= e^{-(\lambda_1 + \lambda_2 + \lambda_3)} \sum_{k=0}^{\min(x,y)} \frac{\lambda_1^{x-k} \lambda_2^{y-k} \lambda_3^k}{(x-k)! (y-k)! k!} \end{aligned}
$$

## Derivation

The Bivariate Poisson distribution arises from three independent latent Poisson variables: $Z_1 \sim \text{Pois}(\lambda_1)$, $Z_2 \sim \text{Pois}(\lambda_2)$, and $Z_3 \sim \text{Pois}(\lambda_3)$. We define $X = Z_1 + Z_3$ and $Y = Z_2 + Z_3$. Here, $Z_1$ represents goals unique to the Home team, $Z_2$ unique to the Away team, and $Z_3$ common goals (representing shared factors like weather, referee strictness, or overall game tempo). The convolution of these independent processes yields the joint PMF shown above. The covariance is $\text{Cov}(X,Y) = \lambda_3$, allowing positive correlation.

## Variables

```json
[
  {
    "name": "$X, Y$",
    "meaning": "Goals scored by Home and Away teams",
    "unit": "integer count"
  },
  {
    "name": "$\\lambda_1$",
    "meaning": "Intensity of Home-specific goal generation",
    "unit": "goals/match"
  },
  {
    "name": "$\\lambda_2$",
    "meaning": "Intensity of Away-specific goal generation",
    "unit": "goals/match"
  },
  {
    "name": "$\\lambda_3$",
    "meaning": "Intensity of Common/Shared goal generation",
    "unit": "goals/match"
  }
]
```

## Theoretical algorithm

- 1. Estimate marginal means $\mu_X$ and $\mu_Y$ from historical data.
- 2. Estimate the covariance $\sigma_{XY}$ from paired observations.
- 3. Solve for parameters: $\lambda_3 = \sigma_{XY}$, $\lambda_1 = \mu_X - \lambda_3$, $\lambda_2 = \mu_Y - \lambda_3$.
- 4. Ensure $\lambda_1, \lambda_2, \lambda_3 \geq 0$. If negative, truncate or use constrained optimization.
- 5. Compute joint probabilities using the summation formula for desired scorelines.

## Numeric examples

```json
[
  {
    "setup": "$\\lambda_1 = 1.2, \\lambda_2 = 0.8, \\lambda_3 = 0.2$. Calculate $P(1,1)$.",
    "steps": "Sum $k=0$ to $1$. Term $k=0$: $\\frac{1.2^1 0.8^1 0.2^0}{1!1!0!} e^{-2.2} = 0.96 e^{-2.2}$. Term $k=1$: $\\frac{1.2^0 0.8^0 0.2^1}{0!0!1!} e^{-2.2} = 0.2 e^{-2.2}$. Sum $= 1.16 e^{-2.2} \\approx 1.16 \\times 0.1108 \\approx 0.1285$.",
    "expected": "Approximately 0.1285."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Bivariate Poisson Distribution", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Lundberg, O.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF02589466", "doi": "10.1007/BF02589466", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


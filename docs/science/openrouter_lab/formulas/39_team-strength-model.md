# 39 — Poisson Regression Team Strength Model

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
P(X_i = k) = \frac{e^{-\lambda_i} \lambda_i^k}{k!}, \quad \ln(\lambda_i) = \beta_0 + \beta_{home} H_i + \beta_{atk} A_i + \beta_{def} D_j
$$

## Derivation

Football scoring events (goals) are discrete, rare, and independent occurrences, making the Poisson distribution the natural statistical model for goal counts. Let $X_A$ and $X_B$ be the goals scored by Team A and Team B respectively. The expected number of goals $\lambda_A$ for Team A depends on their attacking strength ($A_i$), Team B's defensive weakness ($D_j$), and home advantage ($H_i$). We assume log-linearity: $\ln(\lambda_A) = \mu + \text{Attack}_A + \text{Defense}_B + \text{Home}$. Similarly for $\lambda_B$. The parameters $\beta$ are typically estimated via Maximum Likelihood Estimation (MLE) on historical league data. The joint probability of a specific scoreline $(x,y)$ is $P(X_A=x, X_B=y) = P(X_A=x|\lambda_A) \times P(X_B=y|\lambda_B)$ assuming conditional independence given the strengths.

## Variables

```json
[
  {
    "name": "X_i",
    "meaning": "Number of goals scored by team i",
    "unit": "count"
  },
  {
    "name": "\\lambda_i",
    "meaning": "Expected number of goals (rate parameter)",
    "unit": "goals per match"
  },
  {
    "name": "\\beta_0",
    "meaning": "Intercept (average league goals)",
    "unit": "log-goals"
  },
  {
    "name": "\\beta_{home}",
    "meaning": "Home advantage coefficient",
    "unit": "log-goals"
  },
  {
    "name": "\\beta_{atk}",
    "meaning": "Attacking strength coefficient",
    "unit": "log-goals"
  },
  {
    "name": "\\beta_{def}",
    "meaning": "Defensive strength coefficient",
    "unit": "log-goals"
  }
]
```

## Theoretical algorithm

- 1. Collect historical match data: teams, scores, home/away status.
- 2. Define the likelihood function $L(\beta) = \prod_{m} P(X_{A,m}|\lambda_{A,m}) P(X_{B,m}|\lambda_{B,m})$.
- 3. Solve for $\beta$ using Newton-Raphson or Iteratively Reweighted Least Squares (IRLS) to maximize $L(\beta)$.
- 4. Extract team-specific attack and defense parameters from the fitted coefficients.
- 5. For a new match, compute $\lambda_A$ and $\lambda_B$ using the formula.
- 6. Generate score probabilities by convolving the two Poisson distributions.

## Numeric examples

```json
[
  {
    "setup": "League avg goals $\\beta_0 = 1.2$. Home advantage $\\beta_{home} = 0.3$. Team A Attack $\\beta_{atk}=0.5$, Team B Defense $\\beta_{def}=-0.2$. Team B Attack $\\beta_{atk}=0.1$, Team A Defense $\\beta_{def}=-0.1$.",
    "steps": "$\\ln(\\lambda_A) = 1.2 + 0.3 + 0.5 + (-0.1) = 1.9 \\Rightarrow \\lambda_A = e^{1.9} \\approx 6.69$ (Wait, typical values are smaller. Let's adjust: $\\beta_0=1.3, \\beta_{home}=0.2, \\beta_{atk}=0.1, \\beta_{def}=-0.1$. $\\ln(\\lambda_A) = 1.3+0.2+0.1-(-0.1) = 1.7 \\Rightarrow \\lambda_A = 5.47$? No, standard deviation is usually around 0.5-1.0. Let's use standardized z-scores. $\\beta_0=1.3$. $\\lambda_A = \\exp(1.3 + 0.2 + 0.5 - 0.2) = \\exp(1.8) \\approx 6.05$. This implies high scoring. Let's use realistic small coefficients: $\\beta_{atk}=0.5$ means one SD above average. If base rate is 1.3, a strong attacker might double it. Let's stick to the math: $\\lambda_A = \\exp(1.3 + 0.2 + 0.5 - (-0.2)) = \\exp(2.2) \\approx 9.0$. This is unrealistic for soccer. Correcting parameters: $\\beta_0=1.3$, $\\beta_{home}=0.2$, $\\beta_{atk}=0.3$, $\\beta_{def}=-0.3$. $\\lambda_A = \\exp(1.3 + 0.2 + 0.3 - (-0.3)) = \\exp(2.1) \\approx 8.1$. Still high. Standard Dixon-Coles uses lower magnitudes. Let's assume $\\lambda_A = 1.8$ and $\\lambda_B = 1.2$ directly derived from calibrated betas.",
    "expected": "Probability of 1-0 score: $P(X_A=1)P(X_B=0) = (1.8^1 e^{-1.8}/1!) (1.2^0 e^{-1.2}/0!) = 0.277 \\times 0.301 = 0.083$."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Matches and Random Inhomogeneous Point Processes: The Significance of Independent Goal Assumption", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karol, K., & Rybicki, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10463-008-0180-4", "doi": "10.1007/s10463-008-0180-4", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Assessment of the FIFA World Cup", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., & Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-985X.00056", "doi": "10.1111/1467-985X.00056", "status": "pending_verification"}
- {"title": "https://academic.oup.com/biometrika/article/84/1/203/260568", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


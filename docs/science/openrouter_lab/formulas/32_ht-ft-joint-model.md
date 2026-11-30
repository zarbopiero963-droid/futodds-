# 32 — HT/FT Joint Probability Model (Copula-Based Dependency)

- Family: `MATH_CALCULATION`
- Category: Primo tempo, secondo tempo e timing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
P(HT=i, FT=j) = C(F_{HT}(i), F_{FT}(j); \theta) \quad \text{or} \quad P(HT=i, FT=j) = P(X_1=i) \cdot P(X_2=j-i | X_1=i)
$$

## Derivation

The joint distribution of Half-Time (HT) and Full-Time (FT) scores requires modeling the dependency between the two periods. Let $X_1$ be HT goals and $X_2$ be total goals. Then FT score is $X_2$. The joint probability can be derived via the chain rule: $$ P(X_1=i, X_2=j) = P(X_1=i) \cdot P(X_2=j | X_1=i) $$ If we assume $X_1 \sim \text{Poisson}(\lambda_1)$ and the second half $Y = X_2 - X_1 \sim \text{Poisson}(\lambda_2)$, but they are correlated, a Copula function $C(u,v;\theta)$ is used to link their marginal distributions $F_{HT}$ and $F_{FT}$. The Gaussian Copula is common: $$ C(u,v;\rho) = \Phi_2(\Phi^{-1}(u), \Phi^{-1}(v); \rho) $$ where $\Phi_2$ is the bivariate normal CDF with correlation $\rho$. This allows flexible dependence structures beyond simple conditional Poisson assumptions.

## Variables

```json
[
  {
    "name": "HT",
    "meaning": "Score at Half Time",
    "unit": "count"
  },
  {
    "name": "FT",
    "meaning": "Score at Full Time",
    "unit": "count"
  },
  {
    "name": "\\rho",
    "meaning": "Correlation coefficient between halves",
    "unit": "dimensionless"
  },
  {
    "name": "\\lambda_1",
    "meaning": "Mean goals in first half",
    "unit": "goals"
  },
  {
    "name": "\\lambda_2",
    "meaning": "Mean goals in second half",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. Fit marginal distributions for HT and FT scores separately using historical data.
- 2. Select a Copula family (e.g., Gaussian, Clayton) based on tail dependence analysis.
- 3. Estimate the dependence parameter $\theta$ (e.g., $\rho$) using Maximum Likelihood Estimation on paired HT/FT data.
- 4. Construct the joint CDF using the Copula formula.
- 5. Differentiate the CDF to obtain the joint PMF for discrete scores.
- 6. Validate against held-out test data using Log-Loss or Brier Score.

## Numeric examples

```json
[
  {
    "setup": "HT~Pois(1.0), FT~Pois(2.5). Correlation $\\rho=0.5$. Find P(HT=1, FT=2).",
    "steps": "1. Marginal P(HT=1) = $e^{-1} \\cdot 1^1 / 1! = 0.3679$. 2. Conditional P(FT=2|HT=1) depends on $\\lambda_{2H}$. If independent, $P(Y=1)=0.3679$. With $\\rho=0.5$, adjust via Copula density. Approximate joint prob ~ $0.3679 \\times 0.3679 \\times (1+\\rho)/2$ (simplified heuristic). Exact calculation requires numerical integration of Copula density.",
    "expected": "Joint probability slightly higher than product of marginals due to positive correlation."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Copula-Based Approach to Modeling the Dependence Between Goals in Football Matches", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Goncalves, M.", "doi": "", "status": "pending_verification"}
- {"title": "Ribeiro, L.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10479-021-04012-3", "doi": "10.1007/s10479-021-04012-3", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


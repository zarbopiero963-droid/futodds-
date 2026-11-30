# 28 — Full-Time Goal Model (Independent Poisson)

- Family: `MATH_CALCULATION`
- Category: Primo tempo, secondo tempo e timing
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\lambda_{FT} = \lambda_1 + \lambda_2 \\ P(X=k) = \frac{e^{-\lambda_{FT}} \lambda_{FT}^k}{k!}
$$

## Derivation

Let $N_1(t)$ and $N_2(t)$ be independent homogeneous Poisson processes representing goals scored by Team 1 and Team 2, respectively. The rate parameters are $\lambda_1$ and $\lambda_2$ per full match duration $T$. The total number of goals in the match is $S = N_1(T) + N_2(T)$. By the superposition property of independent Poisson processes, $S$ follows a Poisson distribution with parameter $\lambda_{FT} = \lambda_1 + \lambda_2$. The probability mass function for observing exactly $k$ total goals is given by the standard Poisson PMF.

## Variables

```json
[
  {
    "name": "$\\lambda_1$",
    "meaning": "Expected goals for Home Team",
    "unit": "goals/match"
  },
  {
    "name": "$\\lambda_2$",
    "meaning": "Expected goals for Away Team",
    "unit": "goals/match"
  },
  {
    "name": "$\\lambda_{FT}$",
    "meaning": "Total expected goals in match",
    "unit": "goals/match"
  },
  {
    "name": "$k$",
    "meaning": "Observed integer goal count",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Retrieve pre-match offensive/defensive strength indices for both teams.
- 2. Calibrate against league average goals per game to derive base rates $\lambda_1$ and $\lambda_2$.
- 3. Compute $\lambda_{FT} = \lambda_1 + \lambda_2$.
- 4. Apply Poisson PMF to calculate $P(S=k)$ for $k \in \{0, 1, ..., 10\}$.
- 5. Aggregate probabilities for Over/Under markets if required.

## Numeric examples

```json
[
  {
    "setup": "Home Team $\\lambda_1=1.8$, Away Team $\\lambda_2=1.2$. Calculate prob of exactly 2 total goals.",
    "steps": "$\\lambda_{FT} = 1.8 + 1.2 = 3.0$. $P(S=2) = \\frac{e^{-3.0} 3.0^2}{2!} = \\frac{0.0498 \\times 9}{2} = 0.2241$.",
    "expected": "0.2241"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Matches Using Random-Walk Models Based on Sports Two-Way Tables", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coates, G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664769723238", "doi": "10.1080/02664769723238", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


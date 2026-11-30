# 64 — Actual Points vs Expected Points (xPTS) Gap Analysis

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\Delta P_t = \sum_{i=1}^{t} \left( p_i - \hat{p}_i \right)
$$

## Derivation

Let $M$ be a sequence of matches played by a team up to time $t$. For each match $i$, let $A_i$ be the actual points obtained (3 for win, 1 for draw, 0 for loss). Let $\hat{p}_i$ be the expected points derived from the probability distribution of outcomes. Typically, $\hat{p}_i$ is calculated using a Poisson or Bivariate Poisson model for goals, or directly from logistic regression probabilities of Win/Draw/Loss. The gap $\Delta P_t$ represents the cumulative deviation of realized performance from statistical expectation. A positive $\Delta P_t$ indicates over-performance (luck or finishing quality), while negative indicates under-performance.

## Variables

```json
[
  {
    "name": "$\\Delta P_t$",
    "meaning": "Cumulative points gap at time $t$",
    "unit": "points"
  },
  {
    "name": "$A_i$",
    "meaning": "Actual points in match $i$",
    "unit": "points"
  },
  {
    "name": "$\\hat{p}_i$",
    "meaning": "Expected points in match $i$",
    "unit": "points"
  },
  {
    "name": "$t$",
    "meaning": "Number of matches played",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Define the match history $M = \{m_1, m_2, ..., m_t\}$.
- 2. For each match $m_i$, estimate home and away attack/defense strengths using a Poisson GLM or Elo-based conversion.
- 3. Calculate expected goals $\lambda_{h,i}$ and $\lambda_{a,i}$ for both teams.
- 4. Compute outcome probabilities: $P(Win)$, $P(Draw)$, $P(Loss)$ using Skellam distribution or numerical integration of joint Poisson probabilities.
- 5. Derive expected points $\hat{p}_i = 3 \cdot P(Win) + 1 \cdot P(Draw)$.
- 6. Retrieve actual points $A_i$ from match results.
- 7. Accumulate the difference: $\Delta P_t = \Delta P_{t-1} + (A_i - \hat{p}_i)$.
- 8. Normalize by variance if necessary for z-score analysis.

## Numeric examples

```json
[
  {
    "setup": "Team plays 3 matches. Match 1: Expected Win Prob 0.6, Actual Win. Match 2: Expected Draw Prob 0.3, Win Prob 0.3, Loss Prob 0.4. Actual Draw. Match 3: Expected Win Prob 0.2, Actual Loss.",
    "steps": "1. Match 1: $\\hat{p}_1 = 3(0.6) + 1(0.2) = 2.0$. $A_1 = 3$. Diff = $+1.0$. Cumul = $1.0$. 2. Match 2: $\\hat{p}_2 = 3(0.3) + 1(0.3) = 1.2$. $A_2 = 1$. Diff = $-0.2$. Cumul = $0.8$. 3. Match 3: $\\hat{p}_3 = 3(0.2) + 1(0.3) = 0.9$. $A_3 = 0$. Diff = $-0.9$. Cumul = $-0.1$.",
    "expected": "$\\Delta P_3 = -0.1$ points."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: A Statistical Measure of Shot Quality", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hannah Davis", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.statsbomb.com/wp-content/uploads/2016/05/Expected-Goals-Davis.pdf", "doi": "", "status": "pending_verification"}
- {"title": "The Science of Soccer", "doi": "", "status": "pending_verification"}
- {"title": "David J. Miller", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511546255", "doi": "10.1017/CBO9780511546255", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


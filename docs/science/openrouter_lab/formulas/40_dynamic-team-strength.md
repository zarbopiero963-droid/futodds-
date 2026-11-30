# 40 — Dynamic Team Strength (Elo with Time-Decay)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\hat{S}_t = \alpha S_{t-1} + (1 - \alpha) \left( S_{t-1} + K \cdot (R_{actual} - R_{expected}) \right)
$$

## Derivation

The model extends the standard Elo rating system by introducing a time-decay factor $\alpha$ to account for team form volatility. Standard Elo updates are: $S_t = S_{t-1} + K(R_{actual} - E(S_{t-1}))$. To incorporate recency bias, we treat the previous strength $S_{t-1}$ as a prior and the new Elo update as a likelihood signal. The dynamic strength $\hat{S}_t$ is a convex combination of the persistent historical strength ($S_{t-1}$) and the updated post-match strength. This can be viewed as an Exponential Smoothing filter applied to the Elo sequence. Let $U_t = S_{t-1} + K(R_{actual} - E(S_{t-1}))$ be the raw Elo update. Then $\hat{S}_t = \alpha S_{t-1} + (1-\alpha)U_t$. Substituting $U_t$, we get $\hat{S}_t = \alpha S_{t-1} + (1-\alpha)(S_{t-1} + K(R_{actual} - E(S_{t-1}))) = S_{t-1} + (1-\alpha)K(R_{actual} - E(S_{t-1}))$. This effectively reduces the learning rate $K$ to $K' = K(1-\alpha)$, penalizing older data more heavily.

## Variables

```json
[
  {
    "name": "$\\hat{S}_t$",
    "meaning": "Estimated team strength at time $t$ (post-match adjustment)",
    "unit": "rating points"
  },
  {
    "name": "$S_{t-1}$",
    "meaning": "Team strength rating before match $t$",
    "unit": "rating points"
  },
  {
    "name": "$K$",
    "meaning": "Elo K-factor (sensitivity to outcomes)",
    "unit": "dimensionless"
  },
  {
    "name": "$R_{actual}$",
    "meaning": "Actual outcome score (1 for win, 0.5 for draw, 0 for loss)",
    "unit": "binary/ternary"
  },
  {
    "name": "$R_{expected}$",
    "meaning": "Expected outcome probability derived from strength difference",
    "unit": "probability [0,1]"
  },
  {
    "name": "$\\alpha$",
    "meaning": "Decay coefficient (memory retention)",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Initialize team ratings $S_0$ based on historical league position or seed value.
- 2. For each match $t$, calculate expected score $R_{expected} = \frac{1}{1 + 10^{(S_{opponent} - S_{team})/400}}$.
- 3. Compute the raw Elo update: $\Delta S = K \cdot (R_{actual} - R_{expected})$.
- 4. Apply the decay filter: $\hat{S}_t = S_{t-1} + (1 - \alpha) \Delta S$.
- 5. Update state for next iteration: $S_{t} \leftarrow \hat{S}_t$.

## Numeric examples

```json
[
  {
    "setup": "Team A (Rating 1500) vs Team B (Rating 1600). Match result: Team A wins. $K=32$, $\\alpha=0.8$.",
    "steps": "1. $R_{expected} = 1 / (1 + 10^{(1600-1500)/400}) = 1 / (1 + 10^{0.25}) \\approx 0.36$. 2. $R_{actual} = 1$. 3. $\\Delta S = 32 * (1 - 0.36) = 32 * 0.64 = 20.48$. 4. $\\hat{S}_A = 1500 + (1-0.8)*20.48 = 1500 + 4.096 = 1504.1$. 5. Opponent update uses same logic but negative delta.",
    "expected": "New Rating $\\hat{S}_A \\approx 1504.1$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Rating of Chess Players Past and Present", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Arpad E. Elo", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/B978-0-08-022084-8.50012-6", "doi": "10.1016/B978-0-08-022084-8.50012-6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


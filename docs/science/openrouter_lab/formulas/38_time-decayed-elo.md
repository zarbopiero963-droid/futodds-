# 38 — Time-Decayed Elo (Exponential Moving Average Variant)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
S_t = \alpha R_t + (1 - \alpha) S_{t-1}
$$

## Derivation

The standard Elo rating system updates a player's or team's strength $R$ after each match based on the expected score $E$ and actual score $S_{actual}$: $R' = R + K(S_{actual} - E)$. This is a stochastic approximation of the true underlying strength. To account for temporal non-stationarity (team form changes), we treat the Elo rating not as a static parameter but as a state variable in an exponential smoothing filter. Let $S_t$ be the estimated strength at time $t$. The update rule becomes a weighted average of the most recent observed performance metric (or updated Elo score $R_t$) and the previous estimate $S_{t-1}$. The weight $\alpha$ determines the memory decay rate. If $\alpha$ is high, the model reacts quickly to recent changes; if low, it retains historical stability.

## Variables

```json
[
  {
    "name": "S_t",
    "meaning": "Current time-decayed strength estimate",
    "unit": "dimensionless (rating points)"
  },
  {
    "name": "R_t",
    "meaning": "Raw Elo score updated after match t",
    "unit": "dimensionless (rating points)"
  },
  {
    "name": "S_{t-1}",
    "meaning": "Previous time-decayed strength estimate",
    "unit": "dimensionless (rating points)"
  },
  {
    "name": "\\alpha",
    "meaning": "Smoothing factor / learning rate",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Initialize $S_0$ using the baseline Elo rating of the team.
- 2. For each completed match $t$, calculate the raw Elo update $\Delta R_t = K(S_{actual} - E)$.
- 3. Update the raw score: $R_t = R_{t-1} + \Delta R_t$.
- 4. Apply exponential smoothing: $S_t = \alpha R_t + (1 - \alpha) S_{t-1}$.
- 5. Use $S_t$ as the input strength feature for subsequent probability models.

## Numeric examples

```json
[
  {
    "setup": "Team A has $S_{t-1} = 1500$. Raw Elo update $R_t$ increases by 10 points due to a win, so $R_t = 1510$. Let $\\alpha = 0.2$.",
    "steps": "$S_t = 0.2(1510) + 0.8(1500) = 302 + 1200 = 1502$.",
    "expected": "New smoothed strength $S_t = 1502$."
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
- {"title": "N/A (Book)", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://en.wikipedia.org/wiki/Elo_rating_system", "doi": "", "status": "pending_verification"}
- {"title": "Exponential Smoothing: The State of the Art", "doi": "", "status": "pending_verification"}
- {"title": "Hyndman, R.J., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10463-008-0178-y", "doi": "10.1007/s10463-008-0178-y", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


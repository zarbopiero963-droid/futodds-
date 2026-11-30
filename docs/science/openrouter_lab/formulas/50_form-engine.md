# 50 — Exponential Moving Average (EMA) Form Engine

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
F_t = \alpha r_t + (1 - \alpha) F_{t-1}, \quad \text{where } \alpha = \frac{2}{T + 1}
$$

## Derivation

The form engine aims to capture recent team momentum while discarding outdated information. Let $r_t$ be the performance residual (e.g., actual goals scored minus expected goals, or Elo change) at time $t$. We model the current form $F_t$ as an exponentially weighted average of past residuals. This is equivalent to an AR(1) process with specific noise properties or a first-order low-pass filter. The smoothing factor $\alpha$ determines the decay rate. A smaller $\alpha$ (larger $T$) gives more weight to history; a larger $\alpha$ reacts faster to recent changes. The choice $\alpha = \frac{2}{T+1}$ ensures that the effective look-back window is approximately $T$ periods, providing a standard heuristic for matching the 'half-life' of the signal.

## Variables

```json
[
  {
    "name": "F_t",
    "meaning": "Form score at time t (momentum indicator)",
    "unit": "dimensionless (standardized residuals)"
  },
  {
    "name": "r_t",
    "meaning": "Performance residual at time t (e.g., xG difference)",
    "unit": "goals or Elo points"
  },
  {
    "name": "\\alpha",
    "meaning": "Smoothing constant (learning rate)",
    "unit": "dimensionless"
  },
  {
    "name": "T",
    "meaning": "Effective look-back period (window size)",
    "unit": "matches or days"
  }
]
```

## Theoretical algorithm

- 1. Define the performance metric $r_t$ for each match (e.g., Goal Difference normalized by opponent strength).
- 2. Select the window size $T$ based on desired responsiveness (e.g., last 5 games).
- 3. Calculate the smoothing factor $\alpha = \frac{2}{T + 1}$.
- 4. Initialize $F_0$ (e.g., to 0 or the mean of initial observations).
- 5. Iteratively compute $F_t = \alpha r_t + (1 - \alpha) F_{t-1}$ for each subsequent match.

## Numeric examples

```json
[
  {
    "setup": "Team B has residuals $r_t$: [-1, 2, -2, 3, 1]. Let $T=5$, so $\\alpha = 2/(5+1) = 0.333$. Initial $F_0 = 0$.",
    "steps": "t=1: $F_1 = 0.333(-1) + 0.667(0) = -0.333$. t=2: $F_2 = 0.333(2) + 0.667(-0.333) = 0.666 - 0.222 = 0.444$. t=3: $F_3 = 0.333(-2) + 0.667(0.444) = -0.666 + 0.296 = -0.370$. t=4: $F_4 = 0.333(3) + 0.667(-0.370) = 0.999 - 0.247 = 0.752$. t=5: $F_5 = 0.333(1) + 0.667(0.752) = 0.333 + 0.502 = 0.835$.",
    "expected": "Final form score $F_5 \\approx 0.835$, indicating positive recent momentum despite earlier volatility."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Forecasting: Principles and Practice", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hyndman, R.J.; Athanasopoulos, G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-52419-0", "doi": "10.1007/978-3-319-52419-0", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://otexts.com/fpp2/", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Methods in Sports", "doi": "", "status": "pending_verification"}
- {"title": "Stern, H.", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/tast.2010.0001", "doi": "10.1198/tast.2010.0001", "status": "pending_verification"}
- {"title": "https://www.amstat.org/publications/tast/index.cfm", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


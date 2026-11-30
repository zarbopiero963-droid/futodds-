# 34 — Period Goal Ratio Model (Time-Decayed Intensity)

- Family: `MATH_CALCULATION`
- Category: Primo tempo, secondo tempo e timing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\begin{aligned}
& \text{Let } G(t) \text{ be cumulative goals up to time } t. \\
& \text{Intensity } \lambda(t) = \lambda_0 \cdot e^{-\eta t} \cdot (1 + \delta \cdot S(t)) \\
& \text{Expected Goals in period } [t_1, t_2]: \\
& E[G(t_2) - G(t_1)] = \int_{t_1}^{t_2} \lambda(t) dt \\
& \text{Simplified for discrete periods (e.g., 15-min blocks):} \\
& \hat{\lambda}_k = \bar{g} \cdot w_k \cdot \left( \frac{\text{Recent Form Factor}}{\text{League Average}} \right)
\end{aligned}
$$

## Derivation

1. **Temporal Decay**: Football matches often exhibit a decay in intensity or a U-shaped pattern (high start, dip, high end). We model the instantaneous rate $\lambda(t)$ as a function of time $t$.
2. **Exponential Decay Component**: The term $e^{-\eta t}$ captures the general fatigue effect or tactical settling. If $\eta < 0$, it represents increasing intensity (common in late stages).
3. **State Dependency**: The term $(1 + \delta S(t))$ adjusts intensity based on the score state $S(t)$ (e.g., chasing a game increases effort).
4. **Integration**: The expected number of goals in a specific interval is the integral of the rate function over that interval. For discrete betting markets (e.g., 'Next Goal in Next 15 mins'), we approximate this integral as a weighted sum.

## Variables

```json
[
  {
    "name": "G(t)",
    "meaning": "Cumulative goals at time t",
    "unit": "count"
  },
  {
    "name": "lambda(t)",
    "meaning": "Instantaneous goal scoring rate at time t",
    "unit": "goals/min"
  },
  {
    "name": "lambda_0",
    "meaning": "Base initial scoring rate",
    "unit": "goals/min"
  },
  {
    "name": "eta",
    "meaning": "Temporal decay/growth coefficient",
    "unit": "1/min"
  },
  {
    "name": "S(t)",
    "meaning": "Score state variable (e.g., goal difference)",
    "unit": "goals"
  },
  {
    "name": "delta",
    "meaning": "Sensitivity of intensity to score state",
    "unit": "1/goals"
  }
]
```

## Theoretical algorithm

- 1. Define the time intervals of interest (e.g., 0-15, 15-30, ...).
- 2. Estimate base rate $\lambda_0$ from league averages and team strength.
- 3. Determine temporal profile parameters $\eta$ based on historical match data (do teams slow down or speed up?).
- 4. Calculate the expected intensity $\lambda(t)$ for the current minute $t$.
- 5. Integrate $\lambda(t)$ over the remaining duration of the period to get expected goals for that period.
- 6. Convert expected goals to probabilities using Poisson PMF.

## Numeric examples

```json
[
  {
    "setup": "Match in 75th minute. Base rate $\\lambda_0 = 0.05$ goals/min. Decay $\\eta = -0.005$ (increasing intensity). Current score 0-0. Period: 75-90 min (15 mins).",
    "steps": "1. Rate at t=75: $\\lambda(75) = 0.05 \\cdot e^{-(-0.005)(75)} = 0.05 \\cdot e^{0.375} \\approx 0.073$. 2. Rate at t=90: $\\lambda(90) = 0.05 \\cdot e^{0.45} \\approx 0.079$. 3. Approximate integral: Average rate $\\approx 0.076$. 4. Expected goals in 15 mins: $0.076 \\times 15 = 1.14$.",
    "expected": "Expected goals in final 15 mins is 1.14. Prob(No Goal) = $e^{-1.14} \\approx 0.32$. Prob(At least 1 Goal) = 0.68."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling the dynamics of football matches using Hawkes processes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "McHale, I.G., & Cottrell, M.W.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10479-016-2338-4", "doi": "10.1007/s10479-016-2338-4", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical analysis of football match data", "doi": "", "status": "pending_verification"}
- {"title": "Reep, C., & Powell, L.", "doi": "", "status": "pending_verification"}
- {"title": "https://books.google.com/books?id=ZqYzAAAAMAAJ", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


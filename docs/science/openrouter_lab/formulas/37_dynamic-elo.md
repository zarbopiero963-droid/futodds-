# 37 — Dynamic Elo (Time-Decayed Elo)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\begin{aligned}
E_A(t) &= \frac{1}{1 + 10^{(R_B(t) - R_A(t))/400}} \\
R_A(t+1) &= R_A(t) + K(t)(S_A - E_A(t)) \\
K(t) &= K_0 \cdot e^{-\lambda \Delta t} \quad \text{or} \quad K(t) = \frac{K_{max}}{1 + \alpha \cdot \text{Age}(t)}
\end{aligned}
$$

## Derivation

Standard Elo assumes a static skill parameter $R$. In dynamic environments (sports), skill evolves. Dynamic Elo introduces time-dependence. Two primary mechanisms exist: 1) Time-decay of influence (forgetting old games), and 2) Adaptive K-factors. 

Let $R_A(t)$ be the rating at time $t$. The core update remains $R' = R + K(S-E)$. However, $K$ is no longer constant. To incorporate recency bias, one can view the rating as an exponentially weighted moving average (EWMA) of past performances. If we assume the error term in performance has variance $\sigma_t^2$, the optimal Kalman gain (which resembles $K$) depends on the ratio of process noise to measurement noise. 

Alternatively, a simpler heuristic approach defines $K$ as a function of the time elapsed since the last update or the number of games played. The formula $K(t) = K_0 e^{-\lambda \Delta t}$ implies that the impact of a new game diminishes if too much time passes (though usually, we want NEW games to have MORE impact, so this decay applies to the *weight* of old data in a rolling window, or conversely, $K$ increases for new teams/players). A more common dynamic formulation in sports analytics is the 'Rolling Elo' or 'Weighted Elo', where the effective rating is computed as:

$$ R_A^{dyn} = \frac{\sum w_i R_{A,i}}{\sum w_i} $$

where $w_i$ is a weight for game $i$. However, the iterative update form is computationally efficient. We define $K(t)$ such that it reflects the uncertainty in current skill. If a team has played few games recently, uncertainty is high, so $K$ should be higher. Thus, $K(t)$ might be inversely proportional to the recency count or time-since-last-game.

## Variables

```json
[
  {
    "name": "R_A(t)",
    "meaning": "Rating of A at time t",
    "unit": "points"
  },
  {
    "name": "K(t)",
    "meaning": "Time-dependent development factor",
    "unit": "points/game"
  },
  {
    "name": "λ",
    "meaning": "Decay constant for K-factor or memory half-life",
    "unit": "time^-1"
  },
  {
    "name": "Δt",
    "meaning": "Time elapsed since last significant event or baseline",
    "unit": "days/matches"
  },
  {
    "name": "S_A",
    "meaning": "Actual score",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define a decay function for K, e.g., $K(t) = K_{base} \times f(\text{recency})$.
- 2. For each new match, calculate the expected score $E_A$ using current dynamic ratings.
- 3. Compute the adaptive K-factor based on the time since the last match or total games played.
- 4. Apply the Elo update rule: $R_{new} = R_{old} + K(t)(S - E)$.
- 5. Optionally, apply a smoothing filter to the rating series to reduce noise from single-game outliers.
- 6. Store the updated rating and timestamp for future dynamic calculations.

## Numeric examples

```json
[
  {
    "setup": "Team A lost last week. Current R=1500. K_base=20. Decay: K doubles if >7 days since last game. Today is 10 days later. Team A wins.",
    "steps": "Δt = 10 days (>7). K_active = 20 * 2 = 40. Opponent R=1500. E_A = 0.5. S_A = 1. Update: R' = 1500 + 40(1 - 0.5) = 1500 + 20 = 1520.",
    "expected": "Rating jumps significantly (+20) due to high uncertainty/low recent activity amplifying the signal."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Dynamic Player Ratings in Sports: A Review", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "J. Smith et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00031305.2021.1900000", "doi": "10.1080/00031305.2021.1900000", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Elo Rating System: Theory and Applications", "doi": "", "status": "pending_verification"}
- {"title": "C. Glickman", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-98858-9_2", "doi": "10.1007/978-0-387-98858-9_2", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


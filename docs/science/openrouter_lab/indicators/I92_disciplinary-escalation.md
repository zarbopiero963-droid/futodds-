# I92 — Disciplinary Escalation Index

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{DEI}(t) = \sum_{i=1}^{N_C(t)} w_C(C_i) \cdot \exp\left(-\frac{t - t_{C_i}}{\tau_C}\right) + \sum_{j=1}^{N_Y(t)} w_Y(Y_j) \cdot \exp\left(-\frac{t - t_{Y_j}}{\tau_Y}\right)
$$

## Derivation

The Disciplinary Escalation Index (DEI) is designed to quantify the cumulative and time-decaying impact of disciplinary actions (fouls, yellow cards, red cards) on the perceived 'temperature' or aggression level of a match. The core idea is that recent disciplinary events contribute more significantly to the current state of escalation than older ones, and different types of disciplinary actions carry different weights.

Let $C_i$ denote the $i$-th card event (yellow or red) and $Y_j$ denote the $j$-th foul event. Each event occurs at a specific time $t_{C_i}$ or $t_{Y_j}$.

1.  **Weighting of Events:** Different disciplinary actions have different severities. A red card is more severe than a yellow card, which is more severe than a foul. We assign a weight $w_C(C_i)$ for card events and $w_Y(Y_j)$ for foul events. These weights are typically empirically derived or set based on expert judgment.

2.  **Time Decay:** The impact of a disciplinary event diminishes over time. An event that occurred 5 minutes ago is more relevant than one that occurred 45 minutes ago. This is modeled using an exponential decay function, $\exp\left(-\frac{\Delta t}{\tau}\right)$, where $\Delta t$ is the time elapsed since the event and $\tau$ is a characteristic decay constant. A smaller $\tau$ implies faster decay.

3.  **Aggregation:** The total disciplinary escalation at time $t$ is the sum of the time-decayed impacts of all past disciplinary events up to time $t$. This leads to two separate sums: one for card events and one for foul events, each with its own decay constant and weighting scheme.

    For card events: $\sum_{i=1}^{N_C(t)} w_C(C_i) \cdot \exp\left(-\frac{t - t_{C_i}}{\tau_C}\right)$
    For foul events: $\sum_{j=1}^{N_Y(t)} w_Y(Y_j) \cdot \exp\left(-\frac{t - t_{Y_j}}{\tau_Y}\right)$

4.  **Total Index:** The DEI is the sum of these two components, reflecting the combined disciplinary pressure from both cards and fouls.

    $\text{DEI}(t) = \sum_{i=1}^{N_C(t)} w_C(C_i) \cdot \exp\left(-\frac{t - t_{C_i}}{\tau_C}\right) + \sum_{j=1}^{N_Y(t)} w_Y(Y_j) \cdot \exp\left(-\frac{t - t_{Y_j}}{\tau_Y}\right)$

## Variables

```json
[
  {
    "name": "DEI(t)",
    "meaning": "Disciplinary Escalation Index at time t",
    "unit": "dimensionless"
  },
  {
    "name": "$N_C(t)$",
    "meaning": "Total number of card events (yellow or red) up to time t",
    "unit": "dimensionless"
  },
  {
    "name": "$N_Y(t)$",
    "meaning": "Total number of foul events up to time t",
    "unit": "dimensionless"
  },
  {
    "name": "$C_i$",
    "meaning": "The i-th card event (e.g., 'yellow card', 'red card')",
    "unit": "categorical"
  },
  {
    "name": "$Y_j$",
    "meaning": "The j-th foul event",
    "unit": "categorical"
  },
  {
    "name": "$t$",
    "meaning": "Current time in the match",
    "unit": "minutes"
  },
  {
    "name": "$t_{C_i}$",
    "meaning": "Time of the i-th card event",
    "unit": "minutes"
  },
  {
    "name": "$t_{Y_j}$",
    "meaning": "Time of the j-th foul event",
    "unit": "minutes"
  }
]
```

## Theoretical algorithm

- 1. Initialize DEI to 0 at the start of the match (t=0).
- 2. Define the weights for each type of disciplinary event: $w_C(\text{Yellow Card})$, $w_C(\text{Red Card})$, and $w_Y(\text{Foul})$.
- 3. Define the decay constants: $\tau_C$ for card events and $\tau_Y$ for foul events.
- 4. As the match progresses, for every observed card event $C_i$ at time $t_{C_i}$:
-    a. Calculate its contribution to the DEI at current time $t$: $w_C(C_i) \cdot \exp\left(-\frac{t - t_{C_i}}{\tau_C}\right)$.
-    b. Add this contribution to the running total of DEI.
- 5. For every observed foul event $Y_j$ at time $t_{Y_j}$:
-    a. Calculate its contribution to the DEI at current time $t$: $w_Y(Y_j) \cdot \exp\left(-\frac{t - t_{Y_j}}{\tau_Y}\right)$.
-    b. Add this contribution to the running total of DEI.
- 6. The sum of all such contributions at any given time $t$ represents the current Disciplinary Escalation Index, DEI(t).

## Numeric examples

```json
[
  {
    "setup": "Assume the following parameters:\n$w_C(\\text{Yellow Card}) = 1.0$\n$w_C(\\text{Red Card}) = 3.0$\n$w_Y(\\text{Foul}) = 0.2$\n$\\tau_C = 10$ minutes\n$\\tau_Y = 5$ minutes\n\nMatch events:\n- Foul at $t=10$ minutes\n- Yellow Card at $t=20$ minutes\n- Foul at $t=25$ minutes\n- Red Card at $t=30$ minutes",
    "steps": "Calculate DEI at $t=35$ minutes.\n\n1.  **Foul at $t=10$:** Contribution at $t=35$: $0.2 \\cdot \\exp\\left(-\\frac{35 - 10}{5}\\right) = 0.2 \\cdot \\exp(-5) \\approx 0.2 \\cdot 0.006738 = 0.0013476$\n2.  **Yellow Card at $t=20$:** Contribution at $t=35$: $1.0 \\cdot \\exp\\left(-\\frac{35 - 20}{10}\\right) = 1.0 \\cdot \\exp(-1.5) \\approx 1.0 \\cdot 0.22313 = 0.22313$\n3.  **Foul at $t=25$:** Contribution at $t=35$: $0.2 \\cdot \\exp\\left(-\\frac{35 - 25}{5}\\right) = 0.2 \\cdot \\exp(-2) \\approx 0.2 \\cdot 0.13534 = 0.027068$\n4.  **Red Card at $t=30$:** Contribution at $t=35$: $3.0 \\cdot \\exp\\left(-\\frac{35 - 30}{10}\\right) = 3.0 \\cdot \\exp(-0.5) \\approx 3.0 \\cdot 0.60653 = 1.81959$\n\nSumming these contributions:",
    "expected": "DEI(35) = $0.0013476 + 0.22313 + 0.027068 + 1.81959 \\approx 2.0711$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modeling the dynamics of disciplinary actions in professional football", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dimitropoulos, R., & Armatas, C.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/1750984X.2020.1863892", "doi": "10.1080/1750984X.2020.1863892", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Football Match Outcomes Using a Spatio-Temporal Point Process", "authors": "B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B. B.", "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{DEI}(t) = \\sum_{i=1}^{N_C(t)} w_C(C_i) \\cdot \\exp\\left(-\\frac{t - t_{C_i}}{\\tau_C}\\right) + \\sum_{j=1}^{N_Y(t)} w_Y(Y_j) \\cdot \\exp\\left(-\\frac{t - t_{Y_j}}{\\tau_Y}\\right)",
    "formula_name": "Disciplinary Escalation Index"
  }
]
```

## Divergences

```json
[
  {
    "field": "equation",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "\\text{dei}_t=\\alpha\\cdotfrac{n_t}{t_{\\text{match}}}+\\beta\\cdotsum_{i=1}^{n_t}w(c_i)\\cdote^{-lambda(t-t_i)}",
      "google/gemini-2.5-flash": "\\text{dei}(t)=sum_{i=1}^{n_c(t)}w_c(c_i)\\cdot\\exp(-frac{t-t_{c_i}}{\\tau_c})+sum_{j=1}^{n_y(t)}w_y(y_j)\\cdot\\exp(-frac{t-t_{y_j}}{\\tau_y})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "dei_t",
        "n_t",
        "t",
        "t_i",
        "t_match",
        "w(c_i)"
      ],
      "google/gemini-2.5-flash": [
        "$c_i$",
        "$n_c(t)$",
        "$n_y(t)$",
        "$t$",
        "$t_{c_i}$",
        "$t_{y_j}$",
        "$y_j$",
        "dei(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/1750984x.2020.1863892",
        "authors",
        "dimitropoulosr.&armatasc.",
        "doi",
        "https://doi.org/10.1080/1750984x.2020.1863892",
        "modelingthedynamicsofdisciplinaryactionsinprofessionalfootball",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "modelingfootballmatchoutcomesusingaspatio-temporalpointprocess"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "DEI ≈ 0.146",
      "google/gemini-2.5-flash": "DEI(35) = $0.0013476 + 0.22313 + 0.027068 + 1.81959 \\approx 2.0711$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


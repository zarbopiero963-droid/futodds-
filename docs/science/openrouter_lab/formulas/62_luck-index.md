# 62 — Luck Index (Expected Goals Deviation)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\mathcal{L}_i = \frac{(xG_i - G_i) + (xGA_i - GA_i)}{N_{matches}}
$$

## Derivation

The Luck Index quantifies the deviation between actual outcomes and probabilistic expectations. It is derived from the difference between Expected Goals For ($xG$) and Actual Goals For ($G$), and Expected Goals Against ($xGA$) and Actual Goals Against ($GA$). A positive value indicates over-performance (luck or finishing efficiency), while a negative value indicates under-performance. The index is normalized by the number of matches $N$ to allow temporal comparison. Formally, let $\epsilon_t = (xG_t - G_t) + (xGA_t - GA_t)$ be the goal-level luck in match $t$. Then $\mathcal{L} = \frac{1}{N}\sum_{t=1}^{N} \epsilon_t$. Under the assumption that goal scoring follows a Poisson process with rate $\lambda = xG$, the variance of $G$ is approximately $\lambda$. Thus, significant deviations suggest non-stochastic factors.

## Variables

```json
[
  {
    "name": "$xG_i$",
    "meaning": "Cumulative Expected Goals scored by team $i$",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$G_i$",
    "meaning": "Cumulative Actual Goals scored by team $i$",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$xGA_i$",
    "meaning": "Cumulative Expected Goals Against conceded by team $i$",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$GA_i$",
    "meaning": "Cumulative Actual Goals Against conceded by team $i$",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$N_{matches}$",
    "meaning": "Number of matches played in the period",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Calculate cumulative $xG$ and $xGA$ for the team over the specified window.
- 2. Retrieve actual goals scored ($G$) and conceded ($GA$) for the same window.
- 3. Compute the net goal difference deviation: $\Delta = (xG - G) + (xGA - GA)$.
- 4. Normalize by dividing $\Delta$ by the number of matches $N$.
- 5. Interpret sign: Positive = Overperforming (likely regressing); Negative = Underperforming (likely improving).

## Numeric examples

```json
[
  {
    "setup": "Team A plays 10 matches. Total xG = 18.0, Total G = 22. Total xGA = 12.0, Total GA = 9.",
    "steps": "Offensive Luck = 18.0 - 22.0 = -4.0. Defensive Luck = 12.0 - 9.0 = +3.0. Net Deviation = -4.0 + 3.0 = -1.0. Luck Index = -1.0 / 10 = -0.10.",
    "expected": "-0.10 goals/match. Team A has been unlucky in attack but lucky in defense. Net effect suggests regression toward mean performance."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals as a Measure of Performance", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Barrell, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461391.2017.1384555", "doi": "10.1080/17461391.2017.1384555", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


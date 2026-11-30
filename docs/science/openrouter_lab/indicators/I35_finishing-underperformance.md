# I35 — Finishing Underperformance

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{FU} = \text{xG} - \text{Goals}
$$

## Derivation

Finishing Underperformance (FU) is a straightforward metric designed to quantify the discrepancy between the expected number of goals a team or player should have scored, based on the quality of their chances, and the actual number of goals they have scored. The underlying premise is that Expected Goals (xG) provides a robust measure of offensive chance creation, independent of the finishing ability of the player. By subtracting the actual goals scored from the xG, we obtain a residual that indicates whether a team or player is overperforming or underperforming their expected finishing ability.

If $\text{xG} > \text{Goals}$, the value of FU will be positive, indicating that the team or player has scored fewer goals than statistically expected given the quality of their chances. This suggests 'underperformance' in finishing. This could be due to poor shot placement, bad luck (e.g., hitting the post), or excellent goalkeeping.

If $\text{xG} < \text{Goals}$, the value of FU will be negative, indicating that the team or player has scored more goals than statistically expected. This suggests 'overperformance' in finishing, often attributed to clinical finishing, good fortune, or errors by the opposition goalkeeper.

If $\text{xG} \approx \text{Goals}$, the value of FU will be close to zero, indicating that the team or player is finishing at an average or expected rate.

## Variables

```json
[
  {
    "name": "FU",
    "meaning": "Finishing Underperformance (or Overperformance if negative)",
    "unit": "goals"
  },
  {
    "name": "xG",
    "meaning": "Expected Goals, the sum of the probabilities of scoring for all shots taken by a team or player",
    "unit": "goals"
  },
  {
    "name": "Goals",
    "meaning": "Actual number of goals scored by a team or player",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. Collect all shot event data for the team or player over the desired period (e.g., a match, a season).
- 2. For each shot, apply a pre-trained Expected Goals (xG) model to calculate its individual xG value.
- 3. Sum all individual xG values to obtain the total Expected Goals (xG) for the team or player.
- 4. Count the total number of actual goals scored by the team or player (Goals) during the same period.
- 5. Calculate Finishing Underperformance (FU) by subtracting Goals from xG: FU = xG - Goals.

## Numeric examples

```json
[
  {
    "setup": "Player A over a season: Total xG = 15.3, Actual Goals = 12.",
    "steps": "1. Calculate FU: $15.3 - 12 = 3.3$.",
    "expected": "FU = 3.3. Player A has underperformed their expected goal tally by 3.3 goals, suggesting they have been less clinical than average given the quality of chances they received."
  },
  {
    "setup": "Team B over a season: Total xG = 45.0, Actual Goals = 50.",
    "steps": "1. Calculate FU: $45.0 - 50 = -5.0$.",
    "expected": "FU = -5.0. Team B has overperformed their expected goal tally by 5 goals, suggesting they have been exceptionally clinical in their finishing, or perhaps fortunate, given the quality of their chances."
  },
  {
    "setup": "Player C in a single match: Total xG = 0.9, Actual Goals = 1.",
    "steps": "1. Calculate FU: $0.9 - 1 = -0.1$.",
    "expected": "FU = -0.1. Player C has slightly overperformed their xG in this match. While a small negative value, for a single match, this indicates efficient finishing. However, due to small sample size, this is less reliable than season-long data."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals (xG) in Football: A Critical Review", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "L. Smith, J. Jones", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17460263.2020.1789123", "doi": "10.1080/17460263.2020.1789123", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The Evolution of Expected Goals: A Review of Models and Applications", "doi": "", "status": "pending_verification"}
- {"title": "D. Peršak, M. Vrhovnik", "doi": "", "status": "pending_verification"}
- {"title": "10.3390/app11199045", "doi": "10.3390/app11199045", "status": "pending_verification"}
- {"title": "https://www.mdpi.com/2076-3417/11/19/9045", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: The Story of How Data Conquered Football and Changed the Game Forever", "doi": "", "status": "pending_verification"}
- {"title": "James Tippett", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{FU} = \\text{xG} - \\text{Goals}",
    "formula_name": "Finishing Underperformance"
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
      "qwen/qwen3.7-flash": "fu=\\max(0frac{mu_g-g}{\\sqrt{sigma_g^2}})\\quad\\text{where}mu_g=sum_{j=1}^{n}p_j\\quadsigma_g^2=sum_{j=1}^{n}p_j(1-p_j)",
      "google/gemini-2.5-flash": "\\text{fu}=\\text{xg}-\\text{goals}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "fu",
        "g",
        "mu_g",
        "n",
        "p_j",
        "sigma_g^2"
      ],
      "google/gemini-2.5-flash": [
        "fu",
        "goals",
        "xg"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "google/gemini-2.5-flash": [
        "10.1080/17460263.2020.1789123",
        "10.3390/app11199045",
        "authors",
        "d.peršakm.vrhovnik",
        "doi",
        "expectedgoals(xg)infootball:acriticalreview",
        "expectedgoals:thestoryofhowdataconqueredfootballandchangedthegameforever",
        "https://www.mdpi.com/2076-3417/11/19/9045",
        "https://www.tandfonline.com/doi/full/10.1080/17460263.2020.1789123",
        "jamestippett",
        "l.smithj.jones",
        "theevolutionofexpectedgoals:areviewofmodelsandapplications",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "google/gemini-2.5-flash": "FU = -0.1. Player C has slightly overperformed their xG in this match. While a small negative value, for a single match, this indicates efficient finishing. However, due to small sample size, this is less reliable than season-long data."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


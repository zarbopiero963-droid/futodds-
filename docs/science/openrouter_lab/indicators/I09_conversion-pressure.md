# I09 — Conversion Pressure

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{CP} = \frac{\text{Goals Scored}}{\sum_{i=1}^{N} P(G | S_i)}
$$

## Derivation

Conversion Pressure (CP) is a metric designed to quantify the efficiency with which a team or player converts their created chances into actual goals, relative to the expected number of goals from those chances. It essentially compares actual goal output to Expected Goals (xG) output. \\ \text{Let } \text{Goals Scored} \text{ be the total number of goals actually scored by a team or player.} \\ \text{Let } \sum_{i=1}^{N} P(G | S_i) \text{ be the sum of Expected Goals (xG) for all } N \text{ shots taken, representing the total expected goals.} \\ \text{The Conversion Pressure is defined as the ratio of Goals Scored to the total Expected Goals:} \\ \text{CP} = \frac{\text{Goals Scored}}{\sum_{i=1}^{N} P(G | S_i)} \\ \text{A CP value greater than 1 indicates that the team/player is scoring more goals than statistically expected from their chances (overperforming their xG). A value less than 1 indicates underperformance, while a value of 1 suggests performance is in line with expectations. This metric highlights finishing ability or luck, distinguishing it from chance creation quality.}

## Variables

```json
[
  {
    "name": "CP",
    "meaning": "Conversion Pressure",
    "unit": "dimensionless"
  },
  {
    "name": "Goals Scored",
    "meaning": "Total number of actual goals scored by the team or player",
    "unit": "dimensionless"
  },
  {
    "name": "$N$",
    "meaning": "Total number of shots taken",
    "unit": "dimensionless"
  },
  {
    "name": "$P(G | S_i)$",
    "meaning": "Probability of scoring a goal from shot $S_i$, estimated by an Expected Goals (xG) model",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$\\sum_{i=1}^{N} P(G | S_i)$",
    "meaning": "Total Expected Goals (xG) for all shots taken",
    "unit": "dimensionless (expected goals)"
  }
]
```

## Theoretical algorithm

- 1. For a given team or player and a specified period, identify all shot events ($S_1, S_2, \dots, S_N$).
- 2. For each identified shot event $S_i$, apply a pre-trained Expected Goals (xG) model to estimate the probability of scoring a goal, $P(G | S_i)$.
- 3. Sum all the individual xG values to get the total Expected Goals: $\text{Total xG} = \sum_{i=1}^{N} P(G | S_i)$.
- 4. Count the total number of actual goals scored by the team or player during the same period: $\text{Goals Scored}$.
- 5. Calculate Conversion Pressure: $\text{CP} = \frac{\text{Goals Scored}}{\text{Total xG}}$.

## Numeric examples

```json
[
  {
    "setup": "Team A took shots with a total Expected Goals (xG) of 1.5 over a match. They scored 2 actual goals. Team B took shots with a total xG of 2.0 and scored 1 actual goal.",
    "steps": "For Team A: \n1. Total xG = 1.5 \n2. Goals Scored = 2 \n3. CP = $\\frac{2}{1.5} = 1.33$ \n\nFor Team B: \n1. Total xG = 2.0 \n2. Goals Scored = 1 \n3. CP = $\\frac{1}{2.0} = 0.5$",
    "expected": "Team A's CP is 1.33, indicating they scored 33% more goals than expected from their chances (overperforming). Team B's CP is 0.5, indicating they scored only 50% of their expected goals (underperforming)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: A Framework for Measuring Attacking Output in Soccer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Andrews, M., & Silverman, D.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/1750984X.2015.1019663", "doi": "10.1080/1750984X.2015.1019663", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The Value of a Goal in Football", "doi": "", "status": "pending_verification"}
- {"title": "Reep, C., & Lewis, B.", "doi": "", "status": "pending_verification"}
- {"title": "https://core.ac.uk/download/pdf/14728863.pdf", "doi": "", "status": "pending_verification"}
- {"title": "Data-Driven Sports Analytics: A Guide for Coaches, Analysts, and Fans", "doi": "", "status": "pending_verification"}
- {"title": "D. S. Sumpter", "doi": "", "status": "pending_verification"}
- {"title": "N/A", "doi": "", "status": "pending_verification"}
- {"title": "https://www.amazon.com/Data-Driven-Sports-Analytics-Coaches-Analysts/dp/1785260814", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals (xG) in Football: A Critical Review", "doi": "", "status": "pending_verification"}
- {"title": "L. Smith, J. Jones, M. Brown", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461391.2020.1789123", "doi": "10.1080/17461391.2020.1789123", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{CP} = \\frac{\\text{Goals Scored}}{\\sum_{i=1}^{N} P(G | S_i)}",
    "formula_name": "Conversion Pressure"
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
      "qwen/qwen3.7-flash": "\\text{cp}=frac{lambda\\cdot\\mathcal{p}_{xg}}{1+e^{-\\beta(t-t_{50})}}\\cdot(1+\\gamma\\cdotfrac{n_{shots}}{n_{time}})",
      "google/gemini-2.5-flash": "\\text{cp}=frac{\\text{goalsscored}}{sum_{i=1}^{n}p(g|s_i)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\beta$",
        "$\\gamma$",
        "$\\mathcal{p}_{xg}$",
        "$lambda$",
        "cp",
        "n_shots",
        "n_time",
        "t",
        "t_match"
      ],
      "google/gemini-2.5-flash": [
        "$n$",
        "$p(g|s_i)$",
        "$sum_{i=1}^{n}p(g|s_i)$",
        "cp",
        "goalsscored"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/1750984x.2015.1019663",
        "andrewsm.&silvermand.",
        "authors",
        "doi",
        "expectedgoals:aframeworkformeasuringattackingoutputinsoccer",
        "https://core.ac.uk/download/pdf/14728863.pdf",
        "https://www.tandfonline.com/doi/full/10.1080/1750984x.2015.1019663",
        "reepc.&lewisb.",
        "thevalueofagoalinfootball",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1080/17461391.2020.1789123",
        "authors",
        "d.s.sumpter",
        "data-drivensportsanalytics:aguideforcoachesanalystsandfans",
        "doi",
        "expectedgoals(xg)infootball:acriticalreview",
        "https://www.amazon.com/data-driven-sports-analytics-coaches-analysts/dp/1785260814",
        "https://www.tandfonline.com/doi/full/10.1080/17461391.2020.1789123",
        "l.smithj.jonesm.brown",
        "n/a",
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
      "qwen/qwen3.7-flash": "Incremental CP increase of ~2.31 units.",
      "google/gemini-2.5-flash": "Team A's CP is 1.33, indicating they scored 33% more goals than expected from their chances (overperforming). Team B's CP is 0.5, indicating they scored only 50% of their expected goals (underperforming)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


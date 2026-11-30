# 141 — Referee Home Bias

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{Referee Home Bias Index} = \frac{N_{HW} - N_{AW}}{N_{HW} + N_{AW}}
$$

## Derivation

The concept of referee home bias quantifies the extent to which a referee's decisions disproportionately favor the home team over the away team. This bias can manifest in various forms, such as awarding more fouls, penalties, or cards against the away team, or conversely, being more lenient towards the home team. A simple, yet effective, way to quantify this bias for a specific referee is to compare the number of decisions that benefit the home team versus those that benefit the away team in matches officiated by that referee. \newline\newline Let $N_{HW}$ be the count of 'home-winning' decisions made by a referee, and $N_{AW}$ be the count of 'away-winning' decisions. A 'home-winning' decision is one that directly or indirectly benefits the home team (e.g., awarding a penalty to the home team, disallowing an away team goal, sending off an away player). An 'away-winning' decision is the converse. The index is constructed as a normalized difference, ranging from -1 to 1. If $N_{HW} > N_{AW}$, the index is positive, indicating a home bias. If $N_{AW} > N_{HW}$, the index is negative, indicating an away bias (though less common). If $N_{HW} = N_{AW}$, the index is zero, suggesting no discernible bias based on this metric. The denominator $N_{HW} + N_{AW}$ normalizes the difference, ensuring the index is comparable across referees with different total numbers of impactful decisions.

## Variables

```json
[
  {
    "name": "$N_{HW}$",
    "meaning": "Number of impactful decisions made by the referee that favored the home team in matches officiated.",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$N_{AW}$",
    "meaning": "Number of impactful decisions made by the referee that favored the away team in matches officiated.",
    "unit": "dimensionless (count)"
  }
]
```

## Theoretical algorithm

- 1. Define 'impactful decisions': Establish a clear, objective, and consistent set of referee decisions that will be considered for quantifying bias (e.g., penalties, red cards, specific types of fouls).
- 2. Collect match data: Gather data for all matches officiated by the specific referee under analysis, including details of all defined 'impactful decisions' and which team (home or away) benefited or was penalized.
- 3. Categorize decisions: For each match, categorize each 'impactful decision' as either favoring the home team ($N_{HW}$) or favoring the away team ($N_{AW}$). For example, a penalty awarded to the home team counts towards $N_{HW}$. A red card given to an away player also counts towards $N_{HW}$ as it benefits the home team.
- 4. Aggregate counts: Sum $N_{HW}$ and $N_{AW}$ across all matches officiated by the referee.
- 5. Calculate the Referee Home Bias Index: Apply the formula $\frac{N_{HW} - N_{AW}}{N_{HW} + N_{AW}}$.
- 6. Interpret the index: A positive value indicates home bias, a negative value indicates away bias, and a value near zero indicates neutrality. The magnitude indicates the strength of the bias.

## Numeric examples

```json
[
  {
    "setup": "Consider Referee A who has officiated 50 matches. In these matches, decisions deemed 'impactful' and favoring the home team occurred 30 times ($N_{HW}=30$). Decisions favoring the away team occurred 10 times ($N_{AW}=10$).",
    "steps": "1. Identify $N_{HW} = 30$ and $N_{AW} = 10$. \n2. Calculate the sum: $N_{HW} + N_{AW} = 30 + 10 = 40$. \n3. Calculate the difference: $N_{HW} - N_{AW} = 30 - 10 = 20$. \n4. Apply the formula: $\\text{Referee Home Bias Index} = \\frac{20}{40}$.",
    "expected": "The Referee Home Bias Index for Referee A is $0.5$. This positive value indicates a notable home bias."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Referees' home advantage: Evidence from German professional football", "authors": "Mohr, A., & Winter, S.", "year": 2015, "doi": "10.1007/s104", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Referee bias in the English Premier League: Evidence from penalty kicks", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Garicano, Luis and Palacios-Huerta, Ignacio and Prendergast, Canice", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.jpubeco.2004.09.004", "doi": "10.1016/j.jpubeco.2004.09.004", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The home advantage in soccer: An analysis of referee bias", "doi": "", "status": "pending_verification"}
- {"title": "Nevill, Adrian M. and Balmer, Nicola J. and Williams, A. Mark", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/026404102320677391", "doi": "10.1080/026404102320677391", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{Referee Home Bias Index} = \\frac{N_{HW} - N_{AW}}{N_{HW} + N_{AW}}",
    "formula_name": "Referee Home Bias"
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
      "qwen/qwen3.7-flash": "p(e_{ijk}=1|\\mathbf{x})=\\phi(\\alpha+\\beta_{hj}\\cdot\\mathbb{i}_{\\text{home}}+\\mathbf{x}^\\top\\boldsymbol{\\gamma}+u_j+\\epsilon_{ijk})",
      "google/gemini-2.5-flash": "\\text{refereehomebiasindex}=frac{n_{hw}-n_{aw}}{n_{hw}+n_{aw}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\beta_{hj}",
        "\\epsilon_{ijk}",
        "\\mathbb{i}_{\\text{home}}",
        "\\mathbf{x}",
        "e_{ijk}",
        "u_j"
      ],
      "google/gemini-2.5-flash": [
        "$n_{aw}$",
        "$n_{hw}$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s104"
      ],
      "google/gemini-2.5-flash": [
        "10.1016/j.jpubeco.2004.09.004",
        "10.1080/026404102320677391",
        "authors",
        "doi",
        "garicanoluisandpalacios-huertaignacioandprendergastcanice",
        "https://doi.org/10.1016/j.jpubeco.2004.09.004",
        "https://doi.org/10.1080/026404102320677391",
        "nevilladrianm.andbalmernicolaj.andwilliamsa.mark",
        "refereebiasintheenglishpremierleague:evidencefrompenaltykicks",
        "thehomeadvantageinsoccer:ananalysisofrefereebias",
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
      "qwen/qwen3.7-flash": "Referee home bias index $\\hat{\\beta}_{H,X} = 0.074$ (7.4% upward shift in favor of home team)",
      "google/gemini-2.5-flash": "The Referee Home Bias Index for Referee A is $0.5$. This positive value indicates a notable home bias."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


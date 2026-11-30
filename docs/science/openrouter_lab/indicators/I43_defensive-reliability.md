# I43 — Defensive Reliability

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
R_D = \frac{\sum_{i=1}^{N} (1 - \frac{G_A_i}{M_i \cdot G_{A,max}})}{N}
$$

## Derivation

The concept of 'Defensive Reliability' aims to quantify how consistently a team avoids conceding goals over a series of matches. A perfectly reliable defense would concede zero goals. A less reliable defense concedes more goals. To normalize this, we consider the ratio of goals conceded ($G_A_i$) to a maximum possible number of goals conceded in a match ($G_{A,max}$). This maximum could be a theoretical upper bound or a practical maximum observed in the dataset. The term $\frac{G_A_i}{M_i \cdot G_{A,max}}$ represents the proportion of goals conceded relative to this maximum potential, scaled by the number of matches $M_i$ if considering an average rate. However, for simplicity and direct interpretability per match, we can consider $M_i=1$ for individual match analysis or $M_i$ as the total matches played in a period for an average. If $G_A_i$ is the total goals conceded over $M_i$ matches, then $\frac{G_A_i}{M_i}$ is the average goals conceded per match. The term $1 - \frac{G_A_i}{M_i \cdot G_{A,max}}$ then gives a score between 0 and 1 for each match or period, where 1 signifies perfect defense (0 goals conceded) and a lower value signifies more goals conceded. Averaging this score over $N$ observations (e.g., $N$ matches or $N$ periods) provides an overall 'Defensive Reliability' score. The $G_{A,max}$ serves as a normalization factor, ensuring the ratio remains within a sensible range and that the indicator is comparable across different contexts. Without $G_{A,max}$, the ratio $G_A_i/M_i$ could be arbitrarily large, making the $1 - \text{ratio}$ term negative and losing its interpretability as a reliability score. The choice of $G_{A,max}$ is crucial; it should reflect a realistic upper bound for goals conceded in a single match or per-match average over a period.

## Variables

```json
[
  {
    "name": "$R_D$",
    "meaning": "Defensive Reliability indicator",
    "unit": "dimensionless"
  },
  {
    "name": "$G_A_i$",
    "meaning": "Goals conceded by the team in the $i$-th observation (e.g., match or period)",
    "unit": "goals"
  },
  {
    "name": "$M_i$",
    "meaning": "Number of matches covered by the $i$-th observation. Typically $M_i=1$ for individual match data, or total matches in a period for aggregated data.",
    "unit": "matches"
  },
  {
    "name": "$G_{A,max}$",
    "meaning": "Maximum plausible goals conceded per match. A normalization constant.",
    "unit": "goals/match"
  },
  {
    "name": "$N$",
    "meaning": "Total number of observations (e.g., matches or periods) considered for the average",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define the relevant historical period or number of matches ($N$) for which to calculate defensive reliability.
- 2. For each of the $N$ observations (e.g., matches), record the number of goals conceded by the team ($G_A_i$). If aggregating over a period, $G_A_i$ would be the total goals conceded in that period, and $M_i$ the number of matches in that period.
- 3. Select an appropriate value for $G_{A,max}$, based on historical data or domain knowledge, ensuring it is greater than any observed $G_A_i/M_i$.
- 4. For each observation $i$, calculate the normalized defensive performance: $P_i = 1 - \frac{G_A_i}{M_i \cdot G_{A,max}}$.
- 5. Sum these individual performance scores: $\sum_{i=1}^{N} P_i$.
- 6. Divide the sum by the total number of observations $N$ to get the average Defensive Reliability: $R_D = \frac{1}{N} \sum_{i=1}^{N} P_i$.

## Numeric examples

```json
[
  {
    "setup": "Consider a team's last 5 matches. Goals conceded ($G_A_i$) were: 0, 1, 2, 0, 3. Assume $M_i=1$ for each match. Let's set $G_{A,max} = 5$ goals/match, a reasonable upper bound for most football matches.",
    "steps": "1. For match 1: $1 - \\frac{0}{1 \\cdot 5} = 1$. \n2. For match 2: $1 - \\frac{1}{1 \\cdot 5} = 0.8$. \n3. For match 3: $1 - \\frac{2}{1 \\cdot 5} = 0.6$. \n4. For match 4: $1 - \\frac{0}{1 \\cdot 5} = 1$. \n5. For match 5: $1 - \\frac{3}{1 \\cdot 5} = 0.4$. \n6. Sum of scores: $1 + 0.8 + 0.6 + 1 + 0.4 = 3.8$. \n7. Average $R_D = \\frac{3.8}{5}$.",
    "expected": "$R_D = 0.76$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Football Scores: A Poisson Regression Approach", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Carlin, B.P., & Stoffer, D.S.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11009-015-9458-8", "doi": "10.1007/s11009-015-9458-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The Mathematics of Football", "doi": "", "status": "pending_verification"}
- {"title": "David Sumpter", "doi": "", "status": "pending_verification"}
- {"title": "https://books.google.com/books?id=03CgDAAAQBAJ", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Mark J. Dixon, Stuart G. Coles", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2988771", "doi": "10.2307/2988771", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2988771", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "R_D = \\frac{\\sum_{i=1}^{N} (1 - \\frac{G_A_i}{M_i \\cdot G_{A,max}})}{N}",
    "formula_name": "Defensive Reliability"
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
      "qwen/qwen3.7-flash": "dr=\\exp(-\\gammafrac{sigma_c^2}{mu_c^2})\\cdotfrac{mu_{xga}}{mu_c+\\epsilon}",
      "google/gemini-2.5-flash": "r_d=frac{sum_{i=1}^{n}(1-frac{g_a_i}{m_i\\cdotg_{amax}})}{n}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\epsilon",
        "\\gamma",
        "mu_c",
        "mu_{xga}",
        "sigma_c"
      ],
      "google/gemini-2.5-flash": [
        "$g_a_i$",
        "$g_{amax}$",
        "$m_i$",
        "$n$",
        "$r_d$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11009-015-9458-8",
        "authors",
        "carlinb.p.&stofferd.s.",
        "doi",
        "https://doi.org/10.1007/s11009-015-9458-8",
        "modelingfootballscores:apoissonregressionapproach",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.2307/2988771",
        "authors",
        "davidsumpter",
        "doi",
        "https://books.google.com/books?id=03cgdaaaqbaj",
        "https://www.jstor.org/stable/2988771",
        "markj.dixonstuartg.coles",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "themathematicsoffootball",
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
      "qwen/qwen3.7-flash": "DR = 0.740 (after clipping)",
      "google/gemini-2.5-flash": "$R_D = 0.76$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


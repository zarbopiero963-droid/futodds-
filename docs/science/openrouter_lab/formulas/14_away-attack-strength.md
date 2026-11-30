# 14 — Away Attack Strength (AAS)

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\text{AAS}_i = \frac{\lambda_{i, \text{away}}}{\bar{\lambda}_{\text{league}}}
$$

## Derivation

The derivation follows the standardization procedure proposed by Dixon and Coles (1997) and refined by Carling et al. (2008). Let $N$ be the total number of matches in a season. Let $M_i$ be the set of matches where team $i$ played away. The observed goals scored by team $i$ in these matches are $G_{i,j}$ for $j \in M_i$. The average goals scored by team $i$ away from home is $\lambda_{i, \text{away}} = \frac{1}{|M_i|} \sum_{j \in M_i} G_{i,j}$. The league-wide average goals scored per match is $\bar{\lambda}_{\text{league}} = \frac{1}{N} \sum_{k=1}^{N} (G_{\text{home}, k} + G_{\text{away}, k}) / 2$, or more commonly simply the mean of all goal events divided by 2 if treating home/away symmetrically for the baseline. In Poisson regression frameworks, this ratio represents the multiplicative effect of team $i$'s attacking prowess relative to the league average when playing away. If $\text{AAS}_i > 1$, the team scores more than average; if $< 1$, less.

## Variables

```json
[
  {
    "name": "AAS_i",
    "meaning": "Away Attack Strength index for team i",
    "unit": "dimensionless"
  },
  {
    "name": "\\lambda_{i, \\text{away}}",
    "meaning": "Average goals scored by team i in away matches",
    "unit": "goals/match"
  },
  {
    "name": "\\bar{\\lambda}_{\\text{league}}",
    "meaning": "League-wide average goals scored per match (per team)",
    "unit": "goals/match"
  }
]
```

## Theoretical algorithm

- 1. Identify all away matches played by team $i$ in the reference period.
- 2. Sum the total goals scored by team $i$ in these matches ($S_i$).
- 3. Count the number of away matches played by team $i$ ($N_i$).
- 4. Calculate team-specific away scoring rate: $\lambda_{i, \text{away}} = S_i / N_i$.
- 5. Calculate the league-wide average scoring rate: $\bar{\lambda}_{\text{league}} = \frac{\sum_{all \text{ teams } t} \lambda_{t, \text{away}}}{T}$, where $T$ is the number of teams.
- 6. Compute the ratio: $\text{AAS}_i = \lambda_{i, \text{away}} / \bar{\lambda}_{\text{league}}$.

## Numeric examples

```json
[
  {
    "setup": "Team A plays 10 away games, scoring 15 goals. League average goals per team per match is 1.2.",
    "steps": "1. $\\lambda_{A, \\text{away}} = 15 / 10 = 1.5$. 2. $\\bar{\\lambda}_{\\text{league}} = 1.2$. 3. $\\text{AAS}_A = 1.5 / 1.2 = 1.25$.",
    "expected": "AAS_A = 1.25"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football matches and related randomness variables", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.", "doi": "", "status": "pending_verification"}
- {"title": "Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664769723094", "doi": "10.1080/02664769723094", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Football (soccer) risk assessment: injury incidence and severity", "doi": "", "status": "pending_verification"}
- {"title": "Carling, C.", "doi": "", "status": "pending_verification"}
- {"title": "Williams, A.M.", "doi": "", "status": "pending_verification"}
- {"title": "Reilly, T.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s40279-008-0001-1", "doi": "10.1007/s40279-008-0001-1", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


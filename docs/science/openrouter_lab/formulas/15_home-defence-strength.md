# 15 — Home Defence Strength (HDS)

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\text{HDS}_j = \frac{\bar{\lambda}_{\text{league}}}{\lambda_{j, \text{home-conceded}}}
$$

## Derivation

Defensive strength is defined inversely to offensive output. Let $C_{j,k}$ be the goals conceded by team $j$ at home in match $k$. The average goals conceded by team $j$ at home is $\lambda_{j, \text{home-conceded}} = \frac{1}{N_j} \sum_{k=1}^{N_j} C_{j,k}$. The league average goals conceded per team per match is $\bar{\lambda}_{\text{league}}$ (which equals the league average goals scored, assuming conservation of goals). The HDS index is constructed such that a value below 1 indicates a strong defense (conceding fewer than average), and above 1 indicates a weak defense. This inverse formulation aligns with the multiplicative model where expected goals against $\lambda_{\text{against}} = \text{OpponentAttack} \times \text{HomeDefence} \times \text{LeagueAvg}$. Thus, $\text{HDS}_j = \bar{\lambda}_{\text{league}} / \lambda_{j, \text{home-conceded}}$.

## Variables

```json
[
  {
    "name": "HDS_j",
    "meaning": "Home Defence Strength index for team j",
    "unit": "dimensionless"
  },
  {
    "name": "\\lambda_{j, \\text{home-conceded}}",
    "meaning": "Average goals conceded by team j in home matches",
    "unit": "goals/match"
  },
  {
    "name": "\\bar{\\lambda}_{\\text{league}}",
    "meaning": "League-wide average goals scored/conceded per match",
    "unit": "goals/match"
  }
]
```

## Theoretical algorithm

- 1. Identify all home matches played by team $j$ in the reference period.
- 2. Sum the total goals conceded by team $j$ in these matches ($C_j$).
- 3. Count the number of home matches played by team $j$ ($N_j$).
- 4. Calculate team-specific home conceding rate: $\lambda_{j, \text{home-conceded}} = C_j / N_j$.
- 5. Retrieve the league-wide average scoring rate: $\bar{\lambda}_{\text{league}}$.
- 6. Compute the inverse ratio: $\text{HDS}_j = \bar{\lambda}_{\text{league}} / \lambda_{j, \text{home-conceded}}$.

## Numeric examples

```json
[
  {
    "setup": "Team B concedes 8 goals in 10 home games. League average is 1.2 goals/match.",
    "steps": "1. $\\lambda_{B, \\text{home-conceded}} = 8 / 10 = 0.8$. 2. $\\bar{\\lambda}_{\\text{league}} = 1.2$. 3. $\\text{HDS}_B = 1.2 / 0.8 = 1.5$.",
    "expected": "HDS_B = 1.5"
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
- {"title": "Statistical models for football prediction", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/0266476022000014756", "doi": "10.1080/0266476022000014756", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


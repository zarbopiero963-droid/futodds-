# I59 — Home-Away Asymmetry

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
A_{HA} = \frac{P_H - P_A}{P_H + P_A}
$$

## Derivation

The concept of Home-Away Asymmetry quantifies the difference in performance or strength between a team's home matches and its away matches, normalized by their sum to provide a relative measure. It is a specific application of a general asymmetry index. Let $P_H$ represent a team's performance metric when playing at home, and $P_A$ represent the same team's performance metric when playing away. The absolute difference in performance is $P_H - P_A$. To make this difference comparable across teams with varying overall performance levels, it is normalized by the sum of their home and away performances, $P_H + P_A$. This normalization ensures the index falls within a bounded range, typically $[-1, 1]$ or $[0, 1]$ depending on the specific formulation. The formula $A_{HA} = \frac{P_H - P_A}{P_H + P_A}$ directly yields a value between -1 and 1. A value of 1 indicates perfect home performance with zero away performance, -1 indicates perfect away performance with zero home performance, and 0 indicates equal home and away performance. This structure is common for relative difference metrics, providing a clear interpretation of the magnitude and direction of the asymmetry.

## Variables

```json
[
  {
    "name": "$A_{HA}$",
    "meaning": "Home-Away Asymmetry index",
    "unit": "Dimensionless"
  },
  {
    "name": "$P_H$",
    "meaning": "Team's performance metric when playing at home",
    "unit": "Dimensionless (e.g., average points per home game, home win rate, average home goal difference)"
  },
  {
    "name": "$P_A$",
    "meaning": "Team's performance metric when playing away",
    "unit": "Dimensionless (e.g., average points per away game, away win rate, average away goal difference)"
  }
]
```

## Theoretical algorithm

- 1. Define a robust 'Performance' metric (e.g., average points per game, win rate, goal difference per game). This metric should be applicable to individual matches and aggregable.
- 2. For a given team, identify all its historical home matches within a specified look-back period (e.g., current season, last 10 home matches).
- 3. Calculate the team's home performance metric, $P_H$, by aggregating the performance metric from these home matches (e.g., sum of points / number of home matches).
- 4. Similarly, identify all its historical away matches within the same look-back period.
- 5. Calculate the team's away performance metric, $P_A$, by aggregating the performance metric from these away matches.
- 6. Compute the Home-Away Asymmetry index $A_{HA}$ using the formula: $A_{HA} = \frac{P_H - P_A}{P_H + P_A}$.
- 7. Interpret the result: A positive $A_{HA}$ indicates a stronger home performance, a negative $A_{HA}$ indicates a stronger away performance (rare but possible for some teams/sports), and a value near zero indicates balanced home and away performance.

## Numeric examples

```json
[
  {
    "setup": "Consider a team whose performance metric is 'average points per game' (PPG). Wins are 3 points, draws 1, losses 0. We want to calculate its Home-Away Asymmetry.",
    "steps": "1. Calculate $P_H$: Over the last 10 home matches, the team achieved 7 wins, 2 draws, 1 loss. Total home points = (7*3) + (2*1) + (1*0) = 21 + 2 + 0 = 23 points. So, $P_H = 23 / 10 = 2.3$ PPG.\n2. Calculate $P_A$: Over the last 10 away matches, the team achieved 3 wins, 3 draws, 4 losses. Total away points = (3*3) + (3*1) + (4*0) = 9 + 3 + 0 = 12 points. So, $P_A = 12 / 10 = 1.2$ PPG.\n3. Compute $A_{HA} = \\frac{P_H - P_A}{P_H + P_A} = \\frac{2.3 - 1.2}{2.3 + 1.2} = \\frac{1.1}{3.5} \\approx 0.314$.",
    "expected": "The Home-Away Asymmetry index is approximately $0.314$. This positive value indicates that the team performs significantly better at home than away, with its home performance being about 31.4% stronger relative to its combined home and away performance."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Draw Probability in Minor League Baseball", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.1997.10474015", "doi": "10.1080/01621459.1997.10474015", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Hierarchical Modelling of Football Results", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11222-008-9098-5", "doi": "10.1007/s11222-008-9098-5", "status": "pending_verification"}
- {"title": "Home advantage in sport: An overview of studies on the advantage of playing at home", "doi": "", "status": "pending_verification"}
- {"title": "Courneya, K. S., & Carron, A. V.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02640419208732172", "doi": "10.1080/02640419208732172", "status": "pending_verification"}
- {"title": "The home advantage in professional football: A review of the literature", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461390600872714", "doi": "10.1080/17461390600872714", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "A_{HA} = \\frac{P_H - P_A}{P_H + P_A}",
    "formula_name": "Home-Away Asymmetry"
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
      "qwen/qwen3.7-flash": "\\mathcal{h}_i=frac{\\hat{\\theta}_i^{\\text{home}}-\\hat{\\theta}_i^{\\text{away}}}{\\hat{\\theta}_i^{\\text{home}}+\\hat{\\theta}_i^{\\text{away}}+\\epsilon}\\quad\\hat{\\theta}_i^{\\text{venue}}=\\exp(\\beta_0+\\beta_{\\text{venue}}+\\gamma_i^{\\text{venue}})",
      "google/gemini-2.5-flash": "a_{ha}=frac{p_h-p_a}{p_h+p_a}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\epsilon",
        "\\hat{\\theta}_i^{\\text{away}}",
        "\\hat{\\theta}_i^{\\text{home}}",
        "\\mathcal{h}_i"
      ],
      "google/gemini-2.5-flash": [
        "$a_{ha}$",
        "$p_a$",
        "$p_h$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11222-008-9098-5",
        "10.1080/01621459.1997.10474015",
        "authors",
        "bayesianhierarchicalmodellingoffootballresults",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1007/s11222-008-9098-5",
        "https://doi.org/10.1080/01621459.1997.10474015",
        "karlisd.ntzoufrasi.",
        "modellingdrawprobabilityinminorleaguebaseball",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1080/02640419208732172",
        "10.1080/17461390600872714",
        "authors",
        "courneyak.s.&carrona.v.",
        "doi",
        "homeadvantageinsport:anoverviewofstudiesontheadvantageofplayingathome",
        "https://doi.org/10.1080/02640419208732172",
        "https://doi.org/10.1080/17461390600872714",
        "pollardr.",
        "thehomeadvantageinprofessionalfootball:areviewoftheliterature",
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
      "qwen/qwen3.7-flash": "\\mathcal{H}_B \\approx 0.24 (moderate home advantage)",
      "google/gemini-2.5-flash": "The Home-Away Asymmetry index is approximately $0.314$. This positive value indicates that the team performs significantly better at home than away, with its home performance being about 31.4% stronger relative to its combined home and away performance."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


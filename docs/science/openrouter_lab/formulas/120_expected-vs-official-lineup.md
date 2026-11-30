# 120 — Expected-vs-Official Lineup Discrepancy Score

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{Discrepancy Score} = \sum_{i=1}^{N} w_i \cdot I(P_{i, \text{expected}} \neq P_{i, \text{official}}) + \sum_{j=1}^{M} w'_j \cdot I(S_{j, \text{expected}} \neq S_{j, \text{official}})
$$

## Derivation

The Discrepancy Score is constructed as a weighted sum of indicator functions. The core idea is to quantify the difference between a predicted (expected) lineup and the actual (official) lineup. This difference can manifest in two primary ways: differences in starting players and differences in the overall formation or tactical setup. \\ \\ Let $P_{\text{expected}} = \{p_{1, \text{expected}}, \dots, p_{N, \text{expected}}\}$ be the set of $N$ expected starting players, and $P_{\text{official}} = \{p_{1, \text{official}}, \dots, p_{N, \text{official}}\}$ be the set of $N$ official starting players. The first term in the sum accounts for player-level discrepancies. An indicator function $I(P_{i, \text{expected}} \neq P_{i, \text{official}})$ evaluates to 1 if the $i$-th player in the expected lineup differs from the $i$-th player in the official lineup (e.g., if comparing player by player in a specific position, or simply checking membership in the set of starters). A weight $w_i$ is assigned to each player, reflecting their importance or impact on the team's performance. For instance, a key striker or goalkeeper might have a higher weight than a less influential midfielder. \\ \\ The second term addresses discrepancies in the tactical formation or overall team structure. Let $S_{\text{expected}} = \{s_{1, \text{expected}}, \dots, s_{M, \text{expected}}\}$ represent $M$ expected structural elements (e.g., formation, key tactical roles, specific player positions), and $S_{\text{official}} = \{s_{1, \text{official}}, \dots, s_{M, \text{official}}\}$ be the corresponding official elements. An indicator function $I(S_{j, \text{expected}} \neq S_{j, \text{official}})$ evaluates to 1 if the $j$-th expected structural element differs from the official one. Weights $w'_j$ are assigned to these structural elements, reflecting their perceived impact on team dynamics. For example, a change in formation from 4-3-3 to 3-5-2 might carry a high weight. \\ \\ The sum of these weighted indicator functions provides a quantitative measure of the overall discrepancy. The weights allow for a nuanced assessment, where changes to critical players or fundamental tactical shifts contribute more significantly to the score than minor, less impactful changes.

## Variables

```json
[
  {
    "name": "$N$",
    "meaning": "Number of starting players (typically 11 in football)",
    "unit": "dimensionless"
  },
  {
    "name": "$M$",
    "meaning": "Number of structural/tactical elements being compared",
    "unit": "dimensionless"
  },
  {
    "name": "$P_{i, \\text{expected}}$",
    "meaning": "Expected $i$-th starting player (or player in $i$-th position)",
    "unit": "player identifier"
  },
  {
    "name": "$P_{i, \\text{official}}$",
    "meaning": "Official $i$-th starting player (or player in $i$-th position)",
    "unit": "player identifier"
  },
  {
    "name": "$S_{j, \\text{expected}}$",
    "meaning": "Expected $j$-th structural/tactical element (e.g., formation, specific role)",
    "unit": "categorical value"
  },
  {
    "name": "$S_{j, \\text{official}}$",
    "meaning": "Official $j$-th structural/tactical element",
    "unit": "categorical value"
  },
  {
    "name": "$I(\\cdot)$",
    "meaning": "Indicator function, equals 1 if the condition is true, 0 otherwise",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define the set of expected starting players ($P_{\text{expected}}$) and expected structural/tactical elements ($S_{\text{expected}}$) for a given match.
- 2. Obtain the official starting players ($P_{\text{official}}$) and official structural/tactical elements ($S_{\text{official}}$) once they are announced.
- 3. For each player position or identified player $i$ (from 1 to $N$), compare $P_{i, \text{expected}}$ with $P_{i, \text{official}}$. If they differ, set $I(P_{i, \text{expected}} \neq P_{i, \text{official}}) = 1$; otherwise, set it to 0.
- 4. Assign a weight $w_i$ to each player position/player discrepancy based on their perceived importance or impact.
- 5. For each structural/tactical element $j$ (from 1 to $M$), compare $S_{j, \text{expected}}$ with $S_{j, \text{official}}$. If they differ, set $I(S_{j, \text{expected}} \neq S_{j, \text{official}}) = 1$; otherwise, set it to 0.
- 6. Assign a weight $w'_j$ to each structural/tactical element discrepancy based on its perceived impact.
- 7. Calculate the Discrepancy Score by summing the products of indicator functions and their corresponding weights: $\sum_{i=1}^{N} w_i \cdot I(P_{i, \text{expected}} \neq P_{i, \text{official}}) + \sum_{j=1}^{M} w'_j \cdot I(S_{j, \text{expected}} \neq S_{j, \text{official}})$.
- 8. The resulting score quantifies the magnitude of the difference between the expected and official lineups.

## Numeric examples

```json
[
  {
    "setup": "Team A is expected to play a 4-3-3 formation with players P1 (GK), P2 (CB), P3 (CB), P4 (LB), P5 (RB), P6 (CM), P7 (CM), P8 (AM), P9 (LW), P10 (RW), P11 (ST). \\\\ Official lineup is 4-4-2 with P1 (GK), P2 (CB), P3 (CB), P4 (LB), P5 (RB), P12 (CM), P7 (CM), P13 (LM), P14 (RM), P9 (ST), P11 (ST). \\\\ Weights: GK=3, CB=1, LB/RB=1, CM=2, AM=2, LW/RW=3, ST=4. Formation change = 5. \\\\ Player P12 is a new CM, P13 a new LM, P14 a new RM. P6, P8, P10 are out. P9 moves from LW to ST. P11 remains ST.",
    "steps": "1. **Player Discrepancies:** \\\\   - P6 (expected CM) vs P12 (official CM): Discrepancy. $w_6=2$. \\\\   - P8 (expected AM) vs P13 (official LM): Discrepancy. $w_8=2$. \\\\   - P10 (expected RW) vs P14 (official RM): Discrepancy. $w_{10}=3$. \\\\   - P9 (expected LW) vs P9 (official ST): Player is present, but position changed. This is better captured by structural changes or a specific player-position discrepancy weight. For simplicity, if we compare player IDs in expected positions, this is a discrepancy. If we compare sets of players, it's not. Let's assume player-position comparison. P9 expected LW, P9 official ST. Discrepancy. $w_9=3$. \\\\   - Other players (P1, P2, P3, P4, P5, P7, P11) are consistent or their roles are similar enough not to count as a player ID discrepancy. \\\\   Player Discrepancy Score = $2 (P6) + 2 (P8) + 3 (P10) + 3 (P9) = 10$. \\\\ 2. **Structural/Tactical Discrepancies:** \\\\   - Expected Formation: 4-3-3. Official Formation: 4-4-2. This is a major change. $w'_{\text{formation}}=5$. \\\\   Structural Discrepancy Score = $5$. \\\\ 3. **Total Discrepancy Score:** Sum of player and structural scores.",
    "expected": "Total Discrepancy Score = $10 + 5 = 15$."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Lineup Prediction in Football Using Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Kohli, M., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1145/3447548.3467352", "doi": "10.1145/3447548.3467352", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Predicting Football Match Outcomes Using Machine Learning Techniques", "doi": "", "status": "pending_verification"}
- {"title": "Constantinou, A. C., Fenton, N. E., & Nielson, M. R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/ICMLA.2012.133", "doi": "10.1109/ICMLA.2012.133", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/6413797", "doi": "", "status": "pending_verification"}
- {"title": "Predicting the outcome of football matches: a comparison of statistical models", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H., & Salvesen, Ø.", "doi": "", "status": "pending_verification"}
- {"title": "https://www.researchgate.net/publication/228498808_Predicting_the_outcome_of_football_matches_a_comparison_of_statistical_models", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{Discrepancy Score} = \\sum_{i=1}^{N} w_i \\cdot I(P_{i, \\text{expected}} \\neq P_{i, \\text{official}}) + \\sum_{j=1}^{M} w'_j \\cdot I(S_{j, \\text{expected}} \\neq S_{j, \\text{official}})",
    "formula_name": "Expected-vs-Official Lineup Discrepancy Score"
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
      "qwen/qwen3.7-flash": "\\mathcal{d}=sum_{i=1}^{11}w_i\\cdot\\mathbb{i}(l_{officiali}\\neql_{expectedi})+lambda\\cdot\\|\\mathbf{v}_{exp}-\\mathbf{v}_{off}\\|_2",
      "google/gemini-2.5-flash": "\\text{discrepancyscore}=sum_{i=1}^{n}w_i\\cdoti(p_{i\\text{expected}}\\neqp_{i\\text{official}})+sum_{j=1}^{m}w'_j\\cdoti(s_{j\\text{expected}}\\neqs_{j\\text{official}})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathbb{i}",
        "\\mathbf{v}",
        "\\mathcal{d}",
        "lambda",
        "w_i"
      ],
      "google/gemini-2.5-flash": [
        "$i(\\cdot)$",
        "$m$",
        "$n$",
        "$p_{i\\text{expected}}$",
        "$p_{i\\text{official}}$",
        "$s_{j\\text{expected}}$",
        "$s_{j\\text{official}}$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1145/3447548.3467352",
        "authors",
        "doi",
        "https://doi.org/10.1145/3447548.3467352",
        "kohlim.etal.",
        "lineuppredictioninfootballusingmachinelearning",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1109/icmla.2012.133",
        "authors",
        "constantinoua.c.fentonn.e.&nielsonm.r.",
        "doi",
        "https://ieeexplore.ieee.org/document/6413797",
        "https://www.researchgate.net/publication/228498808_predicting_the_outcome_of_football_matches_a_comparison_of_statistical_models",
        "predictingfootballmatchoutcomesusingmachinelearningtechniques",
        "predictingtheoutcomeoffootballmatches:acomparisonofstatisticalmodels",
        "rueh.&salvesenø.",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "INTERPRETATION_ONLY",
      "google/gemini-2.5-flash": "STANDARD_SCIENTIFIC"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Discrepancy Index = 0.5. Moderate surprise.",
      "google/gemini-2.5-flash": "Total Discrepancy Score = $10 + 5 = 15$."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


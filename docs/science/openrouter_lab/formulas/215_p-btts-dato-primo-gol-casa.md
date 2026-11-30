# 215 — P(BTTS dato primo gol casa)

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
P(BTTS | FG_H) = \frac{P(BTTS \cap FG_H)}{P(FG_H)}
$$

## Derivation

This formula is an application of the fundamental definition of conditional probability. Given two events, A and B, the probability of A occurring given that B has occurred is $P(A|B) = \frac{P(A \cap B)}{P(B)}$.\n\nIn this specific context:\n- Event A is 'Both Teams To Score' (BTTS). This means the final score is not 0-0, and neither team has 0 goals (e.g., 1-1, 2-1, 1-2, 3-2, etc.).\n- Event B is 'First Goal Scored by Home Team' ($FG_H$). This means the home team scored the first goal of the match.\n\nTherefore, the probability of Both Teams To Score given that the first goal was scored by the home team is $P(BTTS | FG_H) = \frac{P(BTTS \cap FG_H)}{P(FG_H)}$.\n\nTo calculate $P(BTTS \cap FG_H)$, we need to identify matches where the home team scored the first goal AND both teams scored by the end of the match. This implies that if the home team scored first, the away team must also score at least one goal for BTTS to occur. The score sequence would be H-A-..., where H is the home team's goal and A is the away team's goal, and the final score must be such that both teams have at least one goal.\n\nTo calculate $P(FG_H)$, we simply identify all matches where the home team scored the first goal, regardless of the final outcome. This can be estimated empirically by counting occurrences in historical data.\n\nThis conditional probability is crucial because the event $FG_H$ provides significant information. If the home team scores first, it changes the game state, potentially influencing the away team's strategy (e.g., becoming more attacking) and thus altering the probability of them scoring.

## Variables

```json
[
  {
    "name": "$P(BTTS | FG_H)$",
    "meaning": "Probability of Both Teams To Score in the match given that the home team scored the first goal.",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(BTTS \\cap FG_H)$",
    "meaning": "Joint probability of Both Teams To Score AND the home team scoring the first goal.",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(FG_H)$",
    "meaning": "Probability of the home team scoring the first goal of the match.",
    "unit": "dimensionless (probability)"
  }
]
```

## Theoretical algorithm

- 1. Collect a comprehensive dataset of past football matches, including the sequence of goals (or at least which team scored first) and the full-time scores.
- 2. Identify all matches where the home team scored the first goal. Count these matches to determine the total number of occurrences of $FG_H$. Let this be $N_{FG_H}$.
- 3. From the subset of matches identified in step 2 (where $FG_H$ occurred), identify how many of these matches also resulted in Both Teams To Score (i.e., the away team also scored at least one goal). Count these matches to determine the number of occurrences of $BTTS \cap FG_H$. Let this be $N_{BTTS \cap FG_H}$.
- 4. Calculate the empirical conditional probability: $P(BTTS | FG_H) = \frac{N_{BTTS \cap FG_H}}{N_{FG_H}}$.
- 5. (Optional, for model-based approach): If using a generative model, estimate parameters for goal-scoring probabilities for each team, potentially adjusting for game state (e.g., being 1-0 up/down). Then, simulate or calculate the probabilities of the required events.

## Numeric examples

```json
[
  {
    "setup": "Consider a dataset of 8,000 past football matches. We want to calculate $P(BTTS | FG_H)$.",
    "steps": "1. We find that in 4,000 matches, the home team scored the first goal ($N_{FG_H} = 4000$).\\n2. Out of these 4,000 matches, 2,800 matches ended with both teams having scored at least one goal ($N_{BTTS \\cap FG_H} = 2800$).",
    "expected": "The conditional probability is $P(BTTS | FG_H) = \\frac{2800}{4000} = 0.70$. This means there is a 70% chance of Both Teams To Score given that the home team scored the first goal."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Modelling association football scores and in-play wins", "authors": "Karlis, D., Ntzoufras, I.", "year": 2003, "doi": "10.1016/S0169-2070(02)0005", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A hierarchical Bayesian model for predicting football match outcomes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H., Held, L.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11222-005-4782-7", "doi": "10.1007/s11222-005-4782-7", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling football matches using bivariate Poisson distributions", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/sim.1402", "doi": "10.1002/sim.1402", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "P(BTTS | FG_H) = \\frac{P(BTTS \\cap FG_H)}{P(FG_H)}",
    "formula_name": "P(BTTS dato primo gol casa)"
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
      "qwen/qwen3.7-flash": "p(\\text{btts}\\midh_1)=frac{sum_{h=2}^{\\infty}sum_{a=1}^{\\infty}p(h=ha=a)}{p(h\\geq1)}",
      "google/gemini-2.5-flash": "p(btts|fg_h)=frac{p(btts\\capfg_h)}{p(fg_h)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "a",
        "h",
        "h_1"
      ],
      "google/gemini-2.5-flash": [
        "$p(btts\\capfg_h)$",
        "$p(btts|fg_h)$",
        "$p(fg_h)$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/s0169-2070(02)0005"
      ],
      "google/gemini-2.5-flash": [
        "10.1002/sim.1402",
        "10.1007/s11222-005-4782-7",
        "ahierarchicalbayesianmodelforpredictingfootballmatchoutcomes",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/s11222-005-4782-7",
        "https://onlinelibrary.wiley.com/doi/abs/10.1002/sim.1402",
        "karlisd.ntzoufrasi.",
        "modellingfootballmatchesusingbivariatepoissondistributions",
        "rueh.heldl.",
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
      "qwen/qwen3.7-flash": "0.547",
      "google/gemini-2.5-flash": "The conditional probability is $P(BTTS | FG_H) = \\frac{2800}{4000} = 0.70$. This means there is a 70% chance of Both Teams To Score given that the home team scored the first goal."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


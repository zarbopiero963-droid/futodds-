# I47 — Late Goal Susceptibility

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{LGS}_i = \frac{\sum_{j=1}^{N_i} \mathbb{I}(t_{g,j} > T_{\text{late}}) \cdot w(t_{g,j})}{\sum_{j=1}^{N_i} w(t_{g,j})}
$$

## Derivation

The Late Goal Susceptibility (LGS) for a team $i$ is a measure of its propensity to concede goals in the latter stages of a match. It is fundamentally a weighted proportion of goals conceded after a predefined 'late' threshold time $T_{\text{late}}$.\n\nLet $G_i$ be the set of all goals conceded by team $i$ over a historical period. For each goal $g \in G_i$, let $t_g$ be the time at which the goal was conceded. We define an indicator function $\mathbb{I}(t_g > T_{\text{late}})$ which is 1 if the goal was conceded after $T_{\text{late}}$ and 0 otherwise.\n\nTo account for the varying importance or recency of matches, a weighting function $w(t_{g,j})$ can be applied. This function could depend on the match date, opponent strength, or other factors. If no weighting is applied, $w(t_{g,j}) = 1$ for all goals.\n\nThe numerator sums the weighted contributions of all 'late' goals conceded. The denominator sums the weights of all goals conceded, serving as a normalization factor. This ensures that LGS is a proportion, bounded between 0 and 1.\n\nSpecifically, for a team $i$ and a set of $N_i$ goals conceded in its historical matches, indexed by $j=1, \dots, N_i$, where $t_{g,j}$ is the time of the $j$-th goal conceded:\n\n1. Identify all goals conceded by team $i$ in a relevant historical dataset.\n2. For each goal $j$, record its time $t_{g,j}$.\n3. Define a threshold $T_{\text{late}}$ that delineates 'late' goals.\n4. For each goal $j$, determine if it was conceded after $T_{\text{late}}$ using the indicator function $\mathbb{I}(t_{g,j} > T_{\text{late}})$.\n5. Assign a weight $w(t_{g,j})$ to each goal, reflecting its relevance (e.g., recency, match importance). If all goals are equally relevant, $w(t_{g,j}) = 1$.\n6. Sum the weighted late goals: $\sum_{j=1}^{N_i} \mathbb{I}(t_{g,j} > T_{\text{late}}) \cdot w(t_{g,j})$.\n7. Sum the weights of all goals: $\sum_{j=1}^{N_i} w(t_{g,j})$.\n8. Divide the sum of weighted late goals by the sum of all weights to obtain the LGS.

## Variables

```json
[
  {
    "name": "$\\text{LGS}_i$",
    "meaning": "Late Goal Susceptibility for team $i$",
    "unit": "dimensionless (proportion)"
  },
  {
    "name": "$N_i$",
    "meaning": "Total number of goals conceded by team $i$ over the historical period",
    "unit": "count"
  },
  {
    "name": "$t_{g,j}$",
    "meaning": "Time at which the $j$-th goal was conceded by team $i$",
    "unit": "minutes"
  },
  {
    "name": "$\\mathbb{I}(t_{g,j} > T_{\\text{late}})$",
    "meaning": "Indicator function, equals 1 if the $j$-th goal was conceded after $T_{\\text{late}}$, 0 otherwise",
    "unit": "dimensionless"
  },
  {
    "name": "$w(t_{g,j})$",
    "meaning": "Weight assigned to the $j$-th goal conceded, potentially based on recency or match importance",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define the 'late goal' threshold $T_{\text{late}}$ (e.g., 80 minutes).
- 2. Select the historical period and matches to be included in the analysis for team $i$.
- 3. For each selected match, identify all goals conceded by team $i$ and record their exact concession times $t_{g,j}$.
- 4. For each goal $j$, calculate its weight $w(t_{g,j})$ based on the chosen weighting function (e.g., uniform weight of 1, or a recency-based decay).
- 5. Initialize two accumulators: `weighted_late_goals_sum = 0` and `total_weights_sum = 0`.
- 6. Iterate through all recorded goals conceded by team $i$:
-    a. Add $w(t_{g,j})$ to `total_weights_sum`.
-    b. If $t_{g,j} > T_{\text{late}}$, add $w(t_{g,j})$ to `weighted_late_goals_sum`.
- 7. Calculate $\text{LGS}_i = \frac{\text{weighted_late_goals_sum}}{\text{total_weights_sum}}$.
- 8. If `total_weights_sum` is zero (no goals conceded in the period), LGS is undefined or can be set to a default value (e.g., 0 or 0.5 if no data).

## Numeric examples

```json
[
  {
    "setup": "Consider Team A's last 50 conceded goals. We set $T_{\\text{late}} = 80$ minutes. We use uniform weighting, so $w(t_{g,j}) = 1$ for all goals. The goal times (in minutes) are: [10, 15, 22, 30, 35, 40, 48, 55, 60, 65, 70, 72, 78, 81, 83, 85, 88, 90+1, 90+3, 90+5] for the first 20 goals. Assume the remaining 30 goals are all conceded before 80 minutes.",
    "steps": "1. Identify goals conceded after $T_{\\text{late}} = 80$ minutes. These are: 81, 83, 85, 88, 90+1, 90+3, 90+5. There are 7 such goals.\\n2. Since $w(t_{g,j}) = 1$ for all goals, `weighted_late_goals_sum` = $1 \\times 7 = 7$.\\n3. `total_weights_sum` = $1 \\times 50 = 50$ (total goals conceded).\\n4. Calculate LGS: $\\text{LGS}_A = \\frac{7}{50}$.",
    "expected": "$\\text{LGS}_A = 0.14$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling football outcomes using the bivariate Poisson distribution", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10985-009-9124-2", "doi": "10.1007/s10985-009-9124-2", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Bayesian Hierarchical Model for Predicting Football Match Results", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1057/palgrave.gr.9400058", "doi": "10.1057/palgrave.gr.9400058", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Results", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347356", "doi": "10.2307/2347356", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2347356", "doi": "", "status": "pending_verification"}
- {"title": "Predicting the outcome of football matches", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H., & Salvesen, Ø.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00171", "doi": "10.1111/1467-9876.00171", "status": "pending_verification"}
- {"title": "Statistical modelling of association football data", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{LGS}_i = \\frac{\\sum_{j=1}^{N_i} \\mathbb{I}(t_{g,j} > T_{\\text{late}}) \\cdot w(t_{g,j})}{\\sum_{j=1}^{N_i} w(t_{g,j})}",
    "formula_name": "Late Goal Susceptibility"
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
      "qwen/qwen3.7-flash": "\\text{lgs}_{i}=frac{sum_{t=60}^{90}lambda_i(t)\\cdotw(t)}{int_{60}^{90}lambda_i(t)dt+\\epsilon}",
      "google/gemini-2.5-flash": "\\text{lgs}_i=frac{sum_{j=1}^{n_i}\\mathbb{i}(t_{gj}>t_{\\text{late}})\\cdotw(t_{gj})}{sum_{j=1}^{n_i}w(t_{gj})}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\text{lgs}_i$",
        "$lambda_i(t)$",
        "$t$",
        "$w(t)$"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbb{i}(t_{gj}>t_{\\text{late}})$",
        "$\\text{lgs}_i$",
        "$n_i$",
        "$t_{gj}$",
        "$w(t_{gj})$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10985-009-9124-2",
        "10.1057/palgrave.gr.9400058",
        "abayesianhierarchicalmodelforpredictingfootballmatchresults",
        "authors",
        "doi",
        "https://doi.org/10.1007/s10985-009-9124-2",
        "https://doi.org/10.1057/palgrave.gr.9400058",
        "karlisd.&ntzoufrasi.",
        "modellingfootballoutcomesusingthebivariatepoissondistribution",
        "pollardr.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1111/1467-9876.00065",
        "10.1111/1467-9876.00171",
        "10.2307/2347356",
        "authors",
        "dixonm.j.&coless.g.",
        "doi",
        "https://onlinelibrary.wiley.com/doi/abs/10.1111/1467-9876.00065",
        "https://onlinelibrary.wiley.com/doi/abs/10.1111/1467-9876.00171",
        "https://www.jstor.org/stable/2347356",
        "maherm.j.",
        "modellingassociationfootballscoresandresults",
        "predictingtheoutcomeoffootballmatches",
        "rueh.&salvesenø.",
        "statisticalmodellingofassociationfootballdata",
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
      "qwen/qwen3.7-flash": "LGS > 1.0 suggests above-average late-game defensive frailty.",
      "google/gemini-2.5-flash": "$\\text{LGS}_A = 0.14$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


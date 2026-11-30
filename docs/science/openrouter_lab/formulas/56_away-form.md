# 56 — Away Form (away-specific team form, exponentially weighted)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\hat{F}^{A}_{i,t} = \frac{\sum_{k=1}^{n} w_k\, p^{A}_{i,t-k}}{\sum_{k=1}^{n} w_k}, \qquad w_k = \lambda^{\,k-1},\ \lambda\in(0,1),\qquad p^{A}_{i,t-k} = \begin{cases}3 & \text{win}\\1 & \text{draw}\\0 & \text{loss}\end{cases}\ \text{(only matches where } i \text{ played away)}
$$

## Derivation

Let M_i^{A} be the chronologically ordered set of away matches of team i before time t. Restricting the standard exponentially weighted moving average (EWMA) of points to M_i^{A} yields a form estimator that reacts only to away performance. Since the EWMA satisfies the recursion \hat F_{new}=\lambda \hat F_{old}+(1-\lambda)p_{new}, normalising the geometric weights gives \sum_{k\ge1}\lambda^{k-1}=\frac{1}{1-\lambda} as n\to\infty, so the weights sum to a finite constant and the estimator is a convex combination of observed points. The effective memory length is N_{eff}=\frac{1+\lambda}{1-\lambda}, i.e. the half-life h=\ln(0.5)/\ln(\lambda). Using points (rather than goals) gives a bounded, ordinal-scaled signal; the normalised value lies in [0,3].

## Variables

```json
[
  {
    "name": "F^A_{i,t}",
    "meaning": "Estimated away form of team i at time t",
    "unit": "points per match (dimensionless ratio, range 0–3)"
  },
  {
    "name": "p^A_{i,t-k}",
    "meaning": "Points obtained in the k-th most recent away match",
    "unit": "points (integer 0,1,3)"
  },
  {
    "name": "w_k",
    "meaning": "Recency weight of the k-th most recent away match",
    "unit": "dimensionless"
  },
  {
    "name": "n",
    "meaning": "Number of away matches in the window",
    "unit": "matches (count)"
  },
  {
    "name": "\\lambda",
    "meaning": "Decay factor",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Build the ordered list of team i’s away matches strictly before the reference date t, most recent first.
- 2. Truncate to the last n matches (or use all available if fewer).
- 3. Map each result to points p ∈ {0,1,3}.
- 4. Compute weights w_k = λ^{k−1} for k=1..n.
- 5. Compute the weighted mean \hat F^A_{i,t} = Σ w_k p_k / Σ w_k.
- 6. If the sample is short, apply the shrinkage form with prior mean μ_0 and pseudo-count m.
- 7. Return the form value and, optionally, its effective sample size N_eff = (Σw_k)^2/Σw_k^2 for downstream weighting.

## Numeric examples

```json
[
  {
    "setup": "Team i, last 4 away results (most recent first): W, D, L, W → points p = (3,1,0,3); λ = 0.9; no truncation needed (n=4).",
    "steps": "Weights w = (1, 0.9, 0.81, 0.729). Numerator = 3·1 + 1·0.9 + 0·0.81 + 3·0.729 = 3 + 0.9 + 0 + 2.187 = 6.087. Denominator = 1 + 0.9 + 0.81 + 0.729 = 3.439. Ratio = 6.087/3.439 ≈ 1.770.",
    "expected": "Away form ≈ 1.77 points per match, above the typical league average (~1.4), indicating a relatively strong recent away record. With shrinkage (m=2, μ_0=1.4): (6.087+2.8)/(3.439+2) = 8.887/5.439 ≈ 1.634, illustrating mild regression to the mean."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Forecasting: Principles and Practice", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hyndman, R.J. & Athanasopoulos, G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-71152-2", "doi": "10.1007/978-3-319-71152-2", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://otexts.com/fpp3/", "doi": "", "status": "pending_verification"}
- {"title": "Dynamic Modelling and Predicting of Association Football Matches (Dixon & Coles)", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Forecasting Exponentially Weighted Moving Averages / Holt–Winters background (Brown exponential smoothing)", "doi": "", "status": "pending_verification"}
- {"title": "Hyndman, R.J.; Athanasopoulos, G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-031-19890-1", "doi": "10.1007/978-3-031-19890-1", "status": "pending_verification"}
- {"title": "Evaluating Soccer Match Prediction Models: A Deep Learning Approach and Feature Importance Analysis", "doi": "", "status": "pending_verification"}
- {"title": "Hubáček, O.; Šourek, G.; Železný, F.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.ijforecast.2018.12.001", "doi": "10.1016/j.ijforecast.2018.12.001", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\hat{F}^{A}_{i,t} = \\frac{\\sum_{k=1}^{n} w_k\\, p^{A}_{i,t-k}}{\\sum_{k=1}^{n} w_k}, \\qquad w_k = \\lambda^{\\,k-1},\\ \\lambda\\in(0,1),\\qquad p^{A}_{i,t-k} = \\begin{cases}3 & \\text{win}\\\\1 & \\text{draw}\\\\0 & \\text{loss}\\end{cases}\\ \\text{(only matches where } i \\text{ played away)}",
    "formula_name": "Away Form (away-specific team form, exponentially weighted)"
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
      "qwen/qwen3.7-flash": "f_{\\text{away}}(t)=sum_{i=1}^{k}w_i\\cdoty_i\\quadw_i=frac{\\exp(-\\alpha(t-t_i))}{sum_{j=1}^{k}\\exp(-\\alpha(t-t_j))}",
      "anthropic/claude-haiku-5.5": "\\hat{f}^{a}_{it}=frac{sum_{k=1}^{n}w_k\\p^{a}_{it-k}}{sum_{k=1}^{n}w_k}\\qquadw_k=lambda^{\\k-1}\\lambda\\in(01)\\qquadp^{a}_{it-k}=\\begin{cases}3&\\text{win}\\\\1&\\text{draw}\\\\0&\\text{loss}\\end{cases}\\\\text{(onlymatcheswhere}i\\text{playedaway)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha",
        "f_away",
        "tt_i",
        "w_i",
        "y_i"
      ],
      "anthropic/claude-haiku-5.5": [
        "f^a_{it}",
        "lambda",
        "n",
        "p^a_{it-k}",
        "w_k"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-319-71152-2",
        "authors",
        "doi",
        "forecasting:principlesandpractice",
        "https://otexts.com/fpp3/",
        "hyndmanr.j.&athanasopoulosg.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-3-031-19890-1",
        "10.1016/j.ijforecast.2018.12.001",
        "10.1111/1467-9876.00065",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "dynamicmodellingandpredictingofassociationfootballmatches(dixon&coles)",
        "evaluatingsoccermatchpredictionmodels:adeeplearningapproachandfeatureimportanceanalysis",
        "forecastingexponentiallyweightedmovingaverages/holt-wintersbackground(brownexponentialsmoothing)",
        "https://doi.org/10.1016/j.ijforecast.2018.12.001",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://otexts.com/fpp3/",
        "hubáčeko.šourekg.železnýf.",
        "hyndmanr.j.athanasopoulosg.",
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
      "qwen/qwen3.7-flash": "F_away \\approx 2.33 pts",
      "anthropic/claude-haiku-5.5": "Away form ≈ 1.77 points per match, above the typical league average (~1.4), indicating a relatively strong recent away record. With shrinkage (m=2, μ_0=1.4): (6.087+2.8)/(3.439+2) = 8.887/5.439 ≈ 1.634, illustrating mild regression to the mean."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


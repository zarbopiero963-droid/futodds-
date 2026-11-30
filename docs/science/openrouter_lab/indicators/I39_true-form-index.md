# I39 — True Form Index (TFI)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{TFI}_i(t) = \frac{\sum_{m=1}^M \omega_m\, (y_{i,t-m+1} - \bar{y}_{\text{opp},i,t-m+1})}{\sqrt{\sum_{m=1}^M \omega_m\, s^2_{i,t-m+1} + \kappa}},\\
\omega_m = (1-\alpha)\alpha^{m-1},\quad 0<\alpha<1,\\
\bar{y}_{\text{opp},i,t'} = \sum_{j\in\mathcal{O}_{i,t'}} w_{ij,t'} y_{j,t'},
$$

## Derivation

1. Goal: quantify recent 'true form' of entity i at time t as a standardized, time-decayed contrast between its performance and opponents'.
\\
2. Let y_{i,t'} be an observable performance metric at match time t' (goals, net rating). Raw recent signal is weighted sum with exponential decay:
\\
S^{raw}_i(t)=\sum_{m=1}^M \omega_m\, y_{i,t-m+1},\quad \omega_m=(1-\alpha)\alpha^{m-1},
\\
with normalization \sum_{m=1}^M\omega_m\approx 1-alpha^M.
\\
3. To adjust for opponent difficulty, subtract contemporaneous opponent-averaged performance \bar{y}_{\text{opp},i,t'} computed per match t'.
\\
4. To make the index comparable across entities and stabilize noise, divide by a weighted pooled standard deviation: denominator approximate standard error combining match-level variances s^2_{i,t'} and a small ridge \kappa>0 to avoid division by zero.
\\
5. Combine to TFI:
\\
\text{TFI}_i(t)=\dfrac{\sum_{m=1}^M \omega_m\,\big(y_{i,t-m+1}-\bar{y}_{\text{opp},i,t-m+1}\big)}{\sqrt{\sum_{m=1}^M \omega_m\, s^2_{i,t-m+1} + \kappa}}.
\\
6. Interpretation: positive TFI indicates above-expected recent performance accounting for opponent difficulty and variability; magnitude in standard-error units.

## Variables

```json
[
  {
    "name": "TFI_i(t)",
    "meaning": "True Form Index for entity i at time t",
    "unit": "dimensionless (z-score)"
  },
  {
    "name": "y_{i,t'}",
    "meaning": "observable performance metric for i at match time t' (e.g., goal difference)",
    "unit": "metric units (goals, points)"
  },
  {
    "name": "\\bar{y}_{opp,i,t'}",
    "meaning": "weighted mean performance of opponents faced by i in match t'",
    "unit": "same as y"
  },
  {
    "name": "s^2_{i,t'}",
    "meaning": "estimated variance of performance for match t' (or residual variance)",
    "unit": "metric^2"
  },
  {
    "name": "M",
    "meaning": "number of past matches considered",
    "unit": "matches"
  },
  {
    "name": "\\omega_m",
    "meaning": "time-decay weight for lag m",
    "unit": "dimensionless (sum<1)"
  },
  {
    "name": "\\alpha",
    "meaning": "decay factor controlling emphasis on recent matches",
    "unit": "dimensionless (0<\\alpha<1)"
  },
  {
    "name": "\\kappa",
    "meaning": "ridge to stabilize denominator",
    "unit": "metric^2"
  }
]
```

## Theoretical algorithm

- 1. Choose metric y (e.g., goal difference per match) and select M and \alpha consistent with domain (season length, match frequency).
- 2. For each past match t' for i (t- M+1 .. t) compute y_{i,t'} and compute opponent-weighted average \bar{y}_{opp,i,t'} using opponents in that match (or league-adjusted expected conceded values).
- 3. Decide per-match variance estimate s^2_{i,t'}: either empirical residual variance across comparable matches or a model-implied variance (Poisson: var=mean).
- 4. Compute decay weights \omega_m = (1-\alpha)\alpha^{m-1} and normalize if desired to sum to 1-\alpha^M.
- 5. Compute numerator N = \sum_{m=1}^M \omega_m (y_{i,t-m+1} - \bar{y}_{opp,i,t-m+1}).
- 6. Compute denominator D = \sqrt{\sum_{m=1}^M \omega_m s^2_{i,t-m+1} + \kappa}.
- 7. Evaluate TFI = N/D. Optionally smooth TFI across time (EWMA) to avoid volatility.
- 8. Validate TFI predictive utility using lead-outcomes (next-match performance) via logistic or rank-correlation tests.

## Numeric examples

```json
[
  {
    "setup": "Player/team i last M=5 matches (most recent first): y = [2, 1, -1, 0, 3] (goal differences). Opponent means per match: opp = [0.5, 0.0, -0.5, 0.2, 1.0]. Choose \\alpha=0.8, \\kappa=0.01. Use s^2 per match approximated by 1.0 each for simplicity.",
    "steps": "1. Weights: \\omega_1=(1-0.8)0.8^{0}=0.2, \\omega_2=0.16, \\omega_3=0.128, \\omega_4=0.1024, \\omega_5=0.08192. Sum approx 0.68992.\\\\\n2. Compute per-match adjusted values: d = y - opp = [1.5,1.0,-0.5,-0.2,2.0].\\\\\n3. Numerator N = \\sum \\omega_m d_m = 0.2*1.5 + 0.16*1.0 + 0.128*(-0.5) + 0.1024*(-0.2) + 0.08192*2.0 \\\\= 0.3 + 0.16 -0.064 -0.02048 +0.16384 = 0.53936.\\\\\n4. Denominator D = sqrt(\\sum \\omega_m s^2_m + \\kappa) = sqrt(0.68992*1.0 +0.01)=sqrt(0.69992)=0.83661.\\\\\n5. TFI = 0.53936 / 0.83661 = 0.6449.",
    "expected": "TFI_i(t) ≈ 0.645 (interpreted as ~0.65 standard-errors above opponent-adjusted recent expected performance)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: A Statistical Method for Evaluating Soccer Team Performance", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Carlin, J.", "doi": "", "status": "pending_verification"}
- {"title": "Hernandez, C.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/10691898.2017.1291185", "doi": "10.1080/10691898.2017.1291185", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Soccer Matches: Prediction Using Match Statistics", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0167-9473(02)00068-8", "doi": "10.1016/S0167-9473(02)00068-8", "status": "pending_verification"}
- {"title": "On the measurement of form in association football", "doi": "", "status": "pending_verification"}
- {"title": "Hvattum L.M., Arntzen H.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.ejor.2009.09.019", "doi": "10.1016/j.ejor.2009.09.019", "status": "pending_verification"}
- {"title": "Temporal hierarchical models for sports team abilities", "doi": "", "status": "pending_verification"}
- {"title": "F. Glickman", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/aoas/1022003529", "doi": "10.1214/aoas/1022003529", "status": "pending_verification"}
- {"title": "Weighted moving averages and exponential smoothing methods in sports analytics", "doi": "", "status": "pending_verification"}
- {"title": "Various review", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "Review literature (no single DOI)", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{TFI}_i(t) = \\frac{\\sum_{m=1}^M \\omega_m\\, (y_{i,t-m+1} - \\bar{y}_{\\text{opp},i,t-m+1})}{\\sqrt{\\sum_{m=1}^M \\omega_m\\, s^2_{i,t-m+1} + \\kappa}},\\\\\n\\omega_m = (1-\\alpha)\\alpha^{m-1},\\quad 0<\\alpha<1,\\\\\n\\bar{y}_{\\text{opp},i,t'} = \\sum_{j\\in\\mathcal{O}_{i,t'}} w_{ij,t'} y_{j,t'},",
    "formula_name": "True Form Index (TFI)"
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
      "qwen/qwen3.7-flash": "\\text{tfi}_i(t)=frac{1}{\\tau}int_{t-\\tau}^{t}w(lambda)\\cdot[\\alpha\\cdot\\mathbb{e}[\\text{performance}_i(lambda)]+(1-\\alpha)\\cdot\\mathbb{e}[\\text{result}_i(lambda)]]dlambda",
      "openai/gpt-5-mini": "\\text{tfi}_i(t)=frac{sum_{m=1}^m\\omega_m\\(y_{it-m+1}-\\bar{y}_{\\text{opp}it-m+1})}{\\sqrt{sum_{m=1}^m\\omega_m\\s^2_{it-m+1}+\\kappa}}\\\\\\omega_m=(1-\\alpha)\\alpha^{m-1}\\quad0<\\alpha<1\\\\\\bar{y}_{\\text{opp}it'}=sum_{j\\in\\mathcal{o}_{it'}}w_{ijt'}y_{jt'}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha",
        "\\tau",
        "lambda",
        "performance_i",
        "result_i",
        "tfi_i(t)",
        "w(lambda)"
      ],
      "openai/gpt-5-mini": [
        "\\alpha",
        "\\bar{y}_{oppit'}",
        "\\kappa",
        "\\omega_m",
        "m",
        "s^2_{it'}",
        "tfi_i(t)",
        "y_{it'}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/s0167-9473(02)00068-8",
        "10.1080/10691898.2017.1291185",
        "authors",
        "carlinj.",
        "doi",
        "expectedgoals:astatisticalmethodforevaluatingsoccerteamperformance",
        "hernandezc.",
        "https://doi.org/10.1016/s0167-9473(02)00068-8",
        "https://www.tandfonline.com/doi/full/10.1080/10691898.2017.1291185",
        "pollardr.",
        "statisticalmodelsforsoccermatches:predictionusingmatchstatistics",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1016/j.ejor.2009.09.019",
        "10.1214/aoas/1022003529",
        "authors",
        "doi",
        "f.glickman",
        "https://doi.org/10.1016/j.ejor.2009.09.019",
        "https://doi.org/10.1214/aoas/1022003529",
        "hvattuml.m.arntzenh.",
        "onthemeasurementofforminassociationfootball",
        "reviewliterature(nosingledoi)",
        "temporalhierarchicalmodelsforsportsteamabilities",
        "title",
        "url",
        "variousreview",
        "weightedmovingaveragesandexponentialsmoothingmethodsinsportsanalytics",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "TFI score reflecting strong recent form but adjusted for one loss.",
      "openai/gpt-5-mini": "TFI_i(t) ≈ 0.645 (interpreted as ~0.65 standard-errors above opponent-adjusted recent expected performance)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


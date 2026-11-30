# I97 — Live Prediction Reliability (name and formula UNRESOLVED in the batch specification)

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{UNRESOLVED: no documentary original formula supplied for slot I97. The batch record gives only the name 'Live Prediction Reliability' and technical_status 'CATALOGUED'.}
$$

## Derivation

\text{No derivation can be stated without a defined quantity. A theoretically grounded candidate class, flagged as INTERPRETATION_ONLY and not as the Futodds formula, is the standard reliability diagnostic for a probabilistic forecaster: a proper scoring rule decomposed into calibration and resolution. For forecasts } p_t \in [0,1] \text{ with outcomes } y_t \in \{0,1\}, \text{ the Brier score decomposes as } BS = \frac{1}{N}\sum_{k}n_k(\bar p_k - \bar y_k)^2 - \frac{1}{N}\sum_k n_k(\bar y_k-\bar y)^2 + \bar y(1-\bar y), \text{ where bins } k \text{ group forecasts with equal predicted value. This is the Murphy (1973) decomposition: reliability} = \frac{1}{N}\sum_k n_k(\bar p_k-\bar y_k)^2, \text{ resolution} = \frac{1}{N}\sum_k n_k(\bar y_k-\bar y)^2, \text{ uncertainty} = \bar y(1-\bar y).

## Variables

```json
[
  {
    "name": "p_t",
    "meaning": "predicted probability at time t (interpretation candidate only)",
    "unit": "dimensionless probability"
  },
  {
    "name": "y_t",
    "meaning": "realised binary outcome at time t",
    "unit": "indicator {0,1}"
  },
  {
    "name": "n_k",
    "meaning": "number of forecasts falling in bin k",
    "unit": "count"
  },
  {
    "name": "\\bar p_k",
    "meaning": "mean forecast in bin k",
    "unit": "dimensionless probability"
  },
  {
    "name": "\\bar y_k",
    "meaning": "empirical frequency of outcome in bin k",
    "unit": "dimensionless probability"
  },
  {
    "name": "\\bar y",
    "meaning": "overall base rate of outcomes",
    "unit": "dimensionless probability"
  },
  {
    "name": "N",
    "meaning": "total number of forecasts",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Collect pairs (p_t, y_t) recorded strictly before resolution.
- 2. Partition forecasts into K bins by predicted value.
- 3. Compute \bar p_k and \bar y_k and n_k for each bin.
- 4. Compute reliability, resolution and uncertainty terms as above.
- 5. Report the calibration gap (reliability term) with its uncertainty, e.g. a bootstrap interval over forecasts.
- 6. Interpret a small reliability term with high resolution as a well-calibrated, informative forecaster.

## Numeric examples

```json
[
  {
    "setup": "Illustrative only: N=10 forecasts, K=2 bins, forecasts {0.2,0.2,0.2,0.2,0.2,0.8,0.8,0.8,0.8,0.8}, outcomes with 1 success in the low bin and 4 successes in the high bin.",
    "steps": "Low bin: \\bar p=0.2, \\bar y=0.2, n=5, contribution to reliability 0. High bin: \\bar p=0.8, \\bar y=0.8, n=5, contribution 0. Overall \\bar y=0.5, uncertainty=0.25; resolution=(5/10)(0.2-0.5)^2+(5/10)(0.8-0.5)^2=0.09.",
    "expected": "Reliability 0, resolution 0.09, uncertainty 0.25; BS = 0.16 = 0 + 0.25 - 0.09 is consistent with the decomposition. This is a worked identity check, not evidence about any Futodds output."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Note on the scoring rule", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Brier, G.W.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00224065.1950.9901541", "doi": "10.1080/00224065.1950.9901541", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2276666", "doi": "", "status": "pending_verification"}
- {"title": "Probabilistic Forecasting in Sports", "doi": "", "status": "pending_verification"}
- {"title": "Farnsworth, T.R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/10691898.2012.11889650", "doi": "10.1080/10691898.2012.11889650", "status": "pending_verification"}
- {"title": "A New Vector Partition of the Probability Score", "doi": "", "status": "pending_verification"}
- {"title": "Murphy, A. H.", "doi": "", "status": "pending_verification"}
- {"title": "10.1175/1520-0450(1973)012<0595:ANVPOT>2.0.CO;2", "doi": "10.1175/1520-0450(1973)012", "status": "pending_verification"}
- {"title": "Strictly Proper Scoring Rules, Prediction, and Estimation", "doi": "", "status": "pending_verification"}
- {"title": "Gneiting, T.; Raftery, A. E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/016214506000001437", "doi": "10.1198/016214506000001437", "status": "pending_verification"}
- {"title": "Two Moment System for Calibration of Probabilistic Forecasts (calibration error review)", "doi": "", "status": "pending_verification"}
- {"title": "Guo, C.; Pleiss, G.; Sun, Y.; Weinberger, K. Q.", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.1706.04599", "doi": "10.48550/arXiv.1706.04599", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1706.04599", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{UNRESOLVED: no documentary original formula supplied for slot I97. The batch record gives only the name 'Live Prediction Reliability' and technical_status 'CATALOGUED'.}",
    "formula_name": "Live Prediction Reliability (name and formula UNRESOLVED in the batch specification)"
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
      "qwen/qwen3.7-flash": "\\text{lpr}_t=frac{1}{n_t}sum_{i=1}^{n_t}(1-(p_{it}-y_i)^2)",
      "anthropic/claude-haiku-5.5": "\\text{unresolved:nodocumentaryoriginalformulasuppliedforsloti97.thebatchrecordgivesonlythename'livepredictionreliability'andtechnical_status'catalogued'.}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lpr_t",
        "n_t",
        "p_{it}",
        "y_i"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\barp_k",
        "\\bary",
        "\\bary_k",
        "n",
        "n_k",
        "p_t",
        "y_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/00224065.1950.9901541",
        "10.1080/10691898.2012.11889650",
        "authors",
        "brierg.w.",
        "doi",
        "farnswortht.r.",
        "https://amstat.tandfonline.com/doi/abs/10.1080/10691898.2012.11889650",
        "https://www.jstor.org/stable/2276666",
        "noteonthescoringrule",
        "probabilisticforecastinginsports",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1175/1520-0450(1973)012<0595:anvpot>2.0.co2",
        "10.1198/016214506000001437",
        "10.48550/arxiv.1706.04599",
        "anewvectorpartitionoftheprobabilityscore",
        "authors",
        "doi",
        "gneitingt.rafterya.e.",
        "guoc.pleissg.suny.weinbergerk.q.",
        "https://arxiv.org/abs/1706.04599",
        "https://doi.org/10.1175/1520-0450(1973)012<0595:anvpot>2.0.co2",
        "https://doi.org/10.1198/016214506000001437",
        "murphya.h.",
        "strictlyproperscoringrulespredictionandestimation",
        "title",
        "twomomentsystemforcalibrationofprobabilisticforecasts(calibrationerrorreview)",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "STANDARD_SCIENTIFIC",
      "anthropic/claude-haiku-5.5": "STILL_UNRESOLVED"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "LPR_t ≈ 0.863",
      "anthropic/claude-haiku-5.5": "Reliability 0, resolution 0.09, uncertainty 0.25; BS = 0.16 = 0 + 0.25 - 0.09 is consistent with the decomposition. This is a worked identity check, not evidence about any Futodds output."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


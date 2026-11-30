# I66 — Historical Similarity Score (HSS)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\mathrm{HSS}(x^{*}) = \frac{\sum_{i=1}^{N} w_i\, \mathbf{1}\{y_i = y^{*}\}}{\sum_{i=1}^{N} w_i}, \qquad w_i = \exp\!\left(-\frac{d_W(x^{*},x_i)^{2}}{2h^{2}}\right)
$$

## Derivation

Let x^* be the pre-match feature vector of the current fixture and \{(x_i,y_i)\}_{i=1}^{N} a historical reference set with outcome labels y_i. A Gaussian kernel converts a distance d_W(x^*,x_i)=\sqrt{(x^*-x_i)^\top W (x^*-x_i)} into a similarity weight; W is a positive-definite metric matrix (e.g. diagonal inverse variances). The Nadaraya-Watson-type estimator of P(Y=y^*|X=x^*) is the weighted frequency above, which is the kernel-smoothed conditional probability. Under standard regularity (bounded density, h -> 0 with N h^d -> infinity), this estimator is consistent for the conditional probability (Nadaraya 1964; Watson 1964). Thus HSS is the local frequency estimator of the conditional outcome probability given similar historical conditions.

## Variables

```json
[
  {
    "name": "x^*",
    "meaning": "feature vector of the current pre-match fixture",
    "unit": "mixed (rating points, rates, counts; standardised recommended)"
  },
  {
    "name": "x_i",
    "meaning": "feature vector of historical match i",
    "unit": "same as x^*"
  },
  {
    "name": "y_i, y^*",
    "meaning": "historical outcome label and target outcome",
    "unit": "categorical"
  },
  {
    "name": "W",
    "meaning": "positive-definite metric matrix weighting features",
    "unit": "inverse squared feature units"
  },
  {
    "name": "d_W",
    "meaning": "Mahalanobis-type distance",
    "unit": "dimensionless after standardisation"
  },
  {
    "name": "h",
    "meaning": "kernel bandwidth",
    "unit": "dimensionless"
  },
  {
    "name": "w_i",
    "meaning": "kernel weight of historical match i",
    "unit": "dimensionless in (0,1]"
  },
  {
    "name": "N",
    "meaning": "size of historical reference set",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Standardise all features using reference-set moments and fix a metric W.
- 2. For the current fixture x^*, compute d_W(x^*, x_i) for all historical matches i.
- 3. Compute kernel weights w_i = exp(-d_W^2/(2h^2)).
- 4. Sum weights over matches whose outcome equals y^*, divide by total weight.
- 5. Report HSS(x^*) and, optionally, the effective sample size (sum w_i)^2 / sum w_i^2 as a confidence diagnostic.

## Numeric examples

```json
[
  {
    "setup": "Three historical matches with weights computed from distances d=0.5, 1.0, 1.5 and h=1.0; outcomes y=home, away, home; target y*=home.",
    "steps": "w = exp(-0.125)=0.8825, exp(-0.5)=0.6065, exp(-1.125)=0.3247; numerator = 0.8825+0.3247=1.2072; denominator = 1.8137; HSS = 1.2072/1.8137 = 0.6656.",
    "expected": "HSS approximately 0.67 for the home outcome, reflecting weighted local frequency."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Dynamic Time Warping Algorithm Review", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "H. Sakoe", "doi": "", "status": "pending_verification"}
- {"title": "T. Chiba", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TASSP.1978.1163055", "doi": "10.1109/TASSP.1978.1163055", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/1163055", "doi": "", "status": "pending_verification"}
- {"title": "Similarity Measures for Time Series Data", "doi": "", "status": "pending_verification"}
- {"title": "J. Gao", "doi": "", "status": "pending_verification"}
- {"title": "et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TPAMI.2014.2323466", "doi": "10.1109/TPAMI.2014.2323466", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/6845000", "doi": "", "status": "pending_verification"}
- {"title": "On Estimating Regression", "doi": "", "status": "pending_verification"}
- {"title": "Nadaraya, E. A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1137/1109020", "doi": "10.1137/1109020", "status": "pending_verification"}
- {"title": "Smooth Regression Analysis", "doi": "", "status": "pending_verification"}
- {"title": "Watson, G. S.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/1266770", "doi": "10.2307/1266770", "status": "pending_verification"}
- {"title": "Density Estimation for Statistics and Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "Silverman, B. W.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4899-3324-9", "doi": "10.1007/978-1-4899-3324-9", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\mathrm{HSS}(x^{*}) = \\frac{\\sum_{i=1}^{N} w_i\\, \\mathbf{1}\\{y_i = y^{*}\\}}{\\sum_{i=1}^{N} w_i}, \\qquad w_i = \\exp\\!\\left(-\\frac{d_W(x^{*},x_i)^{2}}{2h^{2}}\\right)",
    "formula_name": "Historical Similarity Score (HSS)"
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
      "qwen/qwen3.7-flash": "\\text{hss}=frac{1}{1+\\alpha\\cdotd_{dtw}(\\mathbf{x}_{curr}\\mathbf{x}_{hist})}",
      "anthropic/claude-haiku-5.5": "\\mathrm{hss}(x^{*})=frac{sum_{i=1}^{n}w_i\\\\mathbf{1}\\{y_i=y^{*}\\}}{sum_{i=1}^{n}w_i}\\qquadw_i=\\exp\\!(-frac{d_w(x^{*}x_i)^{2}}{2h^{2}})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "d_dtw",
        "hss",
        "x_curr",
        "x_hist",
        "α"
      ],
      "anthropic/claude-haiku-5.5": [
        "d_w",
        "h",
        "n",
        "w",
        "w_i",
        "x^*",
        "x_i",
        "y_iy^*"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1109/tassp.1978.1163055",
        "10.1109/tpami.2014.2323466",
        "authors",
        "doi",
        "dynamictimewarpingalgorithmreview",
        "etal.",
        "h.sakoe",
        "https://ieeexplore.ieee.org/document/1163055",
        "https://ieeexplore.ieee.org/document/6845000",
        "j.gao",
        "similaritymeasuresfortimeseriesdata",
        "t.chiba",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-1-4899-3324-9",
        "10.1137/1109020",
        "10.2307/1266770",
        "authors",
        "densityestimationforstatisticsanddataanalysis",
        "doi",
        "https://doi.org/10.1007/978-1-4899-3324-9",
        "https://doi.org/10.1137/1109020",
        "https://doi.org/10.2307/1266770",
        "nadarayae.a.",
        "onestimatingregression",
        "silvermanb.w.",
        "smoothregressionanalysis",
        "title",
        "url",
        "watsong.s.",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "0.909",
      "anthropic/claude-haiku-5.5": "HSS approximately 0.67 for the home outcome, reflecting weighted local frequency."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


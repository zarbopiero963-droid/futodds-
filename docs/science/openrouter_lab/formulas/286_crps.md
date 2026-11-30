# 286 — Continuous Ranked Probability Score (CRPS)

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\mathrm{CRPS}(F, y) = \int_{-\infty}^{+\infty} \left( F(x) - \mathbb{1}\{x \ge y\} \right)^2 \, dx = \mathbb{E}_F|X - y| - \tfrac{1}{2}\mathbb{E}_F|X - X'|
$$

## Derivation

Let F be a predictive CDF and y the realized observation. Define the Heaviside indicator H_y(x)=\mathbb{1}\{x\ge y\}. The integrated squared difference between the forecast CDF and the step function at y is the CRPS. Expanding: \int (F-H_y)^2 dx = \int F^2 dx - 2\int F H_y dx + \int H_y^2 dx. Splitting the integral at y and using \int_{-\infty}^{\infty}(1-F)\mathbb{1}\{x\ge y\}... Standard manipulation (Gneiting & Raftery 2007, Eq. 21) with X,X' iid ~F yields the kernel form \mathbb{E}|X-y| - \tfrac12\mathbb{E}|X-X'|, which is strictly proper for distributions with finite first moment. For an ensemble with members x_1..x_M the sample estimator is \frac{1}{M}\sum_i|x_i-y| - \frac{1}{2M^2}\sum_{i,j}|x_i-x_j|.

## Variables

```json
[
  {
    "name": "F",
    "meaning": "predictive cumulative distribution function",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "y",
    "meaning": "realized observation",
    "unit": "same unit as forecast variable"
  },
  {
    "name": "X, X'",
    "meaning": "independent draws from F",
    "unit": "same unit as y"
  },
  {
    "name": "M",
    "meaning": "number of ensemble members",
    "unit": "count"
  },
  {
    "name": "CRPS",
    "meaning": "score, lower is better",
    "unit": "same unit as y"
  }
]
```

## Theoretical algorithm

- 1. Obtain the predictive distribution F (parametric CDF or M ensemble members).
- 2. Compute the first term E_F|X-y| (mean absolute deviation of members from y).
- 3. Compute the spread term E_F|X-X'| over all member pairs.
- 4. Form CRPS = term1 - 0.5*term2.
- 5. Average CRPS over all forecast-observation pairs in the evaluation window.
- 6. For skill comparison, form CRPSS = 1 - mean CRPS / mean CRPS_reference.

## Numeric examples

```json
[
  {
    "setup": "Gaussian forecast F = N(μ=2, σ=1), observation y = 3",
    "steps": "Closed form (Gneiting et al. 2005): CRPS = σ[ z(2Φ(z)-1) + 2φ(z) - 1/√π ], with z=(y-μ)/σ=1, Φ(1)=0.8413, φ(1)=0.2420. Then CRPS = 1[1(0.6827) + 0.4839 - 0.5642] = 1[0.6827+0.4839-0.5642] = 0.6024.",
    "expected": "CRPS ≈ 0.602; compared with MAE of the mean forecast |2-3|=1, CRPS is lower because it rewards the calibrated spread."
  },
  {
    "setup": "Ensemble of M=4 members {1,2,3,4}, observation y=2.5",
    "steps": "Term1 = (|1-2.5|+|2-2.5|+|3-2.5|+|4-2.5|)/4 = (1.5+0.5+0.5+1.5)/4 = 1.0. Term2 = (1/(2·16))·Σ_{i,j}|x_i-x_j| = (1/32)·20 = 0.625 (sum over all ordered pairs of absolute differences: 2·(1+2+3+1+2+1)=20). CRPS = 1.0 - 0.5·0.625 = 0.6875.",
    "expected": "CRPS ≈ 0.688."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Probabilistic Forecasts Using Quantile and Density Estimators", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Gneiting, T., & Raftery, A. E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/106186007X201254", "doi": "10.1198/106186007X201254", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Strictly Proper Scoring Rules, Prediction, and Estimation", "doi": "", "status": "pending_verification"}
- {"title": "Gneiting, T.; Raftery, A.E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/016214506000001437", "doi": "10.1198/016214506000001437", "status": "pending_verification"}
- {"title": "Calibrated Probabilistic Forecasting Using Ensemble Model Output Statistics and Minimum CRPS Estimation", "doi": "", "status": "pending_verification"}
- {"title": "Gneiting, T.; Raftery, A.E.; Westveld, A.H.; Goldman, T.", "doi": "", "status": "pending_verification"}
- {"title": "10.1175/MWR2904.1", "doi": "10.1175/MWR2904.1", "status": "pending_verification"}
- {"title": "Quantifying the Impact of Ensemble Size on the Quality of Ensemble Forecasts (fair CRPS)", "doi": "", "status": "pending_verification"}
- {"title": "Ferro, C.A.T.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/qj.2270", "doi": "10.1002/qj.2270", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\mathrm{CRPS}(F, y) = \\int_{-\\infty}^{+\\infty} \\left( F(x) - \\mathbb{1}\\{x \\ge y\\} \\right)^2 \\, dx = \\mathbb{E}_F|X - y| - \\tfrac{1}{2}\\mathbb{E}_F|X - X'|",
    "formula_name": "Continuous Ranked Probability Score (CRPS)"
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
      "qwen/qwen3.7-flash": "\\text{crps}(fy)=int_{-\\infty}^{\\infty}[f(x)-\\mathbb{i}(x\\geqy)]^2\\dx",
      "anthropic/claude-haiku-5.5": "\\mathrm{crps}(fy)=int_{-\\infty}^{+\\infty}(f(x)-\\mathbb{1}\\{x\\gey\\})^2\\dx=\\mathbb{e}_f|x-y|-\\tfrac{1}{2}\\mathbb{e}_f|x-x'|"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "f(x)",
        "x",
        "y"
      ],
      "anthropic/claude-haiku-5.5": [
        "crps",
        "f",
        "m",
        "xx'",
        "y"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1198/106186007x201254",
        "authors",
        "doi",
        "gneitingt.&rafterya.e.",
        "https://doi.org/10.1198/106186007x201254",
        "probabilisticforecastsusingquantileanddensityestimators",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1002/qj.2270",
        "10.1175/mwr2904.1",
        "10.1198/016214506000001437",
        "authors",
        "calibratedprobabilisticforecastingusingensemblemodeloutputstatisticsandminimumcrpsestimation",
        "doi",
        "ferroc.a.t.",
        "gneitingt.rafterya.e.",
        "gneitingt.rafterya.e.westvelda.h.goldmant.",
        "https://doi.org/10.1002/qj.2270",
        "https://doi.org/10.1175/mwr2904.1",
        "https://doi.org/10.1198/016214506000001437",
        "quantifyingtheimpactofensemblesizeonthequalityofensembleforecasts(faircrps)",
        "strictlyproperscoringrulespredictionandestimation",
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
      "qwen/qwen3.7-flash": "0.0833",
      "anthropic/claude-haiku-5.5": "CRPS ≈ 0.688."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


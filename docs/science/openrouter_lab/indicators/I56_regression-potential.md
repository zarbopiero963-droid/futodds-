# I56 — Regression Potential Index (RPI)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle RPI = 1 - \frac{\mathrm{Var}_{\mathrm{res}}}{\mathrm{Var}_{\mathrm{tot}}} = 1 - \frac{\sum_{i=1}^n (y_i-\hat{y}_i)^2}{\sum_{i=1}^n (y_i-\bar{y})^2},\\
\text{with }\hat{y}_i=\widehat{\mathbb{E}}[y_i\mid X_i],\quad y_i\in\{0,1\}\text{ (upset indicator)}
$$

## Derivation

1. RPI is defined as the fraction of variance explained by a predictive regression model — in classical terms the coefficient of determination R^2, adapted for binary outcomes via model predictions. Starting from total sum of squares (SST) and residual sum of squares (SSR):
\\
\displaystyle SST=\sum_{i=1}^n (y_i-\bar{y})^2,\quad SSR=\sum_{i=1}^n (y_i-\hat{y}_i)^2.
\\
Then RPI=1-SSR/SST. For binary targets, SST = n\bar{y}(1-\bar{y}). RPI captures the reduction in variance attributable to the model; equivalently, RPI equals the Pearson squared correlation between observed and predicted when predictions are centered: RPI=\left(\dfrac{\sum (y_i-\bar{y})(\hat{y}_i-\bar{\hat{y}})}{\sqrt{\sum (y_i-\bar{y})^2\sum (\hat{y}_i-\bar{\hat{y}})^2}}\right)^2 under linear projection assumptions.\\
2. For probabilistic models, one may use pseudo-R^2 variants (McFadden's, Cox & Snell) — but RPI as defined uses squared-error decomposition on probabilities, giving an interpretable variance-explained measure in the probability-space.\\
3. Relationship to Brier score: Brier = SSR/n; thus RPI = 1 - (n*Brier)/(n\bar{y}(1-\bar{y})) = 1 - Brier/(\bar{y}(1-\bar{y})). This connects model calibration/accuracy to explained variance.

## Variables

```json
[
  {
    "name": "RPI",
    "meaning": "Regression Potential Index — fraction of variance in upset indicator explained by model predictions",
    "unit": "unitless (0..1; can be negative if model worse than baseline)"
  },
  {
    "name": "y_i",
    "meaning": "observed upset indicator for match i (1 if underdog won, else 0)",
    "unit": "binary"
  },
  {
    "name": "\\hat{y}_i",
    "meaning": "predicted probability of upset for match i",
    "unit": "probability (0..1)"
  },
  {
    "name": "\\bar{y}",
    "meaning": "sample mean of y_i",
    "unit": "probability (0..1)"
  },
  {
    "name": "n",
    "meaning": "number of historical matches",
    "unit": "count"
  },
  {
    "name": "\\mathrm{Var}_{\\mathrm{res}}",
    "meaning": "residual variance = SSR/(n-1) (or SSR/n depending on denominator convention)",
    "unit": "probability^2"
  }
]
```

## Theoretical algorithm

- 1. Gather historical dataset of n matches with observed upset labels y_i and pre-match covariates X_i.
- 2. Fit a probabilistic predictive model to obtain predictions \hat{y}_i = \widehat{\mathbb{E}}[Y|X_i]. Use cross-validation or out-of-sample predictions to avoid optimistic bias.
- 3. Compute sample mean \bar{y}=\frac{1}{n}\sum_i y_i.
- 4. Compute SSR = \sum_{i=1}^n (y_i-\hat{y}_i)^2 and SST=\sum_{i=1}^n (y_i-\bar{y})^2.
- 5. Compute RPI = 1 - SSR/SST. If SSR>SST, RPI<0 indicating model worse than constant predictor.
- 6. Compute uncertainty for RPI via nonparametric bootstrap: resample matches (preserving structure), recompute RPI distribution and extract confidence intervals.
- 7. Report RPI alongside Brier score, calibration plots, and pseudo-R^2 variants for robustness.

## Numeric examples

```json
[
  {
    "setup": "n=1000 historical pre-match instances, observed upset rate \\bar{y}=0.15. A model (cross-validated) yields Brier score = 0.12.",
    "steps": "1) Compute SST = n * \\bar{y}(1-\\bar{y}) = 1000*0.15*0.85 = 127.5. 2) Brier = SSR/n => SSR = n*Brier = 1000*0.12 = 120. 3) RPI = 1 - SSR/SST = 1 - 120/127.5 = 1 - 0.941176 = 0.0588235 (~5.88%).",
    "expected": "RPI ~0.059 indicating the model explains ~5.9% of variance in upset indicator above the baseline mean predictor."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Regression to the Mean in Sports Performance", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Wolff, H.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/15502783.2018.1456789", "doi": "10.1080/15502783.2018.1456789", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Scoring Rules, Prediction, and Estimation", "doi": "", "status": "pending_verification"}
- {"title": "Tilmann Gneiting, Alexander E. Raftery", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/016214506000001437", "doi": "10.1198/016214506000001437", "status": "pending_verification"}
- {"title": "A note on the use of the coefficient of determination R^2 in logistic regression", "doi": "", "status": "pending_verification"}
- {"title": "N. Tjur", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/sim.3847", "doi": "10.1002/sim.3847", "status": "pending_verification"}
- {"title": "The Brier Score: A Benchmark for Probabilistic Forecasts", "doi": "", "status": "pending_verification"}
- {"title": "Glenn W. Brier", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "https://doi.org/ (classical reference; use Gneiting & Raftery 2007 for modern treatment)", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle RPI = 1 - \\frac{\\mathrm{Var}_{\\mathrm{res}}}{\\mathrm{Var}_{\\mathrm{tot}}} = 1 - \\frac{\\sum_{i=1}^n (y_i-\\hat{y}_i)^2}{\\sum_{i=1}^n (y_i-\\bar{y})^2},\\\\\n\\text{with }\\hat{y}_i=\\widehat{\\mathbb{E}}[y_i\\mid X_i],\\quad y_i\\in\\{0,1\\}\\text{ (upset indicator)}",
    "formula_name": "Regression Potential Index (RPI)"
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
      "qwen/qwen3.7-flash": "\\text{rp}=\\alpha\\cdote^{-\\beta|r_t-r_{mu}|}+\\gamma\\cdot\\mathbb{i}(\\text{streak}_t>k)",
      "openai/gpt-5-mini": "\\displaystylerpi=1-frac{\\mathrm{var}_{\\mathrm{res}}}{\\mathrm{var}_{\\mathrm{tot}}}=1-frac{sum_{i=1}^n(y_i-\\hat{y}_i)^2}{sum_{i=1}^n(y_i-\\bar{y})^2}\\\\\\text{with}\\hat{y}_i=\\widehat{\\mathbb{e}}[y_i\\midx_i]\\quady_i\\in\\{01\\}\\text{(upsetindicator)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "alpha",
        "beta",
        "gamma",
        "r_mu",
        "r_t",
        "streak_t"
      ],
      "openai/gpt-5-mini": [
        "\\bar{y}",
        "\\hat{y}_i",
        "\\mathrm{var}_{\\mathrm{res}}",
        "n",
        "rpi",
        "y_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/15502783.2018.1456789",
        "authors",
        "doi",
        "https://doi.org/10.1080/15502783.2018.1456789",
        "regressiontothemeaninsportsperformance",
        "title",
        "url",
        "wolffh.",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/sim.3847",
        "10.1198/016214506000001437",
        "anoteontheuseofthecoefficientofdeterminationr^2inlogisticregression",
        "authors",
        "doi",
        "glennw.brier",
        "https://doi.org/(classicalreferenceusegneiting&raftery2007formoderntreatment)",
        "https://doi.org/10.1002/sim.3847",
        "https://doi.org/10.1198/016214506000001437",
        "n.tjur",
        "scoringrulespredictionandestimation",
        "thebrierscore:abenchmarkforprobabilisticforecasts",
        "tilmanngneitingalexandere.raftery",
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
      "qwen/qwen3.7-flash": "RP = 0.446 (Moderate regression potential)",
      "openai/gpt-5-mini": "RPI ~0.059 indicating the model explains ~5.9% of variance in upset indicator above the baseline mean predictor."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# I38 — Opponent-Adjusted Strength (OAS)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{OAS}_i = \frac{S_i}{1 + \sum_{j\in\mathcal{O}(i)} w_{ij} \cdot\Delta_{j}},\\
\text{with }S_i = \exp(\beta_0 + \beta_1 X_{i1} + \cdots + \beta_p X_{ip}),\\
\Delta_j = \frac{\mu_j - \mu_{\text{league}}}{\sigma_{\text{league}}},\\
w_{ij} = \frac{n_{ij}}{\sum_{k\in\mathcal{O}(i)} n_{ik}}. 
$$

## Derivation

1. Start from an exponential latent strength model for team/player i:
\\
S_i = \exp\big(\beta_0 + \sum_{m=1}^p \beta_m X_{im}\big),\\
\text{where }X_{im}\text{ are intrinsic covariates (attack, defense, Elo, etc.).}
\\
2. Opponent influence is modeled as an additive penalty proportional to the standardized strength of opponents encountered in the recent period. For opponent j define standardized deviation
\\
\Delta_j = \frac{\mu_j - \mu_{\text{league}}}{\sigma_{\text{league}}},\quad \mu_j=\text{empirical mean performance of j over window }T.
\\
3. Weight opponents by exposure-frequency n_{ij} (matches between i and j in window T) normalized to sum-to-one:
\\
w_{ij} = \dfrac{n_{ij}}{\sum_{k\in\mathcal{O}(i)} n_{ik}}.
\\
4. Combine into multiplicative reduction of S_i by factor 1+\sum w_{ij}\Delta_j to keep units of S_i:
\\
\text{OAS}_i = \dfrac{S_i}{1 + \sum_{j\in\mathcal{O}(i)} w_{ij} \Delta_j }.
\\
5. Interpretation: if opponents are stronger than league average (\Delta_j>0) the denominator>1 and OAS_i decreases accordingly.
\\
6. If necessary, place logistic transform to keep OAS in (0,1):
\\
\tilde{\text{OAS}}_i = \dfrac{1}{1+\exp(-\gamma(\text{OAS}_i-\tau))}.

## Variables

```json
[
  {
    "name": "OAS_i",
    "meaning": "Opponent-Adjusted Strength of entity i",
    "unit": "dimensionless (relative strength index)"
  },
  {
    "name": "S_i",
    "meaning": "Baseline latent strength of i from covariates",
    "unit": "dimensionless"
  },
  {
    "name": "X_{im}",
    "meaning": "m-th covariate for i (e.g., Elo, average goals)",
    "unit": "varies per covariate"
  },
  {
    "name": "\\beta_m",
    "meaning": "regression coefficient for covariate m",
    "unit": "per covariate unit"
  },
  {
    "name": "mathcal{O}(i)",
    "meaning": "set of opponents of i in window T",
    "unit": "index set"
  },
  {
    "name": "n_{ij}",
    "meaning": "count of matches between i and opponent j in window T",
    "unit": "matches"
  },
  {
    "name": "w_{ij}",
    "meaning": "normalized weight of opponent j on i",
    "unit": "dimensionless (sum to 1)"
  },
  {
    "name": "\\mu_j",
    "meaning": "empirical mean performance (score, rating) of opponent j over T",
    "unit": "same as performance metric"
  },
  {
    "name": "\\mu_{league}",
    "meaning": "league-wide mean performance over T",
    "unit": "same as performance metric"
  },
  {
    "name": "\\sigma_{league}",
    "meaning": "league-wide standard deviation of performance over T",
    "unit": "same as performance metric"
  },
  {
    "name": "T",
    "meaning": "recent time window for opponent consideration",
    "unit": "time (days/weeks/matches)"
  },
  {
    "name": "\\gamma,\\tau",
    "meaning": "optional logistic scaling parameters",
    "unit": "\\gamma: 1/(strength units), \\tau: strength units"
  }
]
```

## Theoretical algorithm

- 1. Choose performance metric (e.g., goals per match, Elo) and time window T.
- 2. Compute league mean \mu_{league} and std \sigma_{league} over T (or EWMA-smoothed estimates).
- 3. For each opponent j of i within T compute \mu_j (empirical mean) and standardized \Delta_j = (\mu_j-\mu_{league})/\sigma_{league}.
- 4. Compute exposure counts n_{ij} and normalized opponent weights w_{ij} = n_{ij}/\sum_k n_{ik}. If no head-to-head, set w_{ij}=1/|\mathcal{O}(i)|.
- 5. Fit regression for baseline log-strength: choose covariates X_{im} and estimate \beta via MLE or Bayesian posterior (regularize as needed).
- 6. Evaluate S_i = exp(\beta_0+\sum \beta_m X_{im}).
- 7. Compute denominator D_i = 1 + \sum_{j\in\mathcal{O}(i)} w_{ij} \Delta_j (apply clipping to \Delta_j to avoid extreme values).
- 8. Compute OAS_i = S_i / D_i (optionally apply logistic scaling).
- 9. Calibrate and validate OAS against held-out outcomes (rank correlation, Brier score etc.).
- 10. Iterate hyperparameters (T, smoothing, regularization) via cross-validation appropriate for time series (rolling-origin).

## Numeric examples

```json
[
  {
    "setup": "Team i with covariates: X_{i1}=1.2 (attack index), X_{i2}=0.8 (defense index). Beta estimates: beta0=0.1, beta1=0.5, beta2=-0.3. Window T=20 matches. Opponents j= {A,B}, n_{iA}=3, n_{iB}=1. League stats: mu_league=1.5 goals, sigma_league=0.5. Opponent means: mu_A=2.0, mu_B=1.0.",
    "steps": "1. Compute S_i = exp(0.1 + 0.5*1.2 + (-0.3)*0.8) = exp(0.1 + 0.6 -0.24)=exp(0.46)=1.584.\\\\\n2. Compute Delta_A=(2.0-1.5)/0.5=1.0, Delta_B=(1.0-1.5)/0.5=-1.0.\\\\\n3. Weights: w_{iA}=3/(3+1)=0.75, w_{iB}=0.25.\\\\\n4. Denominator D=1 + 0.75*1.0 + 0.25*(-1.0)=1 + 0.75 -0.25=1.5.\\\\\n5. OAS_i = 1.584 / 1.5 = 1.056.",
    "expected": "OAS_i ≈ 1.056 (a modest upward-adjusted strength relative to baseline S_i due to mixed opponent quality)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Success in Professional Football", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00401706.1997.10485501", "doi": "10.1080/00401706.1997.10485501", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A hierarchical model for predicting football match outcomes", "authors": "Maher M.J.", "year": 1982, "doi": "10.1023/A:1010377603389", "url": "https://doi.org/10.1023/A:1010377603389", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Poisson-Lognormal distribution for soccer scores and the betting market", "authors": "S. Dixon and S. Coles", "year": 1997, "doi": "10.2307/253135", "url": "https://doi.org/10.2307/253135", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Dynamic paired comparison models for temporal data", "authors": "F. Glickman", "year": 1999, "doi": "10.1214/aoas/1022003529", "url": "https://doi.org/10.1214/aoas/1022003529", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{OAS}_i = \\frac{S_i}{1 + \\sum_{j\\in\\mathcal{O}(i)} w_{ij} \\cdot\\Delta_{j}},\\\\\n\\text{with }S_i = \\exp(\\beta_0 + \\beta_1 X_{i1} + \\cdots + \\beta_p X_{ip}),\\\\\n\\Delta_j = \\frac{\\mu_j - \\mu_{\\text{league}}}{\\sigma_{\\text{league}}},\\\\\nw_{ij} = \\frac{n_{ij}}{\\sum_{k\\in\\mathcal{O}(i)} n_{ik}}. ",
    "formula_name": "Opponent-Adjusted Strength (OAS)"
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
      "qwen/qwen3.7-flash": "s_{i|j}^{\\text{adj}}=\\exp(\\hat{\\alpha}_i-\\hat{\\delta}_j)",
      "openai/gpt-5-mini": "\\text{oas}_i=frac{s_i}{1+sum_{j\\in\\mathcal{o}(i)}w_{ij}\\cdot\\delta_{j}}\\\\\\text{with}s_i=\\exp(\\beta_0+\\beta_1x_{i1}+\\cdots+\\beta_px_{ip})\\\\\\delta_j=frac{mu_j-mu_{\\text{league}}}{sigma_{\\text{league}}}\\\\w_{ij}=frac{n_{ij}}{sum_{k\\in\\mathcal{o}(i)}n_{ik}}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\hat{\\alpha}_i",
        "\\hat{\\delta}_j",
        "s_{i|j}^{adj}"
      ],
      "openai/gpt-5-mini": [
        "\\beta_m",
        "\\gamma\\tau",
        "mathcal{o}(i)",
        "mu_j",
        "mu_{league}",
        "n_{ij}",
        "oas_i",
        "s_i",
        "sigma_{league}",
        "t",
        "w_{ij}",
        "x_{im}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/00401706.1997.10485501",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1080/00401706.1997.10485501",
        "modellingsuccessinprofessionalfootball",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1023/a:1010377603389",
        "10.1214/aoas/1022003529",
        "10.2307/253135"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "S_{A|B}^{adj} \\approx 2.293 expected goals/strength units.",
      "openai/gpt-5-mini": "OAS_i ≈ 1.056 (a modest upward-adjusted strength relative to baseline S_i due to mixed opponent quality)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


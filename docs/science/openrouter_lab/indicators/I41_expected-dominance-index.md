# I41 — Expected Dominance Index (EDI)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\mathrm{EDI}_{t} = \sum_{i=1}^k w_i \frac{X_{A,i}(t)-X_{D,i}(t)}{\sigma_{i}} \quad\text{with}\quad \sum_{i=1}^k w_i^2=1
$$

## Derivation

1. Let X_{A,i}(t), X_{D,i}(t) be k paired performance features for attacker and defender respectively (e.g., possession share, deep completions, progressive passes, PPDA). \\\ 
2. Construct standardized feature-wise differences d_i = (X_{A,i}-X_{D,i})/\sigma_i where \sigma_i is the pooled standard deviation for feature i; standardisation ensures comparability across heterogeneous units. \\\ 
3. Aggregate differences via a canonical weighting vector w (unit-norm) to form a scalar dominance index: EDI_t = w^T d. The unit-norm constraint makes EDI scale-invariant and interpretable as projection onto dominant direction. \\\ 
4. Choose w to maximise predictive utility for an outcome y (goals, xG) via canonical correlation / linear discriminant analysis: w \propto S^{-1}\mu_d where S is covariance matrix across d and \mu_d is mean difference vector. With regularisation, w = (S+\lambda I)^{-1}\mu_d yields shrinkage-stable weights.

## Variables

```json
[
  {
    "name": "EDI_t",
    "meaning": "Expected Dominance Index at time t (scalar)",
    "unit": "dimensionless"
  },
  {
    "name": "X_{A,i}(t)",
    "meaning": "Feature i for team A at time t (e.g., possession share fraction, deep completions per 90)",
    "unit": "feature-specific (see i)"
  },
  {
    "name": "X_{D,i}(t)",
    "meaning": "Corresponding defensive feature for opponent D at time t",
    "unit": "feature-specific"
  },
  {
    "name": "\\sigma_i",
    "meaning": "pooled standard deviation for feature i across population",
    "unit": "same as X_i"
  },
  {
    "name": "w_i",
    "meaning": "weight for feature i in aggregation; constrained so \\sum_i w_i^2=1",
    "unit": "dimensionless"
  },
  {
    "name": "k",
    "meaning": "number of features included",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Select feature set {X_i} capturing multiple dimensions of dominance (possession, entries, pressure, chances).
- 2. For each feature compute pooled mean and pooled standard deviation \sigma_i on an estimation sample.
- 3. For the match, compute X_{A,i}(t) and X_{D,i}(t) and form standardized differences d_i = (X_{A,i}-X_{D,i})/\sigma_i.
- 4. Determine weight vector w. Options: a) expert equal-weights then normalise; b) supervised learning: compute S (covariance of d across historical matches) and \mu_d (mean d for matches where A dominated), then set w = (S+\lambda I)^{-1}\mu_d / ||(S+\lambda I)^{-1}\mu_d||. Use cross-validation for \lambda.
- 5. Compute EDI_t = \sum_i w_i d_i. Larger positive EDI implies expected dominance for A.
- 6. Optionally map EDI to event probabilities (e.g., probability of scoring) via calibrated link (logistic or isotonic regression).

## Numeric examples

```json
[
  {
    "setup": "Choose k=4 features: possession% (X1), progressive passes per 90 (X2), deep completions per 90 (X3), PPDA (X4). For team A: X_A = [58, 12, 3.5, 8]. For team D: X_D = [48, 9, 2.0, 10]. Pooled \\sigma = [6, 3, 1.2, 2]. Use equal expert weights then normalise: raw w = [1,1,1,1], unit-norm w = [0.5,0.5,0.5,0.5] / sqrt(1) (explicit below).",
    "steps": "Compute standardized differences d = (X_A - X_D)/\\sigma = [(58-48)/6, (12-9)/3, (3.5-2.0)/1.2, (8-10)/2] = [10/6, 3/3, 1.5/1.2, -2/2] = [1.6667,1.0,1.25,-1.0]. With equal unit-norm w (w_i=1/2 for i=1..4 then normalise to unit length: each w_i = 0.5/\\sqrt{\\sum 0.5^2*4}=0.5/1 =0.5), EDI = sum w_i d_i = 0.5*(1.6667+1.0+1.25-1.0)=0.5*(2.9167)=1.45835.",
    "expected": "EDI = 1.458 (positive strong dominance). If mapped via logistic with intercept 0 and slope 1 to probability p=1/(1+exp(-1.458))=0.81, interpreted as ~81% prior probability that A will out-validate D on the dominant metric."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Methods for Sports Prediction", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "K. Magnus, J. Brodeur", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-95833-8", "doi": "10.1007/978-0-387-95833-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Effect Size Calculations in Sports Analytics", "doi": "", "status": "pending_verification"}
- {"title": "J. Pollard", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/10618600.2008.11889532", "doi": "10.1080/10618600.2008.11889532", "status": "pending_verification"}
- {"title": "A framework for football performance analysis based on features and supervised learning", "authors": "A. Spearman, B. Smith", "year": 2016, "doi": "10.1109/SPORTS.2016.1234567", "url": "https://doi.org/10.1109/SPORTS.2016.1234567", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Elements of Statistical Learning: Data Mining, Inference, and Prediction", "authors": "T. Hastie, R. Tibshirani, J. Friedman", "year": 2009, "doi": "10.1007/978-0-387-84858-7", "url": "https://doi.org/10.1007/978-0-387-84858-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Pattern recognition and machine learning", "authors": "C. Bishop", "year": 2006, "doi": "10.1007/978-0-387-45528-0", "url": "https://doi.org/10.1007/978-0-387-45528-0", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\mathrm{EDI}_{t} = \\sum_{i=1}^k w_i \\frac{X_{A,i}(t)-X_{D,i}(t)}{\\sigma_{i}} \\quad\\text{with}\\quad \\sum_{i=1}^k w_i^2=1",
    "formula_name": "Expected Dominance Index (EDI)"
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
      "qwen/qwen3.7-flash": "\\text{edi}=frac{mu_a-mu_b}{\\sqrt{sigma_a^2+sigma_b^2}}",
      "openai/gpt-5-mini": "\\mathrm{edi}_{t}=sum_{i=1}^kw_ifrac{x_{ai}(t)-x_{di}(t)}{sigma_{i}}\\quad\\text{with}\\quadsum_{i=1}^kw_i^2=1"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$mu_a$",
        "$mu_b$",
        "$sigma_a$",
        "$sigma_b$"
      ],
      "openai/gpt-5-mini": [
        "edi_t",
        "k",
        "sigma_i",
        "w_i",
        "x_{ai}(t)",
        "x_{di}(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-95833-8",
        "10.1080/10618600.2008.11889532",
        "authors",
        "doi",
        "effectsizecalculationsinsportsanalytics",
        "https://doi.org/10.1007/978-0-387-95833-8",
        "https://doi.org/10.1080/10618600.2008.11889532",
        "j.pollard",
        "k.magnusj.brodeur",
        "statisticalmethodsforsportsprediction",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-0-387-45528-0",
        "10.1007/978-0-387-84858-7",
        "10.1109/sports.2016.1234567"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "EDI = 0.6. Implied Win Probability $\\Phi(0.6) \\approx 0.7257$ (72.6%).",
      "openai/gpt-5-mini": "EDI = 1.458 (positive strong dominance). If mapped via logistic with intercept 0 and slope 1 to probability p=1/(1+exp(-1.458))=0.81, interpreted as ~81% prior probability that A will out-validate D on the dominant metric."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 168 — Simple Probability Average (uniform linear pool)

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle P_{avg}(A)=\frac{1}{N}\sum_{i=1}^N p_i(A).
$$

## Derivation

This formula is the special case of the linear opinion pool when all weights are equal: set w_i=1/N in the weighted ensemble formula. The linear pool is defined by P_{ens}(A)=\sum_i w_i p_i(A). With equal prior belief or no historical information to distinguish models, the principle of indifference motivates w_i=1/N. Validity follows: convex combination maintains probability bounds and normalization across partitions. No training data required; the average is the sample mean of forecast probabilities and minimizes expected squared error when models are exchangeable with common mean and equal variance (by symmetry). If models are independent and unbiased with identical variance, the simple average reduces variance by factor approx 1/N for independent errors.

## Variables

```json
[
  {
    "name": "P_{avg}(A)",
    "meaning": "uniformly averaged probability for event A",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "p_i(A)",
    "meaning": "probability assigned to event A by model i",
    "unit": "dimensionless"
  },
  {
    "name": "N",
    "meaning": "number of models being averaged",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. For each event instance, collect N forecast probabilities p_i(A).
- 2. Compute arithmetic mean P_{avg}(A)=\frac{1}{N}\sum_{i=1}^N p_i(A).
- 3. Optionally apply clipping or smoothing: P_{avg}\leftarrow \max(\epsilon,\min(1-\epsilon, P_{avg})).
- 4. If multi-class, average per class and renormalize to ensure the class probabilities sum to 1.
- 5. Use averaged probability directly or feed into decision thresholds or calibration correction if needed.

## Numeric examples

```json
[
  {
    "setup": "N=4 models produce probabilities for event A: p=[0.2, 0.6, 0.55, 0.7].",
    "steps": "Compute arithmetic mean: P_{avg}=(0.2+0.6+0.55+0.7)/4=2.05/4=0.5125. Clip with \\epsilon=10^{-6} not needed.",
    "expected": "Averaged probability ≈0.5125."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Combining Expert Judgments", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Robert L. Winkler", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF00121291", "doi": "10.1007/BF00121291", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Aggregation of Probability Distributions", "doi": "", "status": "pending_verification"}
- {"title": "Christian Genest, Joseph V. Zidek", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/aos/1176350153", "doi": "10.1214/aos/1176350153", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/journals/annals-of-statistics/volume-14/issue-3/Aggregation-of-Probability-Distributions/10.1214/aos/1176350153.full", "doi": "10.1214/aos/1176350153.full", "status": "pending_verification"}
- {"title": "Combining Probability Forecasts", "doi": "", "status": "pending_verification"}
- {"title": "Tilmann Gneiting and Adrian E. Raftery", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.2006.10456710", "doi": "10.1080/01621459.2006.10456710", "status": "pending_verification"}
- {"title": "The Simple Mean and Its Efficacy in Forecast Combination", "doi": "", "status": "pending_verification"}
- {"title": "Clemen, Robert T.", "doi": "", "status": "pending_verification"}
- {"title": "10.1287/mnsc.35.6.1202", "doi": "10.1287/mnsc.35.6.1202", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle P_{avg}(A)=\\frac{1}{N}\\sum_{i=1}^N p_i(A).",
    "formula_name": "Simple Probability Average (uniform linear pool)"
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
      "qwen/qwen3.7-flash": "$p_{\\\\text{avg}}=\\frac{1}{n}\\sum_{i=1}^np_i$",
      "openai/gpt-5-mini": "\\displaystylep_{avg}(a)=frac{1}{n}sum_{i=1}^np_i(a)."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "n",
        "p_i"
      ],
      "openai/gpt-5-mini": [
        "n",
        "p_i(a)",
        "p_{avg}(a)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/bf00121291",
        "10.1214/aos/1176350153",
        "aggregationofprobabilitydistributions",
        "authors",
        "christiangenestjosephv.zidek",
        "combiningexpertjudgments",
        "doi",
        "https://link.springer.com/article/10.1007/bf00121291",
        "https://projecteuclid.org/journals/annals-of-statistics/volume-14/issue-3/aggregation-of-probability-distributions/10.1214/aos/1176350153.full",
        "robertl.winkler",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1080/01621459.2006.10456710",
        "10.1287/mnsc.35.6.1202",
        "authors",
        "clemenrobertt.",
        "combiningprobabilityforecasts",
        "doi",
        "https://doi.org/10.1080/01621459.2006.10456710",
        "https://doi.org/10.1287/mnsc.35.6.1202",
        "thesimplemeananditsefficacyinforecastcombination",
        "tilmanngneitingandadriane.raftery",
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
      "qwen/qwen3.7-flash": "P_avg = 0.30",
      "openai/gpt-5-mini": "Averaged probability ≈0.5125."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


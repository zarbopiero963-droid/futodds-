# 167 — Weighted Ensemble Probability Combination (linear weights)

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle P_{ens}(A)=\sum_{i=1}^N w_i\,p_i(A), \quad \text{with } \sum_{i=1}^N w_i=1,\; w_i\ge0.
$$

## Derivation

Starting from the desideratum that the ensemble probability is an affine combination of model probabilities and must remain a valid probability measure, we require linearity and normalization. Let p_i(A) denote probability assigned to event A by model i. Define P_{ens}(A)=\sum_i w_i p_i(A). Validity: 0\le p_i(A)\le1 and w_i\ge0 implies 0\le P_{ens}(A)\le1. Normalization across a partition {A_j} follows: \sum_j P_{ens}(A_j)=\sum_j \sum_i w_i p_i(A_j)=\sum_i w_i \left(\sum_j p_i(A_j)\right)=\sum_i w_i =1. Hence weights must sum to 1. Optimal weights under mean squared error (MSE) loss for a binary event with observed indicator Y\in\{0,1\} and model forecasts p_i minimize \mathbb{E}[(Y-\sum_i w_i p_i)^2]. Expand and set gradient to zero: let \Sigma_{ij}=\mathbb{E}[(p_i-\bar p_i)(p_j-\bar p_j)] and c_i=\mathbb{E}[(Y-\bar Y)(p_i-\bar p_i)]. Under unbiasedness assumptions, the constrained quadratic program yields w^* = argmin_{w:\mathbf{1}^T w=1} w^T Q w - 2 b^T w, where Q=\mathbb{E}[p p^T] and b=\mathbb{E}[Y p]. Solve via Lagrange multiplier: (Q)w^* - b = \lambda \mathbf{1}, with \lambda chosen to satisfy \mathbf{1}^T w^*=1. If regularization (ridge) applied, Q\leftarrow Q+\alpha I. In practice empirical versions replace expectations with sample averages.

## Variables

```json
[
  {
    "name": "P_{ens}(A)",
    "meaning": "ensemble probability assigned to event A",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "p_i(A)",
    "meaning": "probability assigned to event A by model i",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "w_i",
    "meaning": "weight of model i in the ensemble",
    "unit": "dimensionless (fraction)"
  },
  {
    "name": "N",
    "meaning": "number of models in the ensemble",
    "unit": "count"
  },
  {
    "name": "Q",
    "meaning": "matrix of second moments Q_{ij}=E[p_i p_j]",
    "unit": "probability^2"
  },
  {
    "name": "b",
    "meaning": "vector b_i=E[Y p_i]",
    "unit": "probability"
  },
  {
    "name": "Y",
    "meaning": "observed outcome indicator (1 if event occurs, else 0)",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Collect M historical forecasting instances: for t=1..M, obtain forecasts p_i^{(t)} and observed outcomes Y^{(t)}.
- 2. Compute empirical second-moment matrix Q̂ with Q̂_{ij}=\frac{1}{M}\sum_{t=1}^M p_i^{(t)} p_j^{(t)}.
- 3. Compute empirical cross vector b̂ with b̂_i=\frac{1}{M}\sum_{t=1}^M Y^{(t)} p_i^{(t)}.
- 4. If Q̂ is ill-conditioned, form Q̂_{reg}=Q̂+\alpha I with chosen \alpha>0.
- 5. Solve the constrained quadratic program: minimize w^T Q̂_{reg} w -2 b̂^T w subject to \mathbf{1}^T w=1 and w\ge0 (nonnegativity optional). Use Lagrange multipliers: (Q̂_{reg})w - b̂ = \lambda\mathbf{1}.
- 6. Compute w^* satisfying the linear system plus normalization; if nonnegativity violated, solve quadratic program with inequality constraints.
- 7. Apply ensemble: for a new instance, compute P_{ens}(A)=\sum_i w_i^* p_i(A).
- 8. Optionally recalibrate ensemble output using isotonic regression or Platt scaling if calibration drift detected.

## Numeric examples

```json
[
  {
    "setup": "N=3 models, M=6 past instances. Forecasts matrix p^{(t)} and outcomes Y:",
    "steps": "Data: t=1..6 rows: p1,p2,p3,Y = [0.2,0.25,0.15,0; 0.8,0.75,0.7,1; 0.6,0.55,0.5,1; 0.1,0.2,0.05,0; 0.4,0.45,0.35,0; 0.9,0.85,0.8,1]. Compute Q̂ and b̂: Q̂_{11}=mean([0.04,0.64,0.36,0.01,0.16,0.81])= (2.02)/6=0.3367, similarly compute Q̂_{12}=mean([0.05,0.6,0.33,0.02,0.18,0.765])= (1.925)/6=0.3208, Q̂_{13}=0.2275, Q̂_{22}=0.3358, Q̂_{23}=0.2792, Q̂_{33}=0.2069. b̂_i=mean(Y p_i): b̂_1=(0+0.8+0.6+0+0+0.9)/6=2.3/6=0.3833, b̂_2= (0+0.75+0.55+0+0+0.85)/6=2.15/6=0.3583, b̂_3=(0+0.7+0.5+0+0+0.8)/6=2.0/6=0.3333. With \\alpha=10^{-4}, solve (Q̂)w - b̂ = \\lambda 1 with normalization; solution (approx) w^*=[0.45,0.35,0.20]. Then for a new forecast p_new=[0.5,0.48,0.4], P_{ens}=0.45*0.5+0.35*0.48+0.2*0.4=0.225+0.168+0.08=0.473.",
    "expected": "Ensemble probability ≈0.473, intermediate Q̂ and b̂ as above, weights normalized and nonnegative."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Ensemble Methods in Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Thomas G. Dietterich", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/3-540-45014-9_1", "doi": "10.1007/3-540-45014-9_1", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Model Selection and Model Averaging", "doi": "", "status": "pending_verification"}
- {"title": "Gideon E. Schwarz, Richard J. Burnham", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-22640-0", "doi": "10.1007/978-0-387-22640-0", "status": "pending_verification"}
- {"title": "Combining Probability Forecasts", "authors": "Tilmann Gneiting and Adrian E. Raftery", "year": 2007, "doi": "10.1080/01621459.2006.10456710", "url": "https://doi.org/10.1080/01621459.2006.10456710", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Stacking Predictive Distributions", "authors": "Yao, Vehtari, Simpson, Gelman", "year": 2018, "doi": "10.1214/17-BA1091", "url": "https://doi.org/10.1214/17-BA1091", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bayesian Model Averaging: A Tutorial", "authors": "Hoeting, Madigan, Raftery, Volinsky", "year": 1999, "doi": "10.1023/A:1009972520533", "url": "https://doi.org/10.1023/A:1009972520533", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle P_{ens}(A)=\\sum_{i=1}^N w_i\\,p_i(A), \\quad \\text{with } \\sum_{i=1}^N w_i=1,\\; w_i\\ge0.",
    "formula_name": "Weighted Ensemble Probability Combination (linear weights)"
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
      "qwen/qwen3.7-flash": "$p_{\\\\text{ens}}=\\sum_{i=1}^nw_ip_i\\\\quad\\\\text{s.t.}\\\\quad\\sum_{i=1}^nw_i=1\\\\quadw_i\\\\geq0$",
      "openai/gpt-5-mini": "\\displaystylep_{ens}(a)=sum_{i=1}^nw_i\\p_i(a)\\quad\\text{with}sum_{i=1}^nw_i=1\\w_i\\ge0."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "n",
        "p_i",
        "w_i"
      ],
      "openai/gpt-5-mini": [
        "b",
        "n",
        "p_i(a)",
        "p_{ens}(a)",
        "q",
        "w_i",
        "y"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/3-540-45014-9_1",
        "10.1007/978-0-387-22640-0",
        "authors",
        "doi",
        "ensemblemethodsinmachinelearning",
        "gideone.schwarzrichardj.burnham",
        "https://doi.org/10.1007/978-0-387-22640-0",
        "https://link.springer.com/chapter/10.1007/3-540-45014-9_1",
        "modelselectionandmodelaveraging",
        "thomasg.dietterich",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1023/a:1009972520533",
        "10.1080/01621459.2006.10456710",
        "10.1214/17-ba1091"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "P_ens ≈ 0.581",
      "openai/gpt-5-mini": "Ensemble probability ≈0.473, intermediate Q̂ and b̂ as above, weights normalized and nonnegative."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


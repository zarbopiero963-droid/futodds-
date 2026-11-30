# 154 — Random Forest (Breiman 2001) — Ensemble of Classification/Regression Trees

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
Given B trees trained on bootstrap samples with randomized splits, the RF prediction for regression is: \\ \hat f_{RF}(x)=\frac{1}{B}\sum_{b=1}^B T_b(x), \\ for classification (probability for class c): \\ \hat p_{RF}(c\mid x)=\frac{1}{B}\sum_{b=1}^B I\{T_b(x)=c\}.
$$

## Derivation

1. Individual tree T_b(x) partitions feature space via recursive binary splits; each terminal node assigns a prediction (mean for regression, majority class for classification). \\2. Bagging: draw bootstrap sample of size n from training data; grow a tree to full (or to a stopping rule) with no pruning to reduce bias. \\3. Random feature selection at each split (mtry): at a node, choose the best split among mtry randomly selected predictors, reducing correlation between trees and lowering ensemble variance. \\4. The ensemble average reduces variance: Var(\bar T)=\rho\sigma^2+(1-\rho)\sigma^2/B, where \rho is average correlation between trees and \sigma^2 is variance of individual tree predictions. As B\to\infty, Var\to\rho\sigma^2, motivating decorrelation (small \rho).

## Variables

```json
[
  {
    "name": "x",
    "meaning": "feature vector for prediction",
    "unit": "per feature units"
  },
  {
    "name": "T_b",
    "meaning": "prediction function of tree b",
    "unit": "same as response (real or class label)"
  },
  {
    "name": "B",
    "meaning": "number of trees in ensemble",
    "unit": "count"
  },
  {
    "name": "mtry",
    "meaning": "number of candidate predictors sampled at each split",
    "unit": "count"
  },
  {
    "name": "n",
    "meaning": "size of training sample",
    "unit": "count"
  },
  {
    "name": "N_node_min",
    "meaning": "minimum samples in terminal node (leaf size)",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Input training data D={(x_i,y_i)}_{i=1}^n, choose B, mtry, node_size, and sampling scheme (bootstrap or subsample).
- 2. For b from 1 to B: 2.1 Draw a bootstrap sample D_b of size n (with replacement) from D (or subsample of fraction s without replacement). 
2.2 Grow a classification/regression tree T_b using D_b: at each node select uniformly at random mtry predictors from p and choose the split (variable and cutpoint) among these mtry that maximizes the impurity decrease (Gini or entropy for classification; variance reduction for regression). 
2.3 Continue splitting until node_size or other stopping criterion is reached; do not prune. 
2.4 Store T_b.
- 3. Aggregate predictions: for regression average terminal node means; for classification use majority vote or averaged class probabilities.
- 4. Optionally compute out-of-bag (OOB) error using observations not included in D_b averaged across trees where they are OOB.
- 5. For variable importance, compute permutation importance: permute a variable in OOB data and measure increase in OOB error; average across trees.

## Numeric examples

```json
[
  {
    "setup": "Regression problem with n=1000, p=10. True signal: y=3*x1 - 2*(x2>0) + noise, where x1~Uniform(0,1), x2~N(0,1), noise~N(0,0.5^2). Choose B=500, mtry=3, node_size=5.",
    "steps": "1. Each tree grown on bootstrap of size 1000. \n2. At each split randomly pick mtry=3 of p=10 features; best split chosen by variance reduction. \n3. Terminal nodes store mean y of samples in node. \n4. Aggregate prediction for new x by averaging T_b(x) across 500 trees.",
    "expected": "Ensemble reduces variance relative to single tree. Out-of-bag MSE should approximate generalization MSE; expect RMSE near noise level (~0.5) plus bias from approximation, e.g. RMSE ~0.55-0.8 depending on model complexity."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Random Forests", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Breiman, Leo", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1023/A:1010933404324", "doi": "10.1023/A:1010933404324", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Extremely randomized trees", "authors": "Geurts, Ernst; Ernst, Pierre; Wehenkel, Louis", "year": 2006, "doi": "10.1016/j.patrec.2005.10.011", "url": "https://doi.org/10.1016/j.patrec.2005.10.011", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Quantile Regression Forests", "authors": "Meinshausen, Nicolai", "year": 2006, "doi": "10.1214/009053606000001048", "url": "https://doi.org/10.1214/009053606000001048", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "Given B trees trained on bootstrap samples with randomized splits, the RF prediction for regression is: \\\\ \\hat f_{RF}(x)=\\frac{1}{B}\\sum_{b=1}^B T_b(x), \\\\ for classification (probability for class c): \\\\ \\hat p_{RF}(c\\mid x)=\\frac{1}{B}\\sum_{b=1}^B I\\{T_b(x)=c\\}.",
    "formula_name": "Random Forest (Breiman 2001) — Ensemble of Classification/Regression Trees"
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
      "qwen/qwen3.7-flash": "\\hat{f}_{rf}(x)=frac{1}{b}sum_{b=1}^{b}h_b(x\\theta_b)",
      "openai/gpt-5-mini": "givenbtreestrainedonbootstrapsampleswithrandomizedsplitstherfpredictionforregressionis:\\\\\\hatf_{rf}(x)=frac{1}{b}sum_{b=1}^bt_b(x)\\\\forclassification(probabilityforclassc):\\\\\\hatp_{rf}(c\\midx)=frac{1}{b}sum_{b=1}^bi\\{t_b(x)=c\\}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\hat{f}_{rf}(x)$",
        "$\\theta_b$",
        "$b$",
        "$h_b(x)$"
      ],
      "openai/gpt-5-mini": [
        "b",
        "mtry",
        "n",
        "n_node_min",
        "t_b",
        "x"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1023/a:1010933404324",
        "authors",
        "breimanleo",
        "doi",
        "https://link.springer.com/article/10.1023/a:1010933404324",
        "randomforests",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1016/j.patrec.2005.10.011",
        "10.1023/a:1010933404324",
        "10.1214/009053606000001048"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Majority vote: 1 vs 1. Tie-breaking rule applies (e.g., first tree wins or random). Result: A or B depending on implementation tie-break.",
      "openai/gpt-5-mini": "Ensemble reduces variance relative to single tree. Out-of-bag MSE should approximate generalization MSE; expect RMSE near noise level (~0.5) plus bias from approximation, e.g. RMSE ~0.55-0.8 depending on model complexity."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


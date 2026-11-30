# 177 — Performance-Weighted Ensemble

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\hat{Y}_{PWE} = \sum_{i=1}^{N} w_i \hat{Y}_i
$$

## Derivation

The Performance-Weighted Ensemble (PWE) method is a form of weighted averaging where the weights $w_i$ assigned to each individual model's prediction $\hat{Y}_i$ are determined by the historical performance of that model. The fundamental idea is that models that have performed better in the past should contribute more to the final ensemble prediction. This is a direct application of the principle of 'wisdom of the crowd' where individual 'experts' (models) are given influence proportional to their demonstrated expertise.

Let $M = \{M_1, M_2, \dots, M_N\}$ be a set of $N$ individual predictive models. Each model $M_i$ produces a prediction $\hat{Y}_i$ for a given event. The goal is to combine these individual predictions into a single, more robust ensemble prediction $\hat{Y}_{PWE}$.

The core of PWE lies in defining the weights $w_i$. These weights are typically derived from a performance metric $P_i$ associated with each model $M_i$. Common performance metrics include accuracy, Brier score, log-loss, or mean squared error (MSE), depending on the nature of the prediction (classification or regression).

If $P_i$ is a metric where higher values indicate better performance (e.g., accuracy), then a direct weighting scheme could be:
$w_i' = P_i$

If $P_i$ is a metric where lower values indicate better performance (e.g., Brier score, log-loss, MSE), then the weights should be inversely proportional to $P_i$. A common approach is to use the inverse or a transformation like $1/P_i$ or $\exp(-P_i)$. For instance, if $P_i$ is a loss metric:
$w_i' = \frac{1}{P_i}$ (assuming $P_i > 0$)
or
$w_i' = \exp(-\alpha P_i)$ for some scaling factor $\alpha > 0$.

Regardless of the specific transformation, the raw weights $w_i'$ must be normalized to ensure they sum to 1, satisfying the condition for a convex combination:
$\sum_{i=1}^{N} w_i = 1$

So, the normalized weights are calculated as:
$w_i = \frac{w_i'}{\sum_{j=1}^{N} w_j'}$

Once the normalized weights $w_i$ are determined, the ensemble prediction $\hat{Y}_{PWE}$ is simply the weighted average of the individual predictions:
$\hat{Y}_{PWE} = \sum_{i=1}^{N} w_i \hat{Y}_i$

This method is conceptually straightforward and relies on the empirical observation that models that have performed well historically are likely to perform well in the future, thus deserving a greater influence on the final prediction. It is a form of meta-learning where the meta-model (the ensemble) learns to combine base models based on their past performance.

## Variables

```json
[
  {
    "name": "$\\hat{Y}_{PWE}$",
    "meaning": "Ensemble prediction",
    "unit": "Dimensionless (e.g., probability, score)"
  },
  {
    "name": "$N$",
    "meaning": "Number of individual models in the ensemble",
    "unit": "Dimensionless"
  },
  {
    "name": "$w_i$",
    "meaning": "Normalized weight assigned to model $i$",
    "unit": "Dimensionless"
  },
  {
    "name": "$\\hat{Y}_i$",
    "meaning": "Prediction from individual model $i$",
    "unit": "Dimensionless (e.g., probability, score)"
  },
  {
    "name": "$P_i$",
    "meaning": "Performance metric for model $i$ (e.g., accuracy, Brier score, log-loss)",
    "unit": "Dimensionless (e.g., probability, score, log-units)"
  },
  {
    "name": "$w_i'$",
    "meaning": "Unnormalized weight for model $i$",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. **Define the Ensemble Set:** Identify the $N$ individual predictive models ($M_1, \dots, M_N$) that will form the ensemble.
- 2. **Select Performance Metric:** Choose an appropriate performance metric ($P$) based on the prediction task (e.g., Brier score for probabilities, accuracy for classification, MSE for regression).
- 3. **Collect Historical Performance Data:** For each model $M_i$, collect its predictions and the corresponding true outcomes over a defined historical window. Calculate the performance metric $P_i$ for each model based on this historical data.
- 4. **Determine Unnormalized Weights:** Apply a chosen weighting function to transform each model's performance metric $P_i$ into an unnormalized weight $w_i'$. If $P_i$ is a loss (lower is better), use an inverse or exponential function (e.g., $w_i' = 1/P_i$ or $w_i' = \exp(-\alpha P_i)$). If $P_i$ is a gain (higher is better), use $w_i' = P_i$. Handle cases where $P_i$ might be zero or infinite for inverse functions (e.g., add a small epsilon).
- 5. **Normalize Weights:** Calculate the sum of all unnormalized weights, $\sum_{j=1}^{N} w_j'$. Then, normalize each weight by dividing it by this sum: $w_i = \frac{w_i'}{\sum_{j=1}^{N} w_j'}$. This ensures that $\sum_{i=1}^{N} w_i = 1$.
- 6. **Obtain Current Predictions:** For a new event, obtain the individual prediction $\hat{Y}_i$ from each model $M_i$.
- 7. **Calculate Ensemble Prediction:** Compute the final ensemble prediction $\hat{Y}_{PWE}$ as the weighted sum of the individual predictions: $\hat{Y}_{PWE} = \sum_{i=1}^{N} w_i \hat{Y}_i$.

## Numeric examples

```json
[
  {
    "setup": "Consider an ensemble of three models ($M_1, M_2, M_3$) predicting the probability of a football match outcome. We use Brier Score as the performance metric (lower is better). Historical Brier Scores are $P_1 = 0.15$, $P_2 = 0.10$, $P_3 = 0.20$. For a new match, the individual predictions are $\\hat{Y}_1 = 0.60$, $\\hat{Y}_2 = 0.55$, $\\hat{Y}_3 = 0.70$.",
    "steps": "1. **Calculate unnormalized weights ($w_i'$):** Using the inverse of the Brier Score.\n   $w_1' = 1/P_1 = 1/0.15 \\approx 6.6667$\n   $w_2' = 1/P_2 = 1/0.10 = 10.0000$\n   $w_3' = 1/P_3 = 1/0.20 = 5.0000$\n\n2. **Sum unnormalized weights:**\n   $\\sum w_j' = 6.6667 + 10.0000 + 5.0000 = 21.6667$\n\n3. **Normalize weights ($w_i$):**\n   $w_1 = 6.6667 / 21.6667 \\approx 0.3077$\n   $w_2 = 10.0000 / 21.6667 \\approx 0.4615$\n   $w_3 = 5.0000 / 21.6667 \\approx 0.2308$\n   (Check: $0.3077 + 0.4615 + 0.2308 = 1.0000$)\n\n4. **Calculate ensemble prediction:**\n   $\\hat{Y}_{PWE} = w_1 \\hat{Y}_1 + w_2 \\hat{Y}_2 + w_3 \\hat{Y}_3$\n   $\\hat{Y}_{PWE} = (0.3077 \\times 0.60) + (0.4615 \\times 0.55) + (0.2308 \\times 0.70)$\n   $\\hat{Y}_{PWE} = 0.18462 + 0.253825 + 0.16156 = 0.600005$",
    "expected": "The Performance-Weighted Ensemble prediction for the new match is approximately $0.6000$."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Combining Pattern Classifiers: Methods and Algorithms", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Luigi Genuario", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/0471654788", "doi": "10.1002/0471654788", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://books.google.com/books?id=ZqYvAAAAYAAJ", "doi": "", "status": "pending_verification"}
- {"title": "Optimal Combination of Forecasts", "doi": "", "status": "pending_verification"}
- {"title": "T. Armstrong, J. S. Wharton", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/0377-2217(83)90053-6", "doi": "10.1016/0377-2217(83)90053-6", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/science/article/pii/0377221783900536", "doi": "", "status": "pending_verification"}
- {"title": "Ensemble Methods in Machine Learning", "authors": "Thomas G. Dietterich", "year": 2000, "doi": "10.1007/3-540-45014-9_1", "url": "https://link.springer.com/chapter/10.1007/3-540-45014-9_1", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Predicting Football Match Outcomes Using a Weighted Ensemble of Machine Learning Models", "authors": "Constantinos D. Katsis, Ioannis E. Livieris, Panagiotis Pintelas", "year": 2018, "doi": "10.1007/978-3-319-97817-1_10", "url": "https://link.springer.com/chapter/10.1007/978-3-319-97817-1_10", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bayesian Model Averaging: A Tutorial", "authors": "Jennifer A. Hoeting, David Madigan, Adrian E. Raftery, Chris T. Volinsky", "year": 1999, "doi": "10.1214/ss/1009212519", "url": "https://projecteuclid.org/journals/statistical-science/volume-14/issue-4/Bayesian-Model-Averaging-A-Tutorial/ss/1009212519.full", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\hat{Y}_{PWE} = \\sum_{i=1}^{N} w_i \\hat{Y}_i",
    "formula_name": "Performance-Weighted Ensemble"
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
      "qwen/qwen3.7-flash": "\\hat{y}_{pwe}=frac{sum_{k=1}^{k}w_k\\hat{y}_k}{sum_{k=1}^{k}w_k}\\quad\\text{where}w_k=frac{1}{\\hat{sigma}_k^2+\\epsilon}",
      "google/gemini-2.5-flash": "\\hat{y}_{pwe}=sum_{i=1}^{n}w_i\\hat{y}_i"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\epsilon",
        "\\hat{sigma}_k^2",
        "\\hat{y}_k",
        "\\hat{y}_{pwe}",
        "w_k"
      ],
      "google/gemini-2.5-flash": [
        "$\\hat{y}_i$",
        "$\\hat{y}_{pwe}$",
        "$n$",
        "$p_i$",
        "$w_i$",
        "$w_i'$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/0471654788",
        "10.1016/0377-2217(83)90053-6",
        "authors",
        "combiningpatternclassifiers:methodsandalgorithms",
        "doi",
        "https://books.google.com/books?id=zqyvaaaayaaj",
        "https://www.sciencedirect.com/science/article/pii/0377221783900536",
        "luigigenuario",
        "optimalcombinationofforecasts",
        "t.armstrongj.s.wharton",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/3-540-45014-9_1",
        "10.1007/978-3-319-97817-1_10",
        "10.1214/ss/1009212519"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Prediction 11.05, closer to Model A's prediction due to its lower variance.",
      "google/gemini-2.5-flash": "The Performance-Weighted Ensemble prediction for the new match is approximately $0.6000$."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


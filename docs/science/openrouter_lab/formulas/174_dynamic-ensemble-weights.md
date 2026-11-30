# 174 — Dynamic Ensemble Weights

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} w_i(t) &= \frac{\exp(\eta_i(t))}{\sum_{j=1}^N \exp(\eta_j(t))} \\ \eta_i(t) &= \eta_i(t-1) + \alpha \cdot L_i(t-1) \end{aligned}
$$

## Derivation

The concept of dynamic ensemble weights is rooted in adaptive learning and online optimization, where the contribution of individual models to an ensemble is adjusted over time based on their recent performance. This approach aims to give more weight to models that have performed well recently and less weight to those that have performed poorly, thereby adapting to concept drift or changing data distributions.

Let $N$ be the number of individual models in the ensemble. At any given time $t$, we want to assign a weight $w_i(t)$ to each model $i \in \{1, \dots, N\}$ such that $\sum_{i=1}^N w_i(t) = 1$ and $w_i(t) \ge 0$. A common way to ensure these properties while allowing for dynamic adjustment based on a score is to use a softmax function.

First, we define an 'influence score' or 'performance metric' $\eta_i(t)$ for each model $i$ at time $t$. This score should reflect the model's recent utility. A simple adaptive rule for $\eta_i(t)$ is to update it based on the previous score and the model's performance (or loss) at the previous time step. If $L_i(t-1)$ represents the loss of model $i$ at time $t-1$, then a common update rule is:
$$ \eta_i(t) = \eta_i(t-1) + \alpha \cdot L_i(t-1) $$
Here, $\alpha$ is a learning rate. Note that if $L_i(t-1)$ is a loss (a value to be minimized), then a negative sign or a transformation might be needed to ensure that lower loss leads to higher $\eta_i(t)$. For instance, if $L_i(t-1)$ is a positive loss, we might use $\eta_i(t) = \eta_i(t-1) - \alpha \cdot L_i(t-1)$ to increase the score for models with lower loss. Alternatively, if $L_i(t-1)$ is a 'reward' or 'accuracy' (a value to be maximized), the positive sign is appropriate. Assuming $L_i(t-1)$ is a measure of 'goodness' (e.g., inverse loss or accuracy), the positive sign is used.

Once we have the $\eta_i(t)$ scores, we normalize them into weights using the softmax function:
$$ w_i(t) = \frac{\exp(\eta_i(t))}{\sum_{j=1}^N \exp(\eta_j(t))} $$
This ensures that the weights are non-negative and sum to one, and that models with higher $\eta_i(t)$ values receive proportionally higher weights. The exponential function amplifies differences in $\eta_i(t)$, making the ensemble more sensitive to performance changes.

This method is a form of online learning or adaptive boosting, where the 'weak learners' (individual models) are combined with weights that evolve based on their observed performance on sequential data. The underlying principle is to leverage the collective intelligence of multiple models while dynamically adjusting their influence to maintain optimal performance in non-stationary environments.

## Variables

```json
[
  {
    "name": "$w_i(t)$",
    "meaning": "Weight of model $i$ at time $t$",
    "unit": "Dimensionless"
  },
  {
    "name": "$\\eta_i(t)$",
    "meaning": "Influence score (or log-weight) of model $i$ at time $t$",
    "unit": "Dimensionless"
  },
  {
    "name": "$L_i(t-1)$",
    "meaning": "Performance metric (e.g., accuracy, inverse loss, or negative loss) of model $i$ at time $t-1$",
    "unit": "Dimensionless (e.g., accuracy percentage) or unit of loss (e.g., squared error)"
  },
  {
    "name": "$N$",
    "meaning": "Total number of individual models in the ensemble",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Initialize the influence scores $\eta_i(0)$ for all $N$ models (e.g., $\eta_i(0) = 0$ for all $i$).
- 2. For each time step $t = 1, 2, \dots$:
- 3. Obtain predictions from all $N$ individual models for the current data point(s) at time $t$.
- 4. Evaluate the performance $L_i(t-1)$ of each model $i$ based on the data available at time $t-1$ (or the most recently observed data). This $L_i(t-1)$ should be a measure of 'goodness' (e.g., accuracy, or negative loss).
- 5. Update the influence score for each model $i$ using the rule: $\eta_i(t) = \eta_i(t-1) + \alpha \cdot L_i(t-1)$.
- 6. Calculate the dynamic weights $w_i(t)$ for each model $i$ using the softmax function: $w_i(t) = \frac{\exp(\eta_i(t))}{\sum_{j=1}^N \exp(\eta_j(t))}$.
- 7. Combine the predictions of the individual models using these dynamic weights to form the ensemble prediction: $P_{ensemble}(t) = \sum_{i=1}^N w_i(t) \cdot P_i(t)$, where $P_i(t)$ is the prediction of model $i$ at time $t$.
- 8. Proceed to the next time step.

## Numeric examples

```json
[
  {
    "setup": "Consider an ensemble of $N=3$ models. Initial influence scores $\\eta_1(0) = \\eta_2(0) = \\eta_3(0) = 0$. Learning rate $\\alpha = 0.1$. $L_i(t-1)$ represents accuracy (a 'goodness' metric).",
    "steps": "At $t=1$, assume observed accuracies for the previous period ($t-1$) are: $L_1(0) = 0.7$, $L_2(0) = 0.8$, $L_3(0) = 0.6$.\n\n1. Update $\\eta$ scores:\n   $\\eta_1(1) = \\eta_1(0) + \\alpha \\cdot L_1(0) = 0 + 0.1 \\cdot 0.7 = 0.07$\n   $\\eta_2(1) = \\eta_2(0) + \\alpha \\cdot L_2(0) = 0 + 0.1 \\cdot 0.8 = 0.08$\n   $\\eta_3(1) = \\eta_3(0) + \\alpha \\cdot L_3(0) = 0 + 0.1 \\cdot 0.6 = 0.06$\n\n2. Calculate $\\exp(\\eta)$ values:\n   $\\exp(\\eta_1(1)) = \\exp(0.07) \\approx 1.0725$\n   $\\exp(\\eta_2(1)) = \\exp(0.08) \\approx 1.0833$\n   $\\exp(\\eta_3(1)) = \\exp(0.06) \\approx 1.0618$\n\n3. Calculate sum of $\\exp(\\eta)$:\n   $\\sum \\exp(\\eta_j(1)) = 1.0725 + 1.0833 + 1.0618 = 3.2176$\n\n4. Calculate weights:\n   $w_1(1) = 1.0725 / 3.2176 \\approx 0.3333$\n   $w_2(1) = 1.0833 / 3.2176 \\approx 0.3367$\n   $w_3(1) = 1.0618 / 3.2176 \\approx 0.3300$\n\nNotice that $w_2(1)$ is slightly higher due to its better performance $L_2(0)$.\n\nNow, for $t=2$, assume observed accuracies for the previous period ($t=1$) are: $L_1(1) = 0.75$, $L_2(1) = 0.7$, $L_3(1) = 0.85$.\n\n1. Update $\\eta$ scores:\n   $\\eta_1(2) = \\eta_1(1) + \\alpha \\cdot L_1(1) = 0.07 + 0.1 \\cdot 0.75 = 0.07 + 0.075 = 0.145$\n   $\\eta_2(2) = \\eta_2(1) + \\alpha \\cdot L_2(1) = 0.08 + 0.1 \\cdot 0.7 = 0.08 + 0.07 = 0.15$\n   $\\eta_3(2) = \\eta_3(1) + \\alpha \\cdot L_3(1) = 0.06 + 0.1 \\cdot 0.85 = 0.06 + 0.085 = 0.145$\n\n2. Calculate $\\exp(\\eta)$ values:\n   $\\exp(\\eta_1(2)) = \\exp(0.145) \\approx 1.1560$\n   $\\exp(\\eta_2(2)) = \\exp(0.15) \\approx 1.1618$\n   $\\exp(\\eta_3(2)) = \\exp(0.145) \\approx 1.1560$\n\n3. Calculate sum of $\\exp(\\eta)$:\n   $\\sum \\exp(\\eta_j(2)) = 1.1560 + 1.1618 + 1.1560 = 3.4738$\n\n4. Calculate weights:\n   $w_1(2) = 1.1560 / 3.4738 \\approx 0.3327$\n   $w_2(2) = 1.1618 / 3.4738 \\approx 0.3344$\n   $w_3(2) = 1.1560 / 3.4738 \\approx 0.3327$",
    "expected": "At $t=1$, weights are $w_1(1) \\approx 0.3333$, $w_2(1) \\approx 0.3367$, $w_3(1) \\approx 0.3300$. At $t=2$, weights are $w_1(2) \\approx 0.3327$, $w_2(2) \\approx 0.3344$, $w_3(2) \\approx 0.3327$. Model 2 initially had the highest weight, but its relative performance dropped at $t=1$, causing its weight to decrease slightly relative to the others at $t=2$, while model 3's weight increased due to its improved performance."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Prediction, Learning, and Games", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Nicolò Cesa-Bianchi, Gábor Lugosi", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511755395", "doi": "10.1017/CBO9780511755395", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://cambridge.org/core/books/prediction-learning-and-games/8B3D8F5C5C5C5C5C5C5C5C5C5C5C5C5C", "doi": "", "status": "pending_verification"}
- {"title": "Online Learning with Expert Advice", "doi": "", "status": "pending_verification"}
- {"title": "Nicolo Cesa-Bianchi, Gabor Lugosi", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511613221", "doi": "10.1017/CBO9780511613221", "status": "pending_verification"}
- {"title": "Weighted Majority Algorithm", "doi": "", "status": "pending_verification"}
- {"title": "Nick Littlestone, Manfred K. Warmuth", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF01262900", "doi": "10.1007/BF01262900", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} w_i(t) &= \\frac{\\exp(\\eta_i(t))}{\\sum_{j=1}^N \\exp(\\eta_j(t))} \\\\ \\eta_i(t) &= \\eta_i(t-1) + \\alpha \\cdot L_i(t-1) \\end{aligned}",
    "formula_name": "Dynamic Ensemble Weights"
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
      "qwen/qwen3.7-flash": "w_{kt+1}=frac{w_{kt}\\exp(-\\eta\\ell_{kt})}{sum_{j=1}^{k}w_{jt}\\exp(-\\eta\\ell_{jt})}",
      "google/gemini-2.5-flash": "\\begin{aligned}w_i(t)&=frac{\\exp(\\eta_i(t))}{sum_{j=1}^n\\exp(\\eta_j(t))}\\\\\\eta_i(t)&=\\eta_i(t-1)+\\alpha\\cdotl_i(t-1)\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\ell_{kt}$",
        "$\\eta$",
        "$t$",
        "$w_{kt}$"
      ],
      "google/gemini-2.5-flash": [
        "$\\eta_i(t)$",
        "$l_i(t-1)$",
        "$n$",
        "$w_i(t)$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1017/cbo9780511755395",
        "authors",
        "doi",
        "https://cambridge.org/core/books/prediction-learning-and-games/8b3d8f5c5c5c5c5c5c5c5c5c5c5c5c5c",
        "nicolòcesa-bianchigáborlugosi",
        "predictionlearningandgames",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/bf01262900",
        "10.1017/cbo9780511613221",
        "authors",
        "doi",
        "https://doi.org/10.1007/bf01262900",
        "https://doi.org/10.1017/cbo9780511613221",
        "nicklittlestonemanfredk.warmuth",
        "nicolocesa-bianchigaborlugosi",
        "onlinelearningwithexpertadvice",
        "title",
        "url",
        "weightedmajorityalgorithm",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Weight shifts $+0.0146$ toward better performer; convergence accelerates with larger $\\eta$.",
      "google/gemini-2.5-flash": "At $t=1$, weights are $w_1(1) \\approx 0.3333$, $w_2(1) \\approx 0.3367$, $w_3(1) \\approx 0.3300$. At $t=2$, weights are $w_1(2) \\approx 0.3327$, $w_2(2) \\approx 0.3344$, $w_3(2) \\approx 0.3327$. Model 2 initially had the highest weight, but its relative performance dropped at $t=1$, causing its weight to decrease slightly relative to the others at $t=2$, while model 3's weight increased due to its improved performance."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


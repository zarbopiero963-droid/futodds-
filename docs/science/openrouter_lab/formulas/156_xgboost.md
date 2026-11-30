# 156 — XGBoost

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned}
\mathcal{L}^{(t)}(\theta) &= \sum_{i=1}^N \left[ L(y_i, \hat{y}_i^{(t-1)}) + g_i f_t(x_i) + \frac{1}{2} h_i f_t^2(x_i) \right] + \Omega(f_t) \\
\Omega(f_t) &= \gamma T + \frac{1}{2} \lambda \sum_{j=1}^T w_j^2
\end{aligned}
$$

## Derivation

XGBoost (eXtreme Gradient Boosting) is an optimized distributed gradient boosting library designed for efficiency, flexibility, and portability. It extends the traditional Gradient Boosting framework by introducing several key enhancements, most notably a more regularized model formalization and a second-order Taylor expansion of the loss function.

Recall that Gradient Boosting aims to minimize a loss function $L(y, F(x))$ by iteratively adding base learners. At iteration $t$, we want to find a new base learner $f_t(x)$ that minimizes:
$\mathcal{L}^{(t)} = \sum_{i=1}^N L(y_i, \hat{y}_i^{(t-1)} + f_t(x_i)) + \Omega(f_t)$
where $\hat{y}_i^{(t-1)}$ is the prediction from the ensemble up to iteration $t-1$, and $\Omega(f_t)$ is a regularization term for the new base learner $f_t$.

XGBoost uses a second-order Taylor expansion of the loss function around the current prediction $\hat{y}_i^{(t-1)}$ to approximate the objective function. For a single data point $i$, let $L(y_i, \hat{y}_i^{(t-1)} + f_t(x_i))$ be the loss. Using Taylor expansion:
$L(y_i, \hat{y}_i^{(t-1)} + f_t(x_i)) \approx L(y_i, \hat{y}_i^{(t-1)}) + L'(y_i, \hat{y}_i^{(t-1)}) f_t(x_i) + \frac{1}{2} L''(y_i, \hat{y}_i^{(t-1)}) f_t^2(x_i)$

Let $g_i = L'(y_i, \hat{y}_i^{(t-1)})$ be the first-order gradient (negative pseudo-residual) and $h_i = L''(y_i, \hat{y}_i^{(t-1)})$ be the second-order gradient (Hessian). Substituting these into the objective function, and dropping the constant term $L(y_i, \hat{y}_i^{(t-1)})$ (as it doesn't affect the optimization of $f_t$):
$\mathcal{L}^{(t)}(\theta) = \sum_{i=1}^N \left[ g_i f_t(x_i) + \frac{1}{2} h_i f_t^2(x_i) \right] + \Omega(f_t)$

This is the core objective function that XGBoost minimizes at each step. The regularization term $\Omega(f_t)$ is applied to the complexity of the new tree $f_t$. For a decision tree, it is defined as:
$\Omega(f_t) = \gamma T + \frac{1}{2} \lambda \sum_{j=1}^T w_j^2$
where $T$ is the number of leaves in the tree, $w_j$ is the output score of leaf $j$, $\gamma$ is the regularization parameter on the number of leaves, and $\lambda$ is the regularization parameter on the L2 norm of the leaf weights.

To find the optimal $f_t$, XGBoost converts this objective into a form that can be optimized for each tree structure. For a fixed tree structure, let $I_j$ be the set of data points assigned to leaf $j$. Then $f_t(x_i) = w_j$ for $x_i \in I_j$. The objective becomes:
$\mathcal{L}^{(t)}(\theta) = \sum_{j=1}^T \left[ \left( \sum_{i \in I_j} g_i \right) w_j + \frac{1}{2} \left( \sum_{i \in I_j} h_i + \lambda \right) w_j^2 \right] + \gamma T$

For a fixed tree structure, each leaf $j$ can be optimized independently. By setting the derivative with respect to $w_j$ to zero, we find the optimal weight for each leaf:
$w_j^* = - \frac{\sum_{i \in I_j} g_i}{\sum_{i \in I_j} h_i + \lambda}$

Substituting $w_j^*$ back into the objective gives the optimal objective value for a given tree structure:
$\mathcal{L}^{(t)}(\theta) = - \frac{1}{2} \sum_{j=1}^T \frac{(\sum_{i \in I_j} g_i)^2}{\sum_{i \in I_j} h_i + \lambda} + \gamma T$

This formula is used to evaluate the quality of a tree structure. XGBoost then uses a greedy algorithm to grow trees, splitting nodes based on the gain achieved by the split. The gain for a split is calculated as:
$\text{Gain} = \frac{1}{2} \left[ \frac{(\sum_{i \in I_L} g_i)^2}{\sum_{i \in I_L} h_i + \lambda} + \frac{(\sum_{i \in I_R} g_i)^2}{\sum_{i \in I_R} h_i + \lambda} - \frac{(\sum_{i \in I_L \cup I_R} g_i)^2}{\sum_{i \in I_L \cup I_R} h_i + \lambda} \right] - \gamma$
where $I_L$ and $I_R$ are the instance sets of the left and right child nodes after the split. A split is made only if the gain is positive. This is a significant improvement over standard gradient boosting, as it directly optimizes a regularized objective function.

## Variables

```json
[
  {
    "name": "$\\mathcal{L}^{(t)}(\\theta)$",
    "meaning": "The objective function to minimize at iteration $t$",
    "unit": "Dimensionless (depends on loss function)"
  },
  {
    "name": "$L(y_i, \\hat{y}_i^{(t-1)})$",
    "meaning": "The loss function for true target $y_i$ and previous prediction $\\hat{y}_i^{(t-1)}$",
    "unit": "Dimensionless (depends on loss function)"
  },
  {
    "name": "$g_i$",
    "meaning": "The first-order gradient of the loss function with respect to $\\hat{y}_i^{(t-1)}$ (pseudo-residual)",
    "unit": "Dimensionless (depends on loss function)"
  },
  {
    "name": "$h_i$",
    "meaning": "The second-order gradient (Hessian) of the loss function with respect to $\\hat{y}_i^{(t-1)}$",
    "unit": "Dimensionless (depends on loss function)"
  },
  {
    "name": "$f_t(x_i)$",
    "meaning": "The prediction of the new base learner (tree) for input $x_i$ at iteration $t$",
    "unit": "Dimensionless (matches target variable $y$)"
  },
  {
    "name": "$\\Omega(f_t)$",
    "meaning": "The regularization term for the new base learner $f_t$",
    "unit": "Dimensionless"
  },
  {
    "name": "$y_i$",
    "meaning": "The true target value for data point $i$",
    "unit": "Dimensionless (e.g., probability, score)"
  },
  {
    "name": "$x_i$",
    "meaning": "The feature vector for data point $i$",
    "unit": "Dimensionless"
  },
  {
    "name": "$N$",
    "meaning": "The total number of data points in the training set",
    "unit": "Dimensionless"
  },
  {
    "name": "$T$",
    "meaning": "The number of leaves in the current decision tree $f_t$",
    "unit": "Dimensionless"
  },
  {
    "name": "$w_j$",
    "meaning": "The output score (weight) of leaf $j$",
    "unit": "Dimensionless (matches target variable $y$)"
  }
]
```

## Theoretical algorithm

- 1. Initialize the ensemble model $\hat{y}^{(0)}$ with a constant value (e.g., 0 for many objectives, or the mean/median for squared error).
- 2. For $t = 1$ to $M$ (number of boosting stages):
-    a. For each data point $i=1, \dots, N$, compute the first-order gradient $g_i$ and second-order gradient $h_i$ of the loss function with respect to the current prediction $\hat{y}_i^{(t-1)}$:
      $g_i = \frac{\partial L(y_i, \hat{y}_i^{(t-1)})}{\partial \hat{y}_i^{(t-1)}}$
      $h_i = \frac{\partial^2 L(y_i, \hat{y}_i^{(t-1)})}{\partial (\hat{y}_i^{(t-1)})^2}$
-    b. Construct a new decision tree $f_t(x)$ by iteratively splitting nodes to minimize the regularized objective function. For each potential split:
-       i. Calculate the gain for the split using the formula:
         $\text{Gain} = \frac{1}{2} \left[ \frac{(\sum_{i \in I_L} g_i)^2}{\sum_{i \in I_L} h_i + \lambda} + \frac{(\sum_{i \in I_R} g_i)^2}{\sum_{i \in I_R} h_i + \lambda} - \frac{(\sum_{i \in I_L \cup I_R} g_i)^2}{\sum_{i \in I_L \cup I_R} h_i + \lambda} \right] - \gamma$
-       ii. Choose the split that yields the maximum positive gain. If no split yields positive gain, stop growing the branch.
-    c. Once the tree structure $f_t(x)$ is determined, calculate the optimal weight $w_j^*$ for each leaf $j$:
      $w_j^* = - \frac{\sum_{i \in I_j} g_i}{\sum_{i \in I_j} h_i + \lambda}$
-    d. Update the ensemble model prediction:
      $\hat{y}_i^{(t)} = \hat{y}_i^{(t-1)} + \text{eta} \cdot f_t(x_i)$ (where $f_t(x_i)$ outputs $w_j^*$ for $x_i \in I_j$)
- 3. The final model is $\hat{y}^{(M)}$. For classification, this output is often passed through a sigmoid or softmax function.

## Numeric examples

```json
[
  {
    "setup": "Consider a binary classification problem with LogLoss: $L(y, \\hat{y}) = y \\log(1 + e^{-\\hat{y}}) + (1-y) \\log(1 + e^{\\hat{y}})$. (Note: XGBoost uses a raw score $\\hat{y}$ which is then transformed by sigmoid for probability). Let's use one data point $(x_1, y_1=1)$ and current prediction $\\hat{y}_1^{(0)} = 0$ (raw score). We want to calculate $g_1$ and $h_1$. Assume $\\lambda=1, \\gamma=0$.",
    "steps": "1. **Initial prediction (raw score):** $\\hat{y}_1^{(0)} = 0$.\n2. **Loss function (for raw score $\\hat{y}$):** $L(y, \\hat{y}) = y \\log(1 + e^{-\\hat{y}}) + (1-y) \\log(1 + e^{\\hat{y}})$.\n   The probability $p = \\frac{1}{1+e^{-\\hat{y}}}$.\n   The gradients are:\n   $g_i = \\frac{\\partial L(y_i, \\hat{y}_i)}{\\partial \\hat{y}_i} = p_i - y_i$\n   $h_i = \\frac{\\partial^2 L(y_i, \\hat{y}_i)}{\\partial \\hat{y}_i^2} = p_i(1-p_i)$\n3. **Calculate $g_1$ and $h_1$ for $(x_1, y_1=1)$ with $\\hat{y}_1^{(0)}=0$:**\n   a. First, calculate the probability $p_1$ from $\\hat{y}_1^{(0)}$:\n      $p_1 = \\frac{1}{1+e^{-0}} = \\frac{1}{1+1} = 0.5$.\n   b. Calculate $g_1$:\n      $g_1 = p_1 - y_1 = 0.5 - 1 = -0.5$.\n   c. Calculate $h_1$:\n      $h_1 = p_1(1-p_1) = 0.5(1-0.5) = 0.25$.\n4. **Optimal leaf weight for a single leaf tree (if this were the only data point in a leaf):**\n   $w_1^* = - \\frac{g_1}{h_1 + \\lambda} = - \\frac{-0.5}{0.25 + 1} = - \\frac{-0.5}{1.25} = 0.4$.\n5. **Update prediction (assuming eta=0.1):**\n   $\\hat{y}_1^{(1)} = \\hat{y}_1^{(0)} + \\text{eta} \\cdot w_1^* = 0 + 0.1 \\cdot 0.4 = 0.04$.\n   The new raw prediction is $0.04$. The corresponding probability is $p = \\frac{1}{1+e^{-0.04}} \\approx 0.5099$. The model has slightly increased its prediction towards 1.",
    "expected": "For the data point $(x_1, y_1=1)$ and initial raw prediction $\\hat{y}_1^{(0)}=0$, the first-order gradient $g_1 = -0.5$ and second-order gradient $h_1 = 0.25$. If this were the only point in a leaf, the optimal leaf weight would be $w_1^* = 0.4$. With a learning rate of 0.1, the updated raw prediction becomes $0.04$."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "XGBoost: A Scalable Tree Boosting System", "authors": "Tianqi Chen, Carlos Guestrin", "year": 2016, "doi": "10.1145/2939671.2939785", "url": "https://dl.acm.org/doi/10.1145/2939671.2939785", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Greedy Function Approximation: A Gradient Boosting Machine", "authors": "Jerome H. Friedman", "year": 2001, "doi": "10.1214/aos/1013203451", "url": "https://projecteuclid.org/journals/annals-of-statistics/volume-29/issue-5/Greedy-function-approximation-A-gradient-boosting-machine/10.1214/aos/1013203451.full", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned}\n\\mathcal{L}^{(t)}(\\theta) &= \\sum_{i=1}^N \\left[ L(y_i, \\hat{y}_i^{(t-1)}) + g_i f_t(x_i) + \\frac{1}{2} h_i f_t^2(x_i) \\right] + \\Omega(f_t) \\\\\n\\Omega(f_t) &= \\gamma T + \\frac{1}{2} \\lambda \\sum_{j=1}^T w_j^2\n\\end{aligned}",
    "formula_name": "XGBoost"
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
      "qwen/qwen3.7-flash": "\\mathcal{l}^{(t)}=sum_{i=1}^nl(y_i\\hat{y}_i^{(t-1)}+f_t(x_i))+\\omega(f_t)\\quad\\omega(f)=\\gammat+frac{1}{2}lambda\\|w\\|^2",
      "google/gemini-2.5-flash": "\\begin{aligned}\\mathcal{l}^{(t)}(\\theta)&=sum_{i=1}^n[l(y_i\\hat{y}_i^{(t-1)})+g_if_t(x_i)+frac{1}{2}h_if_t^2(x_i)]+\\omega(f_t)\\\\\\omega(f_t)&=\\gammat+frac{1}{2}lambdasum_{j=1}^tw_j^2\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\gamma",
        "g_i",
        "h_i",
        "lambda",
        "t",
        "w_j"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathcal{l}^{(t)}(\\theta)$",
        "$\\omega(f_t)$",
        "$f_t(x_i)$",
        "$g_i$",
        "$h_i$",
        "$l(y_i\\hat{y}_i^{(t-1)})$",
        "$n$",
        "$t$",
        "$w_j$",
        "$x_i$",
        "$y_i$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "google/gemini-2.5-flash": [
        "10.1145/2939671.2939785",
        "10.1214/aos/1013203451"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


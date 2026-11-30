# 157 — LightGBM

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} L(y, F_M(x)) &= \sum_{i=1}^N l(y_i, F_M(x_i)) + \sum_{m=1}^M \Omega(f_m) \\ F_M(x) &= F_{M-1}(x) + \nu f_M(x) \\ f_M(x) &= \arg\min_{f} \sum_{i=1}^N \left[ l(y_i, F_{M-1}(x_i) + f(x_i)) + \Omega(f) \right] \end{aligned}
$$

## Derivation

LightGBM is an implementation of Gradient Boosting Decision Trees (GBDT), which iteratively builds an ensemble of weak learners (typically decision trees) to minimize a differentiable loss function. The core idea of GBDT is to fit each new weak learner to the negative gradient of the loss function with respect to the current ensemble's prediction. This is a functional gradient descent approach.

Let $F_0(x)$ be the initial model, often a constant value (e.g., the mean of the target variable for regression, or log-odds for classification). At each iteration $m$ from $1$ to $M$, we want to find a new weak learner $f_m(x)$ that improves the overall model $F_m(x) = F_{m-1}(x) + \nu f_m(x)$, where $\nu$ is a learning rate.

The objective is to minimize the loss function $L(y, F_M(x))$ over the training data, which includes a regularization term $\Omega(f_m)$ for each tree:
$$ L(y, F_M(x)) = \sum_{i=1}^N l(y_i, F_M(x_i)) + \sum_{m=1}^M \Omega(f_m) $$
At iteration $m$, we want to find $f_m(x)$ that minimizes:
$$ \sum_{i=1}^N l(y_i, F_{m-1}(x_i) + f_m(x_i)) + \Omega(f_m) $$
Using a second-order Taylor expansion of the loss function $l(y_i, F_{m-1}(x_i) + f_m(x_i))$ around $F_{m-1}(x_i)$:
$$ l(y_i, F_{m-1}(x_i) + f_m(x_i)) \approx l(y_i, F_{m-1}(x_i)) + g_i f_m(x_i) + \frac{1}{2} h_i f_m(x_i)^2 $$
where $g_i = \left[ \frac{\partial l(y_i, F(x_i))}{\partial F(x_i)} \right]_{F(x_i)=F_{m-1}(x_i)}$ is the first derivative (gradient) and $h_i = \left[ \frac{\partial^2 l(y_i, F(x_i))}{\partial F(x_i)^2} \right]_{F(x_i)=F_{m-1}(x_i)}$ is the second derivative (Hessian).

Ignoring the constant term $l(y_i, F_{m-1}(x_i))$, the objective for $f_m(x)$ becomes:
$$ \sum_{i=1}^N \left[ g_i f_m(x_i) + \frac{1}{2} h_i f_m(x_i)^2 \right] + \Omega(f_m) $$
LightGBM, like XGBoost, uses this second-order approximation. The regularization term $\Omega(f)$ for a decision tree $f$ is typically defined as:
$$ \Omega(f) = \gamma T + \frac{1}{2} \lambda \sum_{j=1}^T w_j^2 $$
where $T$ is the number of leaves in the tree, $w_j$ is the output score of the $j$-th leaf, $\gamma$ is the regularization parameter for the number of leaves, and $\lambda$ is the L2 regularization parameter for leaf scores.

For a fixed tree structure, the optimal output score $w_j^*$ for each leaf $j$ (containing instances $I_j$) is found by setting the derivative of the objective with respect to $w_j$ to zero:
$$ \sum_{i \in I_j} (g_i + h_i w_j) + \lambda w_j = 0 \implies w_j^* = - \frac{\sum_{i \in I_j} g_i}{\sum_{i \in I_j} h_i + \lambda} $$
Substituting $w_j^*$ back into the objective gives the optimal gain for a split. LightGBM introduces two key optimizations for efficiency:

1.  **Gradient-based One-Side Sampling (GOSS):** Instead of using all data instances to calculate gradients, GOSS keeps all instances with large gradients and randomly samples from instances with small gradients. This focuses on under-trained instances without significantly losing accuracy, as instances with small gradients are already well-trained.
2.  **Exclusive Feature Bundling (EFB):** EFB bundles mutually exclusive features (features that rarely take non-zero values simultaneously) into a single feature. This reduces the number of features and speeds up histogram-based split finding.

LightGBM also uses a leaf-wise (best-first) tree growth strategy instead of level-wise. While level-wise ensures balanced trees, leaf-wise can reduce loss more efficiently by focusing on splitting leaves that yield the largest reduction in loss, potentially leading to deeper, asymmetric trees.

## Variables

```json
[
  {
    "name": "$y_i$",
    "meaning": "True target value for instance $i$",
    "unit": "dimensionless"
  },
  {
    "name": "$F_M(x_i)$",
    "meaning": "Predicted value for instance $i$ after $M$ boosting iterations",
    "unit": "dimensionless"
  },
  {
    "name": "$l(y_i, F(x_i))$",
    "meaning": "Differentiable loss function for instance $i$",
    "unit": "dimensionless"
  },
  {
    "name": "$f_m(x)$",
    "meaning": "The $m$-th weak learner (decision tree)",
    "unit": "dimensionless"
  },
  {
    "name": "$x_i$",
    "meaning": "Feature vector for instance $i$",
    "unit": "dimensionless"
  },
  {
    "name": "$N$",
    "meaning": "Total number of training instances",
    "unit": "dimensionless"
  },
  {
    "name": "$M$",
    "meaning": "Total number of boosting iterations (trees)",
    "unit": "dimensionless"
  },
  {
    "name": "$g_i$",
    "meaning": "First-order gradient of the loss function for instance $i$",
    "unit": "dimensionless"
  },
  {
    "name": "$h_i$",
    "meaning": "Second-order gradient (Hessian) of the loss function for instance $i$",
    "unit": "dimensionless"
  },
  {
    "name": "$T$",
    "meaning": "Number of leaves in a decision tree",
    "unit": "dimensionless"
  },
  {
    "name": "$w_j$",
    "meaning": "Output score of leaf $j$",
    "unit": "dimensionless"
  },
  {
    "name": "$I_j$",
    "meaning": "Set of instances falling into leaf $j$",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Initialize the ensemble model $F_0(x)$ with a constant value (e.g., mean of target for regression, log-odds for classification).
- 2. For $m = 1$ to $M$ (number of boosting iterations):
-    a. Calculate the first-order gradients $g_i = \left[ \frac{\partial l(y_i, F(x_i))}{\partial F(x_i)} \right]_{F(x_i)=F_{m-1}(x_i)}$ and second-order gradients $h_i = \left[ \frac{\partial^2 l(y_i, F(x_i))}{\partial F(x_i)^2} \right]_{F(x_i)=F_{m-1}(x_i)}$ for each instance $i$.
-    b. Apply Gradient-based One-Side Sampling (GOSS): Select all instances with large absolute gradients and randomly sample a fraction of instances with small absolute gradients.
-    c. Apply Exclusive Feature Bundling (EFB): Group mutually exclusive features into bundles to reduce feature dimensionality.
-    d. Build a new decision tree $f_m(x)$ using the sampled data and bundled features. This tree is grown leaf-wise (best-first) by iteratively splitting leaves that yield the maximum gain, calculated using the $g_i$ and $h_i$ values, until stopping criteria (e.g., max_leaves, min_gain_to_split) are met.
-    e. For each leaf $j$ of the new tree, calculate the optimal output score $w_j^* = - \frac{\sum_{i \in I_j} g_i}{\sum_{i \in I_j} h_i + \lambda}$.
-    f. Update the ensemble model: $F_m(x) = F_{m-1}(x) + \nu f_m(x)$, where $f_m(x)$ assigns $w_j^*$ to instances falling into leaf $j$.
- 3. The final model is $F_M(x)$. For prediction, sum the outputs of all trees, scaled by the learning rate.

## Numeric examples

```json
[
  {
    "setup": "Consider a simple regression problem with a single feature $x$ and target $y$. We want to predict $y$ using a LightGBM model with a squared error loss $l(y, F(x)) = \\frac{1}{2}(y - F(x))^2$. Assume we have one instance $(x_1=1, y_1=10)$ and the current model prediction is $F_{m-1}(x_1) = 8$. We want to calculate the optimal leaf output for a new tree $f_m(x)$ that would contain this instance in a leaf $j$. Assume $\\lambda = 0.1$.",
    "steps": "1. Calculate the first-order gradient $g_1 = \\frac{\\partial}{\\partial F(x_1)} \\frac{1}{2}(y_1 - F(x_1))^2 = -(y_1 - F(x_1))$.\n   $g_1 = -(10 - 8) = -2$.\n2. Calculate the second-order gradient $h_1 = \\frac{\\partial^2}{\\partial F(x_1)^2} \\frac{1}{2}(y_1 - F(x_1))^2 = 1$.\n   $h_1 = 1$.\n3. Calculate the optimal leaf output $w_j^*$ for this instance (assuming it's the only one in leaf $j$):\n   $w_j^* = - \\frac{g_1}{h_1 + \\lambda} = - \\frac{-2}{1 + 0.1} = \\frac{2}{1.1}$.",
    "expected": "$w_j^* \\approx 1.818$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "LightGBM: A Highly Efficient Gradient Boosting Decision Tree", "authors": "Ke, Guolin; Meng, Quoc; Finley, Thomas; et al.", "year": 2017, "doi": "10.5555/3295222.3295342", "url": "https://proceedings.neurips.cc/paper/2017/hash/6449f44a105f37cdae8d4733ba675339-Abstract.html", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "LightGBM: A Highly Efficient Gradient Boosting Decision Tree", "authors": "Guolin Ke, Qi Meng, Thomas Finley, Taifeng Wang, Wei Chen, Weidong Ma, Qiwei Ye, Tie-Yan Liu", "year": 2017, "doi": "10.5591/978-1-57735-760-4-abs", "url": "https://proceedings.neurips.cc/paper/2017/file/6449f44a102fde849925700205262186-Paper.pdf", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Greedy Function Approximation: A Gradient Boosting Machine", "authors": "Jerome H. Friedman", "year": 2001, "doi": "10.1214/aos/1013203451", "url": "https://projecteuclid.org/journals/annals-of-statistics/volume-29/issue-5/Greedy-function-approximation-A-gradient-boosting-machine/10.1214/aos/1013203451.full", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "XGBoost: A Scalable Tree Boosting System", "authors": "Tianqi Chen, Carlos Guestrin", "year": 2016, "doi": "10.1145/2939672.2939785", "url": "https://dl.acm.org/doi/10.1145/2939672.2939785", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} L(y, F_M(x)) &= \\sum_{i=1}^N l(y_i, F_M(x_i)) + \\sum_{m=1}^M \\Omega(f_m) \\\\ F_M(x) &= F_{M-1}(x) + \\nu f_M(x) \\\\ f_M(x) &= \\arg\\min_{f} \\sum_{i=1}^N \\left[ l(y_i, F_{M-1}(x_i) + f(x_i)) + \\Omega(f) \\right] \\end{aligned}",
    "formula_name": "LightGBM"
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
      "qwen/qwen3.7-flash": "\\hat{y}_i=sum_{k=1}^{k}f_k(x_i)\\quadf_k\\in\\mathcal{f}\\quad\\mathcal{f}=\\{f(x)=w_{q(x)}\\}",
      "google/gemini-2.5-flash": "\\begin{aligned}l(yf_m(x))&=sum_{i=1}^nl(y_if_m(x_i))+sum_{m=1}^m\\omega(f_m)\\\\f_m(x)&=f_{m-1}(x)+\\nuf_m(x)\\\\f_m(x)&=\\arg\\min_{f}sum_{i=1}^n[l(y_if_{m-1}(x_i)+f(x_i))+\\omega(f)]\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\hat{y}_i$",
        "$f_k(x_i)$",
        "$g_i$",
        "$h_i$",
        "$k$",
        "$w_{q(x)}$"
      ],
      "google/gemini-2.5-flash": [
        "$f_m(x)$",
        "$f_m(x_i)$",
        "$g_i$",
        "$h_i$",
        "$i_j$",
        "$l(y_if(x_i))$",
        "$m$",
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
      "qwen/qwen3.7-flash": [
        "10.5555/3295222.3295342"
      ],
      "google/gemini-2.5-flash": [
        "10.1145/2939672.2939785",
        "10.1214/aos/1013203451",
        "10.5591/978-1-57735-760-4-abs"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Initial leaf weight update is -0.5. Predictions adjusted by eta * (-0.5).",
      "google/gemini-2.5-flash": "$w_j^* \\approx 1.818$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 155 — Gradient Boosting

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
F_m(x) &= F_{m-1}(x) + \nu h_m(x) \\
h_m(x) &= -\rho_m \sum_{i=1}^N \nabla L(y_i, F_{m-1}(x_i)) \\
\rho_m &= \arg\min_{\rho} \sum_{i=1}^N L(y_i, F_{m-1}(x_i) + \rho h_m(x_i))
\end{aligned}
$$

## Derivation

Gradient Boosting is an ensemble learning technique that builds a strong predictive model from a sequence of weaker models, typically decision trees. The core idea is to iteratively train new models to predict the residuals (errors) of the previous models. This approach can be formalized as a functional gradient descent algorithm.

Let $F(x)$ be the ensemble model we are trying to build. We start with an initial model $F_0(x)$, which is often a simple constant value (e.g., the mean or median of the target variable).

At each iteration $m$, we want to improve the current ensemble $F_{m-1}(x)$ by adding a new base learner $h_m(x)$. The goal is to minimize a loss function $L(y, F(x))$ that measures the discrepancy between the true target $y$ and the prediction $F(x)$.

We seek to find $F_m(x)$ such that $F_m(x) = F_{m-1}(x) + h_m(x)$ minimizes the loss function. In the context of gradient boosting, we approximate this by performing a gradient descent step in function space. The 'negative gradient' of the loss function with respect to the current prediction $F_{m-1}(x)$ serves as the target for the new base learner.

Specifically, for each data point $(x_i, y_i)$, we compute the negative gradient of the loss function:
$g_i = -\left[ \frac{\partial L(y_i, F(x_i))}{\partial F(x_i)} \right]_{F(x_i) = F_{m-1}(x_i)}$

These negative gradients, $g_i$, are the 'pseudo-residuals' that the new base learner $h_m(x)$ is trained to predict. So, we fit a base learner (e.g., a decision tree) to the dataset $\{(x_i, g_i)\}_{i=1}^N$. Let this fitted model be $\tilde{h}_m(x)$.

Once $\tilde{h}_m(x)$ is trained, we need to determine the optimal step size (or learning rate) $\rho_m$ for this new component. This is typically done via a line search to minimize the original loss function:
$\rho_m = \arg\min_{\rho} \sum_{i=1}^N L(y_i, F_{m-1}(x_i) + \rho \tilde{h}_m(x_i))$

Finally, the ensemble model is updated:
$F_m(x) = F_{m-1}(x) + \nu \rho_m \tilde{h}_m(x)$
where $\nu$ is a shrinkage parameter (learning rate) that scales the contribution of each new tree, preventing overfitting. In many implementations, the line search for $\rho_m$ is simplified or omitted, and $\nu$ directly scales $\tilde{h}_m(x)$. The equation provided in the slot combines the learning rate $\nu$ with the line search result $\rho_m$ and represents $h_m(x)$ as the scaled negative gradient direction, which is then fitted by a base learner.

The general form of the update is:
$F_m(x) = F_{m-1}(x) + \nu \cdot \text{base_learner}(x, \text{target_residuals})$
where $\text{target_residuals}$ are the negative gradients. The equation in the slot is a more specific formulation where $h_m(x)$ is the direction of the negative gradient (often approximated by fitting a tree to the negative gradients), and $\rho_m$ is the optimal step size in that direction.

## Variables

```json
[
  {
    "name": "$F_m(x)$",
    "meaning": "The ensemble model's prediction at iteration $m$ for input $x$",
    "unit": "Dimensionless (matches target variable $y$)"
  },
  {
    "name": "$F_{m-1}(x)$",
    "meaning": "The ensemble model's prediction at iteration $m-1$ for input $x$",
    "unit": "Dimensionless (matches target variable $y$)"
  },
  {
    "name": "$h_m(x)$",
    "meaning": "The base learner (e.g., decision tree) fitted to the negative gradients at iteration $m$",
    "unit": "Dimensionless (matches target variable $y$)"
  },
  {
    "name": "$L(y_i, F(x_i))$",
    "meaning": "The loss function for true target $y_i$ and predicted value $F(x_i)$",
    "unit": "Dimensionless (depends on loss function)"
  },
  {
    "name": "$\\nabla L(y_i, F_{m-1}(x_i))$",
    "meaning": "The gradient of the loss function with respect to $F(x_i)$, evaluated at $F_{m-1}(x_i)$",
    "unit": "Dimensionless (depends on loss function)"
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
  }
]
```

## Theoretical algorithm

- 1. Initialize the ensemble model $F_0(x)$ with a constant value, typically the argument that minimizes the loss function over the training data (e.g., $F_0(x) = \arg\min_c \sum_{i=1}^N L(y_i, c)$).
- 2. For $m = 1$ to $M$ (number of boosting stages):
-    a. Compute the negative gradient (pseudo-residuals) for each data point $i=1, \dots, N$:
      $g_i = -\left[ \frac{\partial L(y_i, F(x_i))}{\partial F(x_i)} \right]_{F(x_i) = F_{m-1}(x_i)}$
-    b. Fit a base learner, $h_m(x)$, to the pseudo-residuals $\{(x_i, g_i)\}_{i=1}^N$. This means $h_m(x)$ is trained to predict $g_i$ given $x_i$.
-    c. Compute the optimal step size $\rho_m$ (or 'gamma') by performing a line search to minimize the loss function:
      $\rho_m = \arg\min_{\rho} \sum_{i=1}^N L(y_i, F_{m-1}(x_i) + \rho h_m(x_i))$
-    d. Update the ensemble model:
      $F_m(x) = F_{m-1}(x) + \nu \rho_m h_m(x)$
- 3. The final model is $F_M(x)$.
- 4. For prediction on new data $x_{new}$, compute $F_M(x_{new})$. For classification, this output is often passed through a sigmoid or softmax function.

## Numeric examples

```json
[
  {
    "setup": "Consider a simple regression problem with one feature $x$ and target $y$. We want to predict $y$ using Gradient Boosting with squared error loss $L(y, F(x)) = \\frac{1}{2}(y - F(x))^2$. Let's use a single data point $(x_1=1, y_1=10)$ for simplicity and illustrate one iteration. Assume $F_0(x) = 5$ (initial constant prediction). Learning rate $\\nu = 0.1$. Base learner $h_m(x)$ is a simple constant.",
    "steps": "1. **Initialize:** $F_0(x) = 5$.\n2. **Iteration 1 (m=1):**\n   a. **Compute negative gradient:**\n      $\\frac{\\partial L(y_1, F(x_1))}{\\partial F(x_1)} = \\frac{\\partial}{\\partial F(x_1)} \\left[ \\frac{1}{2}(y_1 - F(x_1))^2 \\right] = -(y_1 - F(x_1))$\n      $g_1 = -(-(y_1 - F_0(x_1))) = y_1 - F_0(x_1) = 10 - 5 = 5$.\n   b. **Fit base learner:** We fit $h_1(x)$ to predict $g_1=5$. If $h_1(x)$ is a constant, then $h_1(x) = 5$.\n   c. **Compute optimal step size $\\rho_1$:**\n      $\\rho_1 = \\arg\\min_{\\rho} L(y_1, F_0(x_1) + \\rho h_1(x_1)) = \\arg\\min_{\\rho} \\frac{1}{2}(10 - (5 + \\rho \\cdot 5))^2$\n      To minimize $(10 - 5 - 5\\rho)^2 = (5 - 5\\rho)^2$, we set the derivative with respect to $\\rho$ to zero:\n      $2(5 - 5\\rho)(-5) = 0 \\implies 5 - 5\\rho = 0 \\implies \\rho_1 = 1$.\n   d. **Update ensemble model:**\n      $F_1(x) = F_0(x) + \\nu \\rho_1 h_1(x) = 5 + 0.1 \\cdot 1 \\cdot 5 = 5 + 0.5 = 5.5$.\n3. **Prediction:** For $x_1=1$, the new prediction is $F_1(1) = 5.5$. The residual is $10 - 5.5 = 4.5$. The next iteration would target this residual.",
    "expected": "After one iteration, the model prediction for $x_1=1$ is $F_1(1) = 5.5$. The model has moved closer to the true value of 10."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Greedy Function Approximation: A Gradient Boosting Machine", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "J. H. Friedman", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/aos/1013203451", "doi": "10.1214/aos/1013203451", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/journals/annals-of-statistics/volume-29/issue-5/Greedy-Function-Approximation-A-Gradient-Boosting-Machine/10.1214/aos/1013203451.full", "doi": "10.1214/aos/1013203451.full", "status": "pending_verification"}
- {"title": "Jerome H. Friedman", "doi": "", "status": "pending_verification"}
- {"title": "Additive Logistic Regression: A Statistical View of Boosting", "doi": "", "status": "pending_verification"}
- {"title": "Jerome H. Friedman, Trevor Hastie, Robert Tibshirani", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/aos/1016218223", "doi": "10.1214/aos/1016218223", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/journals/annals-of-statistics/volume-28/issue-2/Additive-logistic-regression-A-statistical-view-of-boosting/10.1214/aos/1016218223.full", "doi": "10.1214/aos/1016218223.full", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned}\nF_m(x) &= F_{m-1}(x) + \\nu h_m(x) \\\\\nh_m(x) &= -\\rho_m \\sum_{i=1}^N \\nabla L(y_i, F_{m-1}(x_i)) \\\\\n\\rho_m &= \\arg\\min_{\\rho} \\sum_{i=1}^N L(y_i, F_{m-1}(x_i) + \\rho h_m(x_i))\n\\end{aligned}",
    "formula_name": "Gradient Boosting"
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
      "qwen/qwen3.7-flash": "f_m(x)=sum_{m=1}^m\\nu\\cdotf_m(x)\\quadf_m(x)=\\arg\\min_{f}sum_{i=1}^nl(y_if_{m-1}(x_i)+f(x_i))",
      "google/gemini-2.5-flash": "\\begin{aligned}f_m(x)&=f_{m-1}(x)+\\nuh_m(x)\\\\h_m(x)&=-\\rho_msum_{i=1}^n\\nablal(y_if_{m-1}(x_i))\\\\\\rho_m&=\\arg\\min_{\\rho}sum_{i=1}^nl(y_if_{m-1}(x_i)+\\rhoh_m(x_i))\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\nu",
        "f_m(x)",
        "f_{m-1}(x)",
        "l(\\cdot)",
        "x_i",
        "y_i"
      ],
      "google/gemini-2.5-flash": [
        "$\\nablal(y_if_{m-1}(x_i))$",
        "$f_m(x)$",
        "$f_{m-1}(x)$",
        "$h_m(x)$",
        "$l(y_if(x_i))$",
        "$n$",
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
        "10.1214/aos/1013203451",
        "authors",
        "doi",
        "greedyfunctionapproximation:agradientboostingmachine",
        "https://projecteuclid.org/journals/annals-of-statistics/volume-29/issue-5/greedy-function-approximation-a-gradient-boosting-machine/10.1214/aos/1013203451.full",
        "j.h.friedman",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1214/aos/1013203451",
        "10.1214/aos/1016218223",
        "additivelogisticregression:astatisticalviewofboosting",
        "authors",
        "doi",
        "greedyfunctionapproximation:agradientboostingmachine",
        "https://projecteuclid.org/journals/annals-of-statistics/volume-28/issue-2/additive-logistic-regression-a-statistical-view-of-boosting/10.1214/aos/1016218223.full",
        "https://projecteuclid.org/journals/annals-of-statistics/volume-29/issue-5/greedy-function-approximation-a-gradient-boosting-machine/10.1214/aos/1013203451.full",
        "jeromeh.friedman",
        "jeromeh.friedmantrevorhastieroberttibshirani",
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
      "qwen/qwen3.7-flash": "F_1(x) = 0.4 for all x. Subsequent iterations refine splits toward true conditional means.",
      "google/gemini-2.5-flash": "After one iteration, the model prediction for $x_1=1$ is $F_1(1) = 5.5$. The model has moved closer to the true value of 10."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


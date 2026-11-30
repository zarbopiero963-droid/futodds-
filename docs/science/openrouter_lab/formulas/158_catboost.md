# 158 — CatBoost

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} F_M(x) &= F_{M-1}(x) + \nu f_M(x) \\ f_M(x) &= \arg\min_{f} \sum_{i=1}^N \left[ l(y_i, F_{M-1}(x_i) + f(x_i)) + \Omega(f) \right] \end{aligned}
$$

## Derivation

CatBoost is an open-source gradient boosting library developed by Yandex. It is based on the Gradient Boosting Decision Trees (GBDT) framework, similar to LightGBM and XGBoost, but introduces several innovations to address common challenges in GBDT, particularly with categorical features and prediction shift.

The fundamental principle of CatBoost, like other GBDT algorithms, is to iteratively build an ensemble of decision trees. At each step $m$, a new tree $f_m(x)$ is added to the ensemble $F_m(x) = F_{m-1}(x) + \nu f_m(x)$, where $F_{m-1}(x)$ is the model from the previous iteration and $\nu$ is the learning rate. The new tree $f_m(x)$ is trained to minimize a loss function $L(y, F_M(x))$ over the training data, typically by fitting to the negative gradients (residuals) of the current model's predictions.

CatBoost's key innovations are:

1.  **Ordered Boosting (Permutation-driven Boosting):** Traditional GBDT algorithms suffer from a 'prediction shift' or 'target leakage' problem. When calculating gradients for a specific instance $x_i$, the current model $F_{m-1}(x_i)$ has been trained on the entire dataset, including $x_i$ itself. This can lead to a biased estimate of the gradient, especially for small datasets or when features are highly correlated with the target. CatBoost addresses this by using an ordered boosting scheme. For each instance $x_i$, the gradient is calculated using a model $F_{m-1}^{(i)}(x_i)$ that was trained only on a subset of the data *prior* to $x_i$ in a random permutation. Specifically, for each iteration, CatBoost generates a random permutation $\sigma$ of the training data. For each instance $x_i$ in this permutation, the model $F_{m-1}^{(i)}(x_i)$ is built using only the instances $x_j$ where $\sigma(j) < \sigma(i)$. This ensures that the gradient estimate for $x_i$ is unbiased.

2.  **Ordered Target Encoding for Categorical Features:** Categorical features are a major challenge for tree-based models. Simple one-hot encoding can lead to high dimensionality, especially for high-cardinality features, making trees sparse and inefficient. Traditional target encoding (replacing a category with the average target value of instances belonging to that category) can suffer from target leakage, as the target value for the current instance is used in its own encoding.
    CatBoost uses a 'Principle of Ordered Target Encoding'. For each categorical feature and for each instance $x_k$, the categorical feature value is replaced with a statistic calculated only from the target values of instances *prior* to $x_k$ in a random permutation. Specifically, for a given permutation $\sigma$ and a categorical feature $j$, the value for instance $x_k$ is transformed as:
    $$ \text{CatFeature}_j(x_k) = \frac{\sum_{x_l: \sigma(l) < \sigma(k), x_l[j] = x_k[j]} y_l + \text{prior} \cdot \text{P}}{\sum_{x_l: \sigma(l) < \sigma(k), x_l[j] = x_k[j]} 1 + \text{P}} $$
    where $y_l$ is the target value of instance $x_l$, 'prior' is a pre-defined prior value (e.g., average target value over the entire dataset), and 'P' is a regularization term. This ensures that the encoding for $x_k$ does not leak information from its own target value.

3.  **Symmetric Trees (Oblivious Trees):** CatBoost builds symmetric trees, also known as oblivious trees. In an oblivious tree, all nodes at the same level use the same splitting feature and threshold. This means that the tree structure is fixed for a given depth, and all leaves at the same depth are reached by the same sequence of splits. This structure has several advantages:
    *   **Reduced overfitting:** The constrained structure acts as a form of regularization.
    *   **Faster prediction:** The fixed structure allows for very efficient parallel prediction.
    *   **Reduced memory usage:** Storing the tree structure is simpler.
    *   **Robustness to noise:** By forcing splits to be consistent across the entire level, it can be more robust to noisy features.

4.  **Feature Combinations:** CatBoost automatically generates combinations of categorical features. For example, if 'City' and 'Browser' are categorical features, CatBoost can create a new feature 'City_Browser' by combining them. This helps capture complex interactions that might otherwise be missed by individual features.

The loss function and regularization are similar to other GBDT implementations, often using a second-order Taylor expansion for optimization, but the unique handling of gradients and categorical features sets CatBoost apart.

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
    "name": "$\\nu$",
    "meaning": "Learning rate (shrinkage)",
    "unit": "dimensionless"
  },
  {
    "name": "$\\Omega(f)$",
    "meaning": "Regularization term for tree $f$",
    "unit": "dimensionless"
  },
  {
    "name": "$\\sigma$",
    "meaning": "Random permutation of training instances",
    "unit": "dimensionless"
  },
  {
    "name": "$\\text{prior}$",
    "meaning": "Prior value for target encoding (e.g., global average target)",
    "unit": "dimensionless"
  },
  {
    "name": "$\\text{P}$",
    "meaning": "Regularization term for target encoding (strength of prior)",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Initialize the ensemble model $F_0(x)$ with a constant value (e.g., mean of target for regression, log-odds for classification).
- 2. For $m = 1$ to $M$ (number of boosting iterations):
-    a. Generate a random permutation $\sigma$ of the training instances.
-    b. For each instance $x_i$ in the training set (in the order of $\sigma$):
-       i. For each categorical feature, apply Ordered Target Encoding: Calculate the encoded value for $x_i$ using only instances $x_l$ where $\sigma(l) < \sigma(i)$ and $x_l[j] = x_i[j]$, combined with a prior.
-       ii. Calculate the first-order gradients $g_i$ and second-order gradients $h_i$ for $x_i$ using a model $F_{m-1}^{(i)}(x_i)$ that was trained only on instances $x_l$ where $\sigma(l) < \sigma(i)$. This is the Ordered Boosting step.
-    c. Build a new symmetric decision tree $f_m(x)$ using the processed features and the calculated gradients. The tree is grown level-wise, with all nodes at the same level using the same split condition. CatBoost also automatically considers combinations of categorical features during split finding.
-    d. For each leaf $j$ of the new tree, calculate the optimal output score $w_j^*$ based on the accumulated gradients and Hessians of instances falling into that leaf, similar to other GBDT implementations, incorporating L2 regularization.
-    e. Update the ensemble model: $F_m(x) = F_{m-1}(x) + \nu f_m(x)$, where $f_m(x)$ assigns $w_j^*$ to instances falling into leaf $j$.
- 3. The final model is $F_M(x)$. For prediction, sum the outputs of all trees, scaled by the learning rate.

## Numeric examples

```json
[
  {
    "setup": "Consider a binary classification problem with a categorical feature 'Color' (values: 'Red', 'Blue') and a target $y \\in \\{0, 1\\}$. We have instances: $(x_1: \\text{Color='Red'}, y_1=0)$, $(x_2: \\text{Color='Blue'}, y_2=1)$, $(x_3: \\text{Color='Red'}, y_3=1)$. Let's apply Ordered Target Encoding for $x_3$ with a permutation $\\sigma = (x_1, x_2, x_3)$, a prior of $0.5$ (global average target), and regularization $P=1$.",
    "steps": "1. For $x_3$ (Color='Red'), we consider instances $x_l$ where $\\sigma(l) < \\sigma(3)$, i.e., $x_1$ and $x_2$.\n2. Filter for instances where $x_l[\\text{Color}] = x_3[\\text{Color}] = \\text{'Red'}$. Only $x_1$ satisfies this condition.\n3. Calculate the sum of targets for these instances: $\\sum y_l = y_1 = 0$.\n4. Count these instances: $\\sum 1 = 1$.\n5. Apply the Ordered Target Encoding formula:\n   $\\text{CatFeature}_{\\text{Color}}(x_3) = \\frac{\\sum_{x_l: \\sigma(l) < \\sigma(3), x_l[\\text{Color}] = \\text{'Red'}} y_l + \\text{prior} \\cdot \\text{P}}{\\sum_{x_l: \\sigma(l) < \\sigma(3), x_l[\\text{Color}] = \\text{'Red'}} 1 + \\text{P}}$\n   $\\text{CatFeature}_{\\text{Color}}(x_3) = \\frac{0 + 0.5 \\cdot 1}{1 + 1} = \\frac{0.5}{2}$.",
    "expected": "The encoded value for 'Red' for instance $x_3$ is $0.25$."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "CatBoost: unbiased boosting with categorical features", "authors": "Prokhorenkova, L., Gusev, G., Vorobev, A., Dorogush, A.V., & Gulin, A.", "year": 2018, "doi": "10.5555/3327144.3327269", "url": "https://proceedings.neurips.cc/paper/2018/file/1cbcf73c1887a2a6a436ccbd9b28bf3d-Paper.pdf", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "CatBoost: unbiased boosting with categorical features", "authors": "Liudmila Prokhorenkova, Gleb Gusev, Aleksandr Vorobev, Anna Veronika Dorogush, Andrey Gulin", "year": 2018, "doi": "10.48550/arXiv.1706.09516", "url": "https://arxiv.org/abs/1706.09516", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Greedy Function Approximation: A Gradient Boosting Machine", "authors": "Jerome H. Friedman", "year": 2001, "doi": "10.1214/aos/1013203451", "url": "https://projecteuclid.org/journals/annals-of-statistics/volume-29/issue-5/Greedy-function-approximation-A-gradient-boosting-machine/10.1214/aos/1013203451.full", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} F_M(x) &= F_{M-1}(x) + \\nu f_M(x) \\\\ f_M(x) &= \\arg\\min_{f} \\sum_{i=1}^N \\left[ l(y_i, F_{M-1}(x_i) + f(x_i)) + \\Omega(f) \\right] \\end{aligned}",
    "formula_name": "CatBoost"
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
      "qwen/qwen3.7-flash": "\\hat{y}_i^{(t)}=sum_{j=1}^{t}f_j(x_i\\theta_j)\\\\f_t(x\\theta_t)=\\arg\\min_{f}sum_{i=1}^{n}l(y_i\\hat{y}_i^{(t-1)}+f(x_i\\theta_t))+\\omega(f)\\\\\\text{gradient:}g_i=-.frac{\\partiall(y_if(x_i))}{\\partialf(x_i)}|_{f=\\hat{y}^{(t-1)}}\\\\\\tilde{g}_i=frac{1}{k}sum_{k=1}^{k}g_{\\pi_k(i)}\\quad\\text{(orderedgradient)}",
      "google/gemini-2.5-flash": "\\begin{aligned}f_m(x)&=f_{m-1}(x)+\\nuf_m(x)\\\\f_m(x)&=\\arg\\min_{f}sum_{i=1}^n[l(y_if_{m-1}(x_i)+f(x_i))+\\omega(f)]\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\hat{y}_i$",
        "$\\theta_j$",
        "$\\tilde{g}_i$",
        "$f_j$",
        "$g_i$",
        "$k$",
        "$l$"
      ],
      "google/gemini-2.5-flash": [
        "$\\nu$",
        "$\\omega(f)$",
        "$\\text{prior}$",
        "$\\text{p}$",
        "$f_m(x)$",
        "$f_m(x_i)$",
        "$l(y_if(x_i))$",
        "$m$",
        "$n$",
        "$sigma$",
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
        "10.5555/3327144.3327269"
      ],
      "google/gemini-2.5-flash": [
        "10.1214/aos/1013203451",
        "10.48550/arxiv.1706.09516"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "VENDOR_DOCUMENTED_ORIGINAL",
      "google/gemini-2.5-flash": "STANDARD_SCIENTIFIC"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Tree structure reflects local gradient flow without seeing future targets, reducing overfitting compared to standard GBDT which would see all residuals simultaneously.",
      "google/gemini-2.5-flash": "The encoded value for 'Red' for instance $x_3$ is $0.25$."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


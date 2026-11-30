# 172 — Meta-Learner

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} \hat{y}_{meta} &= g(h_1(X), h_2(X), \dots, h_K(X)) \\ \mathcal{L}_{meta}(\theta_g) &= \mathbb{E}_{(X, Y) \sim \mathcal{D}}[L(Y, g(h_1(X), \dots, h_K(X)))] \end{aligned}
$$

## Derivation

The Meta-Learner, often referred to as Stacking or Stacked Generalization, is an ensemble method that combines the predictions of multiple base learners (level-0 models) using another learning algorithm (level-1 model or meta-learner). The core idea is that by training a model to learn how to best combine the outputs of other models, one can achieve superior predictive performance compared to any single base learner or simpler ensemble methods like bagging or boosting.

Let $X$ be the input features and $Y$ be the target variable. We have $K$ base learners, $h_1, h_2, \dots, h_K$, each trained independently (or semi-independently) on the training data $\mathcal{D}_{train}$. Each base learner $h_k$ produces a prediction $\hat{y}_k = h_k(X)$.

The meta-learner, denoted by $g$, takes these predictions as its input features. That is, the input to the meta-learner is a vector of predictions $[h_1(X), h_2(X), \dots, h_K(X)]$. The meta-learner then learns a function $g$ that maps this vector of predictions to a final prediction $\hat{y}_{meta}$.

To train the meta-learner effectively and avoid overfitting, a common strategy is to use a two-stage process, often involving cross-validation:

1.  **Stage 1: Base Learner Training and Prediction Generation (Out-of-Fold):**
    *   Divide the original training data $\mathcal{D}_{train}$ into $N$ folds (e.g., using K-fold cross-validation). Let's denote these folds as $\mathcal{D}_{train}^{(1)}, \dots, \mathcal{D}_{train}^{(N)}$.
    *   For each fold $j \in \{1, \dots, N\}$:
        *   Train each base learner $h_k$ on the data from all folds *except* fold $j$, i.e., on $\mathcal{D}_{train} \setminus \mathcal{D}_{train}^{(j)}$.
        *   Use the trained $h_k$ to make predictions on the held-out fold $j$, i.e., $\hat{y}_{k,j} = h_k(X_j)$ for $X_j \in \mathcal{D}_{train}^{(j)}$.
    *   Concatenate these out-of-fold predictions for all base learners across all folds to form a new training dataset for the meta-learner. Let $Z_k = [\hat{y}_{k,1}, \dots, \hat{y}_{k,N}]^T$ be the vector of out-of-fold predictions for base learner $k$. The meta-learner's input features will be $Z = [Z_1, Z_2, \dots, Z_K]$. The corresponding target values for the meta-learner are the original target values $Y$ from $\mathcal{D}_{train}$.

2.  **Stage 2: Meta-Learner Training:**
    *   Train the meta-learner $g$ on the dataset $(Z, Y)$ generated in Stage 1. The meta-learner learns the optimal weights or combination function for the base learner predictions. The objective is to minimize a loss function $\mathcal{L}_{meta}$ (e.g., mean squared error for regression, cross-entropy for classification) between the meta-learner's predictions and the true targets $Y$.

3.  **Prediction at Inference Time:**
    *   When a new, unseen input $X_{new}$ arrives, first obtain predictions from all base learners: $\hat{y}_{k,new} = h_k(X_{new})$ for $k=1, \dots, K$. Note that these base learners are typically retrained on the *entire* original training dataset $\mathcal{D}_{train}$ for final deployment, or the models from Stage 1 are used.
    *   Feed these predictions to the trained meta-learner: $\hat{y}_{meta,new} = g(\hat{y}_{1,new}, \dots, \hat{y}_{K,new})$.

The loss function $\mathcal{L}_{meta}$ for the meta-learner is chosen based on the task (e.g., $L_2$ loss for regression, cross-entropy for classification). The overall goal is to minimize this loss with respect to the parameters $\theta_g$ of the meta-learner $g$.

## Variables

```json
[
  {
    "name": "$X$",
    "meaning": "Input feature vector",
    "unit": "dimensionless"
  },
  {
    "name": "$Y$",
    "meaning": "True target variable",
    "unit": "dimensionless"
  },
  {
    "name": "$h_k(X)$",
    "meaning": "Prediction of the $k$-th base learner for input $X$",
    "unit": "dimensionless"
  },
  {
    "name": "$g(\\cdot)$",
    "meaning": "Meta-learner function (level-1 model)",
    "unit": "dimensionless"
  },
  {
    "name": "$\\hat{y}_{meta}$",
    "meaning": "Final prediction of the meta-learner",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathcal{L}_{meta}$",
    "meaning": "Loss function for the meta-learner",
    "unit": "dimensionless"
  },
  {
    "name": "$\\theta_g$",
    "meaning": "Parameters of the meta-learner $g$",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathcal{D}$",
    "meaning": "Data distribution",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. **Data Splitting (Optional but Recommended):** Split the original dataset $\mathcal{D}$ into a training set $\mathcal{D}_{train}$ and a hold-out test set $\mathcal{D}_{test}$. All stacking procedures are performed on $\mathcal{D}_{train}$.
- 2. **Base Learner Training and Meta-Feature Generation:**
-    a. Divide $\mathcal{D}_{train}$ into $N$ folds (e.g., using K-fold cross-validation).
-    b. For each fold $j = 1, \dots, N$:
-       i. Train each base learner $h_k$ ($k=1, \dots, K$) on the data from $\mathcal{D}_{train} \setminus \mathcal{D}_{train}^{(j)}$ (all folds except $j$).
-       ii. Generate predictions $\hat{y}_{k,i}$ for each instance $X_i \in \mathcal{D}_{train}^{(j)}$ using the $k$-th base learner trained in step 2.b.i. Store these predictions.
-    c. After iterating through all folds, concatenate all out-of-fold predictions for each base learner $h_k$ to form a new feature vector $Z_k$ for the meta-learner. The meta-learner's training data will be $([Z_1, \dots, Z_K], Y_{train})$, where $Y_{train}$ are the true labels from $\mathcal{D}_{train}$.
- 3. **Meta-Learner Training:** Train the meta-learner $g$ on the meta-features $([Z_1, \dots, Z_K])$ and the original target values $Y_{train}$.
- 4. **Final Base Learner Training (for Inference):** Retrain each base learner $h_k$ on the *entire* $\mathcal{D}_{train}$ to obtain the final base models for deployment. (Alternatively, the models from step 2.b.i can be averaged or used directly, but retraining on the full data is common).
- 5. **Prediction on New Data:** For a new input $X_{new}$:
-    a. Obtain predictions from each of the final base learners: $\hat{y}_{k,new} = h_k(X_{new})$ for $k=1, \dots, K$.
-    b. Feed these predictions as input to the trained meta-learner: $\hat{y}_{meta,new} = g(\hat{y}_{1,new}, \dots, \hat{y}_{K,new})$. This is the final ensemble prediction.

## Numeric examples

```json
[
  {
    "setup": "Consider a binary classification problem. We have a training set with 100 samples. We use 2 base learners: a Logistic Regression (LR) and a Support Vector Machine (SVM). The meta-learner will be a simple Logistic Regression. We use 5-fold cross-validation for meta-feature generation.",
    "steps": "1. **Data:** 100 samples, 2 features, binary target (0 or 1).\n2. **Fold 1 (20 samples held out):**\n   - Train LR on 80 samples, predict on 20 held-out samples. Predictions: `[0.1, 0.8, ..., 0.3]`\n   - Train SVM on 80 samples, predict on 20 held-out samples. Predictions: `[0.2, 0.7, ..., 0.4]`\n3. **Repeat for Folds 2-5.**\n4. **Meta-features:** After 5 folds, we have 100 LR predictions and 100 SVM predictions, each generated on data unseen by the specific base learner instance. Let these be $Z_{LR}$ and $Z_{SVM}$. The meta-training data is $([Z_{LR}, Z_{SVM}], Y_{true})$.\n5. **Meta-Learner Training:** Train a Logistic Regression model $g$ on $([Z_{LR}, Z_{SVM}], Y_{true})$. For example, $g$ might learn weights $w_{LR}$ and $w_{SVM}$ such that $P(Y=1|Z) = \\text{sigmoid}(w_0 + w_{LR} Z_{LR} + w_{SVM} Z_{SVM})$.\n6. **Final Base Models:** Retrain LR and SVM on all 100 training samples.\n7. **Prediction on New Data (e.g., 1 sample $X_{new}$):**\n   - LR predicts $h_{LR}(X_{new}) = 0.6$.\n   - SVM predicts $h_{SVM}(X_{new}) = 0.7$.\n   - Meta-learner $g$ (e.g., with learned weights $w_0=-0.5, w_{LR}=0.8, w_{SVM}=0.7$) computes: $P(Y=1|X_{new}) = \\text{sigmoid}(-0.5 + 0.8 \\times 0.6 + 0.7 \\times 0.7) = \\text{sigmoid}(-0.5 + 0.48 + 0.49) = \\text{sigmoid}(0.47)$.",
    "expected": "If $\\text{sigmoid}(0.47) \\approx 0.615$, the final meta-learner prediction for $Y=1$ is 0.615. This combines the base learner outputs in a learned, non-linear fashion (due to sigmoid in meta-learner)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Stacked Generalization", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "David H. Wolpert", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0893-6080(05)80023-1", "doi": "10.1016/S0893-6080(05)80023-1", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/science/article/pii/S0893608005800231", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/0893-6080(92)90023-I", "doi": "10.1016/0893-6080(92)90023-I", "status": "pending_verification"}
- {"title": "Ensemble Methods: Foundations and Algorithms", "doi": "", "status": "pending_verification"}
- {"title": "Zhi-Hua Zhou", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b12165", "doi": "10.1201/b12165", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} \\hat{y}_{meta} &= g(h_1(X), h_2(X), \\dots, h_K(X)) \\\\ \\mathcal{L}_{meta}(\\theta_g) &= \\mathbb{E}_{(X, Y) \\sim \\mathcal{D}}[L(Y, g(h_1(X), \\dots, h_K(X)))] \\end{aligned}",
    "formula_name": "Meta-Learner"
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
      "qwen/qwen3.7-flash": "\\hat{y}^{(\\text{meta})}=f_{\\text{meta}}\\big(h_1(\\mathbf{x})h_2(\\mathbf{x})\\dotsh_k(\\mathbf{x})\\big)",
      "google/gemini-2.5-flash": "\\begin{aligned}\\hat{y}_{meta}&=g(h_1(x)h_2(x)\\dotsh_k(x))\\\\\\mathcal{l}_{meta}(\\theta_g)&=\\mathbb{e}_{(xy)\\sim\\mathcal{d}}[l(yg(h_1(x)\\dotsh_k(x)))]\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\hat{y}$",
        "$\\mathbf{x}$",
        "$f_{\\text{meta}}$",
        "$h_k(\\mathbf{x})$"
      ],
      "google/gemini-2.5-flash": [
        "$\\hat{y}_{meta}$",
        "$\\mathcal{d}$",
        "$\\mathcal{l}_{meta}$",
        "$\\theta_g$",
        "$g(\\cdot)$",
        "$h_k(x)$",
        "$x$",
        "$y$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/s0893-6080(05)80023-1",
        "authors",
        "davidh.wolpert",
        "doi",
        "https://www.sciencedirect.com/science/article/pii/s0893608005800231",
        "stackedgeneralization",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1016/0893-6080(92)90023-i",
        "10.1201/b12165",
        "authors",
        "davidh.wolpert",
        "doi",
        "ensemblemethods:foundationsandalgorithms",
        "https://doi.org/10.1016/0893-6080(92)90023-i",
        "https://doi.org/10.1201/b12165",
        "stackedgeneralization",
        "title",
        "url",
        "year",
        "zhi-huazhou"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Meta-prediction $\\hat{y}=0.638$, reflecting dominant contribution from $h_2$.",
      "google/gemini-2.5-flash": "If $\\text{sigmoid}(0.47) \\approx 0.615$, the final meta-learner prediction for $Y=1$ is 0.615. This combines the base learner outputs in a learned, non-linear fashion (due to sigmoid in meta-learner)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


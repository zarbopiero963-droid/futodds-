# 173 — Distributional Ensemble

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P(Y=y|X) &= \frac{1}{K} \sum_{k=1}^{K} P_k(Y=y|X) \quad \text{(for classification, simple average)} \\ F_Y(y|X) &= \frac{1}{K} \sum_{k=1}^{K} F_{Y,k}(y|X) \quad \text{(for regression, average CDF)} \\ \hat{f}_Y(y|X) &= \frac{1}{K} \sum_{k=1}^{K} \hat{f}_{Y,k}(y|X) \quad \text{(for regression, average PDF)} \end{aligned}
$$

## Derivation

A Distributional Ensemble extends the concept of ensemble learning beyond point predictions to combine full predictive distributions from multiple base models. Instead of merely averaging or weighting point estimates (like class probabilities or regression values), a distributional ensemble aims to combine the entire probability distributions (e.g., probability mass functions for discrete outcomes, or probability density functions/cumulative distribution functions for continuous outcomes) predicted by individual models.

The core idea is that different models might capture different aspects of the underlying data generating process, leading to diverse predictive distributions. By combining these distributions, the ensemble can potentially provide a more robust, calibrated, and informative overall predictive distribution, capturing uncertainty more accurately than any single model.

Let $X$ be the input features and $Y$ be the target variable. We have $K$ base learners, $h_1, h_2, \dots, h_K$. Each base learner $h_k$ is trained to output not just a point prediction, but a full predictive distribution $P_k(Y|X)$ (or $F_{Y,k}(y|X)$ or $\hat{f}_{Y,k}(y|X)$).

**For Classification (Discrete Outcomes):**
If the task is classification, each base learner $h_k$ outputs a probability distribution over the classes. For a given input $X$, $h_k$ predicts $P_k(Y=y|X)$ for each class $y$. The simplest way to form a distributional ensemble is to average these probabilities:
$$ P_{ensemble}(Y=y|X) = \frac{1}{K} \sum_{k=1}^{K} P_k(Y=y|X) $$
This is a direct extension of simple averaging for classification, where the output is a probability vector for each class. The resulting $P_{ensemble}(Y=y|X)$ is itself a valid probability distribution (sums to 1 over all $y$).

**For Regression (Continuous Outcomes):**
For regression tasks, each base learner $h_k$ might output a predictive probability density function (PDF) $\hat{f}_{Y,k}(y|X)$ or a cumulative distribution function (CDF) $F_{Y,k}(y|X)$. The ensemble can then be formed by averaging these functions:

*   **Averaging PDFs:**
    $$ \hat{f}_{ensemble}(y|X) = \frac{1}{K} \sum_{k=1}^{K} \hat{f}_{Y,k}(y|X) $$
    This resulting PDF is also a valid PDF (integrates to 1) if each $\hat{f}_{Y,k}$ is a valid PDF.

*   **Averaging CDFs:**
    $$ F_{ensemble}(y|X) = \frac{1}{K} \sum_{k=1}^{K} F_{Y,k}(y|X) $$
    This resulting CDF is also a valid CDF (non-decreasing, limits to 0 and 1) if each $F_{Y,k}$ is a valid CDF.

**Derivation Justification:**
The justification for simple averaging stems from the idea that if individual models are unbiased or have errors that cancel out, their average can lead to a more accurate and robust estimate. When extending this to distributions, averaging probabilities, PDFs, or CDFs directly combines the uncertainty estimates. If models are diverse, they might cover different regions of the outcome space or have different biases in their uncertainty quantification. Averaging them can smooth out individual model idiosyncrasies and provide a more comprehensive view of the predictive uncertainty.

More sophisticated methods exist, such as weighted averaging, where weights $w_k$ are learned (e.g., based on model performance or calibration) such that $\sum_{k=1}^{K} w_k = 1$ and $w_k \ge 0$. For instance:
$$ P_{ensemble}(Y=y|X) = \sum_{k=1}^{K} w_k P_k(Y=y|X) $$
The choice of weights can be optimized to minimize a distributional loss function (e.g., Expected Calibration Error, Continuous Ranked Probability Score (CRPS) for regression) on a validation set.

This approach is particularly valuable when not just the most likely outcome, but also the full range of possible outcomes and their associated probabilities, is important for decision-making (e.g., risk assessment, quantile forecasting).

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
    "name": "$P_k(Y=y|X)$",
    "meaning": "Probability of class $y$ given $X$ from the $k$-th base learner (for classification)",
    "unit": "dimensionless"
  },
  {
    "name": "$F_{Y,k}(y|X)$",
    "meaning": "Cumulative Distribution Function (CDF) of $Y$ given $X$ from the $k$-th base learner (for regression)",
    "unit": "dimensionless"
  },
  {
    "name": "$\\hat{f}_{Y,k}(y|X)$",
    "meaning": "Probability Density Function (PDF) of $Y$ given $X$ from the $k$-th base learner (for regression)",
    "unit": "dimensionless"
  },
  {
    "name": "$P(Y=y|X)$",
    "meaning": "Ensemble probability of class $y$ given $X$",
    "unit": "dimensionless"
  },
  {
    "name": "$F_Y(y|X)$",
    "meaning": "Ensemble CDF of $Y$ given $X$",
    "unit": "dimensionless"
  },
  {
    "name": "$\\hat{f}_Y(y|X)$",
    "meaning": "Ensemble PDF of $Y$ given $X$",
    "unit": "dimensionless"
  },
  {
    "name": "$K$",
    "meaning": "Number of base learners in the ensemble",
    "unit": "dimensionless"
  },
  {
    "name": "$w_k$",
    "meaning": "Weight assigned to the $k$-th base learner's distribution",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. **Base Learner Selection:** Choose $K$ diverse base learning algorithms that are capable of outputting full predictive distributions (e.g., class probabilities for classification, or parameters of a distribution like mean and variance for regression, or direct CDF/PDF estimates).
- 2. **Base Learner Training:** Train each of the $K$ base learners on the training data. For each input $X$, ensure that each trained base learner $h_k$ can output its predictive distribution $P_k(Y|X)$ (or $F_{Y,k}(y|X)$ or $\hat{f}_{Y,k}(y|X)$).
- 3. **Distributional Prediction Generation:** For a new input $X_{new}$, obtain the predictive distribution from each base learner: $P_1(Y|X_{new}), P_2(Y|X_{new}), \dots, P_K(Y|X_{new})$.
- 4. **Ensemble Distribution Aggregation (Simple Averaging):**
   *   **For Classification:** Calculate the ensemble probability for each class $y$ by averaging the probabilities from individual models: $P_{ensemble}(Y=y|X_{new}) = \frac{1}{K} \sum_{k=1}^{K} P_k(Y=y|X_{new})$.
   *   **For Regression (PDFs):** Calculate the ensemble PDF by averaging the PDFs from individual models: $\hat{f}_{ensemble}(y|X_{new}) = \frac{1}{K} \sum_{k=1}^{K} \hat{f}_{Y,k}(y|X_{new})$.
   *   **For Regression (CDFs):** Calculate the ensemble CDF by averaging the CDFs from individual models: $F_{ensemble}(y|X_{new}) = \frac{1}{K} \sum_{k=1}^{K} F_{Y,k}(y|X_{new})$.
- 5. **(Optional) Weighted Averaging:** If weights $w_k$ are used, they must be determined prior to step 4. This typically involves training the base learners, generating their distributions on a validation set, and then optimizing the weights $w_k$ to minimize a distributional loss function (e.g., CRPS for regression, negative log-likelihood for classification) on this validation set. Then, step 4 is modified to use these weights: $P_{ensemble}(Y=y|X_{new}) = \sum_{k=1}^{K} w_k P_k(Y=y|X_{new})$.
- 6. **Decision Making/Quantile Extraction:** Use the aggregated ensemble distribution for downstream tasks, such as making point predictions (e.g., mean, median, mode of the ensemble distribution), calculating prediction intervals (e.g., 95% credible interval from the ensemble CDF), or performing risk analysis.

## Numeric examples

```json
[
  {
    "setup": "Consider a regression problem where we want to predict the distribution of a continuous variable $Y$. We have two base learners, $h_1$ and $h_2$, each predicting a Gaussian distribution for $Y$ given $X$. For a specific input $X_{new}$, $h_1$ predicts $N(\\mu_1, \\sigma_1^2)$ and $h_2$ predicts $N(\\mu_2, \\sigma_2^2)$. Let $h_1$ predict $N(10, 2^2)$ and $h_2$ predict $N(12, 3^2)$.",
    "steps": "1. **Base Learner Distributions:**\n   - Model 1: $P_1(Y|X_{new}) \\sim N(\\mu_1=10, \\sigma_1^2=4)$. Its PDF is $f_1(y) = \\frac{1}{\\sqrt{2\\pi \\cdot 4}} e^{-\\frac{(y-10)^2}{2 \\cdot 4}}$.\n   - Model 2: $P_2(Y|X_{new}) \\sim N(\\mu_2=12, \\sigma_2^2=9)$. Its PDF is $f_2(y) = \\frac{1}{\\sqrt{2\\pi \\cdot 9}} e^{-\\frac{(y-12)^2}{2 \\cdot 9}}$.\n2. **Ensemble PDF (Simple Averaging):**\n   - The ensemble PDF is $f_{ensemble}(y|X_{new}) = \\frac{1}{2} f_1(y) + \\frac{1}{2} f_2(y)$.\n3. **Example Calculation for a specific $y$ (e.g., $y=11$):**\n   - $f_1(11) = \\frac{1}{\\sqrt{8\\pi}} e^{-\\frac{(11-10)^2}{8}} = \\frac{1}{\\sqrt{8\\pi}} e^{-\\frac{1}{8}} \\approx 0.141 \\times 0.882 = 0.124$\n   - $f_2(11) = \\frac{1}{\\sqrt{18\\pi}} e^{-\\frac{(11-12)^2}{18}} = \\frac{1}{\\sqrt{18\\pi}} e^{-\\frac{1}{18}} \\approx 0.094 \\times 0.946 = 0.089$\n   - $f_{ensemble}(11|X_{new}) = \\frac{1}{2}(0.124 + 0.089) = \\frac{1}{2}(0.213) = 0.1065$",
    "expected": "The ensemble PDF at $y=11$ is approximately $0.1065$. The resulting ensemble distribution is a mixture of two Gaussians, which is generally not Gaussian itself. It will have a mean of $(10+12)/2 = 11$ and a variance that is a weighted average of the individual variances plus a term related to the squared difference of means, reflecting the increased uncertainty from combining diverse predictions."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Model Averaging: A Tutorial", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Jennifer A. Hoeting, David Madigan, Adrian E. Raftery, Chris T. Volinsky", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/ss/1009210546", "doi": "10.1214/ss/1009210546", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/journals/statistical-science/volume-14/issue-4/Bayesian-Model-Averaging--A-Tutorial/10.1214/ss/1009210546.full", "doi": "10.1214/ss/1009210546.full", "status": "pending_verification"}
- {"title": "Probabilistic Forecasting and Ensemble Modeling", "doi": "", "status": "pending_verification"}
- {"title": "Tilmann Gneiting, Adrian E. Raftery", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/016214504000001834", "doi": "10.1198/016214504000001834", "status": "pending_verification"}
- {"title": "Ensemble Methods: Foundations and Algorithms", "doi": "", "status": "pending_verification"}
- {"title": "Zhi-Hua Zhou", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b12165", "doi": "10.1201/b12165", "status": "pending_verification"}
- {"title": "Predictive Uncertainty Quantification: A Review of the State of the Art", "doi": "", "status": "pending_verification"}
- {"title": "J. D. Shlens, A. G. Wilson", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TPAMI.2021.3056000", "doi": "10.1109/TPAMI.2021.3056000", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P(Y=y|X) &= \\frac{1}{K} \\sum_{k=1}^{K} P_k(Y=y|X) \\quad \\text{(for classification, simple average)} \\\\ F_Y(y|X) &= \\frac{1}{K} \\sum_{k=1}^{K} F_{Y,k}(y|X) \\quad \\text{(for regression, average CDF)} \\\\ \\hat{f}_Y(y|X) &= \\frac{1}{K} \\sum_{k=1}^{K} \\hat{f}_{Y,k}(y|X) \\quad \\text{(for regression, average PDF)} \\end{aligned}",
    "formula_name": "Distributional Ensemble"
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
      "qwen/qwen3.7-flash": "p(y|\\mathbf{x})=sum_{k=1}^{k}w_k\\p(y|\\mathbf{x}\\theta_k)\\quadsum_{k=1}^{k}w_k=1\\quadw_k\\geq0",
      "google/gemini-2.5-flash": "\\begin{aligned}p(y=y|x)&=frac{1}{k}sum_{k=1}^{k}p_k(y=y|x)\\quad\\text{(forclassificationsimpleaverage)}\\\\f_y(y|x)&=frac{1}{k}sum_{k=1}^{k}f_{yk}(y|x)\\quad\\text{(forregressionaveragecdf)}\\\\\\hat{f}_y(y|x)&=frac{1}{k}sum_{k=1}^{k}\\hat{f}_{yk}(y|x)\\quad\\text{(forregressionaveragepdf)}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\theta_k$",
        "$p(y|\\mathbf{x}\\theta_k)$",
        "$w_k$"
      ],
      "google/gemini-2.5-flash": [
        "$\\hat{f}_y(y|x)$",
        "$\\hat{f}_{yk}(y|x)$",
        "$f_y(y|x)$",
        "$f_{yk}(y|x)$",
        "$k$",
        "$p(y=y|x)$",
        "$p_k(y=y|x)$",
        "$w_k$",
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
        "10.1214/ss/1009210546",
        "authors",
        "bayesianmodelaveraging:atutorial",
        "doi",
        "https://projecteuclid.org/journals/statistical-science/volume-14/issue-4/bayesian-model-averaging--a-tutorial/10.1214/ss/1009210546.full",
        "jennifera.hoetingdavidmadiganadriane.rafterychrist.volinsky",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1109/tpami.2021.3056000",
        "10.1198/016214504000001834",
        "10.1201/b12165",
        "authors",
        "doi",
        "ensemblemethods:foundationsandalgorithms",
        "https://doi.org/10.1109/tpami.2021.3056000",
        "https://doi.org/10.1198/016214504000001834",
        "https://doi.org/10.1201/b12165",
        "j.d.shlensa.g.wilson",
        "predictiveuncertaintyquantification:areviewofthestateoftheart",
        "probabilisticforecastingandensemblemodeling",
        "tilmanngneitingadriane.raftery",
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
      "qwen/qwen3.7-flash": "Mixture mean $1.97$, variance inflated by weight dispersion compared to single-model variance.",
      "google/gemini-2.5-flash": "The ensemble PDF at $y=11$ is approximately $0.1065$. The resulting ensemble distribution is a mixture of two Gaussians, which is generally not Gaussian itself. It will have a mean of $(10+12)/2 = 11$ and a variance that is a weighted average of the individual variances plus a term related to the squared difference of means, reflecting the increased uncertainty from combining diverse predictions."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


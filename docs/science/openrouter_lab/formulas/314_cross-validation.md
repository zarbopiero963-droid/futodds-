# 314 — K-Fold Cross-Validation (generalization error estimator)

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\widehat{\mathrm{CV}}_K = \frac{1}{K}\sum_{k=1}^{K} \frac{1}{|\mathcal{V}_k|}\sum_{i\in\mathcal{V}_k} \mathcal{L}\big(y_i,\, \hat f^{(-k)}(x_i)\big)
$$

## Derivation

Let \mathcal{D}=\{(x_i,y_i)\}_{i=1}^{n} be i.i.d. from P. Partition indices into K disjoint folds \mathcal{V}_1,\dots,\mathcal{V}_K with \bigcup_k \mathcal{V}_k=\{1,\dots,n\}. Let \hat f^{(-k)} be the estimator trained on \mathcal{D}\setminus\mathcal{D}_{\mathcal{V}_k}. The target quantity is the expected out-of-sample risk R = \mathbb{E}_{\mathcal{D}}\,\mathbb{E}_{(X,Y)}[\mathcal{L}(Y,\hat f(X))]. Each fold yields an approximately unbiased estimate of the risk of a model trained on (K-1)/K of the data; averaging over folds reduces variance relative to a single holdout. The bias of the estimator is O(1/(K-1)) in training-set-size terms, and the variance decomposition gives Var(\widehat{CV}_K) = \frac{1}{K}\sigma_{\text{fold}}^2 + \text{covariance terms induced by overlapping training sets}. Bengio & Grandvalet (2004) show no unbiased estimator of Var(CV) exists in general, which bounds what can be claimed about uncertainty.

## Variables

```json
[
  {
    "name": "n",
    "meaning": "number of observations",
    "unit": "dimensionless count"
  },
  {
    "name": "K",
    "meaning": "number of folds",
    "unit": "dimensionless integer, K\\ge 2"
  },
  {
    "name": "\\mathcal{V}_k",
    "meaning": "index set of validation fold k",
    "unit": "set of indices"
  },
  {
    "name": "\\hat f^{(-k)}",
    "meaning": "model fitted without fold k",
    "unit": "depends on model class"
  },
  {
    "name": "\\mathcal{L}",
    "meaning": "loss function",
    "unit": "depends on target (e.g. squared error: y^2 units)"
  }
]
```

## Theoretical algorithm

- 1. Fix K and a partition of {1,...,n} into K disjoint folds of approximately equal size.
- 2. For k = 1,...,K: fit \hat f^{(-k)} on all observations not in \mathcal{V}_k.
- 3. Evaluate the chosen loss on the held-out fold \mathcal{V}_k and compute its mean L_k.
- 4. Aggregate: CV_K = (1/K) \sum_k L_k.
- 5. Optionally report the across-fold standard deviation s_K as a descriptive dispersion, noting it is not a valid standard error of CV_K.

## Numeric examples

```json
[
  {
    "setup": "n=100, K=5, squared-error loss, fold losses L_1..L_5 = 0.82, 0.91, 0.78, 0.88, 0.85.",
    "steps": "CV_5 = (0.82+0.91+0.78+0.88+0.85)/5 = 4.24/5 = 0.848. Sample sd of fold losses ≈ 0.0484.",
    "expected": "Estimated generalisation MSE ≈ 0.848; across-fold sd ≈ 0.048 (descriptive, not a standard error)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Estimating the Prediction Error of Complex Models", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Bishop, C. M.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/0-387-31073-8", "doi": "10.1007/0-387-31073-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://link.springer.com/book/10.1007/978-0-387-27609-7", "doi": "10.1007/978-0-387-27609-7", "status": "pending_verification"}
- {"title": "Cross-validation: what does it estimate and how well does it do it?", "authors": "Bates, Hastie, Tibshirani", "year": 2023, "doi": "10.1080/01621459.2023.2197686", "url": "https://doi.org/10.1080/01621459.2023.2197686", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "No unbiased estimator of the variance of K-fold cross-validation", "authors": "Bengio, Grandvalet", "year": 2004, "doi": "", "url": "https://www.jmlr.org/papers/v5/grandvalet04a.html", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "A study of cross-validation and bootstrap for accuracy estimation and model selection", "authors": "Kohavi", "year": 1995, "doi": "", "url": "https://www.ijcai.org/Proceedings/95-2/Papers/016.pdf", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Algorithmic stability and sanity-check bounds for leave-one-out cross-validation", "authors": "Kearns, Ron", "year": 1999, "doi": "10.1162/089976699300016304", "url": "https://doi.org/10.1162/089976699300016304", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\hat{R}_{CV} = \\frac{1}{K} \\sum_{k=1}^{K} L(\\mathcal{D}_{train}^{(k)}, \\mathcal{D}_{val}^{(k)})",
    "formula_name": "K-Fold Cross-Validation Estimator"
  },
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\widehat{\\mathrm{CV}}_K = \\frac{1}{K}\\sum_{k=1}^{K} \\frac{1}{|\\mathcal{V}_k|}\\sum_{i\\in\\mathcal{V}_k} \\mathcal{L}\\big(y_i,\\, \\hat f^{(-k)}(x_i)\\big)",
    "formula_name": "K-Fold Cross-Validation (generalization error estimator)"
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
      "qwen/qwen3.7-flash": "\\hat{r}_{cv}=frac{1}{k}sum_{k=1}^{k}l(\\mathcal{d}_{train}^{(k)}\\mathcal{d}_{val}^{(k)})",
      "anthropic/claude-haiku-5.5": "\\widehat{\\mathrm{cv}}_k=frac{1}{k}sum_{k=1}^{k}frac{1}{|\\mathcal{v}_k|}sum_{i\\in\\mathcal{v}_k}\\mathcal{l}\\big(y_i\\\\hatf^{(-k)}(x_i)\\big)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\hat{r}_{cv}$",
        "$\\mathcal{d}_{train}^{(k)}$",
        "$\\mathcal{d}_{val}^{(k)}$",
        "$k$",
        "$l$"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\hatf^{(-k)}",
        "\\mathcal{l}",
        "\\mathcal{v}_k",
        "k",
        "n"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/0-387-31073-8",
        "authors",
        "bishopc.m.",
        "doi",
        "estimatingthepredictionerrorofcomplexmodels",
        "https://link.springer.com/book/10.1007/978-0-387-27609-7",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1080/01621459.2023.2197686",
        "10.1162/089976699300016304",
        "astudyofcross-validationandbootstrapforaccuracyestimationandmodelselection",
        "nounbiasedestimatorofthevarianceofk-foldcross-validation"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Mean Error = (0.06+0.04+0.05+0.07+0.03)/5 = 0.05.",
      "anthropic/claude-haiku-5.5": "Estimated generalisation MSE ≈ 0.848; across-fold sd ≈ 0.048 (descriptive, not a standard error)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


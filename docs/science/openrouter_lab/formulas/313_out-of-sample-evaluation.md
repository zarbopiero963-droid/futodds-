# 313 — Out-of-Sample Evaluation (forward-chaining temporal holdout)

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\hat{\mathcal{M}}_{\text{OOS}} = \frac{1}{K}\sum_{j=1}^{K} \mathcal{M}\big(f_{\hat\theta_j}(\mathcal{D}_{\text{test},j}),\, y_{\text{test},j}\big),\qquad \hat\theta_j = \arg\min_{\theta}\sum_{t\in\mathcal{T}^{\text{train}}_j}\ell(f_\theta(x_t),y_t)
$$

## Derivation

Partition time indices into consecutive folds with training set $\mathcal{T}^{\text{train}}_j=\{1,\dots,t_j\}$ and test set $\mathcal{T}^{\text{test}}_j=\{t_j+h,\dots,t_j+h+w-1\}$, where h is a gap (embargo) and w the test width. Under the assumption that the data-generating process is stationary over the test window, the expected generalization error satisfies $\mathbb{E}[\mathcal{M}_{\text{OOS}}]\approx \mathbb{E}_{x,y}[\ell]$ with variance $\text{Var}(\hat{\mathcal{M}}_{\text{OOS}})\approx \frac{1}{K^2}\sum_j \sigma_j^2 + \text{cross-fold covariance}$. Using forward chaining avoids the optimistic bias of random K-fold because each test point is predicted only from its strict past, preserving the causal ordering used by the leakage test (slot 312).

## Variables

```json
[
  {
    "name": "M_OOS",
    "meaning": "Averaged out-of-sample metric across folds",
    "unit": "metric-dependent"
  },
  {
    "name": "K",
    "meaning": "Number of forward-chaining folds",
    "unit": "count (integer >= 1)"
  },
  {
    "name": "t_j",
    "meaning": "Last index of the training window in fold j",
    "unit": "time index"
  },
  {
    "name": "h",
    "meaning": "Embargo gap between train and test",
    "unit": "time steps (integer >= 0)"
  },
  {
    "name": "w",
    "meaning": "Test window width",
    "unit": "time steps"
  },
  {
    "name": "ell",
    "meaning": "Per-observation loss",
    "unit": "loss units"
  }
]
```

## Theoretical algorithm

- 1. Order observations strictly by time.
- 2. Choose K, embargo h, and test width w so that test windows tile the post-warm-up period.
- 3. For each fold j, fit theta_j only on indices up to t_j.
- 4. Predict on the test window and compute the per-fold metric.
- 5. Average across folds to obtain M_OOS.
- 6. Report the spread (standard error across folds) as the uncertainty estimate.

## Numeric examples

```json
[
  {
    "setup": "N=1000 observations, K=4, h=5, w=100, training windows starting at t_1=500, folds with test starts at 505, 605, 705, 805.",
    "steps": "Fold metrics M_1..M_4 = 0.42, 0.45, 0.40, 0.47; mean = 0.435; sample std = 0.0309; standard error = 0.0309/sqrt(4) = 0.0155.",
    "expected": "M_OOS = 0.435 +/- 0.016 (SE). The estimate is interpretable as a forward-looking generalization error with a quantified fold-to-fold spread."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Understanding Machine Learning: From Theory to Algorithms", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Shalev-Shwartz, S. & Ben-David, S.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/9781107588416", "doi": "10.1017/9781107588416", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Generalization Error Bounds for Random Forests", "doi": "", "status": "pending_verification"}
- {"title": "Biau, G. & Scornet, E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/15-AOS1378", "doi": "10.1214/15-AOS1378", "status": "pending_verification"}
- {"title": "A note on the validity of cross-validation for evaluating autoregressive time series prediction", "doi": "", "status": "pending_verification"}
- {"title": "Bergmeir, C., Benitez, J. M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.csda.2011.07.017", "doi": "10.1016/j.csda.2011.07.017", "status": "pending_verification"}
- {"title": "Time series cross-validation and leakage in forecasting", "doi": "", "status": "pending_verification"}
- {"title": "Bergmeir, C., Hyndman, R. J., Koo, B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.csda.2017.11.003", "doi": "10.1016/j.csda.2017.11.003", "status": "pending_verification"}
- {"title": "Advances in Financial Machine Learning (purging and embargo)", "doi": "", "status": "pending_verification"}
- {"title": "Lopez de Prado, M.", "doi": "", "status": "pending_verification"}
- {"title": "UNKNOWN", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\hat{\\mathcal{M}}_{\\text{OOS}} = \\frac{1}{K}\\sum_{j=1}^{K} \\mathcal{M}\\big(f_{\\hat\\theta_j}(\\mathcal{D}_{\\text{test},j}),\\, y_{\\text{test},j}\\big),\\qquad \\hat\\theta_j = \\arg\\min_{\\theta}\\sum_{t\\in\\mathcal{T}^{\\text{train}}_j}\\ell(f_\\theta(x_t),y_t)",
    "formula_name": "Out-of-Sample Evaluation (forward-chaining temporal holdout)"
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
      "qwen/qwen3.7-flash": "\\mathcal{r}_{\\text{oos}}=frac{1}{n_{\\text{test}}}sum_{i=1}^{n_{\\text{test}}}\\ell\\big(f(x_i)y_i\\big)\\quad\\text{withgeneralizationbound}\\mathcal{r}(f)\\leq\\mathcal{r}_{\\text{train}}(f)+\\sqrt{frac{d\\log(2n/\\delta)+\\log(2/\\delta)}{2n}}",
      "anthropic/claude-haiku-5.5": "\\hat{\\mathcal{m}}_{\\text{oos}}=frac{1}{k}sum_{j=1}^{k}\\mathcal{m}\\big(f_{\\hat\\theta_j}(\\mathcal{d}_{\\text{test}j})\\y_{\\text{test}j}\\big)\\qquad\\hat\\theta_j=\\arg\\min_{\\theta}sum_{t\\in\\mathcal{t}^{\\text{train}}_j}\\ell(f_\\theta(x_t)y_t)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\delta",
        "\\ell",
        "d",
        "f",
        "n_test"
      ],
      "anthropic/claude-haiku-5.5": [
        "ell",
        "h",
        "k",
        "m_oos",
        "t_j",
        "w"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1017/9781107588416",
        "10.1214/15-aos1378",
        "authors",
        "biaug.&scornete.",
        "doi",
        "generalizationerrorboundsforrandomforests",
        "https://doi.org/10.1017/9781107588416",
        "https://doi.org/10.1214/15-aos1378",
        "shalev-shwartzs.&ben-davids.",
        "title",
        "understandingmachinelearning:fromtheorytoalgorithms",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1016/j.csda.2011.07.017",
        "10.1016/j.csda.2017.11.003",
        "advancesinfinancialmachinelearning(purgingandembargo)",
        "anoteonthevalidityofcross-validationforevaluatingautoregressivetimeseriesprediction",
        "authors",
        "bergmeirc.benitezj.m.",
        "bergmeirc.hyndmanr.j.koob.",
        "doi",
        "https://doi.org/10.1016/j.csda.2011.07.017",
        "https://doi.org/10.1016/j.csda.2017.11.003",
        "lopezdepradom.",
        "timeseriescross-validationandleakageinforecasting",
        "title",
        "unknown",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "OOS Log-Loss = 0.684 ± 0.018 (95% CI). Baseline naive model = 0.712. Improvement significant (p<0.01).",
      "anthropic/claude-haiku-5.5": "M_OOS = 0.435 +/- 0.016 (SE). The estimate is interpretable as a forward-looking generalization error with a quantified fold-to-fold spread."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


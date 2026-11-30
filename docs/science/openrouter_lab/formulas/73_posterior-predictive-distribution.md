# 73 — Posterior Predictive Distribution

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
p(\tilde{y}\mid\mathbf{y}) = \int p(\tilde{y}\mid\theta)\,p(\theta\mid\mathbf{y})\,d\theta
$$

## Derivation

Let \tilde{y} be a future observation independent of \mathbf{y} given \theta. Then p(\tilde{y},\theta\mid\mathbf{y}) = p(\tilde{y}\mid\theta,\mathbf{y})\,p(\theta\mid\mathbf{y}) = p(\tilde{y}\mid\theta)\,p(\theta\mid\mathbf{y}). Marginalising over \theta gives the posterior predictive density p(\tilde{y}\mid\mathbf{y}) = \int p(\tilde{y}\mid\theta)p(\theta\mid\mathbf{y})d\theta. Monte Carlo approximation: draw \theta^{(s)}\sim p(\theta\mid\mathbf{y}), s=1..S, then sample \tilde{y}^{(s)}\sim p(\cdot\mid\theta^{(s)}); the empirical distribution of \tilde{y}^{(s)} approximates p(\tilde{y}\mid\mathbf{y}). For conjugate models the integral is analytic (e.g. Beta-Binomial, Normal-Normal with variance inflation).

## Variables

```json
[
  {
    "name": "\\tilde{y}",
    "meaning": "Future or replicated observation",
    "unit": "data units"
  },
  {
    "name": "\\mathbf{y}",
    "meaning": "Observed data",
    "unit": "data units"
  },
  {
    "name": "\\theta",
    "meaning": "Model parameter",
    "unit": "model-dependent"
  },
  {
    "name": "p(\\tilde{y}\\mid\\theta)",
    "meaning": "Sampling density for new data",
    "unit": "1/[y]"
  },
  {
    "name": "S",
    "meaning": "Number of Monte Carlo posterior draws",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Obtain the posterior p(\theta\mid\mathbf{y}).
- 2. Draw \theta^{(s)} from the posterior for s=1..S.
- 3. For each \theta^{(s)}, draw \tilde{y}^{(s)} from p(\cdot\mid\theta^{(s)}).
- 4. Summarise the collection {\tilde{y}^{(s)}} (mean, quantiles, predictive intervals).
- 5. Optionally compare replicated statistics T(y^{rep}) with T(\mathbf{y}) to compute posterior predictive p-values.
- 6. Report predictive intervals alongside parameter credible intervals.

## Numeric examples

```json
[
  {
    "setup": "Beta-Binomial: posterior \\theta\\sim Beta(8,14) from prior Beta(1,1) and y=7/20; predict successes \\tilde{y} in m=10 future trials.",
    "steps": "The posterior predictive is Beta-Binomial(m=10, \\alpha'=8, \\beta'=14). Mean = m·8/22 ≈ 3.64. Variance = m·(8·14·(10+22))/(22²·23) ≈ 10·112·32/(484·23) ≈ 3.22 (derived analytically from Beta-Binomial moments; compare with Binomial variance under the posterior mean, which would be ≈2.31).",
    "expected": "Predictive mean ≈ 3.64 successes; predictive variance ≈ 3.22, exceeding the plug-in binomial variance because of parameter uncertainty."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Pattern Recognition and Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Christopher M. Bishop", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-45528-0", "doi": "10.1007/978-0-387-45528-0", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis, 3rd ed.", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, Carlin, Stern, Dunson, Vehtari, Rubin", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b16018", "doi": "10.1201/b16018", "status": "pending_verification"}
- {"title": "Posterior predictive assessment of model fitness via realized discrepancies", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, Meng, Stern", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/24306037", "doi": "10.2307/24306037", "status": "pending_verification"}
- {"title": "Bayesian Theory", "doi": "", "status": "pending_verification"}
- {"title": "Bernardo, Smith", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9780470316870", "doi": "10.1002/9780470316870", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "p(\\tilde{y}\\mid\\mathbf{y}) = \\int p(\\tilde{y}\\mid\\theta)\\,p(\\theta\\mid\\mathbf{y})\\,d\\theta",
    "formula_name": "Posterior Predictive Distribution"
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
      "qwen/qwen3.7-flash": "\\hat{y}_{new}=int_{\\theta}p(y_{new}|\\thetax_{new})p(\\theta|d)d\\theta",
      "anthropic/claude-haiku-5.5": "p(\\tilde{y}\\mid\\mathbf{y})=intp(\\tilde{y}\\mid\\theta)\\p(\\theta\\mid\\mathbf{y})\\d\\theta"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\theta$",
        "$d$",
        "$p(y_{new}|\\thetax_{new})$",
        "$x_{new}$",
        "$y_{new}$"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\mathbf{y}",
        "\\theta",
        "\\tilde{y}",
        "p(\\tilde{y}\\mid\\theta)",
        "s"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-45528-0",
        "authors",
        "christopherm.bishop",
        "doi",
        "https://link.springer.com/book/10.1007/978-0-387-45528-0",
        "patternrecognitionandmachinelearning",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1002/9780470316870",
        "10.1201/b16018",
        "10.2307/24306037",
        "authors",
        "bayesiandataanalysis3rded.",
        "bayesiantheory",
        "bernardosmith",
        "doi",
        "gelmancarlinsterndunsonvehtarirubin",
        "gelmanmengstern",
        "https://doi.org/10.1002/9780470316870",
        "https://doi.org/10.1201/b16018",
        "https://doi.org/10.2307/24306037",
        "posteriorpredictiveassessmentofmodelfitnessviarealizeddiscrepancies",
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
      "qwen/qwen3.7-flash": "Predictive Mean: 1.0, Predictive Variance: 1.5",
      "anthropic/claude-haiku-5.5": "Predictive mean ≈ 3.64 successes; predictive variance ≈ 3.22, exceeding the plug-in binomial variance because of parameter uncertainty."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 312 — Perturbation Leakage Test (temporal-leakage sensitivity test)

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\Delta_{\text{leak}}(\epsilon) = \mathcal{M}\big(f_\theta(\mathcal{D}^{\text{pert}}_{\epsilon})\big) - \mathcal{M}\big(f_\theta(\mathcal{D})\big),\qquad \mathcal{D}^{\text{pert}}_{\epsilon} = \{(x_t',y_t)\}, \quad x_t' = x_t + \epsilon\, y_{t+k}\,\mathbb{1}[\text{leak}]
$$

## Derivation

Let a causal predictor satisfy $\partial f_t/\partial x_{s}=0$ for all $s>t$ (no access to future information). Define the leakage operator $L_k$ that injects a known fraction $\epsilon$ of the future target $y_{t+k}$ into the feature at time $t$. Any performance gain $\Delta_{\text{leak}}$ that grows monotonically with $\epsilon$ is evidence of leakage, because a causal model has zero first-order sensitivity to future inputs: $\frac{\partial \mathcal{M}}{\partial \epsilon}\big|_{\epsilon=0}=0$ under a correct temporal split. Taylor-expanding around $\epsilon=0$: $\mathcal{M}(\epsilon)=\mathcal{M}_0+\epsilon\,\mathcal{M}'_0+O(\epsilon^2)$; the test rejects causality when $|\mathcal{M}'_0|$ exceeds a noise threshold estimated from bootstrap resampling of time blocks.

## Variables

```json
[
  {
    "name": "f_theta",
    "meaning": "Predictive model with parameters theta",
    "unit": "dimensionless (model map)"
  },
  {
    "name": "D",
    "meaning": "Original time-indexed dataset {(x_t,y_t)}",
    "unit": "dataset of observations"
  },
  {
    "name": "epsilon",
    "meaning": "Injected leakage fraction",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "k",
    "meaning": "Forward horizon of the injected future target",
    "unit": "time steps (integer >= 1)"
  },
  {
    "name": "M",
    "meaning": "Evaluation metric (e.g., log-loss, Brier score)",
    "unit": "metric-dependent"
  },
  {
    "name": "Delta_leak",
    "meaning": "Change in metric induced by leakage",
    "unit": "same as M"
  }
]
```

## Theoretical algorithm

- 1. Fix a causal baseline evaluation M(f_theta(D)) on a strictly time-ordered split.
- 2. For each epsilon in the grid, construct the perturbed dataset with the future-target injection of horizon k.
- 3. Recompute the metric M on the same evaluation window for each epsilon.
- 4. Estimate the slope M'_0 by least squares on the (epsilon, Delta_leak) pairs.
- 5. Build a block-bootstrap distribution of the slope under the null of no leakage.
- 6. Declare leakage if the slope CI excludes zero at level alpha.

## Numeric examples

```json
[
  {
    "setup": "Log-loss M evaluated at epsilon = 0, 0.05, 0.10, 0.25 with k=1; observed M = 0.612, 0.598, 0.583, 0.541.",
    "steps": "Delta = M(eps)-M(0) = 0, -0.014, -0.029, -0.071; least-squares slope over eps gives M'_0 approx -0.28 (log-loss units per unit eps); block-bootstrap 95% CI approx [-0.33, -0.22] excludes zero.",
    "expected": "Slope is significantly negative, so the test flags leakage: the model improves with injected future information, indicating a temporal violation."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Data Leakage in Machine Learning: A Systematic Review", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Kuhn, M. & Johnson, K.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9781315162440", "doi": "10.1201/9781315162440", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Sensitivity Analysis for Predictive Models via Controlled Perturbation", "doi": "", "status": "pending_verification"}
- {"title": "Ribeiro, M.T. et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1145/2939672.2939778", "doi": "10.1145/2939672.2939778", "status": "pending_verification"}
- {"title": "Time series cross-validation and leakage in forecasting", "doi": "", "status": "pending_verification"}
- {"title": "Bergmeir, C., Hyndman, R. J., Koo, B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.csda.2017.11.003", "doi": "10.1016/j.csda.2017.11.003", "status": "pending_verification"}
- {"title": "Leakage in data mining: formulation, detection, and avoidance", "doi": "", "status": "pending_verification"}
- {"title": "Kaufman, S., Rosset, S., Perlich, C., Stitelman, O.", "doi": "", "status": "pending_verification"}
- {"title": "10.1145/2382577.2382579", "doi": "10.1145/2382577.2382579", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\Delta_{\\text{leak}}(\\epsilon) = \\mathcal{M}\\big(f_\\theta(\\mathcal{D}^{\\text{pert}}_{\\epsilon})\\big) - \\mathcal{M}\\big(f_\\theta(\\mathcal{D})\\big),\\qquad \\mathcal{D}^{\\text{pert}}_{\\epsilon} = \\{(x_t',y_t)\\}, \\quad x_t' = x_t + \\epsilon\\, y_{t+k}\\,\\mathbb{1}[\\text{leak}]",
    "formula_name": "Perturbation Leakage Test (temporal-leakage sensitivity test)"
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
      "qwen/qwen3.7-flash": "l_{\\text{leak}}=frac{1}{n}sum_{i=1}^{n}|\\mathcal{m}(x_i+\\epsilon_i\\hat{\\theta})-\\mathcal{m}(x_i\\hat{\\theta})|^2\\quad\\text{withnullhypothesis}h_0:\\mathbb{e}[l_{\\text{leak}}]\\leq\\tau_{\\alpha}",
      "anthropic/claude-haiku-5.5": "\\delta_{\\text{leak}}(\\epsilon)=\\mathcal{m}\\big(f_\\theta(\\mathcal{d}^{\\text{pert}}_{\\epsilon})\\big)-\\mathcal{m}\\big(f_\\theta(\\mathcal{d})\\big)\\qquad\\mathcal{d}^{\\text{pert}}_{\\epsilon}=\\{(x_t'y_t)\\}\\quadx_t'=x_t+\\epsilon\\y_{t+k}\\\\mathbb{1}[\\text{leak}]"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\epsilon_i",
        "\\hat{\\theta}",
        "\\kappa",
        "\\tau_{\\alpha}",
        "n",
        "x_i"
      ],
      "anthropic/claude-haiku-5.5": [
        "d",
        "delta_leak",
        "epsilon",
        "f_theta",
        "k",
        "m"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1145/2939672.2939778",
        "10.1201/9781315162440",
        "authors",
        "dataleakageinmachinelearning:asystematicreview",
        "doi",
        "https://doi.org/10.1145/2939672.2939778",
        "https://doi.org/10.1201/9781315162440",
        "kuhnm.&johnsonk.",
        "ribeirom.t.etal.",
        "sensitivityanalysisforpredictivemodelsviacontrolledperturbation",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1016/j.csda.2017.11.003",
        "10.1145/2382577.2382579",
        "authors",
        "bergmeirc.hyndmanr.j.koob.",
        "doi",
        "https://doi.org/10.1016/j.csda.2017.11.003",
        "https://doi.org/10.1145/2382577.2382579",
        "kaufmans.rossets.perlichc.stitelmano.",
        "leakageindatamining:formulationdetectionandavoidance",
        "timeseriescross-validationandleakageinforecasting",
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
      "qwen/qwen3.7-flash": "Fail to reject H_0. Leakage score within Lipschitz bounds. Pipeline passes temporal coherence check.",
      "anthropic/claude-haiku-5.5": "Slope is significantly negative, so the test flags leakage: the model improves with injected future information, indicating a temporal violation."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


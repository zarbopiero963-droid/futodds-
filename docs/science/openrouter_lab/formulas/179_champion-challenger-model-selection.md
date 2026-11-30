# 179 — Champion/Challenger Model Selection (sequential out-of-sample comparison with a deployment rule)

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\Delta_t = \frac{1}{|\mathcal{T}_t|}\sum_{i\in\mathcal{T}_t}\big[L(y_i,\hat f^{\text{ch}}(x_i)) - L(y_i,\hat f^{\text{ch}ampion}(x_i))\big], \qquad \text{promote challenger iff } \frac{\bar\Delta_t}{\widehat{SE}(\bar\Delta_t)} < -z_{1-\alpha}
$$

## Derivation

Let the champion $\hat f_C$ be the incumbent model and challenger $\hat f_H$ a candidate, both evaluated on a held-out evaluation window $\mathcal{T}$ disjoint from training. Define per-observation loss differential $d_i = L(y_i,\hat f_H(x_i)) - L(y_i,\hat f_C(x_i))$. Under stationarity and weak dependence, the sample mean $\bar d = n^{-1}\sum d_i$ satisfies a central limit theorem $\sqrt{n}(\bar d - \mu_d)\Rightarrow N(0,\sigma_d^2)$ with $\sigma_d^2$ estimated by a HAC estimator $\hat\sigma_d^2 = \sum_{|h|\le B} w_h \hat\gamma_h$ (Newey-West weights $w_h=1-|h|/(B+1)$). Testing $H_0:\mu_d\ge 0$ (challenger no better) against $H_1:\mu_d<0$ gives the one-sided statistic $t=\sqrt{n}\bar d/\hat\sigma_d$. The Diebold-Mariano (1995) test has this form; Giacomini and White (2006) extend it to conditional predictive ability. Promotion occurs only if $t<-z_{1-\alpha}$ and any operational constraints are satisfied.

## Variables

```json
[
  {
    "name": "C, H",
    "meaning": "champion (incumbent) and challenger models",
    "unit": "dimensionless (labels)"
  },
  {
    "name": "L(y, hat y)",
    "meaning": "loss function, e.g. squared error or negative log-likelihood",
    "unit": "loss units (e.g. nats or squared target units)"
  },
  {
    "name": "d_i",
    "meaning": "loss differential for observation i",
    "unit": "loss units"
  },
  {
    "name": "mathcal T_t",
    "meaning": "out-of-sample evaluation window at time t",
    "unit": "count of observations"
  },
  {
    "name": "hat sigma_d^2",
    "meaning": "long-run variance of loss differential",
    "unit": "(loss units)^2"
  },
  {
    "name": "alpha",
    "meaning": "significance level for promotion",
    "unit": "probability"
  },
  {
    "name": "z_{1-alpha}",
    "meaning": "standard normal quantile",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Fix the champion model and the challenger model trained only on data preceding the evaluation window.
- 2. Generate out-of-sample predictions for both models on the evaluation window T_t.
- 3. Compute the loss differentials d_i for all evaluation observations.
- 4. Estimate mean differential bar d and HAC long-run variance hat sigma_d^2 with bandwidth B.
- 5. Compute t = sqrt(n) bar d / hat sigma_d and compare with the critical value -z_{1-alpha}.
- 6. Promote the challenger only if the test rejects and the practical margin delta is exceeded; otherwise retain champion.
- 7. Log all decisions and the evaluation window so the process is auditable and repeatable.

## Numeric examples

```json
[
  {
    "setup": "Evaluation window n = 250; mean squared-error differential bar d = -0.12 (challenger better), HAC long-run standard deviation hat sigma_d = 0.80; alpha = 0.05 one-sided, z = 1.645.",
    "steps": "t = sqrt(250) * (-0.12) / 0.80 = 15.811 * (-0.15) = -2.37. Compare with -1.645.",
    "expected": "t = -2.37 < -1.645, so the test rejects H0 at 5% and the challenger may be promoted, provided the practical margin (e.g. |bar d| >= delta) is also met."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Comparing Predictive Accuracy", "authors": "Diebold, F.X. and Mariano, R.S.", "year": 1995, "doi": "10.1080/07350015.1995.10524599", "url": "https://doi.org/10.1080/07350015.1995.10524599", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Tests of Conditional Predictive Ability", "authors": "Giacomini, R. and White, H.", "year": 2006, "doi": "10.1111/j.1468-0262.2006.00718.x", "url": "https://doi.org/10.1111/j.1468-0262.2006.00718.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Model Confidence Set", "authors": "Hansen, P.R., Lunde, A. and Nason, J.M.", "year": 2011, "doi": "10.3982/ECTA5771", "url": "https://doi.org/10.3982/ECTA5771", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix", "authors": "Newey, W.K. and West, K.D.", "year": 1987, "doi": "10.2307/1913610", "url": "https://doi.org/10.2307/1913610", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\Delta_t = \\frac{1}{|\\mathcal{T}_t|}\\sum_{i\\in\\mathcal{T}_t}\\big[L(y_i,\\hat f^{\\text{ch}}(x_i)) - L(y_i,\\hat f^{\\text{ch}ampion}(x_i))\\big], \\qquad \\text{promote challenger iff } \\frac{\\bar\\Delta_t}{\\widehat{SE}(\\bar\\Delta_t)} < -z_{1-\\alpha}",
    "formula_name": "Champion/Challenger Model Selection (sequential out-of-sample comparison with a deployment rule)"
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
      "qwen/qwen3.7-flash": "dm_t=frac{\\bar{d}}{\\sqrt{\\widehat{var}(\\bar{d})}}\\quad\\bar{d}=frac{1}{t}sum_{t=1}^td_t\\quadd_t=f(y_t\\hat{y}_{tc})-f(y_t\\hat{y}_{th})",
      "anthropic/claude-haiku-5.5": "\\delta_t=frac{1}{|\\mathcal{t}_t|}sum_{i\\in\\mathcal{t}_t}\\big[l(y_i\\hatf^{\\text{ch}}(x_i))-l(y_i\\hatf^{\\text{ch}ampion}(x_i))\\big]\\qquad\\text{promotechallengeriff}frac{\\bar\\delta_t}{\\widehat{se}(\\bar\\delta_t)}<-z_{1-\\alpha}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\bar{d}",
        "\\hat{y}_{tc}\\hat{y}_{th}",
        "d_t",
        "f(*)",
        "t",
        "y_t"
      ],
      "anthropic/claude-haiku-5.5": [
        "alpha",
        "ch",
        "d_i",
        "hatsigma_d^2",
        "l(yhaty)",
        "mathcalt_t",
        "z_{1-alpha}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "anthropic/claude-haiku-5.5": [
        "10.1080/07350015.1995.10524599",
        "10.1111/j.1468-0262.2006.00718.x",
        "10.2307/1913610",
        "10.3982/ecta5771"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "|1.565| < 1.96. Fail to reject H_0. Champion retains status. Challenger not promoted.",
      "anthropic/claude-haiku-5.5": "t = -2.37 < -1.645, so the test rejects H0 at 5% and the challenger may be promoted, provided the practical margin (e.g. |bar d| >= delta) is also met."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


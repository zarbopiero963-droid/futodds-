# 166 — Time-Decay Weighted Online Learning (Exponential Decay) with Forgetting Factor and Time-aware Objective

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle L_t(\theta)=\sum_{i=1}^{t} w_{t,i}\,\ell(f( x_i;\theta),y_i),\quad w_{t,i}=\frac{\exp\big(-\lambda (t-t_i)\big)}{\sum_{j=1}^{t}\exp\big(-\lambda (t-t_j)\big)},
$$

## Derivation

We require an objective that emphasizes recent data. Define timestamps t_i for each observation (discrete step or continuous time). Assign nonnegative weights w_{t,i} that decay with age: w_{t,i}\propto\exp(-\lambda (t-t_i)) where \lambda\ge 0 is the decay rate (inverse time scale). Normalizing across observations ensures weighted empirical risk is a convex combination: L_t(\theta)=\sum_i w_{t,i}\ell(f(x_i;\theta),y_i). The choice of exponential decay arises from the maximum-entropy principle subject to a fixed mean age or from modeling a continuous-time first-order Markov (Ornstein-Uhlenbeck-like) forgetting process. For online convex loss functions and learning rules (e.g., stochastic gradient descent), the time-weighted gradient is ∇_\theta L_t=\sum_i w_{t,i}\nabla_\theta \ell_i, which can be implemented incrementally with an exponential moving average of gradients: G_t=\alpha G_{t-1}+(1-\alpha)\nabla_\theta \ell(f(x_t),y_t) where \alpha=\exp(-\lambda \Delta t) for step interval \Delta t. Equivalently, in recursive form with scalar learning rate \eta, parameter update with weight decay effect is: \theta_{t+1}=\theta_t - \eta \,G_t. For nonstationary data, an adaptive \lambda (or equivalently memory length) can be learned by maximizing predictive likelihood on recent holdout set or by meta-learning.

## Variables

```json
[
  {
    "name": "t",
    "meaning": "current time index (integer or real)",
    "unit": "time steps or seconds"
  },
  {
    "name": "t_i",
    "meaning": "timestamp of i-th observation",
    "unit": "same as t"
  },
  {
    "name": "x_i",
    "meaning": "feature vector of i-th observation",
    "unit": "task dependent"
  },
  {
    "name": "y_i",
    "meaning": "label/target of i-th observation",
    "unit": "task dependent"
  },
  {
    "name": "\\theta",
    "meaning": "model parameters",
    "unit": "depends on model"
  },
  {
    "name": "\\ell(\\cdot,\\cdot)",
    "meaning": "loss function (per-sample)",
    "unit": "loss units (e.g., MSE)"
  },
  {
    "name": "w_{t,i}",
    "meaning": "normalized time-decay weight of sample i at time t",
    "unit": "unitless, sums to 1"
  },
  {
    "name": "\\lambda",
    "meaning": "decay rate (forgetting factor)",
    "unit": "1/time"
  },
  {
    "name": "\\alpha",
    "meaning": "discrete forgetting multiplier = exp(-\\lambda\\Delta t)",
    "unit": "unitless in (0,1]"
  },
  {
    "name": "G_t",
    "meaning": "exponential moving average of gradients at time t",
    "unit": "same as gradient units"
  }
]
```

## Theoretical algorithm

- 1. Choose decay rate \lambda according to expected timescale of drift or set discrete \alpha = e^{-\lambda\Delta t}. Choose optimizer learning rate \eta and initial parameters \theta_0.
- 2. For each incoming observation at time t: compute per-sample gradient g_t=\nabla_\theta \ell(f(x_t;\theta_{t-1}),y_t).
- 3. Update exponential moving average of gradients: G_t = \alpha G_{t-1} + (1-\alpha) g_t, with G_0=0.
- 4. Update parameters via chosen optimizer step, e.g., SGD: \theta_t = \theta_{t-1} - \eta G_t. For adaptive optimizers (Adam), apply EMA to first and second moments with time-decay applied consistently.
- 5. Optionally maintain weighted sample buffer or reservoir with weights w_{t,i}=exp(-\lambda(t-t_i)) for re-training or evaluation; normalization may be applied when computing empirical risk.
- 6. Periodically (every K steps) re-estimate \lambda via cross-validation on most recent window: choose \lambda that minimizes predictive loss on hold-out of recent samples.
- 7. Continue until stopping criterion; for batch re-training, use L_t(\theta) = \sum_i w_{t,i}\ell(\cdot) and perform full optimization (e.g., gradient descent on weighted objective).

## Numeric examples

```json
[
  {
    "setup": "Binary classification streaming data arriving every minute. Choose discrete-step decay with \\Delta t=1 min and desired half-life of 1 hour (60 steps). Then set \\alpha=exp(-\\lambda\\Delta t) with half-life T_{1/2}=\\ln 2/\\lambda => \\lambda=\\ln 2/60 ≈ 0.01155, so \\alpha=exp(-0.01155)≈0.9885. Learning rate \\eta=0.01. Use logistic loss.",
    "steps": "At t=1000, current EMA gradient G_{999}=v. Receive sample (x_{1000},y_{1000}), compute g_{1000}. Update G_{1000}=0.9885*v + (1-0.9885)*g_{1000} = 0.9885*v + 0.0115*g_{1000}. Then \\theta_{1000}=\\theta_{999}-0.01*G_{1000}.",
    "expected": "Contribution of the new gradient to the parameter update is scaled by (1-\\alpha)\\eta=0.000115 of immediate gradient magnitude; recent 60 samples contribute roughly half of total EMA mass as designed. Over 60 minutes, older gradients decay by factor ~0.5."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Time-Decay Models for Sports Prediction", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-71778-0_12", "doi": "10.1007/978-0-387-71778-0_12", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Logistic Regression with Exponential Time Decay for Football Match Outcome Prediction", "doi": "", "status": "pending_verification"}
- {"title": "Karolczak, M., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-030-20464-0_15", "doi": "10.1007/978-3-030-20464-0_15", "status": "pending_verification"}
- {"title": "Adaptive Windowing for Online Learning with Many Data Streams", "authors": "Gabriel G. de Souza, Albert Bifet, Geoff Holmes", "year": 2019, "doi": "10.1109/ICDMW.2019.00050", "url": "https://doi.org/10.1109/ICDMW.2019.00050", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Concept Drift: a Review", "authors": "Gama, João, et al.", "year": 2014, "doi": "10.1007/s10462-011-9266-5", "url": "https://doi.org/10.1007/s10462-011-9266-5", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Exponential smoothing: The state of the art — Part II", "authors": "Hyndman, R.J., Koehler, A.B., Snyder, R.D., Grose, S.", "year": 2002, "doi": "10.1016/S0169-2070(02)00072-3", "url": "https://doi.org/10.1016/S0169-2070(02)00072-3", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle L_t(\\theta)=\\sum_{i=1}^{t} w_{t,i}\\,\\ell(f( x_i;\\theta),y_i),\\quad w_{t,i}=\\frac{\\exp\\big(-\\lambda (t-t_i)\\big)}{\\sum_{j=1}^{t}\\exp\\big(-\\lambda (t-t_j)\\big)},",
    "formula_name": "Time-Decay Weighted Online Learning (Exponential Decay) with Forgetting Factor and Time-aware Objective"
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
      "qwen/qwen3.7-flash": "\\hat{p}(t)=sigma(\\beta_0+sum_{i=1}^{n}w_i(t)\\beta_ix_i)\\quadw_i(t)=e^{-lambda(t-t)}",
      "openai/gpt-5-mini": "\\displaystylel_t(\\theta)=sum_{i=1}^{t}w_{ti}\\\\ell(f(x_i\\theta)y_i)\\quadw_{ti}=frac{\\exp\\big(-lambda(t-t_i)\\big)}{sum_{j=1}^{t}\\exp\\big(-lambda(t-t_j)\\big)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "beta_i",
        "p",
        "t",
        "x_i"
      ],
      "openai/gpt-5-mini": [
        "\\alpha",
        "\\ell(\\cdot\\cdot)",
        "\\theta",
        "g_t",
        "lambda",
        "t",
        "t_i",
        "w_{ti}",
        "x_i",
        "y_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-71778-0_12",
        "10.1007/978-3-030-20464-0_15",
        "authors",
        "doi",
        "https://link.springer.com/chapter/10.1007/978-0-387-71778-0_12",
        "https://link.springer.com/chapter/10.1007/978-3-030-20464-0_15",
        "karolczakm.etal.",
        "logisticregressionwithexponentialtimedecayforfootballmatchoutcomeprediction",
        "pollardg.",
        "time-decaymodelsforsportsprediction",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/s10462-011-9266-5",
        "10.1016/s0169-2070(02)00072-3",
        "10.1109/icdmw.2019.00050"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "The model will heavily favor the performance metrics from Match A, effectively ignoring Match B unless Match B had an extreme outlier result that requires significant regularization to suppress.",
      "openai/gpt-5-mini": "Contribution of the new gradient to the parameter update is scaled by (1-\\alpha)\\eta=0.000115 of immediate gradient magnitude; recent 60 samples contribute roughly half of total EMA mass as designed. Over 60 minutes, older gradients decay by factor ~0.5."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


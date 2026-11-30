# I32 — Chaos Index

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\mathrm{CI}(t;\,W,\tau,\alpha)=\;\frac{1}{\mathcal{N}}\;\sum_{i=1}^{n}\;\Big|\,\Delta_{\tau}x_i(t)\,\Big|^{\alpha}\;\exp\!\left(-\frac{|\Delta_{\tau}x_i(t)|}{W}\right),\\[6pt]
\text{with }\Delta_{\tau}x_i(t)=x_i(t)-x_i(t-\tau),\quad \mathcal{N}=\sum_{i=1}^n w_i,\quad w_i=\exp\!\left(-\frac{|\mu_i|}{W}\right).
$$

## Derivation

1. Start with a multivariate time series x_i(t) for i=1\ldots n. Measures of local unpredictability are functions of finite increments \Delta_{\tau}x_i(t).\\
2. To capture both magnitude and frequency of abrupt changes, consider a power transform |\Delta_{\tau}x|^{\alpha} (0<\alpha\le 2). This is common in volatility and heavy-tail modelling (e.g. fractional moments).\\
3. To downweight extremely large but rare shocks that could dominate simple moments, introduce an exponential damping factor exp(-|\Delta_{\tau}x|/W) with scale W>0. This yields a bounded contribution per component.\\
4. Aggregate across components with normalization \mathcal{N} to produce an index invariant to series count. We may choose component weights w_i to reflect base activity: w_i=exp(-|\mu_i|/W) where \mu_i=E_{t'}[\Delta_{\tau}x_i(t')] or another baseline; this reduces influence of inherently volatile series.\\
5. Thus the Chaos Index is the normalized sum in the equation above. If a univariate series is used (n=1) weights reduce to 1 and CI reduces to the single-term expression.

## Variables

```json
[
  {
    "name": "CI(t;W,\\tau,\\alpha)",
    "meaning": "Chaos Index at time t given parameters",
    "unit": "dimensionless"
  },
  {
    "name": "x_i(t)",
    "meaning": "time series (i-th component) — e.g., possession, win probability, event count",
    "unit": "variable-specific (e.g., probability in [0,1], counts)"
  },
  {
    "name": "\\Delta_{\\tau}x_i(t)",
    "meaning": "increment over lag \\tau: x_i(t)-x_i(t-\\tau)",
    "unit": "same as x_i"
  },
  {
    "name": "\\tau",
    "meaning": "lag interval for finite difference",
    "unit": "seconds or play-time units"
  },
  {
    "name": "\\alpha",
    "meaning": "power moment exponent (sensitivity to jump magnitude)",
    "unit": "dimensionless"
  },
  {
    "name": "W",
    "meaning": "exponential damping scale for increments",
    "unit": "same as x_i"
  },
  {
    "name": "n",
    "meaning": "number of components in multivariate series",
    "unit": "count"
  },
  {
    "name": "\\mu_i",
    "meaning": "baseline (expected) increment for series i over \\tau",
    "unit": "same as x_i"
  },
  {
    "name": "w_i",
    "meaning": "component weight for aggregation",
    "unit": "dimensionless"
  },
  {
    "name": "\\mathcal{N}",
    "meaning": "normalizing constant: sum of weights",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Select the set of component time series {x_i(t)} and a lag \tau appropriate to the dynamics of interest.
- 2. For each series compute increments \Delta_{\tau}x_i(t)=x_i(t)-x_i(t-\tau) over the analysis window.
- 3. Estimate baseline increments \mu_i as the sample mean of \Delta_{\tau}x_i over a historical window (or set \mu_i=0 if no baseline).
- 4. Choose hyperparameters \alpha and W. A recommended heuristic: W=median(|\Delta_{\tau}x_i|) aggregated across i; \alpha in [1,2] for sensitivity to magnitude.
- 5. Compute component weights w_i=\exp(-|\mu_i|/W) or alternative weights; compute normalization \mathcal{N}=\sum_i w_i.
- 6. Compute the per-component shaped contribution |\Delta_{\tau}x_i|^{\alpha}\exp(-|\Delta_{\tau}x_i|/W).
- 7. Aggregate CI(t) = (1/\mathcal{N}) \sum_i contribution_i.
- 8. Optionally smooth CI(t) with a short window (e.g., exponential moving average) for visualization; report raw and smoothed indices.

## Numeric examples

```json
[
  {
    "setup": "Univariate case n=1: x(t) is live win probability in [0,1], sampled every 10s. At time t, x(t)=0.60 and x(t-\\tau)=0.55 with \\tau=10s. Choose \\alpha=1.5, W=0.08.",
    "steps": "\\Delta_{\\tau}x=0.05. Compute |\\Delta|^{\\alpha}=0.05^{1.5}=0.05^{1}\\cdot0.05^{0.5}=0.05\\cdot0.2236068=0.01118034. Exponential damping exp(-|\\Delta|/W)=exp(-0.05/0.08)=exp(-0.625)=0.5352614. Product=0.01118034*0.5352614=0.005984. Normalization \\mathcal{N}=1 so CI=0.005984 (dimensionless).",
    "expected": "CI\\approx6.0\\times10^{-3}. Interpretable as low local chaos; larger jump or smaller W would increase CI."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Heavy-Tailed Distributions and Robust Estimation", "authors": "R. Cont and P. Tankov", "year": 2004, "doi": "10.1007/978-3-540-37693-7", "url": "https://doi.org/10.1007/978-3-540-37693-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Multiscale measures of volatility and jump-robust volatility estimation", "authors": "P. Andersen, T. Bollerslev, F.X. Diebold", "year": 2007, "doi": "10.1016/j.jbankfin.2006.07.009", "url": "https://doi.org/10.1016/j.jbankfin.2006.07.009", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Entropy and information in nonlinear dynamical systems", "authors": "P. Grassberger and I. Procaccia", "year": 1983, "doi": "10.1016/0167-2789(83)90138-7", "url": "https://doi.org/10.1016/0167-2789(83)90138-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\mathrm{CI}(t;\\,W,\\tau,\\alpha)=\\;\\frac{1}{\\mathcal{N}}\\;\\sum_{i=1}^{n}\\;\\Big|\\,\\Delta_{\\tau}x_i(t)\\,\\Big|^{\\alpha}\\;\\exp\\!\\left(-\\frac{|\\Delta_{\\tau}x_i(t)|}{W}\\right),\\\\[6pt]\n\\text{with }\\Delta_{\\tau}x_i(t)=x_i(t)-x_i(t-\\tau),\\quad \\mathcal{N}=\\sum_{i=1}^n w_i,\\quad w_i=\\exp\\!\\left(-\\frac{|\\mu_i|}{W}\\right).",
    "formula_name": "Chaos Index"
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
      "qwen/qwen3.7-flash": "$\\mathcal{c}=frac{h(s_t|s_{t-1}\\dotss_{t-k})}{\\log_2m}=-frac{1}{\\log_2m}sum_{xy}p(y|x)p(x)\\log_2p(y|x)$",
      "openai/gpt-5-mini": "\\mathrm{ci}(t\\w\\tau\\alpha)=\\frac{1}{\\mathcal{n}}\\sum_{i=1}^{n}\\\\big|\\\\delta_{\\tau}x_i(t)\\\\big|^{\\alpha}\\\\exp\\!(-frac{|\\delta_{\\tau}x_i(t)|}{w})\\\\[6pt]\\text{with}\\delta_{\\tau}x_i(t)=x_i(t)-x_i(t-\\tau)\\quad\\mathcal{n}=sum_{i=1}^nw_i\\quadw_i=\\exp\\!(-frac{|mu_i|}{w})."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathcal{c}$",
        "$k$",
        "$m$",
        "$p(y|x)$",
        "$s_t$"
      ],
      "openai/gpt-5-mini": [
        "\\alpha",
        "\\delta_{\\tau}x_i(t)",
        "\\mathcal{n}",
        "\\tau",
        "ci(tw\\tau\\alpha)",
        "mu_i",
        "n",
        "w",
        "w_i",
        "x_i(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "openai/gpt-5-mini": [
        "10.1007/978-3-540-37693-7",
        "10.1016/0167-2789(83)90138-7",
        "10.1016/j.jbankfin.2006.07.009"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


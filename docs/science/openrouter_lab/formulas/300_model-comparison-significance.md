# 300 — Model Comparison Significance (Diebold–Mariano test and paired bootstrap comparison of predictive accuracy)

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
d_t=L(e^{A}_t)-L(e^{B}_t),\qquad \bar d=\frac{1}{T}\sum_{t=1}^{T}d_t,\qquad DM=\frac{\bar d}{\sqrt{\widehat{\mathrm{LRV}}/T}},\qquad \widehat{\mathrm{LRV}}=\sum_{k=-(h-1)}^{h-1}\Big(1-\frac{|k|}{h}\Big)\hat\gamma_k
$$

## Derivation

1. Let L be a loss function and e^{A}_t, e^{B}_t the forecast errors of models A and B. 2. Define the loss differential d_t; under H_0: E[d_t]=0. 3. For stationary, short-memory d_t, the CLT gives \sqrt{T}\bar d \Rightarrow N(0,\mathrm{LRV}) where LRV=\sum_{k\in\mathbb Z}\gamma_k, \gamma_k=\mathrm{Cov}(d_t,d_{t-k}). 4. Estimate LRV by a Bartlett-kernel HAC estimator with bandwidth h (Newey–West 1987). 5. Hence DM \to N(0,1) under H_0 by Slutsky. 6. For nested models or parameter estimation uncertainty, Clark–West or West (1996) corrections apply. 7. Paired bootstrap alternative: resample d_t in blocks, build distribution of \bar d^*, test whether 0 lies in CI.

## Variables

```json
[
  {
    "name": "e^{A}_t, e^{B}_t",
    "meaning": "forecast errors of models A and B at time t",
    "unit": "outcome-specific"
  },
  {
    "name": "L(·)",
    "meaning": "loss function (squared error, absolute error, log-loss, Brier)",
    "unit": "loss units"
  },
  {
    "name": "d_t",
    "meaning": "loss differential",
    "unit": "loss units"
  },
  {
    "name": "\\bar d",
    "meaning": "mean loss differential",
    "unit": "loss units"
  },
  {
    "name": "T",
    "meaning": "number of out-of-sample forecasts",
    "unit": "count"
  },
  {
    "name": "h",
    "meaning": "forecast horizon / bandwidth for HAC",
    "unit": "count"
  },
  {
    "name": "\\hat\\gamma_k",
    "meaning": "sample autocovariance of d_t at lag k",
    "unit": "loss units²"
  },
  {
    "name": "DM",
    "meaning": "Diebold–Mariano test statistic",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Obtain out-of-sample forecast errors for both models over T periods.
- 2. Compute loss differentials d_t = L(e^A_t) − L(e^B_t).
- 3. Compute the mean \bar d.
- 4. Estimate \widehat{LRV} with Bartlett kernel and bandwidth h.
- 5. Form DM = \bar d / \sqrt{\widehat{LRV}/T}.
- 6. Compare |DM| to N(0,1) critical value z_{1−α/2}; apply Harvey small-sample correction if T is small.
- 7. Alternatively, run paired block bootstrap on d_t and test whether 0 lies in the (1−α) CI.
- 8. Report sign of \bar d to indicate which model has lower expected loss.

## Numeric examples

```json
[
  {
    "setup": "T=100, \\bar d=−0.5 (model A better), \\widehat{LRV}=4 (assumed), h=1.",
    "steps": "DM = −0.5 / sqrt(4/100) = −0.5 / 0.2 = −2.5.",
    "expected": "|DM|=2.5 > 1.96, reject H_0 at 5%; model A has significantly lower expected loss."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Comparing Predictive Accuracy", "authors": "Diebold, F.X.; Mariano, R.S.", "year": 1995, "doi": "10.1080/07350015.1995.10524599", "url": "https://doi.org/10.1080/07350015.1995.10524599", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix", "authors": "Newey, W.K.; West, K.D.", "year": 1987, "doi": "10.2307/1913610", "url": "https://doi.org/10.2307/1913610", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Testing the Equality of Prediction Mean Squared Errors", "authors": "Harvey, D.; Leybourne, S.; Newbold, P.", "year": 1997, "doi": "10.1016/S0169-2070(96)00719-4", "url": "https://doi.org/10.1016/S0169-2070(96)00719-4", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Evaluating Predictive Accuracy of Nested Models", "authors": "Clark, T.E.; West, K.D.", "year": 2007, "doi": "10.1016/j.jeconom.2006.06.006", "url": "https://doi.org/10.1016/j.jeconom.2006.06.006", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Model Confidence Set", "authors": "Hansen, P.R.; Lunde, A.; Nason, J.M.", "year": 2011, "doi": "10.3982/ECTA5771", "url": "https://doi.org/10.3982/ECTA5771", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "d_t=L(e^{A}_t)-L(e^{B}_t),\\qquad \\bar d=\\frac{1}{T}\\sum_{t=1}^{T}d_t,\\qquad DM=\\frac{\\bar d}{\\sqrt{\\widehat{\\mathrm{LRV}}/T}},\\qquad \\widehat{\\mathrm{LRV}}=\\sum_{k=-(h-1)}^{h-1}\\Big(1-\\frac{|k|}{h}\\Big)\\hat\\gamma_k",
    "formula_name": "Model Comparison Significance (Diebold–Mariano test and paired bootstrap comparison of predictive accuracy)"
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
      "qwen/qwen3.7-flash": "dm_t=frac{\\bar{d}}{\\sqrt{\\hat{v}_d/t}}\\quad\\bar{d}=frac{1}{t}sum_{t=1}^td_t\\quadd_t=l_{1t}-l_{2t}",
      "anthropic/claude-haiku-5.5": "d_t=l(e^{a}_t)-l(e^{b}_t)\\qquad\\bard=frac{1}{t}sum_{t=1}^{t}d_t\\qquaddm=frac{\\bard}{\\sqrt{\\widehat{\\mathrm{lrv}}/t}}\\qquad\\widehat{\\mathrm{lrv}}=sum_{k=-(h-1)}^{h-1}\\big(1-frac{|k|}{h}\\big)\\hat\\gamma_k"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\bar{d}",
        "\\hat{v}_d",
        "d_t",
        "l_{it}",
        "t"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\bard",
        "\\hat\\gamma_k",
        "d_t",
        "dm",
        "e^{a}_te^{b}_t",
        "h",
        "l(*)",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "anthropic/claude-haiku-5.5": [
        "10.1016/j.jeconom.2006.06.006",
        "10.1016/s0169-2070(96)00719-4",
        "10.1080/07350015.1995.10524599",
        "10.2307/1913610",
        "10.3982/ecta5771"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


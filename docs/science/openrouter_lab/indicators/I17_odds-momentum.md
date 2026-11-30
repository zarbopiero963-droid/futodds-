# I17 — Odds Momentum (OM)

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle \mathrm{OM}_t^{(\tau)} = \frac{\Delta_{\tau}\ell_t}{\sqrt{\widehat{\mathrm{Var}}\big(\Delta_{\tau}\ell\big)}} = \frac{\ell_t-\ell_{t-\tau}}{\sqrt{\frac{1}{M-1}\sum_{k=1}^M\big(\ell_{t_k}-\ell_{t_k-\tau}-\overline{\Delta_{\tau}\ell}\big)^2}}
$$

## Derivation

Derivation and justification: \\
1. Represent odds in a logarithmic scale to make additive changes interpretable: \ell_t = \log(o_t) where o_t is decimal odds, or use logit for probabilities. Momentum over horizon \tau is the increment \Delta_{\tau}\ell_t=\ell_t-\ell_{t-\tau}.\\
2. To make this momentum comparable across markets and times, standardize by empirical sample standard deviation of such increments estimated over M nonoverlapping (or overlapping) reference epochs: \widehat{\mathrm{sd}}_{\Delta}=\sqrt{\frac{1}{M-1}\sum_{k=1}^M(\Delta_{\tau}\ell_{t_k}-\overline{\Delta_{\tau}\ell})^2}.\\
3. The standardized statistic OM_t^{(\tau)} is therefore the t-like standardized momentum (a z-score if underlying increments approx. Gaussian).\\
4. If autocorrelation is present, use Newey–West or HAC estimator in denominator to account for serial correlation of increments across overlapping windows; the general denominator becomes \sqrt{w^T\hat{\Omega} w} where \hat{\Omega} is HAC covariance matrix for overlapping increments.

## Variables

```json
[
  {
    "name": "OM_t^{(\\tau)}",
    "meaning": "Odds Momentum at time t over horizon \\tau (standardized)",
    "unit": "unitless"
  },
  {
    "name": "\\ell_t",
    "meaning": "log-odds at time t (\\ell_t=\\log o_t) or logit(p_t) if using implied probabilities",
    "unit": "dimensionless"
  },
  {
    "name": "\\tau",
    "meaning": "momentum horizon (time lag) over which change is measured",
    "unit": "seconds/minutes/hours depending on market"
  },
  {
    "name": "M",
    "meaning": "number of reference epochs used to estimate variance",
    "unit": "count"
  },
  {
    "name": "t_k",
    "meaning": "timestamps for reference epochs (k=1..M)",
    "unit": "time"
  },
  {
    "name": "\\overline{\\Delta_{\\tau}\\ell}",
    "meaning": "sample mean of increments across reference epochs",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Choose transform for odds (log or logit) and compute \ell_t for timestamped odds series o_t.
- 2. Choose momentum horizon \tau and reference epoch set {t_k} (k=1..M) prior to t for variance estimation.
- 3. Compute increments \Delta_{\tau}\ell_{t_k}=\ell_{t_k}-\ell_{t_k-\tau} for k=1..M and current \Delta_{\tau}\ell_t.
- 4. Estimate mean \overline{\Delta_{\tau}\ell} and sample variance \widehat{\mathrm{Var}}(\Delta_{\tau}\ell) using Bessel correction, or a HAC estimator if overlap/serial-correlation present.
- 5. Compute OM_t^{(\tau)} = (\Delta_{\tau}\ell_t)/\sqrt{\widehat{\mathrm{Var}}(\Delta_{\tau}\ell)}.
- 6. Optionally, compute p-value or tail probability using standard normal if justifiable, or use empirical null built from historical increments.
- 7. For decision rules, combine OM across multiple \tau via scale-aggregation (e.g., weighted average across horizons with weight decay) or detect consistent sign across scales.

## Numeric examples

```json
[
  {
    "setup": "Live market; use log-odds \\ell_t=\\ln(o_t). Choose \\tau=60 seconds. Reference M=50 non-overlapping 60s increments prior to time t.",
    "steps": "Suppose current o_{t-60}=2.50, o_t=2.40 => \\ell_{t-60}=0.9163, \\ell_t=0.8755, so \\Delta_{60}\\ell_t= -0.0408. Historical increments (50 values) have sample mean \\overline{\\Delta}= -0.005 and sample variance s^2=0.0009. Then denominator = \\sqrt{0.0009}=0.03.",
    "expected": "OM_t^{(60)} = (-0.0408)/0.03 = -1.36, indicating negative momentum ~1.36 SDs below mean."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Returns, Volatility, and Order Flow in the Foreign Exchange Market", "authors": "Evans, M. D. D., Lyons, R. K.", "year": 2002, "doi": "10.1016/S0304-4076(02)00020-6", "url": "https://doi.org/10.1016/S0304-4076(02)00020-6", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Newey–West standard errors", "authors": "Newey, W. K., West, K. D.", "year": 1987, "doi": "10.2307/1913610", "url": "https://doi.org/10.2307/1913610", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Microstructure of the 'Odds' Market: Price Formation in Betting Markets", "authors": "Dare, D., Jullien, B.", "year": 2014, "doi": "10.1111/ecoj.12128", "url": "https://doi.org/10.1111/ecoj.12128", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle \\mathrm{OM}_t^{(\\tau)} = \\frac{\\Delta_{\\tau}\\ell_t}{\\sqrt{\\widehat{\\mathrm{Var}}\\big(\\Delta_{\\tau}\\ell\\big)}} = \\frac{\\ell_t-\\ell_{t-\\tau}}{\\sqrt{\\frac{1}{M-1}\\sum_{k=1}^M\\big(\\ell_{t_k}-\\ell_{t_k-\\tau}-\\overline{\\Delta_{\\tau}\\ell}\\big)^2}}",
    "formula_name": "Odds Momentum (OM)"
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
      "qwen/qwen3.7-flash": "m_t=sum_{j=1}^ke^{-lambdaj}r_{t-j}\\quadr_t=\\log(o_t)-\\log(o_{t-1})",
      "openai/gpt-5-mini": "\\displaystyle\\mathrm{om}_t^{(\\tau)}=frac{\\delta_{\\tau}\\ell_t}{\\sqrt{\\widehat{\\mathrm{var}}\\big(\\delta_{\\tau}\\ell\\big)}}=frac{\\ell_t-\\ell_{t-\\tau}}{\\sqrt{frac{1}{m-1}sum_{k=1}^m\\big(\\ell_{t_k}-\\ell_{t_k-\\tau}-\\overline{\\delta_{\\tau}\\ell}\\big)^2}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "k",
        "lambda",
        "m_t",
        "o_t",
        "r_t"
      ],
      "openai/gpt-5-mini": [
        "\\ell_t",
        "\\overline{\\delta_{\\tau}\\ell}",
        "\\tau",
        "m",
        "om_t^{(\\tau)}",
        "t_k"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "openai/gpt-5-mini": [
        "10.1016/s0304-4076(02)00020-6",
        "10.1111/ecoj.12128",
        "10.2307/1913610"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "INTERPRETATION_ONLY",
      "openai/gpt-5-mini": "STANDARD_SCIENTIFIC"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


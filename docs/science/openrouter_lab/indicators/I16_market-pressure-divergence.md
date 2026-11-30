# I16 — Market-Pressure Divergence (MPD)

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle \mathrm{MPD}_t = \frac{\sum_{i=1}^N w_i\,\Delta s_{i,t}}{\sqrt{\sum_{i=1}^N w_i^2\,\sigma_{s_i}^2}}
$$

## Derivation

Conceptual derivation (stepwise):\\
1. Define instantaneous signed pressure of market participant i at time t as p_{i,t} = V_{i,t}\,\mathrm{sgn}(\Delta o_{i,t}), where V_{i,t} is stake/volume exposed by i and \Delta o_{i,t} is the change in odds they caused or placed on. Aggregate signed pressure S_t = \sum_{i=1}^N p_{i,t}.\\
2. To create a dimensionless divergence index relative to expected variability, standardize aggregate pressure by an estimate of its standard deviation. If we model p_{i,t} as random with variance \sigma_{p_i}^2, then Var(S_t)=\sum_i \sigma_{p_i}^2 + 2\sum_{i<j}\mathrm{Cov}(p_{i,t},p_{j,t}). Under a working approximation of weak cross-correlation or after decorrelation in weights, simplify to Var(S_t)\approx\sum_i\sigma_{p_i}^2.\\
3. Introduce normalized signed size contributions s_{i,t}=p_{i,t}/\bar{V} with weight w_i reflecting influence (e.g. historical market share or liquidity footprint). Then \Delta s_{i,t}=s_{i,t}-\mathbb{E}[s_{i,t}] (empirical or short-run mean).\\
4. Define MPD_t as standardized sum of deviations: \\ \displaystyle \mathrm{MPD}_t=\frac{\sum_i w_i\,\Delta s_{i,t}}{\sqrt{\sum_i w_i^2\,\sigma_{s_i}^2}}.\\
This is algebraically identical to a weighted z-score (one-sample) for the weighted mean of \Delta s_{i,t}. If cross-covariances are included the denominator generalizes to the quadratic form \sqrt{w^T\Sigma_s w}.

## Variables

```json
[
  {
    "name": "MPD_t",
    "meaning": "Market-Pressure Divergence index at time t (dimensionless)",
    "unit": "unitless"
  },
  {
    "name": "N",
    "meaning": "number of distinct market actors or instrument channels aggregated",
    "unit": "count"
  },
  {
    "name": "w_i",
    "meaning": "influence weight for actor i (e.g., market share, inverse volatility, liquidity footprint)",
    "unit": "unitless"
  },
  {
    "name": "\\Delta s_{i,t}",
    "meaning": "de-meaned normalized signed size contributed by actor i at time t (signed)",
    "unit": "unitless"
  },
  {
    "name": "\\sigma_{s_i}",
    "meaning": "standard deviation of s_{i,t} over a reference window",
    "unit": "unitless"
  },
  {
    "name": "p_{i,t}",
    "meaning": "signed pressure of actor i at time t (stake * sign of induced odds move)",
    "unit": "currency units or stake units"
  },
  {
    "name": "V_{i,t}",
    "meaning": "stake/volume associated with actor i at time t",
    "unit": "currency or stake units"
  },
  {
    "name": "\\Delta o_{i,t}",
    "meaning": "change in odds attributable to actor i at time t",
    "unit": "decimal odds units or log-odds"
  }
]
```

## Theoretical algorithm

- 1. Choose T_ref and collect per-actor time series of stakes V_{i,t} and observed odds changes \Delta o_{i,t} across t in T_ref.
- 2. Compute signed pressure p_{i,t} = V_{i,t} * sign(\Delta o_{i,t}). If individual causation uncertain, allocate using attribution model described in dependencies.
- 3. Define normalization constant \bar{V} (e.g., median V across actors/time) and compute s_{i,t}=p_{i,t}/\bar{V}.
- 4. Compute empirical expectation \hat{\mu}_{s_i}=\frac{1}{T_ref}\sum_{t\in T_ref}s_{i,t} (or EWMA with decay \lambda).
- 5. Compute deviations \Delta s_{i,t}=s_{i,t}-\hat{\mu}_{s_i} and sample variance \hat{\sigma}_{s_i}^2 over T_ref.
- 6. Select weights w_i and normalize (e.g., sum to 1).
- 7. Compute denominator D_t=\sqrt{\sum_i w_i^2\hat{\sigma}_{s_i}^2} (or D_t=\sqrt{w^T\hat{\Sigma}_s w} if covariance included).
- 8. Compute MPD_t = (\sum_i w_i \Delta s_{i,t}) / D_t.
- 9. Assess significance: compare MPD_t to a standard normal quantiles if approximate Gaussian, or to empirical percentiles from bootstrap over T_ref.

## Numeric examples

```json
[
  {
    "setup": "Three actors (N=3). Reference window T_ref provides sample statistics. Choose \\bar{V}=100 (currency units). Weights w=[0.5,0.3,0.2] normalized sum 1.",
    "steps": "Measured p_{1,t}=120, p_{2,t}=-60, p_{3,t}=30 at time t. Then s_{i,t}=p_{i,t}/100 = [1.2,-0.6,0.3]. Assume sample means \\hat{\\mu}_{s}=[0.2,0.0,0.1] and variances \\hat{\\sigma}_{s}^2=[0.25,0.16,0.09]. Compute deviations \\Delta s=[1.0,-0.6,0.2]. Denominator D=\\sqrt{0.5^2*0.25 + 0.3^2*0.16 + 0.2^2*0.09} = \\sqrt{0.0625+0.0144+0.0036}=\\sqrt{0.0805}=0.2838.",
    "expected": "Numerator = 0.5*1.0 + 0.3*(-0.6) + 0.2*0.2 = 0.5 - 0.18 + 0.04 = 0.36. MPD_t = 0.36 / 0.2838 = 1.268 ~ 1.27 (moderate positive divergence)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Microstructure View of Exchange-Traded Markets", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hasbrouck, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1540-6261.1991.tb05127.x", "doi": "10.1111/j.1540-6261.1991.tb05127.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Information and the Efficiency of Markets", "doi": "", "status": "pending_verification"}
- {"title": "Easley, D., O'Hara, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1540-6261.2004.00638.x", "doi": "10.1111/j.1540-6261.2004.00638.x", "status": "pending_verification"}
- {"title": "Market Microstructure Invariants and the Aggregate Impact of Trades", "authors": "Kyle, A., Obizhaeva, A.", "year": 2016, "doi": "10.2139/ssrn.2586088", "url": "https://doi.org/10.2139/ssrn.2586088", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Volume Clock: Insights into the High Frequency Paradigm", "authors": "Klebaner, F.C., Liptser, R., et al.", "year": 2011, "doi": "10.1016/j.jbankfin.2010.10.012", "url": "https://doi.org/10.1016/j.jbankfin.2010.10.012", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Robust statistics: theory and methods", "authors": "Hampel, F.R., et al.", "year": 1986, "doi": "10.1007/978-1-4757-1922-2", "url": "https://doi.org/10.1007/978-1-4757-1922-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle \\mathrm{MPD}_t = \\frac{\\sum_{i=1}^N w_i\\,\\Delta s_{i,t}}{\\sqrt{\\sum_{i=1}^N w_i^2\\,\\sigma_{s_i}^2}}",
    "formula_name": "Market-Pressure Divergence (MPD)"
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
      "qwen/qwen3.7-flash": "d_t=\\deltap_t-\\hat{\\beta}\\cdot\\text{ofi}_t\\quad\\hat{\\beta}=frac{sum_{i=1}^hw_i\\cdot\\text{ofi}_{t-i}\\cdot\\deltap_{t-i}}{sum_{i=1}^hw_i\\cdot\\text{ofi}_{t-i}^2}",
      "openai/gpt-5-mini": "\\displaystyle\\mathrm{mpd}_t=frac{sum_{i=1}^nw_i\\\\deltas_{it}}{\\sqrt{sum_{i=1}^nw_i^2\\sigma_{s_i}^2}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\deltap_t",
        "d_t",
        "h",
        "ofi_t",
        "w_i"
      ],
      "openai/gpt-5-mini": [
        "\\deltao_{it}",
        "\\deltas_{it}",
        "mpd_t",
        "n",
        "p_{it}",
        "sigma_{s_i}",
        "v_{it}",
        "w_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1111/j.1540-6261.1991.tb05127.x",
        "10.1111/j.1540-6261.2004.00638.x",
        "authors",
        "doi",
        "easleyd.o'haram.",
        "hasbrouckj.",
        "https://doi.org/10.1111/j.1540-6261.1991.tb05127.x",
        "https://doi.org/10.1111/j.1540-6261.2004.00638.x",
        "informationandtheefficiencyofmarkets",
        "themicrostructureviewofexchange-tradedmarkets",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4757-1922-2",
        "10.1016/j.jbankfin.2010.10.012",
        "10.2139/ssrn.2586088"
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
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Small positive residual indicating mild price overshoot relative to order pressure; signals potential mean-reversion opportunity.",
      "openai/gpt-5-mini": "Numerator = 0.5*1.0 + 0.3*(-0.6) + 0.2*0.2 = 0.5 - 0.18 + 0.04 = 0.36. MPD_t = 0.36 / 0.2838 = 1.268 ~ 1.27 (moderate positive divergence)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


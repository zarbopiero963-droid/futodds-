# I93 — Liquidity Stress Index (theoretical construction)

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
LSI_t = \sum_{k=1}^{K} w_k \, \tilde{z}_{k,t}, \quad \tilde{z}_{k,t} = \frac{x_{k,t} - \mu_{k,t}}{\sigma_{k,t}}, \quad \sum_k w_k = 1, \; w_k \ge 0
$$

## Derivation

Let x_{k,t} denote K microstructure liquidity proxies (quoted spread s_t, inverse depth d_t^{-1}, Amihud-type price impact |r_t|/V_t, and quote-to-trade ratio q_t). A stress index is a weighted composite of standardized deviations from a rolling reference. Standardization removes unit dependence: \tilde{z}_{k,t} is dimensionless. Setting w_k via a principal component or factor loading gives a variance-maximizing direction; equal weighting after sign alignment (so that higher value = more stress) is the robust default. Expected value under stationarity: E[LSI_t] = 0 when mu is the rolling mean; Var(LSI_t) = w^T Sigma w, where Sigma is the cross-proxy correlation matrix of the standardized proxies.

## Variables

```json
[
  {
    "name": "x_{k,t}",
    "meaning": "k-th raw liquidity proxy at time t",
    "unit": "varies by proxy (bp, unitless ratio, price/volume)"
  },
  {
    "name": "mu_{k,t}, sigma_{k,t}",
    "meaning": "rolling mean and std of proxy k over a lookback window",
    "unit": "same as x_{k,t}"
  },
  {
    "name": "w_k",
    "meaning": "non-negative aggregation weight",
    "unit": "dimensionless"
  },
  {
    "name": "LSI_t",
    "meaning": "composite liquidity stress at time t",
    "unit": "dimensionless (standard deviations)"
  }
]
```

## Theoretical algorithm

- 1. Select K liquidity proxies and orient signs so that higher means more illiquid.
- 2. Compute a rolling mean and standard deviation for each proxy over window L using past data only.
- 3. Form standardized deviations z-tilde for each proxy.
- 4. Fix weights w_k with w_k >= 0 and sum to 1, chosen before observing outcomes.
- 5. Aggregate to LSI_t as the weighted sum.
- 6. Optionally apply an exponential smoother to reduce noise.

## Numeric examples

```json
[
  {
    "setup": "Two proxies, equal weights 0.5 each. At time t: spread = 12 bp with rolling mean 8 bp, sd 2 bp; inverse depth proxy z = 1.0.",
    "steps": "z1 = (12-8)/2 = 2.0; z2 = 1.0; LSI = 0.5(2.0) + 0.5(1.0) = 1.5.",
    "expected": "LSI = 1.5 standard deviations above reference, indicating moderately elevated stress."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Illiquidity and stock returns: cross-section and time-series effects", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Amihud, Y.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0304-405X(02)00191-8", "doi": "10.1016/S0304-405X(02)00191-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "How does noise trading affect the market?", "doi": "", "status": "pending_verification"}
- {"title": "Kyle, A. S.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/1911033", "doi": "10.2307/1911033", "status": "pending_verification"}
- {"title": "Measuring Illiquidity and its Effect on Stock Returns (Amihud illiquidity ratio)", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S1386-4181(01)00024-6", "doi": "10.1016/S1386-4181(01)00024-6", "status": "pending_verification"}
- {"title": "Market Liquidity as a Sentiment Indicator", "doi": "", "status": "pending_verification"}
- {"title": "Baker, M., Stein, J.C.", "doi": "", "status": "pending_verification"}
- {"title": "10.1023/B:JFMK.0000030707.07935.a1", "doi": "10.1023/B:JFMK.0000030707.07935.a1", "status": "pending_verification"}
- {"title": "Liquidity Risk and Expected Stock Returns", "doi": "", "status": "pending_verification"}
- {"title": "Acharya, V.V., Pedersen, L.H.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.jfineco.2004.06.007", "doi": "10.1016/j.jfineco.2004.06.007", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "LSI_t = \\sum_{k=1}^{K} w_k \\, \\tilde{z}_{k,t}, \\quad \\tilde{z}_{k,t} = \\frac{x_{k,t} - \\mu_{k,t}}{\\sigma_{k,t}}, \\quad \\sum_k w_k = 1, \\; w_k \\ge 0",
    "formula_name": "Liquidity Stress Index (theoretical construction)"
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
      "qwen/qwen3.7-flash": "lsi_t=sum_{k=1}^{k}w_k\\cdotz(x_{kt})=sum_{k=1}^{k}w_k\\cdot\\phi^{-1}(frac{1}{2}+frac{1}{2}\\text{erf}(frac{x_{kt}-mu_k}{sigma_k\\sqrt{2}}))",
      "anthropic/claude-haiku-5.5": "lsi_t=sum_{k=1}^{k}w_k\\\\tilde{z}_{kt}\\quad\\tilde{z}_{kt}=frac{x_{kt}-mu_{kt}}{sigma_{kt}}\\quadsum_kw_k=1\\w_k\\ge0"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "k",
        "lsi_t",
        "mu_k",
        "sigma_k",
        "w_k",
        "x_{kt}"
      ],
      "anthropic/claude-haiku-5.5": [
        "lsi_t",
        "mu_{kt}sigma_{kt}",
        "w_k",
        "x_{kt}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/s0304-405x(02)00191-8",
        "10.2307/1911033",
        "amihudy.",
        "authors",
        "doi",
        "howdoesnoisetradingaffectthemarket?",
        "https://doi.org/10.1016/s0304-405x(02)00191-8",
        "https://doi.org/10.2307/1911033",
        "illiquidityandstockreturns:cross-sectionandtime-serieseffects",
        "kylea.s.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1016/j.jfineco.2004.06.007",
        "10.1016/s1386-4181(01)00024-6",
        "10.1023/b:jfmk.0000030707.07935.a1",
        "acharyav.v.pedersenl.h.",
        "amihudy.",
        "authors",
        "bakerm.steinj.c.",
        "doi",
        "https://doi.org/10.1016/j.jfineco.2004.06.007",
        "https://doi.org/10.1016/s1386-4181(01)00024-6",
        "https://doi.org/10.1023/b:jfmk.0000030707.07935.a1",
        "liquidityriskandexpectedstockreturns",
        "marketliquidityasasentimentindicator",
        "measuringilliquidityanditseffectonstockreturns(amihudilliquidityratio)",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "STANDARD_SCIENTIFIC",
      "anthropic/claude-haiku-5.5": "STILL_UNRESOLVED"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "LSI_t = 1.0. Indicates moderate stress; exceeds typical quiet range but below critical threshold of 2.0.",
      "anthropic/claude-haiku-5.5": "LSI = 1.5 standard deviations above reference, indicating moderately elevated stress."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


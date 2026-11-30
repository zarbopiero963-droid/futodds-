# I30 — Game State Volatility (GSV)

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle GSV_{t,W} \;=\; \sqrt{\sum_{k=1}^{K} w_k\,\mathrm{Var}_{\tau\in[t-W,t]}\big( S_{k}(\tau)\big)} \\ = \sqrt{\sum_{k=1}^{K} w_k\left(\frac{1}{W}\sum_{\tau=t-W}^{t}\big(S_k(\tau)-\overline{S}_k\big)^2\right)}
$$

## Derivation

1. Define a vector of K state components S(\tau) = [S_1(\tau),...,S_K(\tau)] observed at discrete times \tau. \\
2. For each component k compute its sample variance over a rolling window of length W: \\ \displaystyle \mathrm{Var}_{\tau\in[t-W,t]}\big(S_k(\tau)\big) = \frac{1}{W}\sum_{\tau=t-W}^{t}\big(S_k(\tau)-\overline{S}_k\big)^2, \\ where \overline{S}_k = \frac{1}{W}\sum_{\tau=t-W}^{t}S_k(\tau). \\
3. Aggregate the per-component variances with nonnegative weights w_k (\sum_k w_k = 1 typically) and take square root to map to standard-deviation scale: \\ \displaystyle GSV_{t,W} = \sqrt{\sum_{k=1}^K w_k \;\mathrm{Var}_{\tau\in[t-W,t]}(S_k(\tau))}. \\
4. Optionally, when components have differing units, use standardized components Z_k(\tau) = (S_k(\tau)-\mu_k)/\sigma_k (population or prior), and compute GSV on Z to form a unitless volatility index: \\ GSV^{(Z)}_{t,W}=\sqrt{\sum_{k=1}^K w_k\,\mathrm{Var}(Z_k(\tau)) }.

## Variables

```json
[
  {
    "name": "t",
    "meaning": "current (discrete) time index (integer)",
    "unit": "s, min, or match-time tick (context dependent)"
  },
  {
    "name": "W",
    "meaning": "rolling window length (number of discrete time ticks)",
    "unit": "ticks (dimensionless count)"
  },
  {
    "name": "K",
    "meaning": "number of game-state components",
    "unit": "count"
  },
  {
    "name": "S_k(\\tau)",
    "meaning": "value of the k-th state component at time \\tau",
    "unit": "component-dependent (see components below)"
  },
  {
    "name": "w_k",
    "meaning": "nonnegative weight assigned to component k in aggregation",
    "unit": "dimensionless; typically sum to 1"
  },
  {
    "name": "\\overline{S}_k",
    "meaning": "sample mean of S_k over window [t-W,t]",
    "unit": "same as S_k"
  }
]
```

## Theoretical algorithm

- 1. Select components S_k(\tau) forming the game-state vector (e.g., score difference, possession share, xG differential, field-control metric).
- 2. Choose window length W and weights w_k; decide whether to standardize components.
- 3. For each time t (starting at t=W), compute sample means \overline{S}_k over \tau\in[t-W,t].
- 4. Compute component sample variances Var_k = (1/W)\sum_{\tau=t-W}^{t} (S_k(\tau)-\overline{S}_k)^2.
- 5. Aggregate variances: V_agg = \sum_{k=1}^K w_k Var_k.
- 6. Take square root: GSV_{t,W} = \sqrt{V_agg}.
- 7. (Optional) Smooth GSV with an exponential filter for robustness to outliers or to produce a live estimate: GSV^{sm}_t = \lambda\,GSV_t + (1-\lambda)GSV^{sm}_{t-1}.
- 8. Calibrate thresholds by historical quantiles to translate GSV values into categorical volatility levels (low/medium/high).

## Numeric examples

```json
[
  {
    "setup": "Choose K=3 components: score_diff (S1, units goals), possession_pct (S2, %), xG_diff (S3, goals). Window W=60 ticks (1 tick = 10s, so 10 minutes). Equal weights w_k=1/3, no standardization. At t, sample means over window: \\overline{S}_1=0.2, \\overline{S}_2=52, \\overline{S}_3=0.05. Sample variances computed as: Var_1=0.04, Var_2=16.0, Var_3=0.0009.",
    "steps": "Aggregate V_agg = (1/3)(0.04 + 16.0 + 0.0009) = (1/3)(16.0409) = 5.34697. Then GSV = sqrt(5.34697) = 2.312.",
    "expected": "GSV_{t,60} = 2.312 (units are hybrid; dominated by possession % variance). Interpretation: moderate volatility, but component units differ, so standardization recommended."
  },
  {
    "setup": "Same as above but standardize components by historical SDs: sigma_1=0.5, sigma_2=8, sigma_3=0.05. Use standardized variances (so Var_{Z1}=0.04/0.5^2=0.16, Var_{Z2}=16/8^2=0.25, Var_{Z3}=0.0009/0.05^2=0.36). Equal weights.",
    "steps": "V_agg = (1/3)(0.16+0.25+0.36)=0.2567; GSV = sqrt(0.2567)=0.5067 (unitless).",
    "expected": "GSV_{t,60}=0.5067 (unitless); interpretable against historical quantiles."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Volatility Estimation for Discrete Financial Data", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Barndorff-Nielsen, O.E., Shephard, N.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0304-4076(02)00102-6", "doi": "10.1016/S0304-4076(02)00102-6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Econometric Analysis of Volatility (EWMA and GARCH) — conceptual foundations", "authors": "J. Campbell, A. Lo, A. MacKinlay", "year": 1997, "doi": "10.2307/2333558", "url": "https://doi.org/10.2307/2333558", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Measuring Volatility in Continuous-Time Processes: The Quadratic Variation Approach", "authors": "Y. Aït-Sahalia, J. Jacod", "year": 2014, "doi": "10.1007/978-3-642-55396-2_1", "url": "https://doi.org/10.1007/978-3-642-55396-2_1", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Principal component analysis", "authors": "K. Pearson", "year": 1901, "doi": "10.1093/biomet/1.3.89", "url": "https://doi.org/10.1093/biomet/1.3.89", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle GSV_{t,W} \\;=\\; \\sqrt{\\sum_{k=1}^{K} w_k\\,\\mathrm{Var}_{\\tau\\in[t-W,t]}\\big( S_{k}(\\tau)\\big)} \\\\ = \\sqrt{\\sum_{k=1}^{K} w_k\\left(\\frac{1}{W}\\sum_{\\tau=t-W}^{t}\\big(S_k(\\tau)-\\overline{S}_k\\big)^2\\right)}",
    "formula_name": "Game State Volatility (GSV)"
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
      "qwen/qwen3.7-flash": "$\\mathcal{v}_{gs}=\\sqrt{frac{1}{t}int_0^tsigma^2(t)\\dt}\\approx\\sqrt{frac{1}{w\\deltat}sum_{k=1}^{w}(\\deltas_k-\\overline{\\deltas})^2}$",
      "openai/gpt-5-mini": "\\displaystylegsv_{tw}\\=\\\\sqrt{sum_{k=1}^{k}w_k\\\\mathrm{var}_{\\tau\\in[t-wt]}\\big(s_{k}(\\tau)\\big)}\\\\=\\sqrt{sum_{k=1}^{k}w_k(frac{1}{w}sum_{\\tau=t-w}^{t}\\big(s_k(\\tau)-\\overline{s}_k\\big)^2)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\deltas_k$",
        "$\\deltat$",
        "$\\mathcal{v}_{gs}$",
        "$s(t)$",
        "$sigma(t)$",
        "$w$"
      ],
      "openai/gpt-5-mini": [
        "\\overline{s}_k",
        "k",
        "s_k(\\tau)",
        "t",
        "w",
        "w_k"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/s0304-4076(02)00102-6",
        "authors",
        "barndorff-nielseno.e.shephardn.",
        "doi",
        "https://doi.org/10.1016/s0304-4076(02)00102-6",
        "title",
        "url",
        "volatilityestimationfordiscretefinancialdata",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-642-55396-2_1",
        "10.1093/biomet/1.3.89",
        "10.2307/2333558"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "$\\mathcal{V}_{GS} \\approx 0.050$ goals/$\\sqrt{\\text{min}}$",
      "openai/gpt-5-mini": "GSV_{t,60}=0.5067 (unitless); interpretable against historical quantiles."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# I04 — Draw Risk (Maximum Drawdown Distribution Estimate with Conditional EVT Tail)

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle D_{t}^{(T)} = \max_{\tau\in[0,T]}\left(\frac{P_{t-\tau^*} - P_{t-\tau}}{P_{t-\tau^*}}\right) ,\\
\text{Operational estimate (rolling window W): }\widehat{MDD}_{t,W}=\max_{s\in[t-W+1,t]}\left(\frac{\max_{u\in[s,t]}P_u-\min_{v\in[u,t]}P_v}{\max_{u\in[s,t]}P_u}\right).\\
\text{Tail-corrected risk (probabilistic): }\Pr(\mathrm{draw}\ge d)\approx 1 - F_{MDD}(d)\approx 1 - GEV_{\xi,\mu,\sigma}(d),
$$

## Derivation

1. Definition: Maximum Drawdown (MDD) over an evaluation horizon T for a realized path up to time t is the largest peak-to-trough loss:\\
\displaystyle D_{t}^{(T)}=\sup_{0\le s\le u\le T}\frac{P_{t+s}-P_{t+u}}{P_{t+s}}=\max_{\tau^*\le\tau}\frac{P_{t-\tau^*}-P_{t-\tau}}{P_{t-\tau^*}},\\
where indices reversed for backward-looking windows. This is deterministic when full path known.\\
2. Empirical rolling estimator: over a historical window W ending at t compute all intra-window peak-to-trough losses and take the maximum: \\ 
\widehat{MDD}_{t,W}=\max_{s\in[t-W+1,t]}\left(\frac{\max_{u\in[s,t]}P_u-\min_{v\in[u,t]}P_v}{\max_{u\in[s,t]}P_u}\right). \\ 
3. To attach probabilities to extreme drawdowns beyond observed sample, model tail of distribution of independent block maxima of drawdowns using Extreme Value Theory (EVT). Let block MDDs over non-overlapping blocks of length B be Y_i. Under suitable conditions the distribution of maxima converges to GEV: \\ 
\displaystyle \Pr\left(\max_{i\le n}Y_i\le y\right) \to \exp\left\{-\left[1+\xi\left(\frac{y-\mu}{\sigma}\right)\right]^{-1/\xi}\right\} =: GEV_{\xi,\mu,\sigma}(y),\\
for 1+\xi(y-\mu)/\sigma>0. \\ 
4. For conditional contemporaneous risk, fit the tail of excesses over high threshold u with Generalized Pareto Distribution (GPD) to estimate \Pr(draw>d) for large d. By Pickands–Balkema–de Haan theorem: for large u, \\ 
\displaystyle \Pr(X-u\le x\mid X>u)\approx 1-\left(1+\frac{\xi x}{\beta}\right)^{-1/\xi},\\
with scale \beta and shape \xi. Translate to drawdowns by block maxima or by using negative returns cumulations.

## Variables

```json
[
  {
    "name": "P_t",
    "meaning": "asset price at time t",
    "unit": "currency units"
  },
  {
    "name": "D_{t}^{(T)}",
    "meaning": "maximum drawdown experienced in horizon T ending at t (backward-looking)",
    "unit": "fraction (0..1) of peak price"
  },
  {
    "name": "\\widehat{MDD}_{t,W}",
    "meaning": "empirical maximum drawdown over historical window W",
    "unit": "fraction (0..1)"
  },
  {
    "name": "W",
    "meaning": "rolling historical window length for empirical MDD",
    "unit": "time steps (integer)"
  },
  {
    "name": "B",
    "meaning": "block length for EVT block maxima",
    "unit": "time steps (integer)"
  },
  {
    "name": "Y_i",
    "meaning": "block-wise maximum drawdown in block i",
    "unit": "fraction"
  },
  {
    "name": "GEV_{\\xi,\\mu,\\sigma}",
    "meaning": "generalized extreme value distribution with shape \\xi, location \\mu, scale \\sigma",
    "unit": "cdf over fractions"
  },
  {
    "name": "GPD_{\\xi,\\beta}",
    "meaning": "generalized Pareto distribution with shape \\xi and scale \\beta",
    "unit": "survival function for excesses"
  }
]
```

## Theoretical algorithm

- 1. Choose historical window W and block size B (with W >> B and sufficient blocks).
- 2. From P_t in window [t-W+1, t], compute all intra-window drawdowns and empirical \widehat{MDD}_{t,W}.
- 3. Partition window into non-overlapping blocks of length B and compute block maxima Y_i = MDD in block i.
- 4. Check dependence: compute sample autocorrelation of Y_i; if strong dependence consider declustering (e.g., pick peaks separated by run length).
- 5. Fit GEV to Y_i via maximum likelihood to estimate (ξ, μ, σ) or fit GPD to excesses over threshold u, selecting u by mean residual life plot or stability plots.
- 6. Compute tail probabilities: for target drawdown d compute 1 - GEV_{\hat\xi,\hat\mu,\hat\sigma}(d) or GPD exceedance probability using empirical exceedance rate above u and conditional tail model.
- 7. Optionally condition parameters on covariates (volatility, liquidity) via nonstationary EVT (time-varying parameters) using generalized likelihood.
- 8. Produce risk measures: Value-at-Risk-style drawdown quantiles, expected maximum drawdown at horizon T, and confidence intervals via profile likelihood or bootstrap of blocks.

## Numeric examples

```json
[
  {
    "setup": "Daily prices for 3 years (~756 days). Set W=252 (1-year), B=21 (monthly blocks). Compute block MDDs Y_i over W yielding n=12 blocks. Suppose observed block MDDs (fractions): {0.12,0.08,0.20,0.05,0.15,0.10,0.22,0.07,0.18,0.09,0.14,0.11}. Fit GEV: MLE estimates (for example) \\hat\\xi=0.12, \\hat\\mu=0.06, \\hat\\sigma=0.05.",
    "steps": "Compute empirical exceedance probability for d=0.25: evaluate GEV cdf at d: z = 1+\\hat\\xi (d-\\hat\\mu)/\\hat\\sigma = 1+0.12*(0.25-0.06)/0.05 = 1+0.12*0.19/0.05 = 1+0.456 =1.456. Then GEV(d)=exp(-z^{-1/\\hat\\xi}) = exp(-1.456^{-1/0.12}). Compute exponent: 1.456^{-8.3333}=exp( -8.3333*ln(1.456) ) ≈ 1.456^{-8.3333} ≈ 0.040. So GEV(d)≈exp(-0.040)=0.961. Thus tail prob ≈ 1 - 0.961 = 0.039.",
    "expected": "Estimated probability of observing a monthly block MDD ≥ 25% is ~3.9% given the fitted GEV and data."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Matches and In-play Win Rates", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-78189-1_12", "doi": "10.1007/978-0-387-78189-1_12", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modeling and forecasting extreme financial returns", "authors": "Embrechts, Klüppelberg, Mikosch", "year": 1997, "doi": "10.1007/978-0-387-21627-1", "url": "https://doi.org/10.1007/978-0-387-21627-1", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On the distribution of maximum drawdown", "authors": "Magdon-Ismail, Atiya, Pratap, Abu-Mostafa", "year": 2004, "doi": "10.1016/S0378-3758(03)00216-2", "url": "https://doi.org/10.1016/S0378-3758(03)00216-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Extreme value theory in finance: a survey", "authors": "McNeil, Frey, Embrechts", "year": 2005, "doi": "10.1007/978-0-387-21627-1_8", "url": "https://doi.org/10.1007/978-0-387-21627-1_8", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle D_{t}^{(T)} = \\max_{\\tau\\in[0,T]}\\left(\\frac{P_{t-\\tau^*} - P_{t-\\tau}}{P_{t-\\tau^*}}\\right) ,\\\\\n\\text{Operational estimate (rolling window W): }\\widehat{MDD}_{t,W}=\\max_{s\\in[t-W+1,t]}\\left(\\frac{\\max_{u\\in[s,t]}P_u-\\min_{v\\in[u,t]}P_v}{\\max_{u\\in[s,t]}P_u}\\right).\\\\\n\\text{Tail-corrected risk (probabilistic): }\\Pr(\\mathrm{draw}\\ge d)\\approx 1 - F_{MDD}(d)\\approx 1 - GEV_{\\xi,\\mu,\\sigma}(d),",
    "formula_name": "Draw Risk (Maximum Drawdown Distribution Estimate with Conditional EVT Tail)"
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
      "qwen/qwen3.7-flash": "p(\\text{draw})=\\phi(frac{|lambda_a-lambda_b|}{\\sqrt{lambda_a+lambda_b}})^{-1}\\cdot\\mathbb{i}_{\\text{parity}}",
      "openai/gpt-5-mini": "\\displaystyled_{t}^{(t)}=\\max_{\\tau\\in[0t]}(frac{p_{t-\\tau^*}-p_{t-\\tau}}{p_{t-\\tau^*}})\\\\\\text{operationalestimate(rollingwindoww):}\\widehat{mdd}_{tw}=\\max_{s\\in[t-w+1t]}(frac{\\max_{u\\in[st]}p_u-\\min_{v\\in[ut]}p_v}{\\max_{u\\in[st]}p_u}).\\\\\\text{tail-correctedrisk(probabilistic):}\\pr(\\mathrm{draw}\\ged)\\approx1-f_{mdd}(d)\\approx1-gev_{\\ximusigma}(d)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\phi",
        "i_0",
        "lambda_a",
        "lambda_b"
      ],
      "openai/gpt-5-mini": [
        "\\widehat{mdd}_{tw}",
        "b",
        "d_{t}^{(t)}",
        "gev_{\\ximusigma}",
        "gpd_{\\xi\\beta}",
        "p_t",
        "w",
        "y_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-78189-1_12",
        "authors",
        "doi",
        "https://link.springer.com/chapter/10.1007/978-0-387-78189-1_12",
        "karlisd.&ntzoufrasi.",
        "modellingassociationfootballmatchesandin-playwinrates",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-0-387-21627-1",
        "10.1007/978-0-387-21627-1_8",
        "10.1016/s0378-3758(03)00216-2"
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
      "qwen/qwen3.7-flash": "Draw Probability ≈ 25.8%",
      "openai/gpt-5-mini": "Estimated probability of observing a monthly block MDD ≥ 25% is ~3.9% given the fitted GEV and data."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


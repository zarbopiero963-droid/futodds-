# I19 — Fair Price Gap

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle FPG_{t}^{(h)} \;=\; \widehat{P}^{(h)}_t \;-\; P^{\mathrm{mid}}_t,\\
\text{with }\; \widehat{P}^{(h)}_t \;=\; \frac{\sum_{i=1}^{n_h} w_{i}^{(h)} P_{t-i\Delta t}}{\sum_{i=1}^{n_h} w_{i}^{(h)}},\quad w_{i}^{(h)} = e^{-\lambda_h i\Delta t},
$$

## Derivation

1. Objective: quantify the gap between an empirically estimated 'fair price' (history-weighted expectation) and current mid-price P^{mid}_t.\\
2. Construct exponentially weighted moving average (EWMA) estimator of price over lookback horizon h:\\
\quad \widehat{P}^{(h)}_t = \sum_{i=1}^{n_h} \alpha^{(h)}_i P_{t-i\Delta t}, \quad \alpha^{(h)}_i = \dfrac{e^{-\lambda_h i\Delta t}}{\sum_{j=1}^{n_h} e^{-\lambda_h j\Delta t}}, \\
where n_h = \lceil h/\Delta t \rceil.\\
3. Define Fair Price Gap as the signed difference: FPG_t^{(h)} = \widehat{P}^{(h)}_t - P^{mid}_t.\\
4. Statistical normalization (optional): define standardized gap Z_t = FPG_t^{(h)} / \hat{\sigma}_{FPG}^{(h)} computed via EWMA or rolling window to allow thresholding.\\
5. For microstructure-aware fair price, incorporate information from order-book imbalance I_t and ephemeral impact model to adjust weights: \\
\quad \widehat{P}^{(h)}_t = \dfrac{\sum_i e^{-\lambda_h i\Delta t} (P_{t-i\Delta t} + \kappa I_{t-i\Delta t})}{\sum_i e^{-\lambda_h i\Delta t}}, \\
where \kappa is an impact coefficient (see variants).

## Variables

```json
[
  {
    "name": "FPG_t^{(h)}",
    "meaning": "Fair Price Gap at time t computed with lookback horizon h",
    "unit": "currency (e.g., USD)"
  },
  {
    "name": "\\widehat{P}^{(h)}_t",
    "meaning": "estimated fair price using historical weighted prices over horizon h",
    "unit": "currency"
  },
  {
    "name": "P^{mid}_t",
    "meaning": "current mid-price (ask+bid)/2 at time t",
    "unit": "currency"
  },
  {
    "name": "P_{t-i\\Delta t}",
    "meaning": "observed transaction or reference price at lag i",
    "unit": "currency"
  },
  {
    "name": "w_i^{(h)} or \\alpha_i^{(h)}",
    "meaning": "weights for historical prices (e.g., exponential)",
    "unit": "dimensionless"
  },
  {
    "name": "\\lambda_h",
    "meaning": "decay rate parameter for EWMA (1/time)",
    "unit": "1/time"
  },
  {
    "name": "h",
    "meaning": "effective lookback horizon",
    "unit": "time (seconds, minutes)"
  },
  {
    "name": "\\Delta t",
    "meaning": "sampling interval",
    "unit": "time"
  },
  {
    "name": "\\kappa",
    "meaning": "order-book imbalance to price impact coefficient",
    "unit": "currency per imbalance unit"
  },
  {
    "name": "\\hat{\\sigma}_{FPG}^{(h)}",
    "meaning": "estimated standard deviation of FPG over a normalization window",
    "unit": "currency"
  }
]
```

## Theoretical algorithm

- 1. Choose sampling interval \Delta t, lookback horizon h and weighting kernel (e.g., exponential with decay \lambda_h).
- 2. Aggregate or resample price series P_{t-i\Delta t} for i = 1..n_h where n_h = ceil(h/\Delta t). Use trade prices or mid-prices as baseline.
- 3. Compute weights \alpha_i^{(h)} = e^{-\lambda_h i\Delta t} / \sum_{j=1}^{n_h} e^{-\lambda_h j\Delta t}.
- 4. Optionally, compute imbalance series I_{t-i\Delta t} and adjust prices by impact term \kappa I_{t-i\Delta t}.
- 5. Compute \widehat{P}^{(h)}_t = sum_i \alpha_i^{(h)} (P_{t-i\Delta t} + \kappa I_{t-i\Delta t}).
- 6. Compute current mid-price P^{mid}_t from best bid/ask and form FPG_t^{(h)} = \widehat{P}^{(h)}_t - P^{mid}_t.
- 7. Optionally normalize: Z_t = FPG_t^{(h)} / \hat{\sigma}_{FPG}^{(h)} and compare to thresholds (e.g., |Z|>2).
- 8. Update recursively: EWMA admits recursion \widehat{P}_t = (1-\beta) P_{t-\Delta t} + \beta \widehat{P}_{t-\Delta t} with \beta = e^{-\lambda_h \Delta t}.

## Numeric examples

```json
[
  {
    "setup": "Use \\Delta t = 1 minute, h = 10 minutes (n_h = 10). Choose exponential decay with \\lambda_h such that e^{-\\lambda_h h} = 0.1 => \\lambda_h = -\\ln(0.1)/10 ≈ 0.2303 per minute. Observed past 10 trade prices (minutes) P_{t-1..t-10} = [100.1, 100.05, 100.02, 100.00, 99.98, 99.95, 99.90, 99.88, 99.85, 99.80] USD. Current best bid=100.20, ask=100.30 so P^{mid}_t=100.25 USD. No imbalance correction (\\kappa=0).",
    "steps": "1. Compute weights: alpha_i proportional to e^{-0.2303 i}, i=1..10. Evaluated numerically (approx): [0.179,0.143,0.115,0.093,0.075,0.061,0.049,0.040,0.032,0.026], sum ≈1 after normalization. 2. Weighted average \\widehat{P}^{(h)}_t ≈ 0.179*100.1 + 0.143*100.05 + 0.115*100.02 + 0.093*100.00 + 0.075*99.98 + 0.061*99.95 + 0.049*99.90 + 0.040*99.88 + 0.032*99.85 + 0.026*99.80 ≈ 100.011 USD (approx). 3. FPG = 100.011 - 100.25 = -0.239 USD.",
    "expected": "FPG_t^{(10min)} ≈ -$0.239, meaning mid-price is ~24 cents above the history-weighted fair price; normalized gap (if \\hat{\\sigma}=0.05) Z ≈ -4.78 (significant)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Mathematics of Gambling", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Edward O. Thorp", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://en.wikipedia.org/wiki/The_Mathematics_of_Gambling", "doi": "", "status": "pending_verification"}
- {"title": "Valuing Sports Bets: A Statistical Approach", "doi": "", "status": "pending_verification"}
- {"title": "Dimitris Karlis, Ioannis Ntzoufras", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0169-2046(03)00038-8", "doi": "10.1016/S0169-2046(03)00038-8", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/science/article/pii/S0169204603000388", "doi": "", "status": "pending_verification"}
- {"title": "Measuring Market Microstructure", "authors": "J. Hasbrouck", "year": 2007, "doi": "10.2307/3592902", "url": "https://doi.org/10.2307/3592902", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Statistical Properties of Short-Term Price Movements", "authors": "N. P. B. O'Hara", "year": 1995, "doi": "", "url": "https://ideas.repec.org", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Market Microstructure Invariance: Empirical Facts and Theoretical Approaches", "authors": "J. Gatheral, T. Hsiao", "year": 2015, "doi": "10.2139/ssrn.2707051", "url": "https://doi.org/10.2139/ssrn.2707051", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle FPG_{t}^{(h)} \\;=\\; \\widehat{P}^{(h)}_t \\;-\\; P^{\\mathrm{mid}}_t,\\\\\n\\text{with }\\; \\widehat{P}^{(h)}_t \\;=\\; \\frac{\\sum_{i=1}^{n_h} w_{i}^{(h)} P_{t-i\\Delta t}}{\\sum_{i=1}^{n_h} w_{i}^{(h)}},\\quad w_{i}^{(h)} = e^{-\\lambda_h i\\Delta t},",
    "formula_name": "Fair Price Gap"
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
      "qwen/qwen3.7-flash": "\\text{fpg}=frac{p_{\\text{market}}-p_{\\text{fair}}}{p_{\\text{fair}}}\\times100\\%",
      "openai/gpt-5-mini": "\\displaystylefpg_{t}^{(h)}\\=\\\\widehat{p}^{(h)}_t\\-\\p^{\\mathrm{mid}}_t\\\\\\text{with}\\\\widehat{p}^{(h)}_t\\=\\frac{sum_{i=1}^{n_h}w_{i}^{(h)}p_{t-i\\deltat}}{sum_{i=1}^{n_h}w_{i}^{(h)}}\\quadw_{i}^{(h)}=e^{-lambda_hi\\deltat}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "o_market",
        "p_fair",
        "p_market"
      ],
      "openai/gpt-5-mini": [
        "\\deltat",
        "\\hat{sigma}_{fpg}^{(h)}",
        "\\kappa",
        "\\widehat{p}^{(h)}_t",
        "fpg_t^{(h)}",
        "h",
        "lambda_h",
        "p^{mid}_t",
        "p_{t-i\\deltat}",
        "w_i^{(h)}or\\alpha_i^{(h)}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/s0169-2046(03)00038-8",
        "authors",
        "dimitriskarlisioannisntzoufras",
        "doi",
        "edwardo.thorp",
        "https://en.wikipedia.org/wiki/the_mathematics_of_gambling",
        "https://www.sciencedirect.com/science/article/pii/s0169204603000388",
        "themathematicsofgambling",
        "title",
        "url",
        "valuingsportsbets:astatisticalapproach",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.2139/ssrn.2707051",
        "10.2307/3592902",
        "statisticalpropertiesofshort-termpricemovements"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "-11.11%. This indicates the market underprices the event compared to the model (overvalued bet).",
      "openai/gpt-5-mini": "FPG_t^{(10min)} ≈ -$0.239, meaning mid-price is ~24 cents above the history-weighted fair price; normalized gap (if \\hat{\\sigma}=0.05) Z ≈ -4.78 (significant)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


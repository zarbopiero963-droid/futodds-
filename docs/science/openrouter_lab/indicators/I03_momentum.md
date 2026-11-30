# I03 — Momentum (Rate-of-Change with Rolling Normalization)

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle M_{t}^{(p,w)} = \frac{P_t - P_{t-p}}{\sigma_{t,w}} ,\\
\text{where }\sigma_{t,w} = \sqrt{\frac{1}{w-1}\sum_{i=0}^{w-1}\left(\Delta P_{t-i} - \overline{\Delta P}_{t,w}\right)^2},\\
\Delta P_{t} = P_{t} - P_{t-1},\quad\overline{\Delta P}_{t,w}=\frac{1}{w}\sum_{i=0}^{w-1}\Delta P_{t-i},
$$

## Derivation

1. Start with the classical momentum (rate-of-change) over lag p:\\
\displaystyle ROC_{t}^{(p)}=\frac{P_t-P_{t-p}}{P_{t-p}}.\\
This raw ROC mixes scale and volatility; to produce a unitless, volatility-adjusted momentum useful across instruments we normalize the absolute price change by a rolling standard deviation of incremental returns (or price differences).\\
2. Use absolute price increment over lag p: \Delta^{(p)}P_t= P_t-P_{t-p}.\\
3. Estimate short-term variability with a rolling window of length w of one-step increments \Delta P_{t-i}, i=0..w-1. The unbiased sample standard deviation: \\ 
\displaystyle \sigma_{t,w}=\sqrt{\frac{1}{w-1}\sum_{i=0}^{w-1}\left(\Delta P_{t-i}-\overline{\Delta P}_{t,w}\right)^2}. \\ 
4. Define normalized momentum: \\ 
\displaystyle M_{t}^{(p,w)}=\frac{\Delta^{(p)}P_t}{\sigma_{t,w}}=\frac{P_t-P_{t-p}}{\sigma_{t,w}}. \\ 
5. For price series expressed in log-price x_t=\ln P_t, an alternate form uses log-returns: \\ 
\displaystyle M^{(p,w)}_{t,\log}=\frac{\sum_{i=0}^{p-1}r_{t-i}}{\sqrt{\frac{1}{w-1}\sum_{i=0}^{w-1}(r_{t-i}-\overline r_{t,w})^2}},\\ r_t=\ln P_t-\ln P_{t-1}. \\ 
This derivation enforces dimensionless comparability and reduces heteroskedastic scale influence.

## Variables

```json
[
  {
    "name": "P_t",
    "meaning": "asset price at time t",
    "unit": "currency units (e.g., USD)"
  },
  {
    "name": "M_{t}^{(p,w)}",
    "meaning": "normalized momentum at time t with lag p and volatility window w",
    "unit": "dimensionless"
  },
  {
    "name": "p",
    "meaning": "momentum lag (lookback period for change)",
    "unit": "time steps (integer)"
  },
  {
    "name": "w",
    "meaning": "window length for rolling standard deviation",
    "unit": "time steps (integer)"
  },
  {
    "name": "\\sigma_{t,w}",
    "meaning": "rolling sample standard deviation of one-step price increments over w",
    "unit": "currency units"
  },
  {
    "name": "\\Delta P_t",
    "meaning": "one-step price increment P_t - P_{t-1}",
    "unit": "currency units"
  },
  {
    "name": "\\overline{\\Delta P}_{t,w}",
    "meaning": "rolling mean of one-step increments over window w",
    "unit": "currency units"
  }
]
```

## Theoretical algorithm

- 1. Choose p (momentum lag) and w (volatility window) with w >= 2.
- 2. Compute one-step increments ΔP_t = P_t - P_{t-1} for all t.
- 3. For each t >= max(p,w): compute Δ^{(p)}P_t = P_t - P_{t-p}.
- 4. For each t compute rolling mean \overline{ΔP}_{t,w} = (1/w)∑_{i=0}^{w-1}ΔP_{t-i}.
- 5. Compute rolling std σ_{t,w} = sqrt( (1/(w-1))∑_{i=0}^{w-1}(ΔP_{t-i}-\overline{ΔP}_{t,w})^2 ).
- 6. Enforce σ_{t,w} = max(σ_{t,w}, min_sigma) to avoid division by zero.
- 7. Compute M_{t}^{(p,w)} = Δ^{(p)}P_t / σ_{t,w}.
- 8. Optionally smooth M_t (e.g., EMA) or truncate extreme tails for robustness.

## Numeric examples

```json
[
  {
    "setup": "Daily closing prices P_t for t=0..10: {100,101,102,103,104,103,105,106,108,109,110}. Choose p=3, w=5, min_sigma=0.0001.",
    "steps": "Compute ΔP_t: {-,1,1,1,1,-1,2,1,2,1,1}. For t=10: Δ^{(3)}P_{10}=P_{10}-P_{7}=110-106=4. Rolling window increments for t=10 (w=5) use ΔP_{10..6}={1,2,1,2,1} with mean 1.4. Sample variance = (1/(5-1)) * sum((xi-1.4)^2) = (1/4)*(0.16+0.36+0.16+0.36+0.16)= (1/4)*1.2=0.3. σ_{10,5}=sqrt(0.3)=0.5477226. Then M_{10}^{(3,5)}=4/0.5477226≈7.305.",
    "expected": "Dimensionless momentum ≈ 7.305, indicating a strong volatility-adjusted upward move over p=3 days."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Technical Analysis of Stock Market Trends", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Edwards, R. H., & Magee, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "Technical Analysis of Financial Markets: A Comprehensive Guide to Trading Methods and Applications", "authors": "John J. Murphy", "year": 1999, "doi": "", "url": "https://books.google.com/books?id=FV9jQgAACAAJ", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "The Econometrics of Financial Markets", "authors": "John Y. Campbell, Andrew W. Lo, A. Craig MacKinlay", "year": 1997, "doi": "10.2307/2710503", "url": "https://doi.org/10.2307/2710503", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Measuring Momentum in Equity Markets", "authors": "Jegadeesh, Narasimhan", "year": 1993, "doi": "10.2307/2328882", "url": "https://doi.org/10.2307/2328882", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle M_{t}^{(p,w)} = \\frac{P_t - P_{t-p}}{\\sigma_{t,w}} ,\\\\\n\\text{where }\\sigma_{t,w} = \\sqrt{\\frac{1}{w-1}\\sum_{i=0}^{w-1}\\left(\\Delta P_{t-i} - \\overline{\\Delta P}_{t,w}\\right)^2},\\\\\n\\Delta P_{t} = P_{t} - P_{t-1},\\quad\\overline{\\Delta P}_{t,w}=\\frac{1}{w}\\sum_{i=0}^{w-1}\\Delta P_{t-i},",
    "formula_name": "Momentum (Rate-of-Change with Rolling Normalization)"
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
      "qwen/qwen3.7-flash": "\\text{momentum}_t=frac{p_t-p_{t-l}}{p_{t-l}}\\times100",
      "openai/gpt-5-mini": "\\displaystylem_{t}^{(pw)}=frac{p_t-p_{t-p}}{sigma_{tw}}\\\\\\text{where}sigma_{tw}=\\sqrt{frac{1}{w-1}sum_{i=0}^{w-1}(\\deltap_{t-i}-\\overline{\\deltap}_{tw})^2}\\\\\\deltap_{t}=p_{t}-p_{t-1}\\quad\\overline{\\deltap}_{tw}=frac{1}{w}sum_{i=0}^{w-1}\\deltap_{t-i}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "l",
        "p_t",
        "p_{t-l}"
      ],
      "openai/gpt-5-mini": [
        "\\deltap_t",
        "\\overline{\\deltap}_{tw}",
        "m_{t}^{(pw)}",
        "p",
        "p_t",
        "sigma_{tw}",
        "w"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "authors",
        "doi",
        "edwardsr.h.&mageej.",
        "technicalanalysisofstockmarkettrends",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.2307/2328882",
        "10.2307/2710503",
        "technicalanalysisoffinancialmarkets:acomprehensiveguidetotradingmethodsandapplications"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Momentum = +4.0",
      "openai/gpt-5-mini": "Dimensionless momentum ≈ 7.305, indicating a strong volatility-adjusted upward move over p=3 days."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


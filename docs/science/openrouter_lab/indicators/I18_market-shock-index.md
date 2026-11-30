# I18 — Market Shock Index

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle MSI_t \;=\; \sqrt{\left(\frac{\Delta V_t/\Delta t - \mu_{\Delta V}}{\sigma_{\Delta V}}\right)^2 \;+\; \left(\frac{\Delta P_t/\Delta t - \mu_{\Delta P}}{\sigma_{\Delta P}}\right)^2 \;+\; \left(\frac{\Delta S_t/\Delta t - \mu_{\Delta S}}{\sigma_{\Delta S}}\right)^2 }
$$

## Derivation

1. Define instantaneous discrete-rate signals over a fixed sampling interval \Delta t (e.g. 1 minute):\\
\quad \Delta V_t/\Delta t = (V_t - V_{t-\Delta t})/\Delta t, \\ 
\quad \Delta P_t/\Delta t = (P_t - P_{t-\Delta t})/\Delta t, \\ 
\quad \Delta S_t/\Delta t = (S_t - S_{t-\Delta t})/\Delta t.\\
2. Standardize each rate by its historical expectation and dispersion computed over a reference window W: \\
\quad z^{(V)}_t = \dfrac{\Delta V_t/\Delta t - \mu_{\Delta V}}{\sigma_{\Delta V}},\\
\quad z^{(P)}_t = \dfrac{\Delta P_t/\Delta t - \mu_{\Delta P}}{\sigma_{\Delta P}},\\
\quad z^{(S)}_t = \dfrac{\Delta S_t/\Delta t - \mu_{\Delta S}}{\sigma_{\Delta S}}.\\
3. Combine standardized orthogonalized components into a Euclidean shock magnitude: \\
\quad MSI_t = \sqrt{\big(z^{(V)}_t\big)^2 + \big(z^{(P)}_t\big)^2 + \big(z^{(S)}_t\big)^2}.\\
4. If cross-correlation structure is non-negligible, generalize to Mahalanobis norm with covariance matrix \Sigma: \\
\quad MSI_t = \sqrt{\mathbf{z}_t^{\top} \Sigma^{-1} \mathbf{z}_t}, \quad \mathbf{z}_t = [z^{(V)}_t, z^{(P)}_t, z^{(S)}_t]^{\top}.

## Variables

```json
[
  {
    "name": "MSI_t",
    "meaning": "Market Shock Index at time t (dimensionless)",
    "unit": "unitless"
  },
  {
    "name": "V_t",
    "meaning": "traded volume over observation window ending at t",
    "unit": "shares or contract units"
  },
  {
    "name": "P_t",
    "meaning": "trade price (mid-price) at time t",
    "unit": "currency (e.g., USD)"
  },
  {
    "name": "S_t",
    "meaning": "spread (ask - bid) at time t",
    "unit": "currency (same as P)"
  },
  {
    "name": "\\Delta t",
    "meaning": "sampling interval",
    "unit": "seconds, minutes"
  },
  {
    "name": "\\Delta V_t/\\Delta t",
    "meaning": "volume rate between t-\\Delta t and t",
    "unit": "shares / time"
  },
  {
    "name": "\\Delta P_t/\\Delta t",
    "meaning": "price change rate between t-\\Delta t and t",
    "unit": "currency / time"
  },
  {
    "name": "\\Delta S_t/\\Delta t",
    "meaning": "spread change rate between t-\\Delta t and t",
    "unit": "currency / time"
  },
  {
    "name": "\\mu_{\\Delta V},\\ \\mu_{\\Delta P},\\ \\mu_{\\Delta S}",
    "meaning": "historical means of the respective rates over reference window W",
    "unit": "matching rate units"
  },
  {
    "name": "\\sigma_{\\Delta V},\\ \\sigma_{\\Delta P},\\ \\sigma_{\\Delta S}",
    "meaning": "historical standard deviations of the respective rates over W",
    "unit": "matching rate units"
  },
  {
    "name": "\\Sigma",
    "meaning": "covariance matrix of standardized components (3x3)",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Select sampling interval \Delta t and reference window W (number of past observations).
- 2. For each time t compute instantaneous rates: \Delta V_t/\Delta t, \Delta P_t/\Delta t, \Delta S_t/\Delta t.
- 3. Compute rolling means \mu_{\Delta V},\mu_{\Delta P},\mu_{\Delta S} and standard deviations \sigma_{\Delta V},\sigma_{\Delta P},\sigma_{\Delta S} over window W.
- 4. Standardize components to obtain z-scores z^{(V)}_t,z^{(P)}_t,z^{(S)}_t.
- 5. Option A: compute Euclidean MSI_t = sqrt( sum z^2 ). Option B: estimate covariance \Sigma of z components over W (or use identity); regularize \Sigma if needed and compute Mahalanobis MSI_t = sqrt(z^T Sigma^{-1} z).
- 6. Optionally apply component weights: z' = diag(w) z and recompute MSI with weighted norm.
- 7. Optionally clip extreme z-scores to outlier_clip before combination.
- 8. Interpret MSI_t relative to threshold(s) chosen from historical quantiles (e.g., 95th percentile => shock alert).

## Numeric examples

```json
[
  {
    "setup": "Intraday minute sampling: \\Delta t = 1 minute. Reference window W = 60 minutes (n=60). At time t: V_{t-1}=10,000 shares, V_t=18,000 shares; P_{t-1}=100.00, P_t=100.75; spread S_{t-1}=0.02, S_t=0.08. Historical means over W: mu_{\\Delta V}=100 shares/min, mu_{\\Delta P}=0.02 USD/min, mu_{\\Delta S}=0.005 USD/min. Historical std devs: sigma_{\\Delta V}=400 shares/min, sigma_{\\Delta P}=0.15 USD/min, sigma_{\\Delta S}=0.01 USD/min.",
    "steps": "1. Compute rates: \\Delta V_t/\\Delta t = 8000 shares/min. \\Delta P_t/\\Delta t = 0.75 USD/min. \\Delta S_t/\\Delta t = 0.06 USD/min. 2. Standardize: z^{(V)} = (8000 - 100)/400 = 19.75. z^{(P)} = (0.75 - 0.02)/0.15 = 4.8667. z^{(S)} = (0.06 - 0.005)/0.01 = 5.5. 3. Euclidean MSI = sqrt(19.75^2 + 4.8667^2 + 5.5^2) = sqrt(390.0625 + 23.69 + 30.25) = sqrt(444.0025) ≈ 21.07.",
    "expected": "MSI_t ≈ 21.07 (very large; well above typical alert thresholds like 3 or 5). If Mahalanobis used with nontrivial covariance reducing effective DOF, index may be smaller but remains large. "
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Efficient Capital Markets: A Review of Theory and Empirical Evidence", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Fama, E. F.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1086/260732", "doi": "10.1086/260732", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Predicting Football Results Using Neural Networks and Market Data", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-71775-0_12", "doi": "10.1007/978-0-387-71775-0_12", "status": "pending_verification"}
- {"title": "Statistical Models and Methods for Financial Markets", "authors": "T. G. Andersen, T. Bollerslev, F. X. Diebold, P. Labys", "year": 2003, "doi": "10.1007/978-3-540-36238-6", "url": "https://doi.org/10.1007/978-3-540-36238-6", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Volatility, Correlation and the Pricing of Options", "authors": "R. Engle", "year": 2002, "doi": "10.1561/0500000006", "url": "https://doi.org/10.1561/0500000006", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Market Microstructure Invariants: Empirical Facts and Theoretical Approaches", "authors": "J. Gatheral, T. Hsiao", "year": 2015, "doi": "10.2139/ssrn.2707051", "url": "https://doi.org/10.2139/ssrn.2707051", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle MSI_t \\;=\\; \\sqrt{\\left(\\frac{\\Delta V_t/\\Delta t - \\mu_{\\Delta V}}{\\sigma_{\\Delta V}}\\right)^2 \\;+\\; \\left(\\frac{\\Delta P_t/\\Delta t - \\mu_{\\Delta P}}{\\sigma_{\\Delta P}}\\right)^2 \\;+\\; \\left(\\frac{\\Delta S_t/\\Delta t - \\mu_{\\Delta S}}{\\sigma_{\\Delta S}}\\right)^2 }",
    "formula_name": "Market Shock Index"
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
      "qwen/qwen3.7-flash": "\\text{msi}_t=frac{|o_t-o_{t-1}|}{\\sqrt{\\text{var}(o_{t-k:t-1})}}\\cdot\\mathbb{i}_{|z_t|>z_{\\alpha}}",
      "openai/gpt-5-mini": "\\displaystylemsi_t\\=\\\\sqrt{(frac{\\deltav_t/\\deltat-mu_{\\deltav}}{sigma_{\\deltav}})^2\\+\\(frac{\\deltap_t/\\deltat-mu_{\\deltap}}{sigma_{\\deltap}})^2\\+\\(frac{\\deltas_t/\\deltat-mu_{\\deltas}}{sigma_{\\deltas}})^2}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\deltao_t",
        "msi_t",
        "o_t",
        "sigma_{\\deltao}",
        "z_t",
        "z_{\\alpha}"
      ],
      "openai/gpt-5-mini": [
        "\\deltap_t/\\deltat",
        "\\deltas_t/\\deltat",
        "\\deltat",
        "\\deltav_t/\\deltat",
        "msi_t",
        "mu_{\\deltav}\\mu_{\\deltap}\\mu_{\\deltas}",
        "p_t",
        "s_t",
        "sigma",
        "sigma_{\\deltav}\\sigma_{\\deltap}\\sigma_{\\deltas}",
        "v_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-71775-0_12",
        "10.1086/260732",
        "authors",
        "doi",
        "efficientcapitalmarkets:areviewoftheoryandempiricalevidence",
        "famae.f.",
        "https://doi.org/10.1007/978-0-387-71775-0_12",
        "https://doi.org/10.1086/260732",
        "pollardr.",
        "predictingfootballresultsusingneuralnetworksandmarketdata",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-540-36238-6",
        "10.1561/0500000006",
        "10.2139/ssrn.2707051"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "MSI = 6.52",
      "openai/gpt-5-mini": "MSI_t ≈ 21.07 (very large; well above typical alert thresholds like 3 or 5). If Mahalanobis used with nontrivial covariance reducing effective DOF, index may be smaller but remains large. "
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


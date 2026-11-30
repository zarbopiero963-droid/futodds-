# I54 — Underdog Resistance Index (URI)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\mathrm{URI} = \frac{\Delta p_{U\leftarrow M}}{\sigma_{p_U}} = \frac{p_U - p_M}{\sqrt{\mathrm{Var}(p_U)}},
$$

## Derivation

Derivation (theoretical justification): \\
1. For an underdog U (lower implied probability) we are interested in its "resistance" to becoming less competitive relative to the matchup median or the favourite. Define a reference competitor M (often the median-probability opponent or the favourite). For this index we choose M as the market median or the immediate superior rival (the next-highest probability above p_U).\\
2. Resistance is high when the gap \Delta p_{U\leftarrow M} = p_U - p_M (note: this will be negative if p_U < p_M; use absolute or sign conventions; here we assume M > U, so define positive gap as p_M - p_U and invert sign to keep URI positive for resistance). To produce a positive, interpretable index we define \Delta p = p_M - p_U > 0 and then resistance is the z-score of that margin relative to the underdog's uncertainty: URI = \Delta p / \sigma_{p_U}.\\
3. Rearranged as above, URI is the number of standard deviations by which the underdog trails its reference; larger URI means larger standardized gap (i.e., more "resistant" to overcoming the gap). For convenience we use the reciprocal or sign variants in alternative formulations; the form above is standard z-type statistic.

## Variables

```json
[
  {
    "name": "URI",
    "meaning": "Underdog Resistance Index (dimensionless; larger = more resistant to upward movement)",
    "unit": "unitless"
  },
  {
    "name": "p_U",
    "meaning": "Implied probability of the underdog prior to match start",
    "unit": "unitless (0 to 1)"
  },
  {
    "name": "p_M",
    "meaning": "Reference probability (median market probability or immediate superior rival p_{superior})",
    "unit": "unitless (0 to 1)"
  },
  {
    "name": "\\Delta p_{U\\leftarrow M}",
    "meaning": "Reference margin; interpreted here as p_M - p_U > 0",
    "unit": "unitless (0 to 1)"
  },
  {
    "name": "\\sigma_{p_U}",
    "meaning": "Standard deviation (uncertainty) of p_U under the chosen probability model",
    "unit": "unitless (0 to 1)"
  }
]
```

## Theoretical algorithm

- 1. Collect pre-match implied probabilities p_i for all outcomes; identify underdog U of interest and reference M (nearest superior or market median).
- 2. Compute margin \Delta p = p_M - p_U (>0 by construction). If \Delta p \le 0, U is not underdog relative to M; choose alternative reference.
- 3. Estimate \sigma_{p_U} via delta method, bootstrap, or posterior SD from Bayesian model.
- 4. Compute URI = \Delta p / \sigma_{p_U}. Interpret as z-score: URI >> 1 indicates large standardized gap (high resistance); URI ≈ 0 indicates indistinguishability; URI < 1 indicates underdog within one standard deviation and thus more likely to overcome.
- 5. Optionally convert URI to tail probability using standard normal: P = 1 - \Phi(URI) if error distribution is approximated Gaussian.

## Numeric examples

```json
[
  {
    "setup": "p_U = 0.18 (underdog), p_M (nearest superior) = 0.30, margin \\Delta p = 0.12. Delta-method yields \\sigma_{p_U} = 0.05.",
    "steps": "URI = 0.12 / 0.05 = 2.4. Tail probability under N(0,1): P = 1 - \\Phi(2.4) ≈ 0.0082 (0.82%).",
    "expected": "URI = 2.4, indicating the underdog is ~2.4 SD below the reference — low chance to overcome if Gaussian approximations hold."
  },
  {
    "setup": "p_U = 0.22, p_M = 0.25, margin = 0.03, \\sigma_{p_U} = 0.04.",
    "steps": "URI = 0.03 / 0.04 = 0.75. Tail P = 1 - \\Phi(0.75) ≈ 0.2266.",
    "expected": "URI = 0.75, indicating the underdog lies within one SD and has substantial chance to move upward."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Hierarchical Modeling of Team Performance in Professional Sports", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Saini, R., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-71997-7", "doi": "10.1007/978-3-319-71997-7", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Generalized Linear Models", "doi": "", "status": "pending_verification"}
- {"title": "McCullagh, P., Nelder, J.A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4899-6617-8", "doi": "10.1007/978-1-4899-6617-8", "status": "pending_verification"}
- {"title": "Applied Predictive Modeling and Uncertainty Quantification (z-statistics and delta method applications)", "doi": "", "status": "pending_verification"}
- {"title": "Hastie, T., Tibshirani, R., Friedman, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-84858-7", "doi": "10.1007/978-0-387-84858-7", "status": "pending_verification"}
- {"title": "Odds and Probability: Statistical Foundations for Betting Markets", "doi": "", "status": "pending_verification"}
- {"title": "Levitt, S., Gjerstad, S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.jebo.2013.04.007", "doi": "10.1016/j.jebo.2013.04.007", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\mathrm{URI} = \\frac{\\Delta p_{U\\leftarrow M}}{\\sigma_{p_U}} = \\frac{p_U - p_M}{\\sqrt{\\mathrm{Var}(p_U)}},",
    "formula_name": "Underdog Resistance Index (URI)"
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
      "qwen/qwen3.7-flash": "r=frac{\\hat{mu}_u}{mu_{baseline}}\\cdot\\exp(-\\gamma\\cdotfrac{\\hat{mu}_f-mu_{baseline}}{sigma_{baseline}})",
      "openai/gpt-5-mini": "\\mathrm{uri}=frac{\\deltap_{uarrowm}}{sigma_{p_u}}=frac{p_u-p_m}{\\sqrt{\\mathrm{var}(p_u)}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\gamma",
        "\\hat{mu}_f",
        "\\hat{mu}_u",
        "mu_{baseline}",
        "r",
        "sigma_{baseline}"
      ],
      "openai/gpt-5-mini": [
        "\\deltap_{uarrowm}",
        "p_m",
        "p_u",
        "sigma_{p_u}",
        "uri"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4899-6617-8",
        "10.1007/978-3-319-71997-7",
        "authors",
        "doi",
        "generalizedlinearmodels",
        "hierarchicalmodelingofteamperformanceinprofessionalsports",
        "https://link.springer.com/book/10.1007/978-1-4899-6617-8",
        "https://link.springer.com/book/10.1007/978-3-319-71997-7",
        "mccullaghp.nelderj.a.",
        "sainir.etal.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-0-387-84858-7",
        "10.1016/j.jebo.2013.04.007",
        "appliedpredictivemodelinganduncertaintyquantification(z-statisticsanddeltamethodapplications)",
        "authors",
        "doi",
        "hastiet.tibshiranir.friedmanj.",
        "https://doi.org/10.1007/978-0-387-84858-7",
        "https://doi.org/10.1016/j.jebo.2013.04.007",
        "levitts.gjerstads.",
        "oddsandprobability:statisticalfoundationsforbettingmarkets",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "R = 0.717 (below baseline resistance; underdog unlikely to overcome elite favourite)",
      "openai/gpt-5-mini": "URI = 0.75, indicating the underdog lies within one SD and has substantial chance to move upward."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 58 — Weighted Head-to-Head (Weighted H2H)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\hat{\mu}^{H2H}_{i,j} = \frac{\sum_{k=1}^{K} w_k\, g_{i,j,k}}{\sum_{k=1}^{K} w_k}, \qquad w_k = \exp\!\left(-\lambda\,(t^{\ast}-t_k)\right)\cdot \omega_{c(k)}
$$

## Derivation

Let the historical meetings between teams i and j be indexed k=1..K with ages \Delta t_k = t^{\ast}-t_k (in years) relative to forecast date t^{\ast}, and goal differential g_{i,j,k}=G^{i}_k-G^{j}_k. A kernel-weighted estimator is the Nadaraya-Watson form applied to the time axis: \hat{\mu}=\sum_k K_h(\Delta t_k)g_k/\sum_k K_h(\Delta t_k), with exponential kernel K_\lambda(\Delta t)=e^{-\lambda\Delta t}. Multiplying by a competition-class weight \omega_{c(k)} (e.g. domestic cup vs league, neutral vs home) adjusts for heterogeneous stakes. The estimator is consistent for the local mean under stationarity; bias increases with \lambda small (oversmoothing) and variance increases with \lambda large (few effective observations). The effective sample size is n_{eff}=(\sum w_k)^2/\sum w_k^2, used to form a shrinkage toward the prior mean via \tilde{\mu}=\frac{n_{eff}\hat{\mu}+\kappa\mu_0}{n_{eff}+\kappa}.

## Variables

```json
[
  {
    "name": "\\hat{\\mu}^{H2H}_{i,j}",
    "meaning": "Weighted expected goal differential of team i versus j",
    "unit": "goals"
  },
  {
    "name": "g_{i,j,k}",
    "meaning": "Goal differential in the k-th historical meeting",
    "unit": "goals"
  },
  {
    "name": "t^{\\ast}",
    "meaning": "Forecast reference date",
    "unit": "years (or match-day index)"
  },
  {
    "name": "t_k",
    "meaning": "Date of k-th meeting",
    "unit": "years"
  },
  {
    "name": "\\lambda",
    "meaning": "Time-decay rate",
    "unit": "1/year"
  },
  {
    "name": "\\omega_{c(k)}",
    "meaning": "Competition/venue importance weight",
    "unit": "dimensionless"
  },
  {
    "name": "n_{eff}",
    "meaning": "Effective number of meetings",
    "unit": "dimensionless"
  },
  {
    "name": "\\kappa",
    "meaning": "Shrinkage pseudo-count",
    "unit": "dimensionless"
  },
  {
    "name": "\\mu_0",
    "meaning": "Prior expected goal differential (e.g. Elo-implied)",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. Collect all meetings between i and j up to t^{\ast}, retaining at most K_{max} most recent.
- 2. For each meeting compute age \Delta t_k and goal differential g_{i,j,k}.
- 3. Assign competition weight \omega_{c(k)} from a fixed lookup table.
- 4. Compute raw weights w_k=e^{-\lambda\Delta t_k}\omega_{c(k)}.
- 5. Compute the weighted mean \hat{\mu}^{H2H}_{i,j}.
- 6. Compute n_{eff} from the weights.
- 7. Shrink toward the prior \mu_0 with pseudo-count \kappa to obtain \tilde{\mu}.
- 8. Return \tilde{\mu} and n_{eff} as a reliability indicator.

## Numeric examples

```json
[
  {
    "setup": "Three meetings: (t_k, g_k, \\omega) = (2 yr ago, +1, 1.0), (4 yr ago, +2, 1.0), (6 yr ago, -1, 1.2). \\lambda=0.3, \\kappa=5, \\mu_0=0.4.",
    "steps": "w_1=e^{-0.6}=0.549; w_2=e^{-1.2}=0.301; w_3=e^{-1.8}×1.2=0.198×1.2=0.238. \\sum w=1.088. \\sum wg = 0.549(1)+0.301(2)+0.238(-1)=0.549+0.602-0.238=0.913. \\hat{\\mu}=0.913/1.088=0.839. n_{eff}=(1.088)^2/(0.301+0.091+0.057)=1.184/0.449≈2.64. \\tilde{\\mu}=(2.64·0.839+5·0.4)/(2.64+5)=(2.215+2.0)/7.64=0.552.",
    "expected": "Shrunk weighted H2H ≈ +0.55 goals, with n_{eff}≈2.6 indicating low reliability."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Bayesian Data Analysis (3rd ed.)", "authors": "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., Rubin, D. B.", "year": 2013, "doi": "10.1201/b16018", "url": "https://doi.org/10.1201/b16018", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Kernel smoothing (Nadaraya-Watson estimator), in Wand & Jones 'Kernel Smoothing'", "authors": "Wand, M. P., Jones, M. C.", "year": 1995, "doi": "10.1201/b14876", "url": "https://doi.org/10.1201/b14876", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Dixon and Coles model for football scores", "authors": "Dixon, M. J., Coles, S. G.", "year": 1997, "doi": "10.1111/1467-9876.00065", "url": "https://doi.org/10.1111/1467-9876.00065", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\hat{\\mu}^{H2H}_{i,j} = \\frac{\\sum_{k=1}^{K} w_k\\, g_{i,j,k}}{\\sum_{k=1}^{K} w_k}, \\qquad w_k = \\exp\\!\\left(-\\lambda\\,(t^{\\ast}-t_k)\\right)\\cdot \\omega_{c(k)}",
    "formula_name": "Weighted Head-to-Head (Weighted H2H)"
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
      "qwen/qwen3.7-flash": "p_w(k)=frac{sum_{i=1}^{n}w_i\\cdot\\mathbb{i}(y_i=k)+\\beta}{sum_{i=1}^{n}w_i+3\\beta}\\quadw_i=\\exp(-\\gamma\\deltat_i)\\cdot\\phi(c_i)",
      "anthropic/claude-haiku-5.5": "\\hat{mu}^{h2h}_{ij}=frac{sum_{k=1}^{k}w_k\\g_{ijk}}{sum_{k=1}^{k}w_k}\\qquadw_k=\\exp\\!(-lambda\\(t^{\\ast}-t_k))\\cdot\\omega_{c(k)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\gamma",
        "\\mathbb{i}()",
        "\\phi(c_i)",
        "p_w(k)",
        "w_i"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\hat{mu}^{h2h}_{ij}",
        "\\kappa",
        "\\omega_{c(k)}",
        "g_{ijk}",
        "lambda",
        "mu_0",
        "n_{eff}",
        "t^{\\ast}",
        "t_k"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "10.1201/b14876",
        "10.1201/b16018"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


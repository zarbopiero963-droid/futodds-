# I53 — Favourite Fragility Index (FFI)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\mathrm{FFI} = \log\left(1 + \frac{\sigma_{p_F}}{\Delta p_{F\to N}}\right) = \log\left(1 + \frac{\sqrt{\mathrm{Var}(p_F)}}{p_F - p_N}\right),
$$

## Derivation

Derivation (theoretical justification): \\
1. Let p_F and p_N be the pre-match implied probabilities for the favourite (F) and the nearest non-favourite (nearest rival, N). The notion of "fragility" is that a favourite is fragile if small perturbations (model uncertainty or market noise) can make it no longer the favourite.\\
2. Define the margin \Delta p_{F\to N} = p_F - p_N > 0 for a favourite. If the uncertainty (standard deviation) of p_F is of the order of this margin, the identity of the favourite is unstable. Thus a natural dimensionless measure is \sigma_{p_F} / \Delta p_{F\to N}.\\
3. To map this positive ratio into a conveniently scaled index with diminishing sensitivity for large ratios and that is bounded below by 0, apply a logarithmic transform with +1 offset to keep 0 when numerator is 0. Hence FFI = \log\left(1 + \frac{\sigma_{p_F}}{\Delta p_{F\to N}}\right). \\
4. If p_F is obtained from a probability model (e.g., bookmaker-implied odds calibrated for margin), then \mathrm{Var}(p_F) comes either from a parametric model of odds uncertainty or from bootstrapped/resampling methods; substitute \sigma_{p_F}=\sqrt{\mathrm{Var}(p_F)}.\\
5. In full form, if p_F and p_N are estimated from a multinomial logistic model with parameter vector \theta and covariance matrix \Sigma_\theta, then propagate uncertainty by the delta method: \\
\quad p_F = g_F(\theta), \quad \mathrm{Var}(p_F) \approx \nabla_\theta g_F(\theta)^T \Sigma_\theta \nabla_\theta g_F(\theta).\\
Substitute into FFI to obtain the expression above.

## Variables

```json
[
  {
    "name": "FFI",
    "meaning": "Favourite Fragility Index (dimensionless, monotone nondecreasing in fragility)",
    "unit": "unitless"
  },
  {
    "name": "p_F",
    "meaning": "Implied probability of the favourite (prior to match start)",
    "unit": "unitless (0 to 1)"
  },
  {
    "name": "p_N",
    "meaning": "Implied probability of the nearest rival (second-highest implied probability)",
    "unit": "unitless (0 to 1)"
  },
  {
    "name": "\\Delta p_{F\\to N}",
    "meaning": "Probability margin between favourite and nearest rival, p_F - p_N",
    "unit": "unitless (0 to 1)"
  },
  {
    "name": "\\sigma_{p_F}",
    "meaning": "Standard deviation (uncertainty) of p_F under the chosen probability model",
    "unit": "unitless (0 to 1)"
  }
]
```

## Theoretical algorithm

- 1. Obtain model or market implied probabilities p_i for all outcomes i before the match (PRE-MATCH).
- 2. Identify favourite F (max p_i) and nearest rival N (second-highest p_i); compute \Delta p_{F\to N} = p_F - p_N. If \Delta p_{F\to N} \le 0, F is undefined (no favourite) and FFI is inapplicable.
- 3. Choose an uncertainty estimation method for p_F: (a) if model parameters \theta with covariance \Sigma_\theta exist, compute \mathrm{Var}(p_F) via the delta method; (b) else use bootstrap/resampling on historical-implied odds; (c) if Bayesian posterior available, use posterior SD.
- 4. Optionally apply calibration factor k to \sigma_{p_F} to account for observed over/under-dispersion: \sigma_{p_F} \leftarrow k\sigma_{p_F}.
- 5. Compute FFI = \log\left(1 + \dfrac{\sigma_{p_F}}{\Delta p_{F\to N}}\right).
- 6. Interpret scale: FFI \approx 0 indicates stable favourite; larger values indicate increased fragility. Optionally map to standardized banding for decision rules.

## Numeric examples

```json
[
  {
    "setup": "p_F = 0.55, p_N = 0.40, margin \\Delta p = 0.15. Suppose delta-method gives \\sigma_{p_F} = 0.04.",
    "steps": "Compute ratio r = \\sigma_{p_F}/\\Delta p = 0.04/0.15 = 0.2666...; FFI = ln(1 + r) = ln(1.2666) = 0.236. Interpretation: moderate fragility; a one-sigma perturbation uses ~27% of margin.",
    "expected": "FFI ≈ 0.236 (dimensionless)"
  },
  {
    "setup": "p_F = 0.35, p_N = 0.33, margin 0.02, \\sigma_{p_F}=0.03 (high uncertainty).",
    "steps": "r = 0.03/0.02 = 1.5; FFI = ln(2.5) = 0.9163.",
    "expected": "FFI ≈ 0.916, indicating high fragility (one-sigma perturbation exceeds margin)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Hierarchical Bayesian Analysis of Home Advantage in Major League Baseball", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Carlin, F.B., Gelfand, A.E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.1996.10476981", "doi": "10.1080/01621459.1996.10476981", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Inverse Mills Ratio and Tail Risk in Sports Forecasting", "doi": "", "status": "pending_verification"}
- {"title": "Saini, R., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-71997-7_4", "doi": "10.1007/978-3-319-71997-7_4", "status": "pending_verification"}
- {"title": "Statistical Methods for Comparing Probabilities and Bootstrap Resampling in Odds Modeling", "doi": "", "status": "pending_verification"}
- {"title": "General reference; conceptual basis from statistical decision theory", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11222-010-9199-1", "doi": "10.1007/s11222-010-9199-1", "status": "pending_verification"}
- {"title": "Delta Method and Its Application in Probability Estimation", "doi": "", "status": "pending_verification"}
- {"title": "Wooldridge, J. M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511806903", "doi": "10.1017/CBO9780511806903", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\mathrm{FFI} = \\log\\left(1 + \\frac{\\sigma_{p_F}}{\\Delta p_{F\\to N}}\\right) = \\log\\left(1 + \\frac{\\sqrt{\\mathrm{Var}(p_F)}}{p_F - p_N}\\right),",
    "formula_name": "Favourite Fragility Index (FFI)"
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
      "qwen/qwen3.7-flash": "f=frac{\\phi(\\alpha)}{1-\\phi(\\alpha)}\\cdotfrac{sigma_d}{mu_d}\\quad\\alpha=frac{mu_d}{sigma_d}",
      "openai/gpt-5-mini": "\\mathrm{ffi}=\\log(1+frac{sigma_{p_f}}{\\deltap_{f\\ton}})=\\log(1+frac{\\sqrt{\\mathrm{var}(p_f)}}{p_f-p_n})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha",
        "\\phi",
        "f",
        "mu_d",
        "sigma_d"
      ],
      "openai/gpt-5-mini": [
        "\\deltap_{f\\ton}",
        "ffi",
        "p_f",
        "p_n",
        "sigma_{p_f}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-319-71997-7_4",
        "10.1080/01621459.1996.10476981",
        "ahierarchicalbayesiananalysisofhomeadvantageinmajorleaguebaseball",
        "authors",
        "carlinf.b.gelfanda.e.",
        "doi",
        "https://link.springer.com/chapter/10.1007/978-3-319-71997-7_4",
        "https://www.tandfonline.com/doi/abs/10.1080/01621459.1996.10476981",
        "inversemillsratioandtailriskinsportsforecasting",
        "sainir.etal.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/s11222-010-9199-1",
        "10.1017/cbo9780511806903",
        "authors",
        "deltamethodanditsapplicationinprobabilityestimation",
        "doi",
        "generalreferenceconceptualbasisfromstatisticaldecisiontheory",
        "https://doi.org/10.1007/s11222-010-9199-1",
        "https://doi.org/10.1017/cbo9780511806903",
        "statisticalmethodsforcomparingprobabilitiesandbootstrapresamplinginoddsmodeling",
        "title",
        "url",
        "wooldridgej.m.",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "F = 2.29 (high fragility; favourite vulnerable to small adverse shifts)",
      "openai/gpt-5-mini": "FFI ≈ 0.916, indicating high fragility (one-sigma perturbation exceeds margin)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


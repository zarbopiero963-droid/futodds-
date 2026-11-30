# 190 — Gumbel Copula

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\( C(u_1, \dots, u_d; \theta) = \exp\left( -\left( \sum_{i=1}^d (-\log u_i)^\theta \right)^{1/\theta} \right) \)
$$

## Derivation

The Gumbel copula is an Archimedean copula, characterized by its generator function. For a d-dimensional Gumbel copula, the generator function is given by \( \phi(t) = (-\log t)^\theta \) for \( t \in (0, 1] \) and \( \theta \ge 1 \). The inverse generator is \( \phi^{-1}(t) = \exp(-t^{1/\theta}) \). \n\nFor an Archimedean copula, the general form is \( C(u_1, \dots, u_d) = \phi^{-1}(\phi(u_1) + \dots + \phi(u_d)) \). \n\nSubstituting the Gumbel generator function: \n\n\( C(u_1, \dots, u_d; \theta) = \phi^{-1}\left( \sum_{i=1}^d \phi(u_i) \right) \) \n\n\( = \phi^{-1}\left( \sum_{i=1}^d (-\log u_i)^\theta \right) \) \n\n\( = \exp\left( -\left( \sum_{i=1}^d (-\log u_i)^\theta \right)^{1/\theta} \right) \) \n\nThis derivation shows how the Gumbel copula is constructed from its specific generator function within the broader class of Archimedean copulas. The parameter \( \theta \) controls the strength of dependence.

## Variables

```json
[
  {
    "name": "\\( u_i \\)",
    "meaning": "Cumulative distribution function (CDF) value for the i-th marginal variable, \\( u_i = F_i(x_i) \\)",
    "unit": "Dimensionless (probability, \\( u_i \\in [0,1] \\))"
  },
  {
    "name": "\\( d \\)",
    "meaning": "Number of marginal variables (dimension of the copula)",
    "unit": "Dimensionless (integer)"
  }
]
```

## Theoretical algorithm

- 1. **Define Marginal CDFs:** Obtain the cumulative distribution functions \( F_1(x_1), \dots, F_d(x_d) \) for each of the \( d \) random variables. These can be empirical or theoretical.
- 2. **Transform to Uniform Margins:** Apply the probability integral transform to each variable: \( u_i = F_i(x_i) \). This transforms the original data to values in \( [0,1] \).
- 3. **Estimate Dependence Parameter \( \theta \):** Estimate the parameter \( \theta \) from the transformed uniform data. Common methods include maximum likelihood estimation (MLE), inference functions for margins (IFM), or method of moments (e.g., based on Kendall's \( \tau \) or Spearman's \( \rho \)). For a bivariate Gumbel copula, \( \theta = 1 / (1 - \tau) \) where \( \tau \) is Kendall's rank correlation coefficient.
- 4. **Construct the Copula Function:** Substitute the estimated \( \theta \) and the uniform margins \( u_i \) into the Gumbel copula formula to obtain the joint CDF \( C(u_1, \dots, u_d; \hat{\theta}) \).
- 5. **Sampling (if needed):** To generate samples from the Gumbel copula, one can use the conditional distribution method or the inverse transform sampling method, often involving numerical root-finding for higher dimensions.

## Numeric examples

```json
[
  {
    "setup": "Consider a bivariate Gumbel copula for two variables, \\( X_1 \\) and \\( X_2 \\), with a dependence parameter \\( \\theta = 2 \\). We want to find the joint probability \\( P(X_1 \\le x_1, X_2 \\le x_2) \\) when \\( F_1(x_1) = 0.7 \\) and \\( F_2(x_2) = 0.8 \\).",
    "steps": "1. Identify the uniform margins: \\( u_1 = 0.7 \\) and \\( u_2 = 0.8 \\). \\n2. Apply the Gumbel copula formula: \\n   \\( C(0.7, 0.8; 2) = \\exp\\left( -\\left( (-\\log 0.7)^2 + (-\\log 0.8)^2 \\right)^{1/2} \\right) \\) \\n3. Calculate intermediate values: \\n   \\( -\\log 0.7 \\approx 0.35667 \\) \\n   \\( -\\log 0.8 \\approx 0.22314 \\) \\n   \\( (-\\log 0.7)^2 \\approx (0.35667)^2 \\approx 0.12721 \\) \\n   \\( (-\\log 0.8)^2 \\approx (0.22314)^2 \\approx 0.04979 \\) \\n   \\( 0.12721 + 0.04979 = 0.17700 \\) \\n   \\( (0.17700)^{1/2} \\approx 0.42071 \\) \\n4. Final calculation: \\n   \\( C(0.7, 0.8; 2) = \\exp(-0.42071) \\approx 0.6565 \\)",
    "expected": "The joint probability \\( C(0.7, 0.8; 2) \\approx 0.6565 \\)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "An Introduction to Copulas", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Nelsen, R.B.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-24474-3", "doi": "10.1007/978-0-387-24474-3", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Roger B. Nelsen", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/0-387-28678-0", "doi": "10.1007/0-387-28678-0", "status": "pending_verification"}
- {"title": "Modelling dependence with copulas", "doi": "", "status": "pending_verification"}
- {"title": "Harry Joe", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9781482253072", "doi": "10.1201/9781482253072", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\( C(u_1, \\dots, u_d; \\theta) = \\exp\\left( -\\left( \\sum_{i=1}^d (-\\log u_i)^\\theta \\right)^{1/\\theta} \\right) \\)",
    "formula_name": "Gumbel Copula"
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
      "qwen/qwen3.7-flash": "c(uv\\theta)=\\exp(-[(-\\lnu)^{\\theta}+(-\\lnv)^{\\theta}]^{1/\\theta})\\quad\\theta\\in[1\\infty)",
      "google/gemini-2.5-flash": "\\(c(u_1\\dotsu_d\\theta)=\\exp(-(sum_{i=1}^d(-\\logu_i)^\\theta)^{1/\\theta})\\)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\theta",
        "u",
        "v"
      ],
      "google/gemini-2.5-flash": [
        "\\(d\\)",
        "\\(u_i\\)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-24474-3",
        "anintroductiontocopulas",
        "authors",
        "doi",
        "https://link.springer.com/book/10.1007/978-0-387-24474-3",
        "nelsenr.b.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/0-387-28678-0",
        "10.1201/9781482253072",
        "anintroductiontocopulas",
        "authors",
        "doi",
        "harryjoe",
        "https://doi.org/10.1007/0-387-28678-0",
        "https://doi.org/10.1201/9781482253072",
        "modellingdependencewithcopulas",
        "rogerb.nelsen",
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
      "qwen/qwen3.7-flash": "Joint CDF value $C(0.9, 0.9; 3) \\approx 0.8756$.",
      "google/gemini-2.5-flash": "The joint probability \\( C(0.7, 0.8; 2) \\approx 0.6565 \\)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


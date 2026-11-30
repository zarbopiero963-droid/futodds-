# 260 — Portfolio Standard Deviation

- Family: `MATH_CALCULATION`
- Category: Money Management e matematica del rischio
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
$$\sigma_P = \sqrt{\sum_{i=1}^{N} w_i^2 \sigma_i^2 + \sum_{i=1}^{N} \sum_{j=1, j \neq i}^{N} w_i w_j \rho_{ij} \sigma_i \sigma_j}$$
$$

## Derivation

The portfolio standard deviation, $\sigma_P$, is simply the square root of the portfolio variance, $\sigma_P^2$. The derivation directly follows from the derivation of portfolio variance.

Given the portfolio variance formula:

$$\sigma_P^2 = \sum_{i=1}^{N} w_i^2 \sigma_i^2 + \sum_{i=1}^{N} \sum_{j=1, j \neq i}^{N} w_i w_j \rho_{ij} \sigma_i \sigma_j$$

The portfolio standard deviation is obtained by taking the positive square root of this expression:

$$\sigma_P = \sqrt{\sigma_P^2} = \sqrt{\sum_{i=1}^{N} w_i^2 \sigma_i^2 + \sum_{i=1}^{N} \sum_{j=1, j \neq i}^{N} w_i w_j \rho_{ij} \sigma_i \sigma_j}$$

In matrix notation, if $\sigma_P^2 = \mathbf{w}^T \mathbf{\Sigma} \mathbf{w}$, then:

$$\sigma_P = \sqrt{\mathbf{w}^T \mathbf{\Sigma} \mathbf{w}}$$

Standard deviation is often preferred over variance as a measure of risk because it is expressed in the same units as the portfolio returns (e.g., percentage), making it more intuitive for interpretation.

## Variables

```json
[
  {
    "name": "$\\sigma_P$",
    "meaning": "Portfolio standard deviation",
    "unit": "dimensionless (return percentage)"
  },
  {
    "name": "$N$",
    "meaning": "Number of assets in the portfolio",
    "unit": "dimensionless"
  },
  {
    "name": "$w_i$",
    "meaning": "Weight of asset $i$ in the portfolio",
    "unit": "dimensionless (proportion)"
  },
  {
    "name": "$\\sigma_i$",
    "meaning": "Standard deviation of returns for asset $i$",
    "unit": "dimensionless (return percentage)"
  },
  {
    "name": "$\\rho_{ij}$",
    "meaning": "Correlation coefficient between returns of asset $i$ and asset $j$",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathbf{w}$",
    "meaning": "Vector of asset weights",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathbf{\\Sigma}$",
    "meaning": "Covariance matrix of asset returns",
    "unit": "dimensionless (squared return percentage)"
  }
]
```

## Theoretical algorithm

- 1. Follow steps 1-4 for calculating Portfolio Variance (Slot 259) to obtain all necessary inputs ($w_i$, $\sigma_i$, $\rho_{ij}$).
- 2. Calculate the portfolio variance, $\sigma_P^2$, using the formula: $\sigma_P^2 = \sum_{i=1}^{N} w_i^2 \sigma_i^2 + \sum_{i=1}^{N} \sum_{j=1, j \neq i}^{N} w_i w_j \rho_{ij} \sigma_i \sigma_j$.
- 3. Take the positive square root of the calculated portfolio variance to obtain the portfolio standard deviation: $\sigma_P = \sqrt{\sigma_P^2}$.

## Numeric examples

```json
[
  {
    "setup": "Using the same setup as for Portfolio Variance (Slot 259): A portfolio with two assets, A and B. Asset A: $w_A = 0.6$, $\\sigma_A = 0.15$. Asset B: $w_B = 0.4$, $\\sigma_B = 0.20$. Correlation $\\rho_{AB} = 0.3$.",
    "steps": "1. First, calculate the portfolio variance as derived in Slot 259:\n   $\\sigma_P^2 = (0.6)^2 (0.15)^2 + (0.4)^2 (0.20)^2 + 2 (0.6) (0.4) (0.3) (0.15) (0.20)$\n   $\\sigma_P^2 = 0.0081 + 0.0064 + 0.00432 = 0.01882$\n2. Take the square root of the portfolio variance to find the portfolio standard deviation:\n   $\\sigma_P = \\sqrt{0.01882} \\approx 0.137185$",
    "expected": "The portfolio standard deviation is approximately $0.137185$, or 13.72%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Portfolio Selection", "authors": "Harry M. Markowitz", "year": 1952, "doi": "10.1111/j.1540-6261.1952.tb01525.x", "url": "https://doi.org/10.1111/j.1540-6261.1952.tb01525.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Risk Management and Performance Measurement", "authors": "Philippe Jorion", "year": 2007, "doi": "10.1002/97", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Portfolio Selection", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Harry Markowitz", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2975974", "doi": "10.2307/2975974", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2975974", "doi": "", "status": "pending_verification"}
- {"title": "Investments", "doi": "", "status": "pending_verification"}
- {"title": "Zvi Bodie, Alex Kane, Alan J. Marcus", "doi": "", "status": "pending_verification"}
- {"title": "N/A (Textbook)", "doi": "", "status": "pending_verification"}
- {"title": "N/A", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "$$\\sigma_P = \\sqrt{\\sum_{i=1}^{N} w_i^2 \\sigma_i^2 + \\sum_{i=1}^{N} \\sum_{j=1, j \\neq i}^{N} w_i w_j \\rho_{ij} \\sigma_i \\sigma_j}$$",
    "formula_name": "Portfolio Standard Deviation"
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
      "qwen/qwen3.7-flash": "sigma_p=\\sqrt{\\mathbf{w}^\\topsigma\\mathbf{w}}",
      "google/gemini-2.5-flash": "$$sigma_p=\\sqrt{sum_{i=1}^{n}w_i^2sigma_i^2+sum_{i=1}^{n}sum_{j=1j\\neqi}^{n}w_iw_j\\rho_{ij}sigma_isigma_j}$$"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathbf{w}",
        "sigma",
        "sigma_p"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbf{sigma}$",
        "$\\mathbf{w}$",
        "$\\rho_{ij}$",
        "$n$",
        "$sigma_i$",
        "$sigma_p$",
        "$w_i$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/97",
        "10.1111/j.1540-6261.1952.tb01525.x"
      ],
      "google/gemini-2.5-flash": [
        "10.2307/2975974",
        "authors",
        "doi",
        "harrymarkowitz",
        "https://www.jstor.org/stable/2975974",
        "investments",
        "n/a",
        "n/a(textbook)",
        "portfolioselection",
        "title",
        "url",
        "year",
        "zvibodiealexkanealanj.marcus"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "\\sigma_p \\approx 0.196 \\text{ or } 19.6\\% \\text{ annualized}",
      "google/gemini-2.5-flash": "The portfolio standard deviation is approximately $0.137185$, or 13.72%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


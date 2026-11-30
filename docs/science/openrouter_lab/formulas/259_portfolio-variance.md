# 259 — Portfolio Variance

- Family: `MATH_CALCULATION`
- Category: Money Management e matematica del rischio
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
$$\sigma_P^2 = \sum_{i=1}^{N} w_i^2 \sigma_i^2 + \sum_{i=1}^{N} \sum_{j=1, j \neq i}^{N} w_i w_j \rho_{ij} \sigma_i \sigma_j$$
$$

## Derivation

The variance of a sum of random variables is given by the sum of their individual variances plus twice the sum of their covariances. Let $R_P$ be the return of the portfolio, which is a weighted sum of the returns of individual assets: $R_P = \sum_{i=1}^{N} w_i R_i$. The variance of the portfolio return is then:

$$\sigma_P^2 = \text{Var}(R_P) = \text{Var}\left(\sum_{i=1}^{N} w_i R_i\right)$$

Using the property $\text{Var}(aX) = a^2 \text{Var}(X)$ and $\text{Var}(X+Y) = \text{Var}(X) + \text{Var}(Y) + 2\text{Cov}(X,Y)$,

$$\sigma_P^2 = \sum_{i=1}^{N} \text{Var}(w_i R_i) + \sum_{i=1}^{N} \sum_{j=1, j \neq i}^{N} \text{Cov}(w_i R_i, w_j R_j)$$

$$ = \sum_{i=1}^{N} w_i^2 \text{Var}(R_i) + \sum_{i=1}^{N} \sum_{j=1, j \neq i}^{N} w_i w_j \text{Cov}(R_i, R_j)$$

We know that $\text{Var}(R_i) = \sigma_i^2$ and $\text{Cov}(R_i, R_j) = \rho_{ij} \sigma_i \sigma_j$, where $\rho_{ij}$ is the correlation coefficient between $R_i$ and $R_j$. Substituting these into the equation:

$$\sigma_P^2 = \sum_{i=1}^{N} w_i^2 \sigma_i^2 + \sum_{i=1}^{N} \sum_{j=1, j \neq i}^{N} w_i w_j \rho_{ij} \sigma_i \sigma_j$$

This can also be expressed in matrix form, which is often more compact for larger portfolios:

$$\sigma_P^2 = \mathbf{w}^T \mathbf{\Sigma} \mathbf{w}$$

where $\mathbf{w}$ is the column vector of weights and $\mathbf{\Sigma}$ is the covariance matrix of asset returns. The elements of $\mathbf{\Sigma}$ are $\Sigma_{ij} = \text{Cov}(R_i, R_j)$. For $i=j$, $\Sigma_{ii} = \text{Var}(R_i) = \sigma_i^2$. For $i \neq j$, $\Sigma_{ij} = \rho_{ij} \sigma_i \sigma_j$.

## Variables

```json
[
  {
    "name": "$\\sigma_P^2$",
    "meaning": "Portfolio variance",
    "unit": "dimensionless (squared return percentage)"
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
    "name": "$\\sigma_i^2$",
    "meaning": "Variance of returns for asset $i$",
    "unit": "dimensionless (squared return percentage)"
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
    "name": "$R_P$",
    "meaning": "Portfolio return",
    "unit": "dimensionless (return percentage)"
  },
  {
    "name": "$R_i$",
    "meaning": "Return of asset $i$",
    "unit": "dimensionless (return percentage)"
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

- 1. Define the set of $N$ assets to be included in the portfolio.
- 2. Determine the weight $w_i$ for each asset $i$, ensuring that $\sum_{i=1}^{N} w_i = 1$.
- 3. For each asset $i$, estimate its individual return variance, $\sigma_i^2$, typically from historical return data.
- 4. For each distinct pair of assets $(i, j)$ where $i \neq j$, estimate the correlation coefficient, $\rho_{ij}$, between their returns, also from historical data.
- 5. Calculate the portfolio variance using the formula: $\sigma_P^2 = \sum_{i=1}^{N} w_i^2 \sigma_i^2 + \sum_{i=1}^{N} \sum_{j=1, j \neq i}^{N} w_i w_j \rho_{ij} \sigma_i \sigma_j$. Alternatively, construct the covariance matrix $\mathbf{\Sigma}$ and the weight vector $\mathbf{w}$, then compute $\sigma_P^2 = \mathbf{w}^T \mathbf{\Sigma} \mathbf{w}$.

## Numeric examples

```json
[
  {
    "setup": "Consider a portfolio with two assets, A and B. Asset A has a weight $w_A = 0.6$, a standard deviation $\\sigma_A = 0.15$ (15%). Asset B has a weight $w_B = 0.4$, a standard deviation $\\sigma_B = 0.20$ (20%). The correlation coefficient between A and B is $\\rho_{AB} = 0.3$.",
    "steps": "1. Identify individual variances: $\\sigma_A^2 = (0.15)^2 = 0.0225$, $\\sigma_B^2 = (0.20)^2 = 0.0400$.\n2. Apply the portfolio variance formula:\n   $\\sigma_P^2 = w_A^2 \\sigma_A^2 + w_B^2 \\sigma_B^2 + 2 w_A w_B \\rho_{AB} \\sigma_A \\sigma_B$\n   $\\sigma_P^2 = (0.6)^2 (0.0225) + (0.4)^2 (0.0400) + 2 (0.6) (0.4) (0.3) (0.15) (0.20)$\n   $\\sigma_P^2 = (0.36)(0.0225) + (0.16)(0.0400) + 2 (0.24) (0.009)$\n   $\\sigma_P^2 = 0.0081 + 0.0064 + 0.00432$\n   $\\sigma_P^2 = 0.01882$",
    "expected": "The portfolio variance is $0.01882$. The portfolio standard deviation (square root of variance) would be $\\sqrt{0.01882} \\approx 0.13718$ or 13.72%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Portfolio Selection", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Harry M. Markowitz", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1540-6261.1952.tb01525.x", "doi": "10.1111/j.1540-6261.1952.tb01525.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Well-Conditioned Estimator For Large-Dimensional Covariance Matrices", "doi": "", "status": "pending_verification"}
- {"title": "Olivier Ledoit, Michael Wolf", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-9868.2004.00438.x", "doi": "10.1111/j.1467-9868.2004.00438.x", "status": "pending_verification"}
- {"title": "Harry Markowitz", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2975974", "doi": "10.2307/2975974", "status": "pending_verification"}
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
    "equation_latex": "$$\\sigma_P^2 = \\sum_{i=1}^{N} w_i^2 \\sigma_i^2 + \\sum_{i=1}^{N} \\sum_{j=1, j \\neq i}^{N} w_i w_j \\rho_{ij} \\sigma_i \\sigma_j$$",
    "formula_name": "Portfolio Variance"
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
      "qwen/qwen3.7-flash": "sigma_p^2=\\mathbf{w}^\\topsigma\\mathbf{w}",
      "google/gemini-2.5-flash": "$$sigma_p^2=sum_{i=1}^{n}w_i^2sigma_i^2+sum_{i=1}^{n}sum_{j=1j\\neqi}^{n}w_iw_j\\rho_{ij}sigma_isigma_j$$"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathbf{w}",
        "sigma",
        "sigma_p^2"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbf{sigma}$",
        "$\\mathbf{w}$",
        "$\\rho_{ij}$",
        "$n$",
        "$r_i$",
        "$r_p$",
        "$sigma_i$",
        "$sigma_i^2$",
        "$sigma_p^2$",
        "$w_i$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1111/j.1467-9868.2004.00438.x",
        "10.1111/j.1540-6261.1952.tb01525.x",
        "authors",
        "awell-conditionedestimatorforlarge-dimensionalcovariancematrices",
        "doi",
        "harrym.markowitz",
        "https://doi.org/10.1111/j.1467-9868.2004.00438.x",
        "https://doi.org/10.1111/j.1540-6261.1952.tb01525.x",
        "olivierledoitmichaelwolf",
        "portfolioselection",
        "title",
        "url",
        "year"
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
      "qwen/qwen3.7-flash": "\\sigma_p^2 = 0.0384 \\text{ (annualized if inputs are annual)}",
      "google/gemini-2.5-flash": "The portfolio variance is $0.01882$. The portfolio standard deviation (square root of variance) would be $\\sqrt{0.01882} \\approx 0.13718$ or 13.72%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


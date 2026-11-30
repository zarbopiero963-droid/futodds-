# 262 — Correlation-Aware Bet Allocation

- Family: `MATH_CALCULATION`
- Category: Money Management e matematica del rischio
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\mathbf{w}^* = \frac{1}{\gamma} \mathbf{\Sigma}^{-1} (\mathbf{\mu} - R_f \mathbf{1})
$$

## Derivation

The concept of Correlation-Aware Bet Allocation is rooted in Modern Portfolio Theory (MPT), specifically the mean-variance optimization framework developed by Harry Markowitz. The goal is to allocate capital across multiple bets (or assets) such that the portfolio's expected return is maximized for a given level of risk, or conversely, risk is minimized for a given expected return. The crucial insight is that the total risk of a portfolio is not merely the sum of individual bet risks, but also depends on the covariances (or correlations) between the returns of these bets.\n\nConsider a portfolio of $N$ bets. Let $\mathbf{w}$ be the vector of weights (allocation percentages) for each bet, such that $\sum_{i=1}^N w_i = 1$. Let $\mathbf{\mu}$ be the vector of expected returns for each bet, and $\mathbf{\Sigma}$ be the covariance matrix of bet returns.\n\nThe expected return of the portfolio is $E[R_p] = \mathbf{w}^T \mathbf{\mu}$.\nThe variance of the portfolio is $\sigma_p^2 = \mathbf{w}^T \mathbf{\Sigma} \mathbf{w}$.\n\nThe objective is to find the optimal weights $\mathbf{w}^*$ that maximize the risk-adjusted return, often formulated as maximizing the utility function $U = E[R_p] - \frac{1}{2}\gamma \sigma_p^2$, where $\gamma$ is the risk aversion coefficient. This is equivalent to maximizing the excess return over the risk-free rate, adjusted for risk.\n\nLet's consider the problem of maximizing the Sharpe Ratio (or a similar utility function) for a portfolio of bets, where a risk-free asset is available. The excess return vector is $\mathbf{\mu}_{excess} = \mathbf{\mu} - R_f \mathbf{1}$, where $\mathbf{1}$ is a vector of ones and $R_f$ is the risk-free rate.\n\nThe optimization problem can be stated as:\n$\max_{\mathbf{w}} \left( \mathbf{w}^T (\mathbf{\mu} - R_f \mathbf{1}) - \frac{1}{2}\gamma \mathbf{w}^T \mathbf{\Sigma} \mathbf{w} \right)$\n\nTo find the optimal weights, we take the derivative with respect to $\mathbf{w}$ and set it to zero:\n$\frac{\partial}{\partial \mathbf{w}} \left( \mathbf{w}^T (\mathbf{\mu} - R_f \mathbf{1}) - \frac{1}{2}\gamma \mathbf{w}^T \mathbf{\Sigma} \mathbf{w} \right) = 0$\n\nUsing matrix calculus rules (specifically, $\frac{\partial}{\partial \mathbf{x}} (\mathbf{a}^T \mathbf{x}) = \mathbf{a}$ and $\frac{\partial}{\partial \mathbf{x}} (\mathbf{x}^T \mathbf{A} \mathbf{x}) = 2 \mathbf{A} \mathbf{x}$ for symmetric $\mathbf{A}$):\n$(\mathbf{\mu} - R_f \mathbf{1}) - \gamma \mathbf{\Sigma} \mathbf{w} = 0$\n\nRearranging for $\mathbf{w}$:\n$\gamma \mathbf{\Sigma} \mathbf{w} = (\mathbf{\mu} - R_f \mathbf{1})$\n$\mathbf{w}^* = \frac{1}{\gamma} \mathbf{\Sigma}^{-1} (\mathbf{\mu} - R_f \mathbf{1})$\n\nThis formula provides the optimal (unconstrained) weights for each bet in the portfolio, taking into account their individual expected returns, the risk-free rate, and their full covariance structure. The inverse of the covariance matrix, $\mathbf{\Sigma}^{-1}$, is crucial as it captures the interdependencies (correlations) between the bets.

## Variables

```json
[
  {
    "name": "$\\mathbf{w}^*$",
    "meaning": "Vector of optimal portfolio weights (allocation percentages) for each bet",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathbf{\\mu}$",
    "meaning": "Vector of expected returns for each individual bet",
    "unit": "percentage per period"
  },
  {
    "name": "$R_f$",
    "meaning": "Risk-free rate of return",
    "unit": "percentage per period"
  },
  {
    "name": "$\\mathbf{1}$",
    "meaning": "Vector of ones (of dimension $N \\times 1$)",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathbf{\\Sigma}$",
    "meaning": "Covariance matrix of bet returns (dimension $N \\times N$)",
    "unit": "percentage squared per period"
  },
  {
    "name": "$\\mathbf{\\Sigma}^{-1}$",
    "meaning": "Inverse of the covariance matrix",
    "unit": "inverse percentage squared per period"
  }
]
```

## Theoretical algorithm

- 1. Define the set of $N$ bets (e.g., sports outcomes, financial assets) for which allocation is desired.
- 2. For each bet $i$, estimate its expected return, $E[R_i]$. Assemble these into the vector $\mathbf{\mu}$.
- 3. Estimate the covariance between the returns of every pair of bets $(i, j)$. Assemble these into the covariance matrix $\mathbf{\Sigma}$. This requires historical data for all bets.
- 4. Determine the appropriate risk-free rate, $R_f$, for the chosen time horizon.
- 5. Select a risk aversion coefficient, $\gamma$, reflecting the investor's tolerance for risk.
- 6. Calculate the excess return vector: $\mathbf{\mu}_{excess} = \mathbf{\mu} - R_f \mathbf{1}$.
- 7. Compute the inverse of the covariance matrix, $\mathbf{\Sigma}^{-1}$. Ensure $\mathbf{\Sigma}$ is positive definite and invertible.
- 8. Calculate the optimal weights using the formula: $\mathbf{w}^* = \frac{1}{\gamma} \mathbf{\Sigma}^{-1} (\mathbf{\mu} - R_f \mathbf{1})$.

## Numeric examples

```json
[
  {
    "setup": "Consider two bets (Bet 1, Bet 2) with expected returns $\\mathbf{\\mu} = \\begin{pmatrix} 0.10 \\\\ 0.15 \\end{pmatrix}$ (10% and 15% respectively). The covariance matrix is $\\mathbf{\\Sigma} = \\begin{pmatrix} 0.04 & 0.01 \\\\ 0.01 & 0.09 \\end{pmatrix}$. The risk-free rate $R_f = 0.02$ (2%). The risk aversion coefficient $\\gamma = 4$.",
    "steps": "1. Calculate the excess return vector: $\\mathbf{\\mu}_{excess} = \\begin{pmatrix} 0.10 \\\\ 0.15 \\end{pmatrix} - 0.02 \\begin{pmatrix} 1 \\\\ 1 \\end{pmatrix} = \\begin{pmatrix} 0.08 \\\\ 0.13 \\end{pmatrix}$.\\n2. Calculate the inverse of the covariance matrix:\\n   $\\text{det}(\\mathbf{\\Sigma}) = (0.04)(0.09) - (0.01)(0.01) = 0.0036 - 0.0001 = 0.0035$.\\n   $\\mathbf{\\Sigma}^{-1} = \\frac{1}{0.0035} \\begin{pmatrix} 0.09 & -0.01 \\\\ -0.01 & 0.04 \\end{pmatrix} \\approx \\begin{pmatrix} 25.714 & -2.857 \\\\ -2.857 & 11.429 \\end{pmatrix}$.\\n3. Apply the allocation formula:\\n   $\\mathbf{w}^* = \\frac{1}{4} \\begin{pmatrix} 25.714 & -2.857 \\\\ -2.857 & 11.429 \\end{pmatrix} \\begin{pmatrix} 0.08 \\\\ 0.13 \\end{pmatrix}$.\\n   $\\mathbf{w}^* = 0.25 \\begin{pmatrix} (25.714)(0.08) + (-2.857)(0.13) \\\\ (-2.857)(0.08) + (11.429)(0.13) \\end{pmatrix}$.\\n   $\\mathbf{w}^* = 0.25 \\begin{pmatrix} 2.05712 - 0.37141 \\\\ -0.22856 + 1.48577 \\end{pmatrix}$.\\n   $\\mathbf{w}^* = 0.25 \\begin{pmatrix} 1.68571 \\\\ 1.25721 \\end{pmatrix}$.",
    "expected": "$\\mathbf{w}^* \\approx \\begin{pmatrix} 0.4214 \\\\ 0.3143 \\end{pmatrix}$. This means approximately 42.14% of the capital (plus/minus any risk-free borrowing/lending) should be allocated to Bet 1 and 31.43% to Bet 2. The remaining capital (1 - 0.4214 - 0.3143 = 0.2643) would be invested in the risk-free asset, or if the sum was greater than 1, the difference would be borrowed at the risk-free rate."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A New Interpretation of Kelly Capital Growth Investment", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "MacLean, R. C., Thorp, E. O., Zhao, H., & Ziemba, W. T.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4419-7339-5", "doi": "10.1007/978-1-4419-7339-5", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The Kelly Criterion in Betting, Gambling, and Investing", "doi": "", "status": "pending_verification"}
- {"title": "Ziemba, W. T.", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9781107415324.004", "doi": "10.1017/CBO9781107415324.004", "status": "pending_verification"}
- {"title": "Portfolio Selection", "doi": "", "status": "pending_verification"}
- {"title": "Harry Markowitz", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2975974", "doi": "10.2307/2975974", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2975974", "doi": "", "status": "pending_verification"}
- {"title": "Capital Asset Prices: A Theory of Market Equilibrium under Conditions of Risk", "doi": "", "status": "pending_verification"}
- {"title": "William F. Sharpe", "doi": "", "status": "pending_verification"}
- {"title": "The Black-Litterman Model: Original Articles", "doi": "", "status": "pending_verification"}
- {"title": "F. Black, R. Litterman", "doi": "", "status": "pending_verification"}
- {"title": "https://www.goldmansachs.com/insights/pages/black-litterman-model-original-articles.html", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\mathbf{w}^* = \\frac{1}{\\gamma} \\mathbf{\\Sigma}^{-1} (\\mathbf{\\mu} - R_f \\mathbf{1})",
    "formula_name": "Correlation-Aware Bet Allocation"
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
      "qwen/qwen3.7-flash": "\\mathbf{f}^*=frac{1}{\\gamma}sigma^{-1}(\\boldsymbol{mu}-r_f\\mathbf{1})",
      "google/gemini-2.5-flash": "\\mathbf{w}^*=frac{1}{\\gamma}\\mathbf{sigma}^{-1}(\\mathbf{mu}-r_f\\mathbf{1})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\boldsymbol{mu}$",
        "$\\gamma$",
        "$\\mathbf{f}$",
        "$r_f$",
        "$sigma$"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbf{1}$",
        "$\\mathbf{mu}$",
        "$\\mathbf{sigma}$",
        "$\\mathbf{sigma}^{-1}$",
        "$\\mathbf{w}^*$",
        "$r_f$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4419-7339-5",
        "10.1017/cbo9781107415324.004",
        "anewinterpretationofkellycapitalgrowthinvestment",
        "authors",
        "doi",
        "https://doi.org/10.1007/978-1-4419-7339-5",
        "https://doi.org/10.1017/cbo9781107415324.004",
        "macleanr.c.thorpe.o.zhaoh.&ziembaw.t.",
        "thekellycriterioninbettinggamblingandinvesting",
        "title",
        "url",
        "year",
        "ziembaw.t."
      ],
      "google/gemini-2.5-flash": [
        "10.2307/2975974",
        "authors",
        "capitalassetprices:atheoryofmarketequilibriumunderconditionsofrisk",
        "doi",
        "f.blackr.litterman",
        "harrymarkowitz",
        "https://www.goldmansachs.com/insights/pages/black-litterman-model-original-articles.html",
        "https://www.jstor.org/stable/2975974",
        "portfolioselection",
        "theblack-littermanmodel:originalarticles",
        "title",
        "url",
        "williamf.sharpe",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Optimal fraction for each bet is 7.4% of bankroll. Total exposure 14.8%, compared to 20% if uncorrelated assumption was used.",
      "google/gemini-2.5-flash": "$\\mathbf{w}^* \\approx \\begin{pmatrix} 0.4214 \\\\ 0.3143 \\end{pmatrix}$. This means approximately 42.14% of the capital (plus/minus any risk-free borrowing/lending) should be allocated to Bet 1 and 31.43% to Bet 2. The remaining capital (1 - 0.4214 - 0.3143 = 0.2643) would be invested in the risk-free asset, or if the sum was greater than 1, the difference would be borrowed at the risk-free rate."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


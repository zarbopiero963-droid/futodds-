# 261 — Sharpe Ratio

- Family: `MATH_CALCULATION`
- Category: Money Management e matematica del rischio
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
S_p = \frac{E[R_p - R_f]}{\sigma_p}
$$

## Derivation

The Sharpe Ratio, developed by William F. Sharpe, is a measure of risk-adjusted return. It quantifies the amount of excess return (or risk premium) an investment portfolio generates per unit of total risk. The core idea is to compare the return of an asset or portfolio to a risk-free asset, then normalize this excess return by the standard deviation of the asset's returns, which serves as a proxy for total risk.\n\nLet $R_p$ be the return of the portfolio and $R_f$ be the risk-free rate. The excess return is $R_p - R_f$. The expected value of this excess return is $E[R_p - R_f]$.\n\nThe total risk of the portfolio is typically measured by the standard deviation of its returns, denoted as $\sigma_p$. This captures the volatility or dispersion of returns around their mean.\n\nTherefore, the Sharpe Ratio $S_p$ is defined as the expected excess return divided by the standard deviation of the portfolio's returns:\n$S_p = \frac{E[R_p - R_f]}{\sigma_p}$\n\nA higher Sharpe Ratio indicates a better risk-adjusted return, meaning the portfolio is generating more return for the amount of risk taken.

## Variables

```json
[
  {
    "name": "$S_p$",
    "meaning": "Sharpe Ratio of the portfolio",
    "unit": "dimensionless"
  },
  {
    "name": "$E[R_p]$",
    "meaning": "Expected return of the portfolio",
    "unit": "percentage per period (e.g., % per year)"
  },
  {
    "name": "$R_f$",
    "meaning": "Risk-free rate of return",
    "unit": "percentage per period (e.g., % per year)"
  },
  {
    "name": "$E[R_p - R_f]$",
    "meaning": "Expected excess return of the portfolio over the risk-free rate",
    "unit": "percentage per period (e.g., % per year)"
  },
  {
    "name": "$\\sigma_p$",
    "meaning": "Standard deviation of the portfolio's returns (volatility)",
    "unit": "percentage per period (e.g., % per year)"
  }
]
```

## Theoretical algorithm

- 1. Define the time horizon for analysis (e.g., annual, monthly).
- 2. Collect historical return data for the portfolio ($R_p$) over the chosen time horizon.
- 3. Calculate the average (expected) return of the portfolio, $E[R_p]$, over the specified period.
- 4. Identify an appropriate risk-free rate ($R_f$) for the same time horizon and currency.
- 5. Calculate the standard deviation of the portfolio's returns, $\sigma_p$, over the specified period.
- 6. Compute the expected excess return: $E[R_p - R_f] = E[R_p] - R_f$.
- 7. Divide the expected excess return by the standard deviation of portfolio returns to obtain the Sharpe Ratio: $S_p = \frac{E[R_p - R_f]}{\sigma_p}$.

## Numeric examples

```json
[
  {
    "setup": "Consider a portfolio with an average annual return of 12% ($E[R_p] = 0.12$). The standard deviation of its annual returns is 15% ($\\sigma_p = 0.15$). The annual risk-free rate is 3% ($R_f = 0.03$).",
    "steps": "1. Calculate the expected excess return: $E[R_p - R_f] = 0.12 - 0.03 = 0.09$.\\n2. Apply the Sharpe Ratio formula: $S_p = \\frac{0.09}{0.15}$.",
    "expected": "$S_p = 0.6$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title\": \"The History of the Sharpe Ratio", "doi": "", "status": "pending_verification"}
- {"title": "\\n          \"authors\": [\"William F. Sharpe", "doi": "", "status": "pending_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Sharpe Ratio", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "William F. Sharpe", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.2469/faj.v50.n1.2178", "doi": "10.2469/faj.v50.n1.2178", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/4479633", "doi": "", "status": "pending_verification"}
- {"title": "Portfolio Theory and Capital Markets", "doi": "", "status": "pending_verification"}
- {"title": "https://books.google.com/books/about/Portfolio_Theory_and_Capital_Markets.html?id=lWwQAAAAMAAJ", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "S_p = \\frac{E[R_p - R_f]}{\\sigma_p}",
    "formula_name": "Sharpe Ratio"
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
      "qwen/qwen3.7-flash": "s_p=frac{e[r_p]-r_f}{sigma_p}",
      "google/gemini-2.5-flash": "s_p=frac{e[r_p-r_f]}{sigma_p}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "e[r_p]",
        "r_f",
        "s_p",
        "sigma_p"
      ],
      "google/gemini-2.5-flash": [
        "$e[r_p-r_f]$",
        "$e[r_p]$",
        "$r_f$",
        "$s_p$",
        "$sigma_p$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\n\"authors\":[\"williamf.sharpe",
        "title\":\"thehistoryofthesharperatio"
      ],
      "google/gemini-2.5-flash": [
        "10.2469/faj.v50.n1.2178",
        "authors",
        "doi",
        "https://books.google.com/books/about/portfolio_theory_and_capital_markets.html?id=lwwqaaaamaaj",
        "https://www.jstor.org/stable/4479633",
        "portfoliotheoryandcapitalmarkets",
        "thesharperatio",
        "title",
        "url",
        "williamf.sharpe",
        "year"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


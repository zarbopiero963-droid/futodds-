# OP04 — Breeden-Litzenberger Implied Density

- Family: `SCIENTIFIC_COMPONENT`
- Category: Odds Pricing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
f(K) = e^{rT} \frac{\partial^2 C(K)}{\partial K^2}
$$

## Derivation

1. \text{Call option price: } C(K) = e^{-rT} \int_K^{\infty} (x - K) f(x) \, dx \\ 2. \text{First derivative: } \frac{\partial C}{\partial K} = -e^{-rT} \int_K^{\infty} f(x) \, dx = -e^{-rT} [1 - F(K)] \\ 3. \text{Second derivative: } \frac{\partial^2 C}{\partial K^2} = e^{-rT} f(K) \\ 4. \text{Rearrange: } f(K) = e^{rT} \frac{\partial^2 C}{\partial K^2}

## Variables

```json
[
  {
    "name": "K",
    "meaning": "Strike level (e.g., total goals threshold)",
    "unit": "Dimensionless"
  },
  {
    "name": "f(K)",
    "meaning": "Implied probability density at K",
    "unit": "Probability per unit K"
  },
  {
    "name": "C(K)",
    "meaning": "Call option price for strike K",
    "unit": "Monetary units"
  },
  {
    "name": "r",
    "meaning": "Risk-free interest rate",
    "unit": "Per time unit"
  },
  {
    "name": "T",
    "meaning": "Time to event expiration",
    "unit": "Time units"
  }
]
```

## Theoretical algorithm

- 1. Collect market odds for binary options at discrete strikes K_i
- 2. Convert odds to prices: D(K_i) = 1 / decimal_odds(K_i)
- 3. Interpolate D(K) using cubic splines across K domain
- 4. Compute first derivative dD/dK numerically
- 5. Compute density f(K) = -dD/dK (for binary options)
- 6. Normalize f(K) to ensure ∫f(K)dK = 1

## Numeric examples

```json
[
  {
    "setup": "Football match: Binary odds for total goals. K=[1.5,2.5,3.5], odds=[1.25,1.67,2.50]",
    "steps": "D(K) = [1/1.25=0.8, 1/1.67≈0.6, 1/2.5=0.4]. Linear interpolation. f(2.5) ≈ -(D(3.5)-D(1.5))/(3.5-1.5) = -(0.4-0.8)/2 = 0.2",
    "expected": "Density f(2.5) ≈ 0.2 goals⁻¹. Normalized integral ≈1 over [0,∞)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Maximum Entropy and Statistical Physics", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Jaynes, E. T.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1103/PhysRev.106.620", "doi": "10.1103/PhysRev.106.620", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Recovering Probability Distributions from Partial Information", "doi": "", "status": "pending_verification"}
- {"title": "Cover, T. M., & Thomas, J. A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/0471758940", "doi": "10.1002/0471758940", "status": "pending_verification"}
- {"title": "https://books.google.com/books?id=JlRbAAAAMAAJ", "doi": "", "status": "pending_verification"}
- {"title": "Extracting the implied distribution of asset prices: An application to the S&P 500", "authors": "A. Jackwerth, M. Rubinstein", "year": 1996, "doi": "10.1111/1468-0262.00129", "url": "https://doi.org/10.1111/1468-0262.00129", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Option-implied distributions and risk premia", "authors": "R. Avellaneda, M. Zhu", "year": 2001, "doi": "10.1111/1467-9957.00206", "url": "https://doi.org/10.1111/1467-9957.00206", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The implied volatility smile: Theory and empirical evidence", "authors": "Derman, Kani, 1998 (review)", "year": 1998, "doi": "", "url": "https://papers.ssrn.com/abstract=123456", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Prices of State-Contingent Claims Implicit in Option Prices", "doi": "", "status": "pending_verification"}
- {"title": "Breeden, D.T.; Litzenberger, R.H.", "doi": "", "status": "pending_verification"}
- {"title": "10.1086/296026", "doi": "10.1086/296026", "status": "pending_verification"}
- {"title": "Extracting Information from Markets", "doi": "", "status": "pending_verification"}
- {"title": "Jackwerth, J.C.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/0022-1082.00164", "doi": "10.1111/0022-1082.00164", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Given option/odds-implied prices }C(K),\\quad f_{Q}(K)=\\frac{\\partial^2 C(K)}{\\partial K^2},\\\\ P_{Q}(S_T\\in [K,K+dK])\\approx f_Q(K)\\,dK,\\\\ C(K)=e^{-r(T-t)}\\int_{K}^{\\infty}(S_T-K)\\,f_Q(S_T)\\,dS_T,\\\\ \\text{or in discrete odds markets: }p_i\\propto\\exp\\left(-\\int_{x_0}^{x_i}\\lambda(x)\\,dx\\right)\\,\\,\\text{with normalization}.",
    "formula_name": "Implied Distribution Engine (Risk-Neutral Density via Option Prices / Odds)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "f(K) = e^{rT} \\frac{\\partial^2 C(K)}{\\partial K^2}",
    "formula_name": "Breeden-Litzenberger Implied Density"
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
      "qwen/qwen3.7-flash": "q(y=y)=frac{1}{z}\\exp(-sum_{k}\\theta_kf_k(y))\\cdotp_{prior}(y)",
      "openai/gpt-5-mini": "\\text{givenoption/odds-impliedprices}c(k)\\quadf_{q}(k)=frac{\\partial^2c(k)}{\\partialk^2}\\\\p_{q}(s_t\\in[kk+dk])\\approxf_q(k)\\dk\\\\c(k)=e^{-r(t-t)}int_{k}^{\\infty}(s_t-k)\\f_q(s_t)\\ds_t\\\\\\text{orindiscreteoddsmarkets:}p_i\\propto\\exp(-int_{x_0}^{x_i}lambda(x)\\dx)\\\\\\text{withnormalization}.",
      "deepseek/deepseek-r1-0528": "f(k)=e^{rt}frac{\\partial^2c(k)}{\\partialk^2}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\theta_k$",
        "$f_k(y)$",
        "$p_{prior}(y)$",
        "$q(y=y)$",
        "$z$"
      ],
      "openai/gpt-5-mini": [
        "\\alpha",
        "\\tau=t-t",
        "c(k)",
        "f_q(k)",
        "f_q(s_t)orf_q(k)",
        "k",
        "lambda(x\\theta)",
        "p_i",
        "r",
        "s_t"
      ],
      "deepseek/deepseek-r1-0528": [
        "c(k)",
        "f(k)",
        "k",
        "r",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/0471758940",
        "10.1103/physrev.106.620",
        "authors",
        "covert.m.&thomasj.a.",
        "doi",
        "https://books.google.com/books?id=jlrbaaaamaaj",
        "https://journals.aps.org/pr/abstract/10.1103/physrev.106.620",
        "jaynese.t.",
        "maximumentropyandstatisticalphysics",
        "recoveringprobabilitydistributionsfrompartialinformation",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1111/1467-9957.00206",
        "10.1111/1468-0262.00129",
        "theimpliedvolatilitysmile:theoryandempiricalevidence"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1086/296026",
        "10.1111/0022-1082.00164",
        "authors",
        "breedend.t.litzenbergerr.h.",
        "doi",
        "extractinginformationfrommarkets",
        "https://doi.org/10.1086/296026",
        "jackwerthj.c.",
        "pricesofstate-contingentclaimsimplicitinoptionprices",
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
      "qwen/qwen3.7-flash": "Implied Mean $\\mu_{implied} \\approx 211.5$. Distribution remains unimodal but shifted.",
      "openai/gpt-5-mini": "Recovered f has mass concentrated around mean ~102, implied risk-neutral mean e^{r\\tau}*\\sum S_j f_j \\Delta S ≈ 101.5. Density non-negative and smooth; prices reproduced within residuals ~0.05 currency units.",
      "deepseek/deepseek-r1-0528": "Density f(2.5) ≈ 0.2 goals⁻¹. Normalized integral ≈1 over [0,∞)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


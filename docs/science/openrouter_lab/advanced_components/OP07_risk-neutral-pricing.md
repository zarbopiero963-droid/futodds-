# OP07 — Risk-Neutral Pricing Formula

- Family: `SCIENTIFIC_COMPONENT`
- Category: Odds Pricing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P_0 = e^{-rT} \mathbb{E}^{\mathbb{Q}}[X]
$$

## Derivation

Derived from the Fundamental Theorem of Asset Pricing: \\ 1. Assume an arbitrage-free market. \\ 2. Construct a risk-neutral measure $\mathbb{Q}$ equivalent to real-world measure $\mathbb{P}$. \\ 3. Discount expected payoff $X$ at risk-free rate $r$ under $\mathbb{Q}$: $P_0 = e^{-rT} \mathbb{E}^{\mathbb{Q}}[X]$.

## Variables

```json
[
  {
    "name": "P_0",
    "meaning": "Present value of the bet",
    "unit": "Monetary units (e.g., USD)"
  },
  {
    "name": "r",
    "meaning": "Continuously compounded risk-free interest rate",
    "unit": "Per annum (dimensionless)"
  },
  {
    "name": "T",
    "meaning": "Time to event settlement",
    "unit": "Years"
  },
  {
    "name": "X",
    "meaning": "Payoff at maturity (1 if event occurs, 0 otherwise)",
    "unit": "Monetary units"
  },
  {
    "name": "\\mathbb{E}^{\\mathbb{Q}}",
    "meaning": "Expectation under risk-neutral measure",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Identify payoff structure X for the event outcome
- 2. Determine risk-free rate r and time T to settlement
- 3. Calibrate risk-neutral probabilities from market odds
- 4. Compute expected payoff: $\mathbb{E}^{\mathbb{Q}}[X] = \sum p_i^{\mathbb{Q}} X_i$
- 5. Discount to present value: $P_0 = e^{-rT} \mathbb{E}^{\mathbb{Q}}[X]$

## Numeric examples

```json
[
  {
    "setup": "Binary outcome: Team A win (pays 1 unit) or loss (0). T=0.5 years, r=2% p.a. Market-implied probability of win: 0.65",
    "steps": "$\\mathbb{E}^{\\mathbb{Q}}[X] = 0.65 \\times 1 + 0.35 \\times 0 = 0.65$\\\\ $P_0 = e^{-0.02 \\times 0.5} \\times 0.65 \\approx 0.99005 \\times 0.65 = 0.6435$",
    "expected": "Fair price = 0.6435 units"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Option Prices as Implicit Probabilities", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Breeden, D. T., & Litzenberger, R. H.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/1911616", "doi": "10.2307/1911616", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/1911616", "doi": "", "status": "pending_verification"}
- {"title": "Financial Markets Under Stress", "doi": "", "status": "pending_verification"}
- {"title": "Froot, K. A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1257/jep.15.4.189", "doi": "10.1257/jep.15.4.189", "status": "pending_verification"}
- {"title": "Arbitrage Theory in Continuous Time", "doi": "", "status": "pending_verification"}
- {"title": "T. Björk", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/acprof:oso/9780199536364.001.0001", "doi": "10.1093/acprof:oso/9780199536364.001.0001", "status": "pending_verification"}
- {"title": "Martingale Measures and Completion of Markets", "doi": "", "status": "pending_verification"}
- {"title": "F. Delbaen, W. Schachermayer", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF01208822", "doi": "10.1007/BF01208822", "status": "pending_verification"}
- {"title": "Minimal Entropy Martingale Measures and Pricing", "doi": "", "status": "pending_verification"}
- {"title": "F. Frittelli", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/PL00004804", "doi": "10.1007/PL00004804", "status": "pending_verification"}
- {"title": "Options, Futures and Other Derivatives", "doi": "", "status": "pending_verification"}
- {"title": "Hull, J.C.", "doi": "", "status": "pending_verification"}
- {"title": "10.2139/ssrn.3247865", "doi": "10.2139/ssrn.3247865", "status": "pending_verification"}
- {"title": "https://ssrn.com/abstract=3247865", "doi": "", "status": "pending_verification"}
- {"title": "The Mathematics of Arbitrage", "doi": "", "status": "pending_verification"}
- {"title": "Delbaen, F., Schachermayer, W.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-540-31299-4", "doi": "10.1007/978-3-540-31299-4", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle V_t = e^{-r(T-t)}\\;\\mathbb{E}^{\\mathbb{Q}}[\\,X\\mid\\mathcal{F}_t\\,] = e^{-r(T-t)}\\sum_{i=1}^n q_i\\,x_i,",
    "formula_name": "Risk‑Neutral Pricing of Discrete Outcome Odds"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P_0 = e^{-rT} \\mathbb{E}^{\\mathbb{Q}}[X]",
    "formula_name": "Risk-Neutral Pricing Formula"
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
      "qwen/qwen3.7-flash": "\\hat{p}_i^{rn}=frac{e^{-rt}\\cdot\\mathbb{e}^{\\mathbb{q}}[x_i]}{sum_{j=1}^{n}e^{-rt}\\cdot\\mathbb{e}^{\\mathbb{q}}[x_j]}",
      "openai/gpt-5-mini": "\\displaystylev_t=e^{-r(t-t)}\\\\mathbb{e}^{\\mathbb{q}}[\\x\\mid\\mathcal{f}_t\\]=e^{-r(t-t)}sum_{i=1}^nq_i\\x_i",
      "deepseek/deepseek-r1-0528": "p_0=e^{-rt}\\mathbb{e}^{\\mathbb{q}}[x]"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\hat{p}_i^{rn}$",
        "$o_i$",
        "$r$",
        "$t$",
        "$x_i$"
      ],
      "openai/gpt-5-mini": [
        "\\mathbb{q}",
        "\\mathcal{f}_t",
        "a_i",
        "q_i",
        "r",
        "t",
        "v_t",
        "x",
        "x_i"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\mathbb{e}^{\\mathbb{q}}",
        "p_0",
        "r",
        "t",
        "x"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1257/jep.15.4.189",
        "10.2307/1911616",
        "authors",
        "breedend.t.&litzenbergerr.h.",
        "doi",
        "financialmarketsunderstress",
        "frootk.a.",
        "https://www.aeaweb.org/articles?id=10.1257/jep.15.4.189",
        "https://www.jstor.org/stable/1911616",
        "optionpricesasimplicitprobabilities",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/bf01208822",
        "10.1007/pl00004804",
        "10.1093/acprof:oso/9780199536364.001.0001",
        "arbitragetheoryincontinuoustime",
        "authors",
        "doi",
        "f.delbaenw.schachermayer",
        "f.frittelli",
        "https://doi.org/10.1007/bf01208822",
        "https://doi.org/10.1007/pl00004804",
        "https://doi.org/10.1093/acprof:oso/9780199536364.001.0001",
        "martingalemeasuresandcompletionofmarkets",
        "minimalentropymartingalemeasuresandpricing",
        "t.björk",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/978-3-540-31299-4",
        "10.2139/ssrn.3247865",
        "authors",
        "delbaenf.schachermayerw.",
        "doi",
        "https://ssrn.com/abstract=3247865",
        "hullj.c.",
        "optionsfuturesandotherderivatives",
        "themathematicsofarbitrage",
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
      "qwen/qwen3.7-flash": "Risk-neutral probabilities: Home 48.3%, Draw 27.6%, Away 24.1%.",
      "openai/gpt-5-mini": "Price ≈ 0.59998 currency units. Implied fair decimal odd (no margin) = 1 / (discounted q1) ≈ 1 / 0.5999836 ≈ 1.6667.",
      "deepseek/deepseek-r1-0528": "Fair price = 0.6435 units"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# OP01 — Arbitrage-Free Price Surface

- Family: `SCIENTIFIC_COMPONENT`
- Category: Odds Pricing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\sum_{i=1}^{n} \frac{1}{O_i(\mathbf{s}, t)} = 1 + \epsilon(\mathbf{s}, t)
$$

## Derivation

Derivation from no-arbitrage principle:\\1. Let $O_i$ be odds for outcome $i$ in $n$-outcome event.\\2. Implied probability: $P_i = 1 / O_i$.\\3. Arbitrage exists if $\sum P_i < 1$.\\4. Bookmaker's overround: $\epsilon = \sum P_i - 1$.\\5. Fair surface requires $\epsilon(\mathbf{s}, t) \geq 0$ for all $\mathbf{s}$ (market states) and $t$ (time).

## Variables

```json
[
  {
    "name": "O_i",
    "meaning": "Decimal odds for outcome i",
    "unit": "Dimensionless (e.g., 2.50)"
  },
  {
    "name": "\\mathbf{s}",
    "meaning": "Market state vector (e.g., score, possession)",
    "unit": "Dimensionless"
  },
  {
    "name": "t",
    "meaning": "Time relative to match start",
    "unit": "Seconds"
  },
  {
    "name": "\\epsilon",
    "meaning": "Market overround (bookmaker margin)",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define the outcome space and market state variables
- 2. Collect bid/ask odds for all outcomes at time t
- 3. Compute implied probabilities: $P_i = 1 / O_i^{\text{mid}}$
- 4. Calculate total implied probability: $P_{\text{total}} = \sum P_i$
- 5. Derive overround: $\epsilon = P_{\text{total}} - 1$
- 6. Verify $\epsilon \geq \epsilon_{\min}$ for all t to ensure viability

## Numeric examples

```json
[
  {
    "setup": "Football 1X2 market: Home (O₁=2.10), Draw (O₂=3.40), Away (O₃=3.60)",
    "steps": "$P_1 = 1/2.10 ≈ 0.4762$, $P_2 = 1/3.40 ≈ 0.2941$, $P_3 = 1/3.60 ≈ 0.2778$; $P_{\\text{total}} = 1.0481$",
    "expected": "$\\epsilon = 1.0481 - 1 = 0.0481$ (4.81% overround)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Mechanics of Financial Markets", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "J.-P. Bouchaud, M. Mezard", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0378-4371(00)00286-3", "doi": "10.1016/S0378-4371(00)00286-3", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Logistic Regression", "doi": "", "status": "pending_verification"}
- {"title": "Hosmer Jr, D. W., Lemeshow, S., Sturdivant, R. X.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781118548387", "doi": "10.1002/9781118548387", "status": "pending_verification"}
- {"title": "Arbitrage Theory in Continuous Time", "authors": "T. Björk", "year": 2009, "doi": "10.1093/acprof:oso/9780199546063.001.0001", "url": "https://doi.org/10.1093/acprof:oso/9780199546063.001.0001", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Mathematics of Financial Derivatives: A Student Introduction", "authors": "P. Wilmott, S. Howison, J. Dewynne", "year": 1995, "doi": "10.1017/CBO9780511804953", "url": "https://doi.org/10.1017/CBO9780511804953", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Feynman–Kac formula and stochastic representations for solutions of degenerate parabolic PDEs", "authors": "L. Boccardo, et al.", "year": 2015, "doi": "10.1016/j.jde.2015.05.014", "url": "https://doi.org/10.1016/j.jde.2015.05.014", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Economics of Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "D. B. Hausch, W. T. Ziemba", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511752104", "doi": "10.1017/CBO9780511752104", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle P(t,\\mathbf{x}) \\;=\\; \\mathbb{E}^{\\mathbb{Q}}\\left[\\;\\sum_{i=1}^{n} \\mathbf{1}_{\\{O=i\\}}\\,V_i(T,\\mathbf{X}_T) \\;\\bigg|\\; \\mathcal{F}_t,\\,\\mathbf{X}_t=\\mathbf{x} \\right] \\\\[6pt]\n\\text{(marker form)}\\quad P(t,\\mathbf{x}) \\;=\\; \\sum_{i=1}^{n} q_i(t,\\mathbf{x})\\,v_i(t,\\mathbf{x}),\\\\[6pt]\n\\text{where } q_i(t,\\mathbf{x}) \\equiv \\mathbb{Q}(O=i\\mid\\mathcal{F}_t,\\mathbf{X}_t=\\mathbf{x}),\\quad v_i(t,\\mathbf{x})\\equiv \\mathbb{E}^{\\mathbb{Q}}[V_i(T,\\mathbf{X}_T)\\mid\\mathcal{F}_t,\\mathbf{X}_t=\\mathbf{x}].",
    "formula_name": "Fair Price Surface (Risk-Neutralized Outcome-Conditional Valuation)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\sum_{i=1}^{n} \\frac{1}{O_i(\\mathbf{s}, t)} = 1 + \\epsilon(\\mathbf{s}, t)",
    "formula_name": "Arbitrage-Free Price Surface"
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
      "qwen/qwen3.7-flash": "\\mathcal{p}(t\\mathbf{x})=frac{1}{sum_{i=1}^{n}\\exp(frac{u_i(t)-u_j(t)}{k_bt_{eff}})+\\epsilon}",
      "openai/gpt-5-mini": "\\displaystylep(t\\mathbf{x})\\=\\\\mathbb{e}^{\\mathbb{q}}[\\sum_{i=1}^{n}\\mathbf{1}_{\\{o=i\\}}\\v_i(t\\mathbf{x}_t)\\\\bigg|\\\\mathcal{f}_t\\\\mathbf{x}_t=\\mathbf{x}]\\\\[6pt]\\text{(markerform)}\\quadp(t\\mathbf{x})\\=\\sum_{i=1}^{n}q_i(t\\mathbf{x})\\v_i(t\\mathbf{x})\\\\[6pt]\\text{where}q_i(t\\mathbf{x})\\equiv\\mathbb{q}(o=i\\mid\\mathcal{f}_t\\mathbf{x}_t=\\mathbf{x})\\quadv_i(t\\mathbf{x})\\equiv\\mathbb{e}^{\\mathbb{q}}[v_i(t\\mathbf{x}_t)\\mid\\mathcal{f}_t\\mathbf{x}_t=\\mathbf{x}].",
      "deepseek/deepseek-r1-0528": "sum_{i=1}^{n}frac{1}{o_i(\\mathbf{s}t)}=1+\\epsilon(\\mathbf{s}t)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\epsilon$",
        "$\\mathcal{p}(t\\mathbf{x})$",
        "$n$",
        "$t_{eff}$",
        "$u_i(t)$"
      ],
      "openai/gpt-5-mini": [
        "\\mathbb{q}",
        "\\mathbf{x}(or\\mathbf{x}_t)",
        "\\mathcal{l}^{\\mathbb{q}}",
        "musigma",
        "o",
        "p(t\\mathbf{x})",
        "q_i(t\\mathbf{x})",
        "t",
        "v_i(t\\mathbf{x})",
        "v_i(t\\mathbf{x}_t)"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\epsilon",
        "\\mathbf{s}",
        "o_i",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/9781118548387",
        "10.1016/s0378-4371(00)00286-3",
        "authors",
        "doi",
        "hosmerjrd.w.lemeshows.sturdivantr.x.",
        "https://doi.org/10.1002/9781118548387",
        "https://doi.org/10.1016/s0378-4371(00)00286-3",
        "j.-p.bouchaudm.mezard",
        "logisticregression",
        "statisticalmechanicsoffinancialmarkets",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1016/j.jde.2015.05.014",
        "10.1017/cbo9780511804953",
        "10.1093/acprof:oso/9780199546063.001.0001"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1017/cbo9780511752104",
        "authors",
        "d.b.hauschw.t.ziemba",
        "doi",
        "https://doi.org/10.1017/cbo9780511752104",
        "theeconomicsofsportsbetting",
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
      "qwen/qwen3.7-flash": "Probabilities: [0.5065, 0.3072, 0.1863]. Odds: [1.97, 3.26, 5.37].",
      "openai/gpt-5-mini": "Fair probability prices: Home = 0.6457, Away = 0.3543. Combined price P(t,x) of payoff \"pay 1 if outcome realized\" equals 1 (reflecting completeness of partition).",
      "deepseek/deepseek-r1-0528": "$\\epsilon = 1.0481 - 1 = 0.0481$ (4.81% overround)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


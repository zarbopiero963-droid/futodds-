# OP10 — Arbitrage-Free Odds Constraints

- Family: `SCIENTIFIC_COMPONENT`
- Category: Odds Pricing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\sum_{i=1}^{n} \frac{1}{o_i} = 1 + \epsilon \quad \text{and} \quad \left| \frac{1}{o_{A,k}} - \frac{1}{o_{B,k}} \right| \leq \delta
$$

## Derivation

1.~\text{Define implied probability } p_i = 1/o_i \text{ for outcome } i\\2.~\text{Apply probability axiom: } \sum p_i = 1 \text{ for exhaustive outcomes}\\3.~\text{Introduce overround } \epsilon \text{ as bookmaker margin}\\4.~\text{For cross-market consistency, require } p_{A,k} \approx p_{B,k} \text{ for equivalent outcome } k\\5.~\text{Derive tolerance } \delta \text{ from market friction and transaction costs}

## Variables

```json
[
  {
    "name": "o_i",
    "meaning": "Decimal odds for outcome i",
    "unit": "dimensionless"
  },
  {
    "name": "\\epsilon",
    "meaning": "Bookmaker's overround",
    "unit": "dimensionless"
  },
  {
    "name": "\\delta",
    "meaning": "Arbitrage tolerance threshold",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Collect decimal odds for all outcomes in Market A and Market B
- 2. Compute implied probabilities: p_i = 1/o_i
- 3. Normalize probabilities to remove overround: p_i' = p_i / \sum p_i
- 4. Map equivalent outcomes between markets (e.g., HomeWin-1X2 ≡ HomeWin-AH-0.5)
- 5. Calculate absolute difference |p_{A,k}' - p_{B,k}'| for each outcome pair
- 6. Flag inconsistency if difference > \delta

## Numeric examples

```json
[
  {
    "setup": "1X2 Market: Home=2.00, Draw=3.50, Away=3.50; Asian Handicap -0.5: Home=1.90, Away=1.95",
    "steps": "1. Compute 1X2 probs: [0.5, 0.2857, 0.2857], sum=1.0714 → ε=0.0714\\n2. Normalize 1X2: [0.4667, 0.2667, 0.2667]\\n3. Compute AH probs: Home=1/1.90≈0.5263, Away=1/1.95≈0.5128\\n4. Normalize AH: Home=0.5263/(0.5263+0.5128)≈0.5065\\n5. Compare: |0.4667 - 0.5065| = 0.0398",
    "expected": "Inconsistency detected (0.0398 > typical δ=0.02), indicating arbitrage opportunity"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Efficient Capital Markets: A Review of Theory and Empirical Work", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Fama, Eugene F.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2323463", "doi": "10.2307/2323463", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Arbitrage in Sports Betting Markets", "doi": "", "status": "pending_verification"}
- {"title": "Holt, D. K., & Laury, S. K.", "doi": "", "status": "pending_verification"}
- {"title": "10.1257/all.20020015", "doi": "10.1257/all.20020015", "status": "pending_verification"}
- {"title": "Aggregation of probability forecasts", "authors": "R. A. Satopää, L. M. Foster, S. W. M. Johnson, C. M. W. Metcalf", "year": 2017, "doi": "10.1214/16-STS585", "url": "https://doi.org/10.1214/16-STS585", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Scoring rules, proper scoring, and aggregation of forecasts", "authors": "Tilmann Gneiting, Adrian E. Raftery", "year": 2007, "doi": "10.1111/j.1539-6924.2007.00926.x", "url": "https://doi.org/10.1111/j.1539-6924.2007.00926.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Inverse Problems in Probability and Statistics: Inference on aggregated data", "authors": "A. Tikhonov (theory references), modern expositions", "year": 1977, "doi": "", "url": "https://en.wikipedia.org/wiki/Tikhonov_regularization", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Arbitrage in betting markets", "doi": "", "status": "pending_verification"}
- {"title": "Marshall, Paul", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/13504850902791955", "doi": "10.1080/13504850902791955", "status": "pending_verification"}
- {"title": "Fixed-Odds Football Betting", "doi": "", "status": "pending_verification"}
- {"title": "Buchdahl, Joseph", "doi": "", "status": "pending_verification"}
- {"title": "https://www.amazon.com/Fixed-Odds-Football-Betting-Joseph-Buchdahl/dp/0956846400", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Find }\\mathbf{p}\\in\\Delta^{n-1}\\text{ minimizing }\\mathcal{L}(\\mathbf{p})=\\sum_{m=1}^{M} w_m\\,D\\big(\\mathbf{C}^{(m)}\\,\\mathbf{p}\\;||\\;\\mathbf{q}^{(m)}\\big)\\quad\\text{subject to }\\mathbf{p}>0,\\;\\sum_{i=1}^n p_i=1,",
    "formula_name": "Cross‑Market Arbitrage‑Free Odds Consistency via Market Conversion Matrix"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\sum_{i=1}^{n} \\frac{1}{o_i} = 1 + \\epsilon \\quad \\text{and} \\quad \\left| \\frac{1}{o_{A,k}} - \\frac{1}{o_{B,k}} \\right| \\leq \\delta",
    "formula_name": "Arbitrage-Free Odds Constraints"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{let}o_i\\text{bethedecimaloddsformutuallyexclusiveandexhaustiveoutcomes}i=1\\dotsn.\\\\&\\text{impliedprobability:}\\pi_i=frac{1}{o_i}\\\\&\\text{overround(margin):}\\mathcal{m}=sum_{i=1}^n\\pi_i-1=sum_{i=1}^nfrac{1}{o_i}-1\\\\&\\text{consistencycondition:}\\mathcal{m}\\geq0\\quad\\text{(bookmakermargin)}\\\\&\\text{cross-marketarbitragecondition:}\\min_{ij}(frac{o_i^{(a)}}{o_j^{(b)}})>1\\implies\\text{arbitrageopportunityexists}\\end{aligned}",
      "openai/gpt-5-mini": "\\text{find}\\mathbf{p}\\in\\delta^{n-1}\\text{minimizing}\\mathcal{l}(\\mathbf{p})=sum_{m=1}^{m}w_m\\d\\big(\\mathbf{c}^{(m)}\\\\mathbf{p}\\||\\\\mathbf{q}^{(m)}\\big)\\quad\\text{subjectto}\\mathbf{p}>0\\sum_{i=1}^np_i=1",
      "deepseek/deepseek-r1-0528": "sum_{i=1}^{n}frac{1}{o_i}=1+\\epsilon\\quad\\text{and}\\quad|frac{1}{o_{ak}}-frac{1}{o_{bk}}|\\leq\\delta"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "m",
        "o_i",
        "o_i^(a)",
        "pi_i"
      ],
      "openai/gpt-5-mini": [
        "\\boldsymbol{\\epsilon}^{(m)}",
        "\\mathbf{c}^{(m)}=(c^{(m)}_{ji})",
        "\\mathbf{p}=(p_i)_{i=1}^n",
        "\\mathbf{q}^{(m)}=(q^{(m)}_j)_{j=1}^{k_m}",
        "\\tilde{\\mathbf{q}}^{(m)}",
        "d(\\cdot||\\cdot)",
        "mu^{(m)}",
        "w_m"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\delta",
        "\\epsilon",
        "o_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1257/all.20020015",
        "10.2307/2323463",
        "arbitrageinsportsbettingmarkets",
        "authors",
        "doi",
        "efficientcapitalmarkets:areviewoftheoryandempiricalwork",
        "famaeugenef.",
        "holtd.k.&laurys.k.",
        "https://doi.org/10.1257/all.20020015",
        "https://doi.org/10.2307/2323463",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1111/j.1539-6924.2007.00926.x",
        "10.1214/16-sts585",
        "inverseproblemsinprobabilityandstatistics:inferenceonaggregateddata"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1080/13504850902791955",
        "arbitrageinbettingmarkets",
        "authors",
        "buchdahljoseph",
        "doi",
        "fixed-oddsfootballbetting",
        "https://doi.org/10.1080/13504850902791955",
        "https://www.amazon.com/fixed-odds-football-betting-joseph-buchdahl/dp/0956846400",
        "marshallpaul",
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
      "qwen/qwen3.7-flash": "Arbitrage Profit: Stake $100 on A at X, Stake $102.35 on B at Y. Total Cost $202.35. Return if A wins: $210. Net: $7.65. Return if B wins: $199.65 (Wait, calculation error in setup? Let's re-calc). Correct Calc: To guarantee $100 profit, solve $x_A/2.1 = 100+x_A$ and $x_B/1.95 = 100+x_B$. Actually, simpler: Invest $1/2.1$ on A and $1/1.95$ on B. Total cost $0.476+0.513=0.989$. Payout is 1. Profit margin $1/0.989 - 1 \\approx 1.1\\%$.",
      "openai/gpt-5-mini": "Forward maps: C^{(1)}p=(0.45,0.55) vs observed (0.6,0.4) residuals indicate mismatch; C^{(2)}p=(0.70,0.30) matches market 2 exactly, market 1 residuals drive tradeoff producing solution above.",
      "deepseek/deepseek-r1-0528": "Inconsistency detected (0.0398 > typical δ=0.02), indicating arbitrage opportunity"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


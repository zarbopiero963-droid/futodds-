# 226 — Market Inefficiency Scanner (theoretical formulation via overround removal, implied-probability dispersion and Kelly-type edge statistic)

- Family: `MATH_CALCULATION`
- Category: Analisi matematica delle quote
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{Given } k \text{ mutually exclusive outcomes with decimal odds } o_i>1,\quad \pi_i^{\text{raw}}=\frac{1}{o_i},\quad \Pi=\sum_{i=1}^{k}\pi_i^{\text{raw}},\quad \hat{p}_i^{\text{fair}}=\frac{\pi_i^{\text{raw}}}{\Pi}.\\ \text{Overround: } \mathcal{O}=\Pi-1.\\ \text{Scanner statistic (edge against a benchmark } q_i):\quad E_i=\frac{q_i\,o_i-1}{o_i-1},\qquad \text{Kelly fraction } f_i^{*}=\frac{q_i o_i-1}{o_i-1}=E_i.\\ \text{Dispersion score across books } b=1,\dots,B:\quad S_i=\frac{\sigma_i^{(\pi)}}{\bar{\pi}_i}\quad(\text{coefficient of variation of implied probabilities}).\\ \text{Flag rule: } \mathcal{I}_i=\mathbf{1}\{E_i>\tau_E\}\cdot\mathbf{1}\{S_i>\tau_S\}.
$$

## Derivation

1. Decimal odds convert to implied probabilities as \pi_i=1/o_i. For a fair market with no margin, \sum_i \pi_i=1. Bookmaker margin therefore appears as \Pi>1.
2. Proportional (multiplicative) normalisation \hat p_i=\pi_i/\Pi is the simplest margin-removal rule; it assumes margin is distributed proportionally to implied probability (Shin-type or power-method alternatives relax this).
3. For a bettor holding subjective probability q_i, expected return per unit stake on outcome i is q_i o_i - 1. Dividing by the net odds o_i-1 gives the Kelly growth-optimal fraction for a single binary bet (Kelly 1956): f^*=(q_i o_i-1)/(o_i-1).
4. Taking the coefficient of variation across B bookmakers isolates relative disagreement independent of the price level, since \sigma/\bar\pi is scale-free.
5. Thresholding E_i and S_i jointly flags outcomes where a positive-expectation edge coexists with cross-book dispersion, reducing false positives from a single stale quote.

## Variables

```json
[
  {
    "name": "o_i",
    "meaning": "decimal odds of outcome i",
    "unit": "dimensionless (>1)"
  },
  {
    "name": "\\pi_i",
    "meaning": "raw implied probability 1/o_i",
    "unit": "probability (0,1)"
  },
  {
    "name": "\\Pi",
    "meaning": "book sum of implied probabilities (overround factor)",
    "unit": "dimensionless (>=1 typically)"
  },
  {
    "name": "\\hat p_i",
    "meaning": "margin-normalised fair probability",
    "unit": "probability"
  },
  {
    "name": "q_i",
    "meaning": "external/benchmark probability for outcome i",
    "unit": "probability"
  },
  {
    "name": "E_i",
    "meaning": "Kelly-type edge fraction",
    "unit": "dimensionless (fraction of bankroll)"
  },
  {
    "name": "S_i",
    "meaning": "cross-book coefficient of variation of implied probability",
    "unit": "dimensionless"
  },
  {
    "name": "B",
    "meaning": "number of bookmakers sampled",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Collect the set of decimal odds o_{i,b} for each outcome i and bookmaker b at a common timestamp.
- 2. Compute raw implied probabilities \pi_{i,b}=1/o_{i,b} and book sums \Pi_b.
- 3. Apply a chosen margin-removal rule to obtain \hat p_{i,b}.
- 4. Compute the mean \bar\pi_i and standard deviation \sigma_i^{(\pi)} across books, then S_i.
- 5. Given benchmark q_i, compute E_i=(q_i o_i^{\text{best}}-1)/(o_i^{\text{best}}-1) using the best available price.
- 6. Raise a flag \mathcal{I}_i when both E_i>\tau_E and S_i>\tau_S hold; otherwise record no inefficiency.

## Numeric examples

```json
[
  {
    "setup": "Three outcomes, decimal odds 2.10, 3.50, 4.20; benchmark q=(0.46,0.28,0.24).",
    "steps": "Raw implied: 0.4762, 0.2857, 0.2381; \\Pi=1.0000 (approx 0.9999 rounding). Edge on outcome 1: E=(0.46·2.10−1)/(2.10−1)=(0.966−1)/1.10=−0.031 (no edge). Outcome 3: E=(0.24·4.20−1)/3.20=(1.008−1)/3.20=0.0025.",
    "expected": "No outcome exceeds a typical threshold \\tau_E=0.02; scanner returns no flag."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Mathematical Theory of Gambling / A New Interpretation of Information Rate", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Kelly, J. L.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/j.1538-7305.1956.tb03809.x", "doi": "10.1002/j.1538-7305.1956.tb03809.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Prices and the Favourite-Longshot Bias / Insider trading and the favourite-longshot bias", "doi": "", "status": "pending_verification"}
- {"title": "Shin, H. S.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2234707", "doi": "10.2307/2234707", "status": "pending_verification"}
- {"title": "Efficiency of Betting Markets", "doi": "", "status": "pending_verification"}
- {"title": "Vaughan Williams, L. (ed.)", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Given } k \\text{ mutually exclusive outcomes with decimal odds } o_i>1,\\quad \\pi_i^{\\text{raw}}=\\frac{1}{o_i},\\quad \\Pi=\\sum_{i=1}^{k}\\pi_i^{\\text{raw}},\\quad \\hat{p}_i^{\\text{fair}}=\\frac{\\pi_i^{\\text{raw}}}{\\Pi}.\\\\ \\text{Overround: } \\mathcal{O}=\\Pi-1.\\\\ \\text{Scanner statistic (edge against a benchmark } q_i):\\quad E_i=\\frac{q_i\\,o_i-1}{o_i-1},\\qquad \\text{Kelly fraction } f_i^{*}=\\frac{q_i o_i-1}{o_i-1}=E_i.\\\\ \\text{Dispersion score across books } b=1,\\dots,B:\\quad S_i=\\frac{\\sigma_i^{(\\pi)}}{\\bar{\\pi}_i}\\quad(\\text{coefficient of variation of implied probabilities}).\\\\ \\text{Flag rule: } \\mathcal{I}_i=\\mathbf{1}\\{E_i>\\tau_E\\}\\cdot\\mathbf{1}\\{S_i>\\tau_S\\}.",
    "formula_name": "Market Inefficiency Scanner (theoretical formulation via overround removal, implied-probability dispersion and Kelly-type edge statistic)"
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
      "qwen/qwen3.7-flash": "$i(t)=frac{p_{\\text{model}}(t)-p_{\\text{mkt}}(t)}{sigma_{\\text{mkt}}(t)}\\quad\\text{or}\\quadd_{kl}(p||q)=sum_{i}p(i)\\lnfrac{p(i)}{q(i)}$",
      "anthropic/claude-haiku-5.5": "\\text{given}k\\text{mutuallyexclusiveoutcomeswithdecimalodds}o_i>1\\quad\\pi_i^{\\text{raw}}=frac{1}{o_i}\\quad\\pi=sum_{i=1}^{k}\\pi_i^{\\text{raw}}\\quad\\hat{p}_i^{\\text{fair}}=frac{\\pi_i^{\\text{raw}}}{\\pi}.\\\\\\text{overround:}\\mathcal{o}=\\pi-1.\\\\\\text{scannerstatistic(edgeagainstabenchmark}q_i):\\quade_i=frac{q_i\\o_i-1}{o_i-1}\\qquad\\text{kellyfraction}f_i^{*}=frac{q_io_i-1}{o_i-1}=e_i.\\\\\\text{dispersionscoreacrossbooks}b=1\\dotsb:\\quads_i=frac{sigma_i^{(\\pi)}}{\\bar{\\pi}_i}\\quad(\\text{coefficientofvariationofimpliedprobabilities}).\\\\\\text{flagrule:}\\mathcal{i}_i=\\mathbf{1}\\{e_i>\\tau_e\\}\\cdot\\mathbf{1}\\{s_i>\\tau_s\\}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "d_kl",
        "i(t)",
        "p_mkt",
        "p_model",
        "sigma_mkt"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\hatp_i",
        "\\pi",
        "\\pi_i",
        "b",
        "e_i",
        "o_i",
        "q_i",
        "s_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "anthropic/claude-haiku-5.5": [
        "10.1002/j.1538-7305.1956.tb03809.x",
        "10.2307/2234707",
        "amathematicaltheoryofgambling/anewinterpretationofinformationrate",
        "authors",
        "doi",
        "efficiencyofbettingmarkets",
        "https://doi.org/10.1002/j.1538-7305.1956.tb03809.x",
        "https://doi.org/10.2307/2234707",
        "kellyj.l.",
        "pricesandthefavourite-longshotbias/insidertradingandthefavourite-longshotbias",
        "shinh.s.",
        "title",
        "url",
        "vaughanwilliamsl.(ed.)",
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


# 224 — Edge Model (bookmaker margin-adjusted edge over a fair probability)

- Family: `MATH_CALCULATION`
- Category: Analisi matematica delle quote
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
E_i = p_i^{\mathrm{model}} \cdot O_i - 1 = \frac{p_i^{\mathrm{model}}}{\hat{p}_i^{\mathrm{mkt}}} - 1, \qquad \hat{p}_i^{\mathrm{mkt}} = \frac{1/O_i}{\sum_{j=1}^{n} 1/O_j}
$$

## Derivation

Let the decimal odds for outcome i be O_i>1, with implied probability q_i = 1/O_i. The book overround is \Pi = \sum_j q_j > 1. Normalizing (proportional de-vigging) gives \hat{p}_i^{\mathrm{mkt}} = q_i/\Pi. A bet of unit stake returns O_i with probability p_i and 0 otherwise, so expected net profit is p_i O_i - 1. Substituting the de-vigged fair probability into the expected return of a model probability p_i^{\mathrm{model}} yields E_i = p_i^{\mathrm{model}} O_i - 1 when the market is assumed fair, and the ratio form above when the market price is taken as the benchmark. The sign of E_i determines positive expected value: E_i>0 iff p_i^{\mathrm{model}} > 1/O_i. Overround correction shifts the break-even threshold from 1/O_i to \hat{p}_i^{\mathrm{mkt}}.

## Variables

```json
[
  {
    "name": "O_i",
    "meaning": "Decimal odds offered for outcome i",
    "unit": "dimensionless (decimal odds)"
  },
  {
    "name": "p_i^{model}",
    "meaning": "Model-estimated probability of outcome i",
    "unit": "probability (0-1)"
  },
  {
    "name": "\\hat{p}_i^{mkt}",
    "meaning": "Overround-normalized market-implied probability",
    "unit": "probability (0-1)"
  },
  {
    "name": "\\Pi",
    "meaning": "Bookmaker overround (sum of implied probabilities)",
    "unit": "dimensionless, typically 1.02-1.10"
  },
  {
    "name": "E_i",
    "meaning": "Relative edge of outcome i",
    "unit": "dimensionless (fraction of stake)"
  }
]
```

## Theoretical algorithm

- 1. Collect decimal odds O_j for all mutually exclusive outcomes of the market.
- 2. Compute q_j = 1/O_j and overround Pi = sum q_j.
- 3. Compute fair probabilities hat p_j = q_j / Pi (or apply Shin/power correction).
- 4. Obtain model probabilities p_j^{model} from an independent estimator.
- 5. Compute E_j = p_j^{model} O_j - 1 for each outcome.
- 6. Flag outcomes with E_j > tau as positive-edge candidates; report uncertainty via propagation of p_j^{model} error.

## Numeric examples

```json
[
  {
    "setup": "Three-way market with odds O = (2.10, 3.40, 3.80); model probabilities p^{model} = (0.47, 0.30, 0.23)",
    "steps": "q = (0.4762, 0.2941, 0.2632), Pi = 1.0335, hat p = (0.4608, 0.2846, 0.2547); E_1 = 0.47*2.10 - 1 = -0.0130; E_2 = 0.30*3.40 - 1 = 0.0200; E_3 = 0.23*3.80 - 1 = -0.1260",
    "expected": "Only outcome 2 shows positive edge (+2.0%) against raw odds; against de-vigged probabilities, E_2 = 0.30/0.2846 - 1 = +0.054, so outcome 2 remains the single positive-edge candidate."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A New Interpretation of Information Rate", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "J. L. Kelly Jr.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TIT.1956.1056815", "doi": "10.1109/TIT.1956.1056815", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Beat the Dealer: A Winning Strategy for the Game of Twenty-One", "doi": "", "status": "pending_verification"}
- {"title": "E. O. Thorp", "doi": "", "status": "pending_verification"}
- {"title": "978-0394719466", "doi": "", "status": "pending_verification"}
- {"title": "https://doi.org/10.1007/978-1-4612-3619-5", "doi": "10.1007/978-1-4612-3619-5", "status": "pending_verification"}
- {"title": "Testing Market Efficiency in Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "Vaughan Williams L., Paton D.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "Modelling the Probability of Outcomes in Football Matches", "doi": "", "status": "pending_verification"}
- {"title": "Dixon M.J., Coles S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Insider Trading and the Favorite-Longshot Bias", "doi": "", "status": "pending_verification"}
- {"title": "Shin H.S.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2234450", "doi": "10.2307/2234450", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "E_i = p_i^{\\mathrm{model}} \\cdot O_i - 1 = \\frac{p_i^{\\mathrm{model}}}{\\hat{p}_i^{\\mathrm{mkt}}} - 1, \\qquad \\hat{p}_i^{\\mathrm{mkt}} = \\frac{1/O_i}{\\sum_{j=1}^{n} 1/O_j}",
    "formula_name": "Edge Model (bookmaker margin-adjusted edge over a fair probability)"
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
      "qwen/qwen3.7-flash": "$e=o\\cdotp_{\\text{true}}-1\\quad\\text{and}\\quadf^*=frac{bp-q}{b}$",
      "anthropic/claude-haiku-5.5": "e_i=p_i^{\\mathrm{model}}\\cdoto_i-1=frac{p_i^{\\mathrm{model}}}{\\hat{p}_i^{\\mathrm{mkt}}}-1\\qquad\\hat{p}_i^{\\mathrm{mkt}}=frac{1/o_i}{sum_{j=1}^{n}1/o_j}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "b",
        "e",
        "f*",
        "o",
        "p_true"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\hat{p}_i^{mkt}",
        "\\pi",
        "e_i",
        "o_i",
        "p_i^{model}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1109/tit.1956.1056815",
        "978-0394719466",
        "anewinterpretationofinformationrate",
        "authors",
        "beatthedealer:awinningstrategyforthegameoftwenty-one",
        "doi",
        "e.o.thorp",
        "https://doi.org/10.1007/978-1-4612-3619-5",
        "https://doi.org/10.1109/tit.1956.1056815",
        "j.l.kellyjr.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "10.2307/2234450",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://doi.org/10.2307/2234450",
        "insidertradingandthefavorite-longshotbias",
        "modellingtheprobabilityofoutcomesinfootballmatches",
        "shinh.s.",
        "testingmarketefficiencyinsportsbetting",
        "title",
        "url",
        "vaughanwilliamsl.patond.",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Stake 5.43% of bankroll. Positive edge confirms value bet.",
      "anthropic/claude-haiku-5.5": "Only outcome 2 shows positive edge (+2.0%) against raw odds; against de-vigged probabilities, E_2 = 0.30/0.2846 - 1 = +0.054, so outcome 2 remains the single positive-edge candidate."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 225 — Expected Value Model (per-unit expected return and Kelly-compatible EV)

- Family: `MATH_CALCULATION`
- Category: Analisi matematica delle quote
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\mathrm{EV}_i = p_i O_i - 1, \qquad \mathbb{E}[R] = \sum_{i} \pi_i \left(p_i O_i - 1\right)\,s_i, \qquad f_i^{*} = \frac{p_i O_i - 1}{O_i - 1}
$$

## Derivation

For a stake s_i on outcome i, the random net return is R_i = s_i(O_i - 1) with probability p_i and R_i = -s_i with probability 1-p_i. Hence \mathbb{E}[R_i] = s_i\,[p_i(O_i-1) - (1-p_i)] = s_i\,(p_i O_i - 1). Per unit stake this gives \mathrm{EV}_i = p_i O_i - 1. For portfolio allocation under the Kelly criterion, maximizing E[\log W] with wealth growth W = 1 + f(O-1) on a win and 1 - f on a loss gives the optimal fraction f^*_i = (p_i O_i - 1)/(O_i - 1) for a single binary bet. The expected value is the numerator of the Kelly fraction, so positive EV is a necessary condition for positive optimal stake.

## Variables

```json
[
  {
    "name": "p_i",
    "meaning": "Probability that outcome i occurs",
    "unit": "probability (0-1)"
  },
  {
    "name": "O_i",
    "meaning": "Decimal odds of outcome i",
    "unit": "dimensionless"
  },
  {
    "name": "\\mathrm{EV}_i",
    "meaning": "Expected value per unit stake",
    "unit": "dimensionless (fraction of stake)"
  },
  {
    "name": "s_i",
    "meaning": "Monetary stake on outcome i",
    "unit": "currency units"
  },
  {
    "name": "f_i^*",
    "meaning": "Kelly-optimal fraction of bankroll",
    "unit": "dimensionless (0-1)"
  },
  {
    "name": "\\pi_i",
    "meaning": "Probability weight of scenario in portfolio aggregation",
    "unit": "probability (0-1)"
  }
]
```

## Theoretical algorithm

- 1. Obtain model probabilities p_i and offered odds O_i.
- 2. Compute EV_i = p_i O_i - 1 for each candidate outcome.
- 3. Discard candidates with EV_i <= threshold.
- 4. For retained candidates, compute f_i^* = EV_i / (O_i - 1).
- 5. Apply fractional multiplier lambda and cap total exposure: f_i = lambda f_i^*, subject to sum f_i bounded.
- 6. Aggregate expected portfolio return sum_i f_i EV_i and variance using covariance of outcomes if bets are correlated.

## Numeric examples

```json
[
  {
    "setup": "p = 0.55, O = 2.00 (even-money style), bankroll B = 1000",
    "steps": "EV = 0.55*2.00 - 1 = 0.10; f* = 0.10/(2.00-1) = 0.10; stake = 100; half-Kelly f = 0.05, stake = 50",
    "expected": "Expected profit per unit stake of +0.10; full Kelly stakes 100 (10% of bankroll), fractional half-Kelly stakes 50 with expected profit 5 per bet."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "An Introduction to Probability Theory and Its Applications", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "W. Feller", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "978-0471257097", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://doi.org/10.1002/9781118032920", "doi": "10.1002/9781118032920", "status": "pending_verification"}
- {"title": "The Mathematics of Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "W. T. Ziemba", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4419-6186-8", "doi": "10.1007/978-1-4419-6186-8", "status": "pending_verification"}
- {"title": "A New Interpretation of Information Rate", "doi": "", "status": "pending_verification"}
- {"title": "Kelly J.L.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/j.1538-7305.1956.tb03809.x", "doi": "10.1002/j.1538-7305.1956.tb03809.x", "status": "pending_verification"}
- {"title": "Fortune's Formula: The Untold Story of the Scientific Betting System That Beat the Casinos and Wall Street", "doi": "", "status": "pending_verification"}
- {"title": "Poundstone W.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "The Kelly Capital Growth Investment Criterion: Theory and Practice", "doi": "", "status": "pending_verification"}
- {"title": "MacLean L.C., Thorp E.O., Ziemba W.T.", "doi": "", "status": "pending_verification"}
- {"title": "10.1142/7598", "doi": "10.1142/7598", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\mathrm{EV}_i = p_i O_i - 1, \\qquad \\mathbb{E}[R] = \\sum_{i} \\pi_i \\left(p_i O_i - 1\\right)\\,s_i, \\qquad f_i^{*} = \\frac{p_i O_i - 1}{O_i - 1}",
    "formula_name": "Expected Value Model (per-unit expected return and Kelly-compatible EV)"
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
      "qwen/qwen3.7-flash": "$\\mathbb{e}[r]=sum_{i=1}^{n}p_i\\cdotx_i=p_{\\text{win}}(o-1)-(1-p_{\\text{win}})$",
      "anthropic/claude-haiku-5.5": "\\mathrm{ev}_i=p_io_i-1\\qquad\\mathbb{e}[r]=sum_{i}\\pi_i(p_io_i-1)\\s_i\\qquadf_i^{*}=frac{p_io_i-1}{o_i-1}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "e[r]",
        "o",
        "p_i",
        "p_win",
        "x_i"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\mathrm{ev}_i",
        "\\pi_i",
        "f_i^*",
        "o_i",
        "p_i",
        "s_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4419-6186-8",
        "978-0471257097",
        "anintroductiontoprobabilitytheoryanditsapplications",
        "authors",
        "doi",
        "https://doi.org/10.1002/9781118032920",
        "https://doi.org/10.1007/978-1-4419-6186-8",
        "themathematicsofsportsbetting",
        "title",
        "url",
        "w.feller",
        "w.t.ziemba",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1002/j.1538-7305.1956.tb03809.x",
        "10.1142/7598",
        "anewinterpretationofinformationrate",
        "authors",
        "doi",
        "fortune'sformula:theuntoldstoryofthescientificbettingsystemthatbeatthecasinosandwallstreet",
        "https://doi.org/10.1002/j.1538-7305.1956.tb03809.x",
        "https://doi.org/10.1142/7598",
        "kellyj.l.",
        "macleanl.c.thorpe.o.ziembaw.t.",
        "poundstonew.",
        "thekellycapitalgrowthinvestmentcriterion:theoryandpractice",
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
      "qwen/qwen3.7-flash": "Positive EV of +17.6% per unit stake. Statistically favorable.",
      "anthropic/claude-haiku-5.5": "Expected profit per unit stake of +0.10; full Kelly stakes 100 (10% of bankroll), fractional half-Kelly stakes 50 with expected profit 5 per bet."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


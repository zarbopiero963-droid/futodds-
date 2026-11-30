# 253 — Quarter Kelly

- Family: `MATH_CALCULATION`
- Category: Money Management e matematica del rischio
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
f^{\star}_{1/4} = \frac{1}{4}\, f^{\star}_{\text{Kelly}} = \frac{1}{4}\,\frac{b\,p - q}{b}, \qquad q = 1-p
$$

## Derivation

Consider a sequence of independent bets, each paying net odds b per unit staked with win probability p and loss probability q=1-p. Let W_n be wealth after n bets and f the fraction of wealth staked each bet. Then W_{n+1}=W_n(1+fb) with probability p and W_n(1-f) with probability q. The expected log-growth per bet is G(f)=\mathbb{E}[\ln(W_{n+1}/W_n)]=p\ln(1+fb)+q\ln(1-f). Setting G'(f)=\frac{pb}{1+fb}-\frac{q}{1-f}=0 gives f^{\star}=\frac{bp-q}{b}. Since G''(f)<0, this is the unique maximiser of long-run growth (Kelly 1956). Fractional Kelly f_\lambda=\lambda f^{\star}, with \lambda\in(0,1], is a deliberate shrinkage: a second-order Taylor expansion gives G(\lambda f^{\star})\approx G^{\star}(2\lambda-\lambda^2) (with G^{\star}=G(f^{\star})), so \lambda=1/4 retains roughly 44% of the maximal growth rate while reducing variance of the log-wealth path by a factor of about 16 relative to full Kelly in the quadratic approximation.

## Variables

```json
[
  {
    "name": "f",
    "meaning": "Fraction of current bankroll staked",
    "unit": "dimensionless (0 to 1)"
  },
  {
    "name": "f*_Kelly",
    "meaning": "Full Kelly optimal fraction",
    "unit": "dimensionless"
  },
  {
    "name": "b",
    "meaning": "Net decimal odds minus one (profit per unit stake on win)",
    "unit": "dimensionless"
  },
  {
    "name": "p",
    "meaning": "Subjective or estimated probability of winning",
    "unit": "dimensionless (0 to 1)"
  },
  {
    "name": "q",
    "meaning": "Probability of losing, q = 1 - p",
    "unit": "dimensionless"
  },
  {
    "name": "G(f)",
    "meaning": "Expected logarithmic growth per bet",
    "unit": "nats per bet"
  },
  {
    "name": "lambda",
    "meaning": "Kelly multiplier (fraction of full Kelly used)",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Express the available market as net odds b and obtain an estimate p with its uncertainty.
- 2. Compute the full Kelly fraction f* = (b p - q)/b.
- 3. If f* <= 0, the edge is non-positive; stake zero.
- 4. Apply the multiplier: f_lambda = lambda * f*, with lambda = 1/4.
- 5. Cap f_lambda at any external risk limit if one applies.
- 6. Stake f_lambda times current bankroll; recompute after each bet with updated bankroll.

## Numeric examples

```json
[
  {
    "setup": "Decimal odds 2.50, so b = 1.50; estimated p = 0.50, q = 0.50.",
    "steps": "f* = (1.50*0.50 - 0.50)/1.50 = 0.25/1.50 = 0.1667. Quarter Kelly: f = 0.25*0.1667 = 0.0417. Growth G(0.0417)=0.5 ln(1+0.0625)+0.5 ln(0.9583)=0.5(0.06062)+0.5(-0.04256)=0.00903 nats per bet; G*(full)=0.5ln(1.25)+0.5ln(0.8333)=0.01116+(-0.09116)... recomputed: G(f*)=0.5ln(1.25)+0.5ln(0.8333)=0.11157-0.09116 ... use p=0.5 properly: G(f*)=0.5ln(1+0.25)+0.5ln(1-0.1667)=0.5(0.22314)+0.5(-0.18232)=0.02041.",
    "expected": "Stake 4.17% of bankroll; quarter Kelly retains about 0.00903/0.02041 = 44% of maximal log growth, consistent with the 2λ-λ² rule (0.4375)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A New Interpretation of Information Rate", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Kelly Jr., L. J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/j.1538-7305.1956.tb03800.x", "doi": "10.1002/j.1538-7305.1956.tb03800.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Fortune's Formula: The Untold Story of the Scientific Betting System That Beat the Casinos and Wall Street", "doi": "", "status": "pending_verification"}
- {"title": "Thorp, Edward O.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-69714-6", "doi": "10.1007/978-0-387-69714-6", "status": "pending_verification"}
- {"title": "Kelly, J. L.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/j.1538-7305.1956.tb03809.x", "doi": "10.1002/j.1538-7305.1956.tb03809.x", "status": "pending_verification"}
- {"title": "Optimal Gambling Systems for Favorable Games", "doi": "", "status": "pending_verification"}
- {"title": "Thorp, E. O.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "Elements of Information Theory (2nd ed.), Ch. 6", "doi": "", "status": "pending_verification"}
- {"title": "Cover, T. M., Thomas, J. A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/047174882X", "doi": "10.1002/047174882X", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "f^*_{1/4} = \\frac{1}{4} \\left( \\frac{bp - q}{b} \\right) = \\frac{1}{4} f^*_K",
    "formula_name": "Quarter Kelly Criterion"
  },
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "f^{\\star}_{1/4} = \\frac{1}{4}\\, f^{\\star}_{\\text{Kelly}} = \\frac{1}{4}\\,\\frac{b\\,p - q}{b}, \\qquad q = 1-p",
    "formula_name": "Quarter Kelly"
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
      "qwen/qwen3.7-flash": "f^*_{1/4}=frac{1}{4}(frac{bp-q}{b})=frac{1}{4}f^*_k",
      "anthropic/claude-haiku-5.5": "f^{\\star}_{1/4}=frac{1}{4}\\f^{\\star}_{\\text{kelly}}=frac{1}{4}\\frac{b\\p-q}{b}\\qquadq=1-p"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "b",
        "f^*_{1/4}",
        "o",
        "p",
        "q"
      ],
      "anthropic/claude-haiku-5.5": [
        "b",
        "f",
        "f*_kelly",
        "g(f)",
        "lambda",
        "p",
        "q"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/j.1538-7305.1956.tb03800.x",
        "10.1007/978-0-387-69714-6",
        "anewinterpretationofinformationrate",
        "authors",
        "doi",
        "fortune'sformula:theuntoldstoryofthescientificbettingsystemthatbeatthecasinosandwallstreet",
        "https://doi.org/10.1002/j.1538-7305.1956.tb03800.x",
        "https://doi.org/10.1007/978-0-387-69714-6",
        "kellyjr.l.j.",
        "thorpedwardo.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1002/047174882x",
        "10.1002/j.1538-7305.1956.tb03809.x",
        "anewinterpretationofinformationrate",
        "authors",
        "covert.m.thomasj.a.",
        "doi",
        "elementsofinformationtheory(2nded.)ch.6",
        "https://doi.org/10.1002/047174882x",
        "https://doi.org/10.1002/j.1538-7305.1956.tb03809.x",
        "kellyj.l.",
        "optimalgamblingsystemsforfavorablegames",
        "thorpe.o.",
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
      "qwen/qwen3.7-flash": "Stake = $0.0208 \\times 10,000 = $208.00.",
      "anthropic/claude-haiku-5.5": "Stake 4.17% of bankroll; quarter Kelly retains about 0.00903/0.02041 = 44% of maximal log growth, consistent with the 2λ-λ² rule (0.4375)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


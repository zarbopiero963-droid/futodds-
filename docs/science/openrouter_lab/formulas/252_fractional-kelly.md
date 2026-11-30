# 252 — Fractional Kelly

- Family: `MATH_CALCULATION`
- Category: Money Management e matematica del rischio
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
f_{\lambda} = \lambda\, f^{*}, \qquad \lambda \in (0,1], \qquad G(\lambda f^{*}) = \lambda\,(2-\lambda)\,G^{*} \text{ (second-order approximation)}
$$

## Derivation

Expand G(f) around f^{*}: G(f) = G^{*} + \tfrac12 G''(f^{*})(f-f^{*})^2 + O((f-f^{*})^3), since G'(f^{*}) = 0. Set f = \lambda f^{*}: G(\lambda f^{*}) \approx G^{*} - \tfrac12 |G''(f^{*})|(1-\lambda)^2 (f^{*})^2. Define the Fisher-type curvature c = |G''(f^{*})|(f^{*})^2 / (2G^{*}). Then G(\lambda f^{*})/G^{*} \approx 1 - c(1-\lambda)^2. For binary bets, the exact expression G(\lambda f^{*}) = p\ln(1+\lambda f^{*}b) + q\ln(1-\lambda f^{*}) is retained and evaluated directly. Variance of log-wealth scales as \lambda^2 times the Kelly value, so the standard deviation of growth is reduced by factor \lambda. Halving the stake (\lambda = 0.5) retains about 75% of the growth rate for the quadratic approximation when c \approx 1, while cutting variance by 75%.

## Variables

```json
[
  {
    "name": "\\lambda",
    "meaning": "fractional multiplier on the Kelly stake",
    "unit": "dimensionless in (0,1]"
  },
  {
    "name": "f_{\\lambda}",
    "meaning": "fractional Kelly stake",
    "unit": "dimensionless"
  },
  {
    "name": "f^{*}",
    "meaning": "full Kelly stake",
    "unit": "dimensionless"
  },
  {
    "name": "G(f)",
    "meaning": "expected log-growth rate per bet",
    "unit": "nats per bet"
  },
  {
    "name": "c",
    "meaning": "normalised curvature of the growth function at the optimum",
    "unit": "dimensionless"
  },
  {
    "name": "\\sigma_{\\ln W}",
    "meaning": "standard deviation of log-wealth per bet",
    "unit": "nats"
  }
]
```

## Theoretical algorithm

- 1. Compute the full Kelly fraction f^{*} from slot 251.
- 2. Choose lambda according to the desired trade-off between growth and drawdown risk, or from a prior on estimation error of p.
- 3. Set f_{lambda} = lambda f^{*} and clip to any exposure cap.
- 4. Evaluate the retained growth ratio G(lambda f^{*})/G^{*} and the variance reduction factor lambda^2 as diagnostics.
- 5. Optionally, choose lambda by minimising expected loss under a posterior over p (Bayesian shrinkage).

## Numeric examples

```json
[
  {
    "setup": "Using slot 251 example: f^{*} = 0.10, G^{*} = 0.00501 nats, p = 0.55, b = 1.00",
    "steps": "Half-Kelly lambda = 0.5: f = 0.05. G(0.05) = 0.55 ln(1.05) + 0.45 ln(0.95) = 0.55(0.04879) + 0.45(-0.05129) = 0.02683 - 0.02308 = 0.00375 nats. Ratio G/G^{*} = 0.00375/0.00501 = 0.749.",
    "expected": "Half-Kelly retains about 75% of full-Kelly log-growth while halving stake; variance of log-wealth reduced by roughly 75%."
  },
  {
    "setup": "Quarter-Kelly lambda = 0.25 on same bet",
    "steps": "f = 0.025. G(0.025) = 0.55 ln(1.025) + 0.45 ln(0.975) = 0.55(0.024693) + 0.45(-0.025318) = 0.013581 - 0.011393 = 0.002188 nats. Ratio = 0.437.",
    "expected": "Quarter-Kelly retains about 44% of growth with substantially smaller drawdown exposure."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The World's Best Betting System", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Ziemba, W.T.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1142/S021902490300191X", "doi": "10.1142/S021902490300191X", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The Kelly Criterion in Finance, Sports, and Gambling", "doi": "", "status": "pending_verification"}
- {"title": "MacLean, L.C., Thorp, E.O., Zhao, W., Ziemba, W.T.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4419-7339-5", "doi": "10.1007/978-1-4419-7339-5", "status": "pending_verification"}
- {"title": "The Kelly Capital Growth Investment Criterion: Theory and Practice", "doi": "", "status": "pending_verification"}
- {"title": "MacLean, L. C., Thorp, E. O., Ziemba, W. T. (eds.)", "doi": "", "status": "pending_verification"}
- {"title": "10.1142/9789814293501", "doi": "10.1142/9789814293501", "status": "pending_verification"}
- {"title": "Optimal Gambling Systems for Favorable Games", "doi": "", "status": "pending_verification"}
- {"title": "Breiman, L.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/", "doi": "", "status": "pending_verification"}
- {"title": "Fortune's Formula: The Untold Story of the Scientific Betting System That Beat the Casinos and Wall Street", "doi": "", "status": "pending_verification"}
- {"title": "Poundstone, W.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "f_{\\lambda} = \\lambda\\, f^{*}, \\qquad \\lambda \\in (0,1], \\qquad G(\\lambda f^{*}) = \\lambda\\,(2-\\lambda)\\,G^{*} \\text{ (second-order approximation)}",
    "formula_name": "Fractional Kelly"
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
      "qwen/qwen3.7-flash": "f_\\alpha^*=\\alpha\\cdotf^*=\\alpha(p-frac{1-p}{b})\\quad0<\\alpha\\le1",
      "anthropic/claude-haiku-5.5": "f_{lambda}=lambda\\f^{*}\\qquadlambda\\in(01]\\qquadg(lambdaf^{*})=lambda\\(2-lambda)\\g^{*}\\text{(second-orderapproximation)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha",
        "f^*",
        "f_\\alpha^*",
        "pbq"
      ],
      "anthropic/claude-haiku-5.5": [
        "c",
        "f^{*}",
        "f_{lambda}",
        "g(f)",
        "lambda",
        "sigma_{\\lnw}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4419-7339-5",
        "10.1142/s021902490300191x",
        "authors",
        "doi",
        "https://link.springer.com/book/10.1007/978-1-4419-7339-5",
        "https://www.worldscientific.com/doi/10.1142/s021902490300191x",
        "macleanl.c.thorpe.o.zhaow.ziembaw.t.",
        "thekellycriterioninfinancesportsandgambling",
        "theworld'sbestbettingsystem",
        "title",
        "url",
        "year",
        "ziembaw.t."
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1142/9789814293501",
        "authors",
        "breimanl.",
        "doi",
        "fortune'sformula:theuntoldstoryofthescientificbettingsystemthatbeatthecasinosandwallstreet",
        "https://doi.org/10.1142/9789814293501",
        "https://projecteuclid.org/",
        "macleanl.c.thorpe.o.ziembaw.t.(eds.)",
        "optimalgamblingsystemsforfavorablegames",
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
      "qwen/qwen3.7-flash": "Stake of 3,000 GBP. Expected geometric growth ~6.1% per trial. Maximum drawdown over 100 trials historically <18% vs ~35% for full Kelly.",
      "anthropic/claude-haiku-5.5": "Quarter-Kelly retains about 44% of growth with substantially smaller drawdown exposure."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


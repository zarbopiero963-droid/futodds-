# 251 — Kelly Criterion (discrete binary-outcome form and continuous log-growth form)

- Family: `MATH_CALCULATION`
- Category: Money Management e matematica del rischio
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
f^{*} = \arg\max_{f\in[0,1]} \; \mathbb{E}\!\left[\ln\!\left(1 + f\,R\right)\right], \qquad \text{binary case: } f^{*} = \frac{bp - q}{b} = p - \frac{q}{b}, \quad q = 1-p
$$

## Derivation

Let wealth W_0 > 0 be staked fraction f of wealth on a bet paying net odds b (win returns b per unit staked) with win probability p, loss probability q = 1-p. Terminal wealth after n i.i.d. bets: W_n = W_0 \prod_{i=1}^{n}(1+f R_i), with R_i = b in a win and R_i = -1 in a loss. Growth rate per bet: G(f) = \frac{1}{n}\ln(W_n/W_0) = \frac{1}{n}\sum_i \ln(1+fR_i) \to \mathbb{E}[\ln(1+fR)] by the strong law of large numbers. Then G(f) = p\ln(1+fb) + q\ln(1-f). Differentiate: G'(f) = \frac{pb}{1+fb} - \frac{q}{1-f} = 0 \Rightarrow pb(1-f) = q(1+fb) \Rightarrow pb - q = f b(p+q) = fb. Hence f^{*} = (bp-q)/b. Concavity: G''(f) = -\frac{p b^2}{(1+fb)^2} - \frac{q}{(1-f)^2} < 0, so the stationary point is the unique global maximum on the admissible interval. The maximal growth rate is G^{*} = p\ln(1+f^{*}b) + q\ln(1-f^{*}). For continuous return distributions the same log-utility principle gives f^{*} solving \mathbb{E}[R/(1+fR)] = 0, with first-order approximation f^{*} \approx \mu/\sigma^2 for small returns (mean \mu, variance \sigma^2).

## Variables

```json
[
  {
    "name": "f",
    "meaning": "fraction of current bankroll staked",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "f^{*}",
    "meaning": "growth-optimal Kelly fraction",
    "unit": "dimensionless"
  },
  {
    "name": "p",
    "meaning": "probability of winning the bet",
    "unit": "dimensionless in (0,1)"
  },
  {
    "name": "q",
    "meaning": "probability of losing, q = 1-p",
    "unit": "dimensionless"
  },
  {
    "name": "b",
    "meaning": "net fractional payout per unit staked (decimal odds minus 1)",
    "unit": "dimensionless (ratio)"
  },
  {
    "name": "R",
    "meaning": "random net return per unit staked",
    "unit": "dimensionless"
  },
  {
    "name": "W_0, W_n",
    "meaning": "initial and terminal bankroll",
    "unit": "monetary units"
  },
  {
    "name": "G(f)",
    "meaning": "expected log-growth rate per bet",
    "unit": "nats per bet"
  },
  {
    "name": "\\mu, \\sigma^2",
    "meaning": "mean and variance of continuous per-bet return",
    "unit": "dimensionless; dimensionless squared"
  }
]
```

## Theoretical algorithm

- 1. Specify the probability model: estimate or posit p and the payout ratio b for the bet.
- 2. Verify the edge condition bp - q > 0; if not, the optimal stake is zero.
- 3. Compute f^{*} = (bp - q)/b for binary bets, or solve E[R/(1+fR)] = 0 for general returns.
- 4. Clip the result to [0, f_max] to enforce exposure constraints.
- 5. Compute expected growth G^{*} as a diagnostic of the attained log-growth rate.
- 6. Propagate uncertainty in p (e.g., Bayesian posterior) by integrating the growth function over the parameter posterior before maximising.

## Numeric examples

```json
[
  {
    "setup": "p = 0.55, decimal odds 2.00 so b = 1.00, q = 0.45",
    "steps": "f^{*} = (1.00*0.55 - 0.45)/1.00 = 0.10. G^{*} = 0.55 ln(1.10) + 0.45 ln(0.90) = 0.55(0.09531) + 0.45(-0.10536) = 0.05242 - 0.04741 = 0.00501 nats per bet.",
    "expected": "Stake 10% of bankroll; expected log-growth about 0.50% per bet."
  },
  {
    "setup": "Same bet but p estimated as 0.60 when true p is 0.55 (overconfidence)",
    "steps": "f = (0.60-0.40)/1 = 0.20; evaluated growth at true p: 0.55 ln(1.20) + 0.45 ln(0.80) = 0.55(0.18232) + 0.45(-0.22314) = 0.10028 - 0.10041 = -0.00013 nats.",
    "expected": "Overbetting by estimation error yields approximately zero or negative growth despite a true positive edge."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A New Interpretation of Information Rate", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Kelly Jr., J.L.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TIT.1956.1056813", "doi": "10.1109/TIT.1956.1056813", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/1056813", "doi": "", "status": "pending_verification"}
- {"title": "The Kelly Criterion in Finance, Sports, and Gambling", "doi": "", "status": "pending_verification"}
- {"title": "MacLean, L.C., Thorp, E.O., Zhao, W., Ziemba, W.T.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4419-7339-5", "doi": "10.1007/978-1-4419-7339-5", "status": "pending_verification"}
- {"title": "Optimal Gambling Systems for Favorable Games", "authors": "Breiman, L.", "year": 1961, "doi": "", "url": "https://projecteuclid.org/", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "A New Interpretation of Information Rate", "authors": "Kelly, J. L.", "year": 1956, "doi": "10.1002/j.1538-7305.1956.tb03809.x", "url": "https://doi.org/10.1002/j.1538-7305.1956.tb03809.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Kelly Capital Growth Investment Criterion: Theory and Practice", "authors": "MacLean, L. C., Thorp, E. O., Ziemba, W. T. (eds.)", "year": 2011, "doi": "10.1142/9789814293501", "url": "https://doi.org/10.1142/9789814293501", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Kelly Criterion in Blackjack, Sports Betting and the Stock Market", "authors": "Thorp, E. O.", "year": 1997, "doi": "", "url": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "f^{*} = \\arg\\max_{f\\in[0,1]} \\; \\mathbb{E}\\!\\left[\\ln\\!\\left(1 + f\\,R\\right)\\right], \\qquad \\text{binary case: } f^{*} = \\frac{bp - q}{b} = p - \\frac{q}{b}, \\quad q = 1-p",
    "formula_name": "Kelly Criterion (discrete binary-outcome form and continuous log-growth form)"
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
      "qwen/qwen3.7-flash": "f^*=frac{bp-q}{b}=p-frac{1-p}{b}",
      "anthropic/claude-haiku-5.5": "f^{*}=\\arg\\max_{f\\in[01]}\\\\mathbb{e}\\![\\ln\\!(1+f\\r)]\\qquad\\text{binarycase:}f^{*}=frac{bp-q}{b}=p-frac{q}{b}\\quadq=1-p"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "b",
        "f^*",
        "o",
        "p",
        "q"
      ],
      "anthropic/claude-haiku-5.5": [
        "b",
        "f",
        "f^{*}",
        "g(f)",
        "musigma^2",
        "p",
        "q",
        "r",
        "w_0w_n"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4419-7339-5",
        "10.1109/tit.1956.1056813",
        "anewinterpretationofinformationrate",
        "authors",
        "doi",
        "https://ieeexplore.ieee.org/document/1056813",
        "https://link.springer.com/book/10.1007/978-1-4419-7339-5",
        "kellyjr.j.l.",
        "macleanl.c.thorpe.o.zhaow.ziembaw.t.",
        "thekellycriterioninfinancesportsandgambling",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1002/j.1538-7305.1956.tb03809.x",
        "10.1142/9789814293501",
        "optimalgamblingsystemsforfavorablegames",
        "thekellycriterioninblackjacksportsbettingandthestockmarket"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Optimal stake of 1,450 EUR. Expected geometric growth per trial \\approx 8.2%. If win, bankroll becomes 11,450; if loss, 8,550.",
      "anthropic/claude-haiku-5.5": "Overbetting by estimation error yields approximately zero or negative growth despite a true positive edge."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


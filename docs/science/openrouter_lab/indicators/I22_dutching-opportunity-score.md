# I22 — Dutching Opportunity Score

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
DOS = \frac{1}{\sum_{i=1}^{N} \frac{1}{O_{back,i}}} - 1
$$

## Derivation

The Dutching Opportunity Score (DOS) is a metric used to identify situations where it is possible to place bets on multiple outcomes within a single event such that a profit is guaranteed regardless of which of those outcomes occurs. This strategy is known as 'dutching'. The core principle relies on the concept of 'overround' or 'underround' in betting markets.

For a set of $N$ mutually exclusive and exhaustive outcomes in a market, if we bet on each outcome $i$ at odds $O_{back,i}$, the total implied probability from these odds is $\sum_{i=1}^{N} \frac{1}{O_{back,i}}$.

*   If $\sum_{i=1}^{N} \frac{1}{O_{back,i}} > 1$, the market has an 'overround' (bookmaker's margin), meaning a guaranteed loss if one bets proportionally on all outcomes.
*   If $\sum_{i=1}^{N} \frac{1}{O_{back,i}} = 1$, the market is 'fair' (no margin), meaning a break-even scenario.
*   If $\sum_{i=1}^{N} \frac{1}{O_{back,i}} < 1$, the market has an 'underround', meaning a guaranteed profit if one bets proportionally on all outcomes. This is the condition for a dutching opportunity.

Let $P_{implied,i} = 1/O_{back,i}$ be the implied probability for outcome $i$. The total implied probability is $P_{total} = \sum_{i=1}^{N} P_{implied,i}$.

If $P_{total} < 1$, then a dutching opportunity exists. The reciprocal of $P_{total}$ can be interpreted as the effective 'fair odds' for the entire market if it were priced without margin. Let $O_{effective} = 1 / P_{total} = 1 / \sum_{i=1}^{N} \frac{1}{O_{back,i}}$.

If $P_{total} < 1$, then $O_{effective} > 1$. The profit margin from dutching can be expressed as a percentage. If we were to bet a total stake $S$ across all outcomes such that we guarantee a return of $R$ regardless of the outcome, then the profit is $R-S$. The percentage profit is $(R-S)/S = R/S - 1$. In a dutching scenario, if we normalize our stakes such that the total implied probability is 1, then $R/S = O_{effective}$.

Therefore, the Dutching Opportunity Score (DOS) is defined as the percentage profit margin achievable from dutching, which is:
$$ DOS = O_{effective} - 1 = \frac{1}{\sum_{i=1}^{N} \frac{1}{O_{back,i}}} - 1 $$
A positive DOS indicates a profitable dutching opportunity, while a negative DOS indicates an overround (bookmaker's margin). A DOS of 0 indicates a perfectly fair market.

## Variables

```json
[
  {
    "name": "$DOS$",
    "meaning": "Dutching Opportunity Score (representing the guaranteed percentage profit margin)",
    "unit": "dimensionless"
  },
  {
    "name": "$N$",
    "meaning": "Total number of outcomes in the market being considered",
    "unit": "dimensionless"
  },
  {
    "name": "$O_{back,i}$",
    "meaning": "Observed back odds for outcome $i$",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Identify a market with $N$ mutually exclusive and exhaustive outcomes (e.g., Home/Draw/Away in football, or all horses in a race).
- 2. For each outcome $i$ from $1$ to $N$, obtain the current observed back odds, $O_{back,i}$. Ensure these odds are from sources that can be simultaneously bet on (e.g., different bookmakers or an exchange).
- 3. Calculate the implied probability for each outcome: $P_{implied,i} = 1/O_{back,i}$.
- 4. Sum these implied probabilities to get the total implied probability for the market: $P_{total} = \sum_{i=1}^{N} P_{implied,i}$.
- 5. Calculate the Dutching Opportunity Score: $DOS = (1 / P_{total}) - 1$.
- 6. If $DOS > 0$, a dutching opportunity exists. The value of $DOS$ represents the guaranteed percentage profit. If $DOS \le 0$, no dutching opportunity exists.

## Numeric examples

```json
[
  {
    "setup": "Consider a tennis match with two outcomes: Player A wins, Player B wins. We observe back odds from different bookmakers.",
    "steps": "1. **Player A wins:** $O_{back,1} = 2.10$ (from Bookmaker X)\n2. **Player B wins:** $O_{back,2} = 1.95$ (from Bookmaker Y)\n3. **Implied Probabilities:**\n   $P_{implied,1} = 1/2.10 \\approx 0.47619$\n   $P_{implied,2} = 1/1.95 \\approx 0.51282$\n4. **Total Implied Probability:** $P_{total} = 0.47619 + 0.51282 = 0.98901$\n5. **Calculate DOS:** $DOS = (1 / 0.98901) - 1 \\approx 1.01111 - 1 = 0.01111$",
    "expected": "The Dutching Opportunity Score is approximately $0.01111$, or $1.111\\%$. This indicates a guaranteed profit of $1.111\\%$ on the total stake if bets are placed proportionally on Player A at 2.10 and Player B at 1.95."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Universal Portfolios with Trading Costs", "authors": "T. M. Cover", "year": 1991, "doi": "10.1007/BF01244869", "url": "https://doi.org/10.1007/BF01244869", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Arbitrage Betting: Theory and Practice", "authors": "M. R. Smith, J", "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Arbitrage Betting: How to Make Money by Exploiting Bookmaker Errors", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Miller, Ben", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.amazon.com/Arbitrage-Betting-Exploiting-Bookmaker-Errors/dp/109062322X", "doi": "", "status": "pending_verification"}
- {"title": "The Mathematics of Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "Benter, Edward O.", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sbrforum.com/betting-articles/mathematics-sports-betting/", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "DOS = \\frac{1}{\\sum_{i=1}^{N} \\frac{1}{O_{back,i}}} - 1",
    "formula_name": "Dutching Opportunity Score"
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
      "qwen/qwen3.7-flash": "$\\text{dos}=(1-sum_{i=1}^{n}frac{1}{o_i})\\times100$",
      "google/gemini-2.5-flash": "dos=frac{1}{sum_{i=1}^{n}frac{1}{o_{backi}}}-1"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "n",
        "o_i"
      ],
      "google/gemini-2.5-flash": [
        "$dos$",
        "$n$",
        "$o_{backi}$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/bf01244869",
        "arbitragebetting:theoryandpractice"
      ],
      "google/gemini-2.5-flash": [
        "arbitragebetting:howtomakemoneybyexploitingbookmakererrors",
        "authors",
        "benteredwardo.",
        "doi",
        "https://www.amazon.com/arbitrage-betting-exploiting-bookmaker-errors/dp/109062322x",
        "https://www.sbrforum.com/betting-articles/mathematics-sports-betting/",
        "millerben",
        "themathematicsofsportsbetting",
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
      "qwen/qwen3.7-flash": "DOS = 13.10 (indicating 13.1% theoretical arbitrage margin)",
      "google/gemini-2.5-flash": "The Dutching Opportunity Score is approximately $0.01111$, or $1.111\\%$. This indicates a guaranteed profit of $1.111\\%$ on the total stake if bets are placed proportionally on Player A at 2.10 and Player B at 1.95."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


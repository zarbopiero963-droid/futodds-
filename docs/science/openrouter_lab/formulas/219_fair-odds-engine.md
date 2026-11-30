# 219 — Fair Odds Engine

- Family: `MATH_CALCULATION`
- Category: Analisi matematica delle quote
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
O_{fair,i} = \frac{1}{P_i}
$$

## Derivation

The concept of 'fair odds' is fundamentally rooted in the definition of probability and the expected value in gambling theory. If an event $i$ has a true probability $P_i$ of occurring, then for a wager to be 'fair' (i.e., to have an expected return of zero for both the bettor and the bookmaker, ignoring any vig or margin), the payout for a successful bet must be such that the product of the payout and the probability of winning equals the stake. \\ \\ Let $S$ be the stake placed on event $i$. Let $O_{fair,i}$ be the fair odds for event $i$, expressed in decimal format. If the bet wins, the total return to the bettor is $S \cdot O_{fair,i}$. The net profit is $S \cdot O_{fair,i} - S$. \\ \\ The expected net profit for the bettor is: \\ $E[Profit] = (S \cdot O_{fair,i} - S) \cdot P_i + (-S) \cdot (1 - P_i)$ \\ \\ For the odds to be 'fair', the expected net profit must be zero: \\ $E[Profit] = 0$ \\ $(S \cdot O_{fair,i} - S) \cdot P_i - S \cdot (1 - P_i) = 0$ \\ Divide by $S$ (assuming $S > 0$): \\ $(O_{fair,i} - 1) \cdot P_i - (1 - P_i) = 0$ \\ $O_{fair,i} \cdot P_i - P_i - 1 + P_i = 0$ \\ $O_{fair,i} \cdot P_i - 1 = 0$ \\ $O_{fair,i} \cdot P_i = 1$ \\ $O_{fair,i} = \frac{1}{P_i}$ \\ \\ This derivation shows that fair odds are simply the reciprocal of the true probability of an event. This relationship ensures that if a bettor places a wager at these odds, their long-term expected return is zero, assuming their probability assessment $P_i$ is accurate.

## Variables

```json
[
  {
    "name": "$O_{fair,i}$",
    "meaning": "Fair odds for event $i$",
    "unit": "dimensionless (decimal odds)"
  },
  {
    "name": "$P_i$",
    "meaning": "True probability of event $i$ occurring",
    "unit": "dimensionless (probability, $0 \\le P_i \\le 1$)"
  }
]
```

## Theoretical algorithm

- 1. Identify the specific event $i$ for which fair odds are to be calculated.
- 2. Determine or estimate the true probability $P_i$ of event $i$ occurring. This step is crucial and often involves sophisticated statistical modeling, historical data analysis, or expert judgment.
- 3. Calculate the fair odds $O_{fair,i}$ by taking the reciprocal of the estimated probability: $O_{fair,i} = 1 / P_i$.

## Numeric examples

```json
[
  {
    "setup": "Consider a football match where a statistical model estimates the probability of a Home Win ($P_H$) as 0.45, a Draw ($P_D$) as 0.30, and an Away Win ($P_A$) as 0.25. (Note: $0.45 + 0.30 + 0.25 = 1.00$, ensuring collective exhaustiveness).",
    "steps": "1. For Home Win: $O_{fair,H} = 1 / P_H = 1 / 0.45$. \\\\ 2. For Draw: $O_{fair,D} = 1 / P_D = 1 / 0.30$. \\\\ 3. For Away Win: $O_{fair,A} = 1 / P_A = 1 / 0.25$.",
    "expected": "Home Win Fair Odds: $O_{fair,H} \\approx 2.222$ \\\\ Draw Fair Odds: $O_{fair,D} \\approx 3.333$ \\\\ Away Win Fair Odds: $O_{fair,A} = 4.000$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "On the estimation of true probabilities from betting odds", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Vannetelbosch, V., & Van Ooteghem, M.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.ejor.2004.06.038", "doi": "10.1016/j.ejor.2004.06.038", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The Mathematics of Betting", "doi": "", "status": "pending_verification"}
- {"title": "Jewell, W.S.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "The Mathematics of Gambling", "doi": "", "status": "pending_verification"}
- {"title": "Edward O. Thorp", "doi": "", "status": "pending_verification"}
- {"title": "https://www.ams.org/journals/notices/201009/rtx100901116p.pdf", "doi": "", "status": "pending_verification"}
- {"title": "Fixed-Odds Betting: The Mathematics of Sport", "doi": "", "status": "pending_verification"}
- {"title": "Joseph Buchdahl", "doi": "", "status": "pending_verification"}
- {"title": "https://www.amazon.com/Fixed-Odds-Betting-Mathematics-Sport-Joseph-Buchdahl/dp/190678300X", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "O_{fair,i} = \\frac{1}{P_i}",
    "formula_name": "Fair Odds Engine"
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
      "qwen/qwen3.7-flash": "$$\\hat{\\boldsymbol{\\pi}}=\\arg\\min_{\\boldsymbol{\\pi}}sum_{i=1}^{k}w_i(\\pi_i\\lnfrac{\\pi_i}{p_i^{\\text{imp}}}-\\pi_i+p_i^{\\text{imp}})\\quad\\text{s.t.}\\quadsum_{i=1}^{k}\\pi_i=1\\\\pi_i>0$$",
      "google/gemini-2.5-flash": "o_{fairi}=frac{1}{p_i}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\omega",
        "\\pi_i",
        "o_i",
        "p_i^{imp}",
        "w_i"
      ],
      "google/gemini-2.5-flash": [
        "$o_{fairi}$",
        "$p_i$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.ejor.2004.06.038",
        "authors",
        "doi",
        "https://doi.org/10.1016/j.ejor.2004.06.038",
        "jewellw.s.",
        "ontheestimationoftrueprobabilitiesfrombettingodds",
        "themathematicsofbetting",
        "title",
        "url",
        "vannetelboschv.&vanooteghemm.",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "authors",
        "doi",
        "edwardo.thorp",
        "fixed-oddsbetting:themathematicsofsport",
        "https://www.amazon.com/fixed-odds-betting-mathematics-sport-joseph-buchdahl/dp/190678300x",
        "https://www.ams.org/journals/notices/201009/rtx100901116p.pdf",
        "josephbuchdahl",
        "themathematicsofgambling",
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
      "qwen/qwen3.7-flash": "Fair probabilities [0.473, 0.281, 0.245] summing to 1.000",
      "google/gemini-2.5-flash": "Home Win Fair Odds: $O_{fair,H} \\approx 2.222$ \\\\ Draw Fair Odds: $O_{fair,D} \\approx 3.333$ \\\\ Away Win Fair Odds: $O_{fair,A} = 4.000$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 222 — Closing Line Model

- Family: `MATH_CALCULATION`
- Category: Analisi matematica delle quote
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P_{CL,i} &= \frac{1}{O_{CL,i}} \\ P'_{CL,i} &= \frac{P_{CL,i}}{\sum_{j=1}^N P_{CL,j}} \end{aligned}
$$

## Derivation

The 'Closing Line Model' refers to the concept that the odds offered by bookmakers just before an event begins (the 'closing line') are considered the most efficient and accurate reflection of the true underlying probabilities of the outcomes. This efficiency stems from the aggregation of information from all market participants (bettors, syndicates, other bookmakers) up to the last moment. The model itself isn't a complex mathematical formula for prediction, but rather a principle for evaluating the accuracy of earlier predictions or the value of earlier bets.

1.  **Information Aggregation:** As an event approaches, more information becomes available (team news, weather, injuries, public sentiment, betting patterns). Bookmakers continuously adjust their odds to reflect this new information and balance their books.

2.  **Market Efficiency Hypothesis:** The closing line is often considered the closest approximation to the 'true' probability distribution because it incorporates the maximum amount of available information and the collective wisdom of the market. This aligns with the Efficient Market Hypothesis from financial economics, adapted to betting markets.

3.  **Conversion to Implied Probabilities:** Similar to the Synthetic Odds Generator, the first step is to convert the closing decimal odds $O_{CL,i}$ for outcome $i$ into implied probabilities $P_{CL,i} = \frac{1}{O_{CL,i}}$.

4.  **Normalization (Optional but Recommended):** To obtain a 'fair' or 'true' probability estimate from the closing line, it is crucial to remove the bookmaker's margin (overround). This is done by normalizing the implied probabilities:
    $P'_{CL,i} = \frac{P_{CL,i}}{\sum_{j=1}^N P_{CL,j}}$.
    These normalized probabilities $P'_{CL,i}$ are then taken as the best available estimate of the true probabilities of the outcomes at the time the event starts.

**Application:** The primary use of the Closing Line Model is not to predict outcomes, but to evaluate the performance of a betting strategy or a predictive model. If a model consistently identifies value bets (bets where the model's predicted probability is higher than the implied probability of the closing line odds, after removing margin), it suggests the model has an edge over the market. Conversely, if a model's predictions are consistently worse than the closing line, it indicates a lack of predictive power.

## Variables

```json
[
  {
    "name": "$O_{CL,i}$",
    "meaning": "Decimal odds for outcome $i$ at the closing line (just before the event starts)",
    "unit": "dimensionless"
  },
  {
    "name": "$P_{CL,i}$",
    "meaning": "Implied probability for outcome $i$ derived from closing line odds",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$N$",
    "meaning": "Total number of possible outcomes in the event",
    "unit": "dimensionless"
  },
  {
    "name": "$P'_{CL,i}$",
    "meaning": "Normalized (fair) probability for outcome $i$ derived from closing line odds",
    "unit": "dimensionless (probability)"
  }
]
```

## Theoretical algorithm

- 1. Identify the official closing decimal odds $O_{CL,i}$ for all outcomes $i$ of an event from a reputable bookmaker or odds aggregator.
- 2. For each outcome $i$, convert the closing decimal odds $O_{CL,i}$ into an implied probability $P_{CL,i} = 1/O_{CL,i}$.
- 3. Calculate the sum of all implied probabilities: $\sum_{j=1}^N P_{CL,j}$. This sum represents the overround of the closing line.
- 4. For each outcome $i$, normalize its implied probability by dividing it by the sum of all implied probabilities: $P'_{CL,i} = P_{CL,i} / (\sum_{j=1}^N P_{CL,j})$. These $P'_{CL,i}$ are the 'true' probabilities according to the Closing Line Model.
- 5. (For evaluation) Compare these normalized closing probabilities $P'_{CL,i}$ with probabilities predicted by a specific model or the implied probabilities of odds taken at an earlier time. A model is considered to have found 'value' if its predicted probability for an outcome is greater than $P'_{CL,i}$ for that outcome.

## Numeric examples

```json
[
  {
    "setup": "Consider a tennis match between Player A and Player B. The closing decimal odds are: $O_{CL,A} = 1.80$ for Player A to win, and $O_{CL,B} = 2.10$ for Player B to win.",
    "steps": "1. Convert to implied probabilities:\n   $P_{CL,A} = 1/1.80 \\approx 0.5556$\n   $P_{CL,B} = 1/2.10 \\approx 0.4762$\n2. Calculate the sum of implied probabilities (overround):\n   $\\sum P_{CL,j} = 0.5556 + 0.4762 = 1.0318$\n3. Normalize probabilities:\n   $P'_{CL,A} = 0.5556 / 1.0318 \\approx 0.5385$\n   $P'_{CL,B} = 0.4762 / 1.0318 \\approx 0.4615$\n   (Check: $0.5385 + 0.4615 = 1.0000$)\n4. These normalized probabilities, $P'_{CL,A} \\approx 0.5385$ and $P'_{CL,B} \\approx 0.4615$, are considered the best estimate of the true probabilities of each player winning according to the Closing Line Model.",
    "expected": "Normalized Closing Probabilities: Player A Win $\\approx 0.5385$, Player B Win $\\approx 0.4615$. These sum to 1 and represent the market's best estimate of true probabilities."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Efficiency of Sports Betting Markets: A Survey", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Froot, K.A.", "doi": "", "status": "pending_verification"}
- {"title": "Derman, E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1257/jep.5.4.161", "doi": "10.1257/jep.5.4.161", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The Wisdom of Crowds: Why the Many Are Smarter Than the Few and How Collective Wisdom Shapes Business, Economies, Societies and Nations", "doi": "", "status": "pending_verification"}
- {"title": "Surowiecki, J.", "doi": "", "status": "pending_verification"}
- {"title": "N/A (popular science book, but foundational to market efficiency concepts)", "doi": "", "status": "pending_verification"}
- {"title": "https://www.goodreads.com/book/show/40789021-the-wisdom-of-crowds", "doi": "", "status": "pending_verification"}
- {"title": "An Empirical Analysis of Betting Market Efficiency in European Football", "doi": "", "status": "pending_verification"}
- {"title": "Forrest, D., Goddard, J., & Simmons, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10683-005-0980-0", "doi": "10.1007/s10683-005-0980-0", "status": "pending_verification"}
- {"title": "Sports Betting and the Efficient Market Hypothesis", "doi": "", "status": "pending_verification"}
- {"title": "Sauer, R. D.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00036849800000004", "doi": "10.1080/00036849800000004", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P_{CL,i} &= \\frac{1}{O_{CL,i}} \\\\ P'_{CL,i} &= \\frac{P_{CL,i}}{\\sum_{j=1}^N P_{CL,j}} \\end{aligned}",
    "formula_name": "Closing Line Model"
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
      "qwen/qwen3.7-flash": "\\text{clv}_i(t)=\\log(frac{o_{market}(t)}{o_{closing}})",
      "google/gemini-2.5-flash": "\\begin{aligned}p_{cli}&=frac{1}{o_{cli}}\\\\p'_{cli}&=frac{p_{cli}}{sum_{j=1}^np_{clj}}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\text{clv}_i(t)$",
        "$o_{closing}$",
        "$o_{market}(t)$"
      ],
      "google/gemini-2.5-flash": [
        "$n$",
        "$o_{cli}$",
        "$p'_{cli}$",
        "$p_{cli}$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1257/jep.5.4.161",
        "authors",
        "dermane.",
        "doi",
        "frootk.a.",
        "https://www.aeaweb.org/articles?id=10.1257/jep.5.4.161",
        "theefficiencyofsportsbettingmarkets:asurvey",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/s10683-005-0980-0",
        "10.1080/00036849800000004",
        "anempiricalanalysisofbettingmarketefficiencyineuropeanfootball",
        "authors",
        "doi",
        "forrestd.goddardj.&simmonsr.",
        "https://link.springer.com/article/10.1007/s10683-005-0980-0",
        "https://www.goodreads.com/book/show/40789021-the-wisdom-of-crowds",
        "https://www.tandfonline.com/doi/abs/10.1080/00036849800000004",
        "n/a(popularsciencebookbutfoundationaltomarketefficiencyconcepts)",
        "sauerr.d.",
        "sportsbettingandtheefficientmarkethypothesis",
        "surowieckij.",
        "thewisdomofcrowds:whythemanyaresmarterthanthefewandhowcollectivewisdomshapesbusinesseconomiessocietiesandnations",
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
      "qwen/qwen3.7-flash": "CLV = +0.0488 nats (Positive Value)",
      "google/gemini-2.5-flash": "Normalized Closing Probabilities: Player A Win $\\approx 0.5385$, Player B Win $\\approx 0.4615$. These sum to 1 and represent the market's best estimate of true probabilities."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


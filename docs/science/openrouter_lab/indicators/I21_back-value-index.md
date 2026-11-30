# I21 — Back Value Index

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
BVI = \frac{1}{N} \sum_{i=1}^{N} \left( \frac{O_{back,i} - O_{fair,i}}{O_{fair,i}} \right)
$$

## Derivation

The Back Value Index (BVI) is designed to quantify the average relative deviation of observed 'back' odds from their estimated 'fair' odds across a set of $N$ events or selections. The core idea is to measure the 'value' offered by a back bet. A positive value indicates that the observed odds are higher than the fair odds, suggesting a potential edge for the bettor. Conversely, a negative value indicates the observed odds are lower than fair odds, implying a disadvantage.

For a single selection $i$, the relative deviation of the observed back odds $O_{back,i}$ from the fair odds $O_{fair,i}$ is given by:
$$ \text{Relative Deviation}_i = \frac{O_{back,i} - O_{fair,i}}{O_{fair,i}} $$
This term represents the percentage difference between the offered odds and the true probability-implied odds. If $O_{back,i} > O_{fair,i}$, the deviation is positive, indicating value. If $O_{back,i} < O_{fair,i}$, the deviation is negative, indicating no value or negative value.

The BVI then aggregates these individual relative deviations by taking their arithmetic mean over $N$ selections or events. This provides an overall average measure of the value present in the observed back odds relative to the fair odds across the considered set:
$$ BVI = \frac{1}{N} \sum_{i=1}^{N} \left( \frac{O_{back,i} - O_{fair,i}}{O_{fair,i}} \right) $$
This aggregation assumes that each selection contributes equally to the overall 'value' assessment. The index can be applied to a single market (e.g., all outcomes in a football match) or across multiple markets/matches.

## Variables

```json
[
  {
    "name": "$BVI$",
    "meaning": "Back Value Index",
    "unit": "dimensionless"
  },
  {
    "name": "$N$",
    "meaning": "Total number of selections or events being considered",
    "unit": "dimensionless"
  },
  {
    "name": "$O_{back,i}$",
    "meaning": "Observed back odds for selection $i$",
    "unit": "dimensionless"
  },
  {
    "name": "$O_{fair,i}$",
    "meaning": "Estimated fair odds for selection $i$",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. For each selection $i$ (from $1$ to $N$) in the set of interest, obtain the observed back odds, $O_{back,i}$.
- 2. For each selection $i$, estimate the fair odds, $O_{fair,i}$. This typically involves estimating the true probability $P_{true,i}$ of the outcome and calculating $O_{fair,i} = 1/P_{true,i}$. Methods for estimating $P_{true,i}$ can range from statistical models (e.g., Poisson regression for goals, Elo ratings for team strength) to market-implied probabilities adjusted for overround.
- 3. For each selection $i$, calculate the relative deviation: $D_i = \frac{O_{back,i} - O_{fair,i}}{O_{fair,i}}$.
- 4. Sum all the individual relative deviations: $\sum_{i=1}^{N} D_i$.
- 5. Divide the sum by the total number of selections $N$ to obtain the Back Value Index: $BVI = \frac{1}{N} \sum_{i=1}^{N} D_i$.

## Numeric examples

```json
[
  {
    "setup": "Consider a football match with three outcomes: Home Win, Draw, Away Win. We have observed back odds and estimated fair odds for each outcome.",
    "steps": "1. **Home Win:** $O_{back,1} = 2.50$, $O_{fair,1} = 2.20$. Relative Deviation = $(2.50 - 2.20) / 2.20 = 0.30 / 2.20 \\approx 0.1364$.\n2. **Draw:** $O_{back,2} = 3.40$, $O_{fair,2} = 3.60$. Relative Deviation = $(3.40 - 3.60) / 3.60 = -0.20 / 3.60 \\approx -0.0556$.\n3. **Away Win:** $O_{back,3} = 3.00$, $O_{fair,3} = 3.10$. Relative Deviation = $(3.00 - 3.10) / 3.10 = -0.10 / 3.10 \\approx -0.0323$.\n4. **Sum of Deviations:** $0.1364 - 0.0556 - 0.0323 = 0.0485$.\n5. **Calculate BVI:** $BVI = 0.0485 / 3 \\approx 0.0162$.",
    "expected": "The Back Value Index is approximately $0.0162$. This positive value suggests, on average, a slight positive value in the observed back odds compared to the fair odds for this market."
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
- {"title": "10.1002/j.1538-7305.1956.tb01719.x", "doi": "10.1002/j.1538-7305.1956.tb01719.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Elements of Information Theory", "doi": "", "status": "pending_verification"}
- {"title": "T. M. Cover, J. A. Thomas", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/047174882X", "doi": "10.1002/047174882X", "status": "pending_verification"}
- {"title": "Sports Betting: A Data Science Approach", "doi": "", "status": "pending_verification"}
- {"title": "Constantinou, Anthony C., Fenton, Norman E., M. Neil, Martin", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-92591-1", "doi": "10.1007/978-3-319-92591-1", "status": "pending_verification"}
- {"title": "The Kelly Criterion: A Guide for Sports Bettors", "doi": "", "status": "pending_verification"}
- {"title": "Buchanan, Mark", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sbrforum.com/betting-articles/kelly-criterion-guide-sports-bettors/", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "BVI = \\frac{1}{N} \\sum_{i=1}^{N} \\left( \\frac{O_{back,i} - O_{fair,i}}{O_{fair,i}} \\right)",
    "formula_name": "Back Value Index"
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
      "qwen/qwen3.7-flash": "$\\text{bvi}=frac{p_{\\text{est}}}{p_{\\text{mkt}}}-1$",
      "google/gemini-2.5-flash": "bvi=frac{1}{n}sum_{i=1}^{n}(frac{o_{backi}-o_{fairi}}{o_{fairi}})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "o",
        "p_est",
        "p_mkt"
      ],
      "google/gemini-2.5-flash": [
        "$bvi$",
        "$n$",
        "$o_{backi}$",
        "$o_{fairi}$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/047174882x",
        "10.1002/j.1538-7305.1956.tb01719.x",
        "anewinterpretationofinformationrate",
        "authors",
        "doi",
        "elementsofinformationtheory",
        "https://doi.org/10.1002/047174882x",
        "https://doi.org/10.1002/j.1538-7305.1956.tb01719.x",
        "j.l.kellyjr.",
        "t.m.coverj.a.thomas",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-3-319-92591-1",
        "authors",
        "buchananmark",
        "constantinouanthonyc.fentonnormane.m.neilmartin",
        "doi",
        "https://doi.org/10.1007/978-3-319-92591-1",
        "https://www.sbrforum.com/betting-articles/kelly-criterion-guide-sports-bettors/",
        "sportsbetting:adatascienceapproach",
        "thekellycriterion:aguideforsportsbettors",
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
      "qwen/qwen3.7-flash": "BVI = 0.248 (indicating 24.8% positive edge)",
      "google/gemini-2.5-flash": "The Back Value Index is approximately $0.0162$. This positive value suggests, on average, a slight positive value in the observed back odds compared to the fair odds for this market."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


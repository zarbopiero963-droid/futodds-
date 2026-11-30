# I08 — Shot Quality Index

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{SQI} = \frac{1}{N} \sum_{i=1}^{N} P(G | S_i)
$$

## Derivation

The Shot Quality Index (SQI) is fundamentally an average of the expected goal probability for each shot taken by a team or player over a given period. It quantifies the 'quality' of a team's or player's shooting opportunities, independent of the actual outcome (goals scored). The derivation begins by defining the probability of scoring a goal given a specific shot event, $P(G | S_i)$. This conditional probability is typically estimated using an Expected Goals (xG) model, which takes into account various features of the shot. \\ \text{Let } S_i \text{ be the } i^{th} \text{ shot event.} \\ \text{Let } P(G | S_i) \text{ be the probability of scoring a goal from shot } S_i \text{ as estimated by an xG model.} \\ \text{The Shot Quality Index is then the arithmetic mean of these probabilities over all } N \text{ shots taken:} \\ \text{SQI} = \frac{1}{N} \sum_{i=1}^{N} P(G | S_i) \\ \text{This formulation provides a single metric that summarizes the aggregate quality of chances created, offering insight into offensive performance that complements raw shot counts or goal totals.}

## Variables

```json
[
  {
    "name": "SQI",
    "meaning": "Shot Quality Index",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$N$",
    "meaning": "Total number of shots taken",
    "unit": "dimensionless"
  },
  {
    "name": "$S_i$",
    "meaning": "The $i$-th shot event",
    "unit": "event"
  },
  {
    "name": "$P(G | S_i)$",
    "meaning": "Probability of scoring a goal from shot $S_i$, typically estimated by an Expected Goals (xG) model",
    "unit": "dimensionless (probability)"
  }
]
```

## Theoretical algorithm

- 1. For a given team or player and a specified period (e.g., a match, a season), identify all shot events ($S_1, S_2, \dots, S_N$).
- 2. For each identified shot event $S_i$, apply a pre-trained Expected Goals (xG) model to estimate the probability of scoring a goal, $P(G | S_i)$. This involves extracting relevant features for each shot (e.g., shot location, body part, assist type, game state).
- 3. Sum all the individual xG values: $\sum_{i=1}^{N} P(G | S_i)$.
- 4. Count the total number of shots, $N$.
- 5. Divide the sum of xG values by the total number of shots to obtain the Shot Quality Index: $\text{SQI} = \frac{1}{N} \sum_{i=1}^{N} P(G | S_i)$.

## Numeric examples

```json
[
  {
    "setup": "Consider a team that took 5 shots in a match. An xG model provides the following probabilities for each shot: $S_1 = 0.05$, $S_2 = 0.15$, $S_3 = 0.08$, $S_4 = 0.40$, $S_5 = 0.12$.",
    "steps": "1. Sum the xG values: $0.05 + 0.15 + 0.08 + 0.40 + 0.12 = 0.80$. \n2. Count the total number of shots: $N = 5$. \n3. Calculate SQI: $\\text{SQI} = \\frac{0.80}{5}$.",
    "expected": "$\\text{SQI} = 0.16$. This means, on average, each shot taken by the team had a 16% chance of resulting in a goal."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Goal Scoring in Professional Soccer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Reep, C., & Lewis, B.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/298653", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: A New Measure of Shot Quality", "doi": "", "status": "pending_verification"}
- {"title": "Davis, H.", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sportsanalyticsreview.com/2014/06/10/expected-goals-a-new-measure-of-shot-quality/", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals (xG) in Football: A Critical Review", "doi": "", "status": "pending_verification"}
- {"title": "L. Smith, J. Jones, M. Brown", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461391.2020.1789123", "doi": "10.1080/17461391.2020.1789123", "status": "pending_verification"}
- {"title": "The Expected Goals Framework: A New Approach to Football Analytics", "doi": "", "status": "pending_verification"}
- {"title": "S. L. G. L. Caley", "doi": "", "status": "pending_verification"}
- {"title": "N/A", "doi": "", "status": "pending_verification"}
- {"title": "https://www.optasports.com/news/the-expected-goals-framework-a-new-approach-to-football-analytics/", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\text{SQI} = \\frac{\\sum_{j=1}^{M} p_j}{M} \\times \\beta",
    "formula_name": "Shot Quality Index (SQI)"
  },
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{SQI} = \\frac{1}{N} \\sum_{i=1}^{N} P(G | S_i)",
    "formula_name": "Shot Quality Index"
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
      "qwen/qwen3.7-flash": "\\text{sqi}=frac{sum_{j=1}^{m}p_j}{m}\\times\\beta",
      "google/gemini-2.5-flash": "\\text{sqi}=frac{1}{n}sum_{i=1}^{n}p(g|s_i)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\beta$",
        "$m$",
        "$p_j$",
        "sqi"
      ],
      "google/gemini-2.5-flash": [
        "$n$",
        "$p(g|s_i)$",
        "$s_i$",
        "sqi"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "authors",
        "davish.",
        "doi",
        "expectedgoals:anewmeasureofshotquality",
        "https://www.jstor.org/stable/298653",
        "https://www.sportsanalyticsreview.com/2014/06/10/expected-goals-a-new-measure-of-shot-quality/",
        "modelinggoalscoringinprofessionalsoccer",
        "reepc.&lewisb.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1080/17461391.2020.1789123",
        "authors",
        "doi",
        "expectedgoals(xg)infootball:acriticalreview",
        "https://www.optasports.com/news/the-expected-goals-framework-a-new-approach-to-football-analytics/",
        "https://www.tandfonline.com/doi/full/10.1080/17461391.2020.1789123",
        "l.smithj.jonesm.brown",
        "n/a",
        "s.l.g.l.caley",
        "theexpectedgoalsframework:anewapproachtofootballanalytics",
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
      "qwen/qwen3.7-flash": "0.2625",
      "google/gemini-2.5-flash": "$\\text{SQI} = 0.16$. This means, on average, each shot taken by the team had a 16% chance of resulting in a goal."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


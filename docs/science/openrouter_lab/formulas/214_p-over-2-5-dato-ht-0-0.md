# 214 — P(Over 2.5 dato HT 0-0)

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
P(O2.5 | HT_{0-0}) = \frac{P(O2.5 \cap HT_{0-0})}{P(HT_{0-0})}
$$

## Derivation

The probability of an event A occurring given that event B has occurred is defined by the conditional probability formula: $P(A|B) = \frac{P(A \cap B)}{P(B)}$. In this context, event A is 'Over 2.5 goals' (O2.5) and event B is 'Half-Time score is 0-0' (HT_{0-0}). Therefore, the probability of Over 2.5 goals given a Half-Time score of 0-0 is $P(O2.5 | HT_{0-0}) = \frac{P(O2.5 \cap HT_{0-0})}{P(HT_{0-0})}$.\n\nTo compute $P(O2.5 \cap HT_{0-0})$, we need to consider the joint probability of both events occurring. This means that the match must end with more than 2.5 goals (i.e., 3 or more goals) AND the score at half-time must have been 0-0. This joint probability can be estimated from historical data by counting the number of matches that satisfy both conditions and dividing by the total number of matches.\n\nAlternatively, one can model the goal-scoring process. If we assume goals are scored independently in each half, or follow a Poisson process, we can derive these probabilities. For instance, if $X_1$ is the number of goals in the first half and $X_2$ is the number of goals in the second half, then $P(HT_{0-0}) = P(X_1 = 0)$. The event $O2.5$ means $X_1 + X_2 \ge 3$. The joint event $O2.5 \cap HT_{0-0}$ means $X_1 = 0$ AND $X_1 + X_2 \ge 3$, which simplifies to $X_1 = 0$ AND $X_2 \ge 3$. If we assume independence between halves, then $P(O2.5 \cap HT_{0-0}) = P(X_1=0) \times P(X_2 \ge 3)$.\n\nHowever, goal scoring in the second half is not entirely independent of the first half's score, especially a 0-0 scoreline, which might indicate cautious play or strong defenses. A more robust approach involves direct empirical estimation from a large dataset of past matches or using a more sophisticated statistical model that accounts for dependencies.

## Variables

```json
[
  {
    "name": "$P(O2.5 | HT_{0-0})$",
    "meaning": "Probability of more than 2.5 goals in the match given that the half-time score was 0-0.",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(O2.5 \\cap HT_{0-0})$",
    "meaning": "Joint probability of more than 2.5 goals in the match AND the half-time score being 0-0.",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(HT_{0-0})$",
    "meaning": "Probability of the half-time score being 0-0.",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$X_1$",
    "meaning": "Number of goals scored in the first half of a match.",
    "unit": "goals"
  },
  {
    "name": "$X_2$",
    "meaning": "Number of goals scored in the second half of a match.",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. Collect a comprehensive dataset of past football matches, including half-time scores and full-time scores.
- 2. Identify all matches where the half-time score was 0-0. Count these matches to determine the total number of occurrences of $HT_{0-0}$. Let this be $N_{HT_{0-0}}$.
- 3. From the subset of matches identified in step 2 (where $HT_{0-0}$ occurred), identify how many of these matches ended with a total of 3 or more goals (i.e., Over 2.5 goals). Count these matches to determine the number of occurrences of $O2.5 \cap HT_{0-0}$. Let this be $N_{O2.5 \cap HT_{0-0}}$.
- 4. Calculate the empirical conditional probability: $P(O2.5 | HT_{0-0}) = \frac{N_{O2.5 \cap HT_{0-0}}}{N_{HT_{0-0}}}$.
- 5. (Optional, for model-based approach): If using a generative model, estimate parameters (e.g., Poisson rates for goals in each half) from the historical data. Then, calculate $P(X_1=0)$ and $P(X_2 \ge 3)$ and combine them, potentially adjusting for dependencies.

## Numeric examples

```json
[
  {
    "setup": "Consider a dataset of 10,000 past football matches. We want to calculate $P(O2.5 | HT_{0-0})$.",
    "steps": "1. We find that 1,500 matches had a half-time score of 0-0 ($N_{HT_{0-0}} = 1500$).\\n2. Out of these 1,500 matches, 300 matches ended with 3 or more goals ($N_{O2.5 \\cap HT_{0-0}} = 300$).",
    "expected": "The conditional probability is $P(O2.5 | HT_{0-0}) = \\frac{300}{1500} = 0.20$. This means there is a 20% chance of Over 2.5 goals given a 0-0 half-time score."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling draw probability in match results", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664769723094", "doi": "10.1080/02664769723094", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347356", "doi": "10.2307/2347356", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2347356", "doi": "", "status": "pending_verification"}
- {"title": "Predicting football results using a bivariate Poisson model", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "P(O2.5 | HT_{0-0}) = \\frac{P(O2.5 \\cap HT_{0-0})}{P(HT_{0-0})}",
    "formula_name": "P(Over 2.5 dato HT 0-0)"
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
      "qwen/qwen3.7-flash": "p(n_{2h}\\geq3\\mids_{ht}=(00))=1-sum_{k=0}^{2}frac{lambda_{2h|0-0}^ke^{-lambda_{2h|0-0}}}{k!}",
      "google/gemini-2.5-flash": "p(o2.5|ht_{0-0})=frac{p(o2.5\\capht_{0-0})}{p(ht_{0-0})}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda_{2h|0-0}",
        "mu",
        "n_{2h}",
        "s_{ht}"
      ],
      "google/gemini-2.5-flash": [
        "$p(ht_{0-0})$",
        "$p(o2.5\\capht_{0-0})$",
        "$p(o2.5|ht_{0-0})$",
        "$x_1$",
        "$x_2$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/02664769723094",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1080/02664769723094",
        "modellingdrawprobabilityinmatchresults",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1111/1467-9876.00065",
        "10.2307/2347356",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://onlinelibrary.wiley.com/doi/abs/10.1111/1467-9876.00065",
        "https://www.jstor.org/stable/2347356",
        "maherm.j.",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "predictingfootballresultsusingabivariatepoissonmodel",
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
      "qwen/qwen3.7-flash": "0.429",
      "google/gemini-2.5-flash": "The conditional probability is $P(O2.5 | HT_{0-0}) = \\frac{300}{1500} = 0.20$. This means there is a 20% chance of Over 2.5 goals given a 0-0 half-time score."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


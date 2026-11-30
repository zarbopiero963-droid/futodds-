# I90 — Goal Chain Probability

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P(\text{Goal Chain}) &= P(\text{Goal}_1 \cap \text{Goal}_2 \cap \dots \cap \text{Goal}_k) \\ &= P(\text{Goal}_1) \cdot P(\text{Goal}_2 | \text{Goal}_1) \cdot P(\text{Goal}_3 | \text{Goal}_1 \cap \text{Goal}_2) \cdot \dots \cdot P(\text{Goal}_k | \text{Goal}_1 \cap \dots \cap \text{Goal}_{k-1}) \end{aligned}
$$

## Derivation

The probability of a sequence of events (a 'chain') occurring is given by the chain rule of probability. For a sequence of $k$ events, $A_1, A_2, \dots, A_k$, the joint probability of all events occurring is:
$$ P(A_1 \cap A_2 \cap \dots \cap A_k) = P(A_1) \cdot P(A_2 | A_1) \cdot P(A_3 | A_1 \cap A_2) \cdot \dots \cdot P(A_k | A_1 \cap \dots \cap A_{k-1}) $$
In the context of a 'Goal Chain', each $A_i$ represents the event of a goal being scored. The specific interpretation of 'Goal Chain' can vary, but typically it refers to a rapid succession of goals by the same team, or by opposing teams within a short timeframe, or a sequence of goals leading to a specific scoreline. The conditional probabilities $P(\text{Goal}_i | \text{previous goals})$ are crucial and reflect the dynamic nature of a football match. For instance, scoring one goal might increase or decrease the probability of scoring another shortly after, depending on team morale, tactical changes, and opponent reactions. If the goals are assumed to be independent (a strong and often unrealistic assumption in football), the formula simplifies to $P(\text{Goal}_1) \cdot P(\text{Goal}_2) \cdot \dots \cdot P(\text{Goal}_k)$. However, in live football, events are highly dependent.

## Variables

```json
[
  {
    "name": "$P(\\text{Goal Chain})$",
    "meaning": "The probability of a specific sequence of $k$ goals occurring.",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(\\text{Goal}_i)$",
    "meaning": "The marginal probability of the $i$-th goal in the sequence occurring.",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(\\text{Goal}_i | \\text{Goal}_1 \\cap \\dots \\cap \\text{Goal}_{i-1})$",
    "meaning": "The conditional probability of the $i$-th goal occurring, given that the previous $i-1$ goals in the sequence have already occurred.",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$k$",
    "meaning": "The number of goals in the specific 'chain' being considered.",
    "unit": "dimensionless (count)"
  }
]
```

## Theoretical algorithm

- 1. Define the specific 'Goal Chain' event: Specify the number of goals ($k$), the teams involved (e.g., Team A scores 2 goals, then Team B scores 1), and the maximum time window ($\Delta t$) within which these goals must occur to constitute a chain.
- 2. Estimate the initial probability of the first goal ($P(\text{Goal}_1)$): This can be derived from pre-match probabilities, live xG models, and current match state (e.g., possession, shots on target).
- 3. For each subsequent goal $i$ in the chain (from $i=2$ to $k$):
-    a. Update the match state: Account for the previous $i-1$ goals having occurred, including changes in score, time elapsed, and potential momentum shifts.
-    b. Estimate the conditional probability $P(\text{Goal}_i | \text{Goal}_1 \cap \dots \cap \text{Goal}_{i-1})$: This estimation should incorporate the updated match state, the time elapsed since the previous goal, and any momentum factors. For example, a Poisson rate might be adjusted: $\lambda' = \lambda \cdot \alpha$, where $\alpha$ is a momentum factor.
-    c. The probability of a goal occurring within the remaining time of the window $\Delta t$ after the previous goal can be calculated using a survival function or exponential distribution if a Poisson process is assumed: $P(\text{Goal within } \Delta t') = 1 - e^{-\lambda' \Delta t'}$.
- 4. Multiply all probabilities: $P(\text{Goal Chain}) = P(\text{Goal}_1) \cdot P(\text{Goal}_2 | \text{Goal}_1) \cdot \dots \cdot P(\text{Goal}_k | \text{Goal}_1 \cap \dots \cap \text{Goal}_{k-1})$.
- 5. Consider the order of goals: If the order of goals within the chain is not specified (e.g., 'Team A scores two goals within 5 minutes'), then sum the probabilities of all possible ordered sequences that satisfy the condition.

## Numeric examples

```json
[
  {
    "setup": "Consider a 'Goal Chain' defined as Team A scoring two goals within a 5-minute window. Current match state: 0-0 in the 30th minute. Team A's average goal rate is $\\lambda_A = 1.5$ goals/90 min. Assume a positive momentum factor $\\alpha = 1.2$ for Team A after scoring.",
    "steps": "1. Convert goal rate to per minute: $\\lambda_A = 1.5 / 90 = 0.0167$ goals/min.\n2. Probability of Team A scoring the first goal ($P(\\text{Goal}_1)$) within the next 5 minutes, assuming a Poisson process: $P(\\text{Goal}_1 \\text{ in } 5 \\text{ min}) = 1 - e^{-\\lambda_A \\cdot 5} = 1 - e^{-0.0167 \\cdot 5} = 1 - e^{-0.0835} \\approx 0.0801$.\n3. After Team A scores the first goal, its rate is adjusted by the momentum factor: $\\lambda_A' = \\lambda_A \\cdot \\alpha = 0.0167 \\cdot 1.2 = 0.02004$ goals/min.\n4. Assume the second goal must occur within the remaining time of the 5-minute window. If the first goal occurred at $t_1$, and the window ends at $t_1 + 5$, the average remaining time for the second goal is $5/2 = 2.5$ minutes (assuming uniform distribution of first goal within the window for simplicity, or more accurately, integrating over possible $t_1$). Let's use a simplified average remaining time of 2.5 minutes for the conditional probability.\n5. Probability of Team A scoring the second goal ($P(\\text{Goal}_2 | \\text{Goal}_1)$) within 2.5 minutes: $P(\\text{Goal}_2 \\text{ in } 2.5 \\text{ min} | \\text{Goal}_1) = 1 - e^{-\\lambda_A' \\cdot 2.5} = 1 - e^{-0.02004 \\cdot 2.5} = 1 - e^{-0.0501} \\approx 0.0489$.\n6. Total Goal Chain Probability: $P(\\text{Goal Chain}) = P(\\text{Goal}_1) \\cdot P(\\text{Goal}_2 | \\text{Goal}_1) = 0.0801 \\cdot 0.0489 \\approx 0.00391$.",
    "expected": "The probability of Team A scoring two goals within a 5-minute window, given the assumptions, is approximately 0.391%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football matches using random-walks", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard R", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.spl.2007.10.032", "doi": "10.1016/j.spl.2007.10.032", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A bivariate Poisson regression model for predicting football results", "doi": "", "status": "pending_verification"}
- {"title": "Carling C, Williams M", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02640410500195660", "doi": "10.1080/02640410500195660", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and In-Play Betting", "authors": "Rue, H., Salvesen, Ø.", "year": 2000, "doi": "10.1111/1467-9876.00196", "url": "https://doi.org/10.1111/1467-9876.00196", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling football matches using a time-varying Poisson process", "authors": "Maher, M. J.", "year": 1982, "doi": "10.2307/2347356", "url": "https://doi.org/10.2307/2347356", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Expected Goals (xG): A New Way of Assessing Shooting Opportunities in Football", "authors": "R. L. Spearman", "year": 2018, "doi": "10.1080/24733938.2018.1446792", "url": "https://doi.org/10.1080/24733938.2018.1446792", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P(\\text{Goal Chain}) &= P(\\text{Goal}_1 \\cap \\text{Goal}_2 \\cap \\dots \\cap \\text{Goal}_k) \\\\ &= P(\\text{Goal}_1) \\cdot P(\\text{Goal}_2 | \\text{Goal}_1) \\cdot P(\\text{Goal}_3 | \\text{Goal}_1 \\cap \\text{Goal}_2) \\cdot \\dots \\cdot P(\\text{Goal}_k | \\text{Goal}_1 \\cap \\dots \\cap \\text{Goal}_{k-1}) \\end{aligned}",
    "formula_name": "Goal Chain Probability"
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
      "qwen/qwen3.7-flash": "\\mathcal{p}_{\\text{chain}}(t)=int_{0}^{t}lambda(\\tau)\\exp(-int_{0}^{\\tau}lambda(s)ds)d\\tau",
      "google/gemini-2.5-flash": "\\begin{aligned}p(\\text{goalchain})&=p(\\text{goal}_1\\cap\\text{goal}_2\\cap\\dots\\cap\\text{goal}_k)\\\\&=p(\\text{goal}_1)\\cdotp(\\text{goal}_2|\\text{goal}_1)\\cdotp(\\text{goal}_3|\\text{goal}_1\\cap\\text{goal}_2)\\cdot\\dots\\cdotp(\\text{goal}_k|\\text{goal}_1\\cap\\dots\\cap\\text{goal}_{k-1})\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathcal{p}_{\\text{chain}}(t)$",
        "$\\tau$",
        "$lambda(t)$",
        "$s$"
      ],
      "google/gemini-2.5-flash": [
        "$k$",
        "$p(\\text{goalchain})$",
        "$p(\\text{goal}_i)$",
        "$p(\\text{goal}_i|\\text{goal}_1\\cap\\dots\\cap\\text{goal}_{i-1})$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.spl.2007.10.032",
        "10.1080/02640410500195660",
        "abivariatepoissonregressionmodelforpredictingfootballresults",
        "authors",
        "carlingcwilliamsm",
        "doi",
        "https://doi.org/10.1016/j.spl.2007.10.032",
        "https://doi.org/10.1080/02640410500195660",
        "modellingassociationfootballmatchesusingrandom-walks",
        "pollardr",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1080/24733938.2018.1446792",
        "10.1111/1467-9876.00196",
        "10.2307/2347356"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Probability of a goal in the next 5 minutes is approximately 17.7%.",
      "google/gemini-2.5-flash": "The probability of Team A scoring two goals within a 5-minute window, given the assumptions, is approximately 0.391%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


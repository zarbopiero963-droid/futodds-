# 217 — P(Next Goal Home dato stato corrente)

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\( P(G_H | S, t) = \frac{\lambda_H(S, t)}{\lambda_H(S, t) + \lambda_A(S, t) + \lambda_D(S, t)} \)
$$

## Derivation

This formula addresses the probability that the next goal scored in a football match will be by the Home team, given the current state of the match. The 'current state' typically includes the current score \( S \) and the time elapsed \( t \). This is often modeled using a continuous-time Markov chain or, more commonly, by assuming goal-scoring events follow independent Poisson processes with intensities that can vary over time and score.

Let \( N_H(t) \) and \( N_A(t) \) be the number of goals scored by the Home and Away teams, respectively, up to time \( t \). We are interested in the event \( G_H \), which is that the next goal is scored by the Home team. This can be framed as a competition between goal-scoring processes.

Assume that goal-scoring events for the Home team follow a Poisson process with intensity \( \lambda_H(S, t) \) and for the Away team with intensity \( \lambda_A(S, t) \). Additionally, there might be a 'draw' intensity \( \lambda_D(S, t) \) if we consider other events, but for 'next goal' this typically simplifies to just Home and Away goals.

If we consider the time until the next goal for the Home team, \( T_H \), and for the Away team, \( T_A \), these are exponentially distributed with rates \( \lambda_H(S, t) \) and \( \lambda_A(S, t) \) respectively. The probability that the next event is a Home goal is the probability that \( T_H < T_A \).

For two independent exponential random variables \( T_1 \sim Exp(\lambda_1) \) and \( T_2 \sim Exp(\lambda_2) \), the probability that \( T_1 < T_2 \) is given by \( \frac{\lambda_1}{\lambda_1 + \lambda_2} \).

Extending this to three competing events (Home goal, Away goal, and potentially 'no more goals' or other events, though for 'next goal' it's usually just Home/Away), if we have rates \( \lambda_H \), \( \lambda_A \), and \( \lambda_D \) (where \( \lambda_D \) could represent the rate of the match ending without another goal, or other non-goal events), the probability that the next event is a Home goal is:

\( P(G_H | S, t) = \frac{\lambda_H(S, t)}{\lambda_H(S, t) + \lambda_A(S, t) + \lambda_D(S, t)} \)

In many practical applications, especially for 'next goal' markets, \( \lambda_D(S, t) \) is implicitly zero or absorbed into the rates if the question is strictly about *who* scores the *next* goal, assuming a goal will be scored. However, if the question is about the probability of the Home team scoring *any* goal next *before the match ends*, then \( \lambda_D(S, t) \) could represent the rate of the match ending. For the specific phrasing 'P(Next Goal Home dato stato corrente)', it implies a goal *will* be scored, and we want to know by whom. In this case, \( \lambda_D(S, t) \) would typically be omitted, simplifying to:

\( P(G_H | S, t) = \frac{\lambda_H(S, t)}{\lambda_H(S, t) + \lambda_A(S, t)} \)

However, the more general form with \( \lambda_D(S, t) \) is useful if \( \lambda_D \) represents the rate of *any other significant event* that would reset the 'next goal' consideration, or if it's a proxy for the match ending without further goals. For simplicity and common interpretation in betting markets, we often assume \( \lambda_D(S, t) \) is zero for the 'next goal scorer' market, focusing solely on the competition between the two teams' scoring rates.

## Variables

```json
[
  {
    "name": "\\( P(G_H | S, t) \\)",
    "meaning": "Probability that the next goal is scored by the Home team, given the current score \\( S \\) and time \\( t \\)",
    "unit": "dimensionless"
  },
  {
    "name": "\\( \\lambda_H(S, t) \\)",
    "meaning": "Instantaneous goal-scoring rate (intensity) for the Home team, dependent on current score \\( S \\) and time \\( t \\)",
    "unit": "goals/minute"
  },
  {
    "name": "\\( \\lambda_A(S, t) \\)",
    "meaning": "Instantaneous goal-scoring rate (intensity) for the Away team, dependent on current score \\( S \\) and time \\( t \\)",
    "unit": "goals/minute"
  },
  {
    "name": "\\( \\lambda_D(S, t) \\)",
    "meaning": "Instantaneous rate of other significant events (e.g., match ending without further goals, or other non-goal events that reset the 'next goal' consideration), dependent on current score \\( S \\) and time \\( t \\)",
    "unit": "events/minute"
  },
  {
    "name": "\\( S \\)",
    "meaning": "Current scoreline (e.g., Home goals - Away goals)",
    "unit": "dimensionless"
  },
  {
    "name": "\\( t \\)",
    "meaning": "Time elapsed in the match",
    "unit": "minutes"
  }
]
```

## Theoretical algorithm

- 1. **Define the functional forms for goal-scoring rates:** Choose appropriate functions for \( \lambda_H(S, t) \) and \( \lambda_A(S, t) \). These functions should capture dependencies on the current score (e.g., a team losing might attack more, increasing their \( \lambda \) and potentially the opponent's counter-attack \( \lambda \)) and time (e.g., rates might increase towards the end of halves). Common approaches include:
    *   Simple constants (less realistic for live betting).
    *   Piecewise constant functions over time intervals.
    *   Functions of score difference and remaining time (e.g., \( \lambda_H(S, t) = f(score_{diff}, T_{match} - t) \)).
    *   More complex models using machine learning to predict rates.
- 2. **Estimate parameters for rate functions:** Use a large dataset of historical football matches. For each match, record goal times, final scores, and pre-match team strengths. Employ statistical methods (e.g., maximum likelihood estimation, Bayesian inference) to fit the parameters of the chosen \( \lambda \) functions.
- 3. **At a given live match state (current score \( S \), current time \( t \)):** Calculate the instantaneous goal-scoring rates for the Home team, \( \lambda_H(S, t) \), and the Away team, \( \lambda_A(S, t) \), using the estimated rate functions.
- 4. **Calculate the probability:** Apply the formula \( P(G_H | S, t) = \frac{\lambda_H(S, t)}{\lambda_H(S, t) + \lambda_A(S, t)} \) (assuming \( \lambda_D \) is zero for 'next goal' market). If \( \lambda_D \) is non-zero (e.g., representing the match ending without further goals), include it in the denominator.

## Numeric examples

```json
[
  {
    "setup": "Consider a match at \\( t = 75 \\) minutes with the score \\( S = \\text{Home 1 - Away 1} \\). Assume our estimated rate functions, based on historical data and team strengths, yield the following instantaneous goal-scoring rates:\n\\( \\lambda_H(S, t) = 0.04 \\) goals/minute (Home team's rate)\n\\( \\lambda_A(S, t) = 0.03 \\) goals/minute (Away team's rate)\n(For simplicity, we assume \\( \\lambda_D \\) is 0, meaning we are only considering who scores the next goal if one is scored.)",
    "steps": "1. Identify the current goal-scoring rates for Home and Away teams: \\( \\lambda_H = 0.04 \\) and \\( \\lambda_A = 0.03 \\).\n2. Apply the formula for the probability of the next goal being Home:\n   \\( P(G_H | S, t) = \\frac{\\lambda_H}{\\lambda_H + \\lambda_A} \\)\n   \\( P(G_H | S, t) = \\frac{0.04}{0.04 + 0.03} \\)\n   \\( P(G_H | S, t) = \\frac{0.04}{0.07} \\)",
    "expected": "\\( P(G_H | S, t) \\approx 0.5714 \\) (or 57.14%). This means the Home team is slightly more likely to score the next goal given the current state."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11222-008-9109-2", "doi": "10.1007/s11222-008-9109-2", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football scores and results", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347356", "doi": "10.2307/2347356", "status": "pending_verification"}
- {"title": "A dynamic model for forecasting football match outcomes", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H., & Salvesen, Ø.", "doi": "", "status": "pending_verification"}
- {"title": "https://www.math.ntnu.no/inla/r-inla.org/papers/RueSalvesen2000.pdf", "doi": "", "status": "pending_verification"}
- {"title": "Modelling football matches using bivariate Poisson distributions", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2348660", "doi": "10.2307/2348660", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\( P(G_H | S, t) = \\frac{\\lambda_H(S, t)}{\\lambda_H(S, t) + \\lambda_A(S, t) + \\lambda_D(S, t)} \\)",
    "formula_name": "P(Next Goal Home dato stato corrente)"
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
      "qwen/qwen3.7-flash": "p(ng_h|ts)=frac{lambda_h(t)e^{-lambda_h(t)}}{lambda_h(t)e^{-lambda_h(t)}+lambda_a(t)e^{-lambda_a(t)}+\\delta_{draw}}",
      "google/gemini-2.5-flash": "\\(p(g_h|st)=frac{lambda_h(st)}{lambda_h(st)+lambda_a(st)+lambda_d(st)}\\)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda_a(t)",
        "lambda_h(t)",
        "p(ng_h)",
        "s"
      ],
      "google/gemini-2.5-flash": [
        "\\(lambda_a(st)\\)",
        "\\(lambda_d(st)\\)",
        "\\(lambda_h(st)\\)",
        "\\(p(g_h|st)\\)",
        "\\(s\\)",
        "\\(t\\)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11222-008-9109-2",
        "authors",
        "doi",
        "https://doi.org/10.1007/s11222-008-9109-2",
        "karlisd.&ntzoufrasi.",
        "modellingassociationfootballscoresandinefficienciesinthebettingmarket",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.2307/2347356",
        "10.2307/2348660",
        "adynamicmodelforforecastingfootballmatchoutcomes",
        "authors",
        "dixonm.j.&coless.g.",
        "doi",
        "https://www.math.ntnu.no/inla/r-inla.org/papers/ruesalvesen2000.pdf",
        "maherm.j.",
        "modellingassociationfootballscoresandresults",
        "modellingfootballmatchesusingbivariatepoissondistributions",
        "rueh.&salvesenø.",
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
      "qwen/qwen3.7-flash": "P(NG_H) ≈ 0.571",
      "google/gemini-2.5-flash": "\\( P(G_H | S, t) \\approx 0.5714 \\) (or 57.14%). This means the Home team is slightly more likely to score the next goal given the current state."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


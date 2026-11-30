# 81 — No More Goals Model

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P(\text{No More Goals in } \Delta t) &= P(N(t_0 + \Delta t) - N(t_0) = 0) \\ &= e^{-\lambda \Delta t} \end{aligned}
$$

## Derivation

The 'No More Goals Model' is fundamentally based on the assumption that goal-scoring events in a football match can be modeled as a Poisson process. A Poisson process is a stochastic process that counts the number of events occurring in a given time interval, provided these events occur with a known constant mean rate and independently of the time since the last event.

Let $N(t)$ be the number of goals scored up to time $t$. If goal-scoring follows a Poisson process with a constant rate $\lambda$ (goals per unit time), then the number of goals scored in any time interval of length $\Delta t$, denoted as $X = N(t_0 + \Delta t) - N(t_0)$, follows a Poisson distribution with parameter $\lambda \Delta t$. The probability mass function for a Poisson distributed random variable $X$ is given by:

$P(X=k) = \frac{(\lambda \Delta t)^k e^{-\lambda \Delta t}}{k!}$

For the event 'No More Goals in $\Delta t$', we are interested in the case where $k=0$. Substituting $k=0$ into the Poisson probability mass function:

$P(X=0) = \frac{(\lambda \Delta t)^0 e^{-\lambda \Delta t}}{0!}$

Since $0! = 1$ and $(\lambda \Delta t)^0 = 1$, the equation simplifies to:

$P(\text{No More Goals in } \Delta t) = e^{-\lambda \Delta t}$

This derivation assumes that the goal-scoring rate $\lambda$ remains constant over the interval $\Delta t$ and is not influenced by previous events or the current scoreline, which are significant simplifications in real football scenarios.

## Variables

```json
[
  {
    "name": "$P(\\text{No More Goals in } \\Delta t)$",
    "meaning": "Probability that no more goals are scored within the specified time interval $\\Delta t$",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$N(t)$",
    "meaning": "Cumulative number of goals scored up to time $t$",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$t_0$",
    "meaning": "Current time or start of the observation interval",
    "unit": "minutes"
  },
  {
    "name": "$\\Delta t$",
    "meaning": "Duration of the future time interval for which 'no goals' is predicted",
    "unit": "minutes"
  }
]
```

## Theoretical algorithm

- 1. Define the time interval $\Delta t$ for which the 'no more goals' probability is to be calculated. This is typically the remaining time in the match or a specific future segment.
- 2. Estimate the average goal-scoring rate $\lambda$ for the match. This can be done using historical data for the teams involved, adjusted for current match conditions (e.g., score, red cards, time remaining).
- 3. Calculate the expected number of goals in the interval $\Delta t$ as $\mu = \lambda \Delta t$.
- 4. Apply the Poisson probability mass function for $k=0$ to find $P(\text{No More Goals}) = e^{-\mu} = e^{-\lambda \Delta t}$.

## Numeric examples

```json
[
  {
    "setup": "Consider a football match at the 75th minute. We want to calculate the probability of 'No More Goals' until the end of regular time (90 minutes). The remaining time $\\Delta t = 90 - 75 = 15$ minutes. Based on historical data and current match state, the estimated average goal-scoring rate $\\lambda$ for both teams combined is 0.03 goals per minute.",
    "steps": "1. Identify $\\Delta t = 15$ minutes.\n2. Identify $\\lambda = 0.03$ goals/minute.\n3. Calculate the expected number of goals in $\\Delta t$: $\\mu = \\lambda \\Delta t = 0.03 \\times 15 = 0.45$.\n4. Apply the formula: $P(\\text{No More Goals}) = e^{-\\mu} = e^{-0.45}$.",
    "expected": "$e^{-0.45} \\approx 0.6376$. So, there is approximately a 63.76% chance of no more goals being scored in the remaining 15 minutes."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football matches using random vector-valued functions", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis D.", "doi": "", "status": "pending_verification"}
- {"title": "Ntzoufas I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10985-009-9118-0", "doi": "10.1007/s10985-009-9118-0", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Poisson regression model for analysing goal scoring in English Premier League football", "doi": "", "status": "pending_verification"}
- {"title": "Vulic N.", "doi": "", "status": "pending_verification"}
- {"title": "Krstajic J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461391.2011.554658", "doi": "10.1080/17461391.2011.554658", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347356", "doi": "10.2307/2347356", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2347356", "doi": "", "status": "pending_verification"}
- {"title": "Modelling football matches using bivariate Poisson distributions", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P(\\text{No More Goals in } \\Delta t) &= P(N(t_0 + \\Delta t) - N(t_0) = 0) \\\\ &= e^{-\\lambda \\Delta t} \\end{aligned}",
    "formula_name": "No More Goals Model"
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
      "qwen/qwen3.7-flash": "\\mathbb{p}(\\text{nomoregoals}\\midtlambda)=e^{-lambda(t-t)}",
      "google/gemini-2.5-flash": "\\begin{aligned}p(\\text{nomoregoalsin}\\deltat)&=p(n(t_0+\\deltat)-n(t_0)=0)\\\\&=e^{-lambda\\deltat}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\deltat",
        "lambda",
        "t"
      ],
      "google/gemini-2.5-flash": [
        "$\\deltat$",
        "$n(t)$",
        "$p(\\text{nomoregoalsin}\\deltat)$",
        "$t_0$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10985-009-9118-0",
        "10.1080/17461391.2011.554658",
        "apoissonregressionmodelforanalysinggoalscoringinenglishpremierleaguefootball",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/s10985-009-9118-0",
        "https://www.tandfonline.com/doi/abs/10.1080/17461391.2011.554658",
        "karlisd.",
        "krstajicj.",
        "modellingassociationfootballmatchesusingrandomvector-valuedfunctions",
        "ntzoufasi.",
        "title",
        "url",
        "vulicn.",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1111/1467-9876.00065",
        "10.2307/2347356",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://www.jstor.org/stable/2347356",
        "maherm.j.",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "modellingfootballmatchesusingbivariatepoissondistributions",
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
      "qwen/qwen3.7-flash": "Probability of no more goals is approximately 68.7%.",
      "google/gemini-2.5-flash": "$e^{-0.45} \\approx 0.6376$. So, there is approximately a 63.76% chance of no more goals being scored in the remaining 15 minutes."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


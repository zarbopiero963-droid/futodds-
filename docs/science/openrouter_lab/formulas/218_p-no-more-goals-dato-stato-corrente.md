# 218 — P(No More Goals dato stato corrente)

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P(\text{No More Goals} | t, s_H, s_A) &= P(G=0 | t, s_H, s_A) \\ &= e^{-\lambda_{total}(t)} \end{aligned}
$$

## Derivation

The probability of no more goals occurring in a football match, given the current time $t$ and score $s_H, s_A$, can be modeled using a Poisson process. A Poisson process is suitable for modeling the number of events (goals) occurring in a fixed interval of time or space, given that these events occur with a known constant mean rate and independently of the time since the last event. While the assumption of a constant mean rate might be simplified for a full match, for the remaining duration of a match, especially when considering the aggregate rate, it can serve as a first approximation.

Let $N(t_1, t_2)$ be the number of goals scored in the time interval $(t_1, t_2]$. We are interested in the probability that $N(t, T_{full}) = 0$, where $t$ is the current time and $T_{full}$ is the total duration of the match (e.g., 90 minutes plus injury time).

If we assume that goals arrive according to a Poisson process with a time-dependent intensity function $\lambda(u)$, then the number of goals in an interval $(t, T_{full}]$ follows a Poisson distribution with parameter $\Lambda(t, T_{full}) = \int_t^{T_{full}} \lambda(u) du$. For simplicity, and often in practical applications, an average goal rate $\bar{\lambda}$ is used for the remaining duration, or a more sophisticated model for $\lambda(u)$ is employed.

Let $\lambda_{total}(t)$ be the expected total number of goals remaining from time $t$ until the end of the match. This $\lambda_{total}(t)$ is the parameter of the Poisson distribution for the number of remaining goals. The probability mass function for a Poisson distribution is given by $P(X=k) = \frac{\lambda^k e^{-\lambda}}{k!}$.

For the case of no more goals, $k=0$:
$P(G=0 | \lambda_{total}(t)) = \frac{\lambda_{total}(t)^0 e^{-\lambda_{total}(t)}}{0!} = \frac{1 \cdot e^{-\lambda_{total}(t)}}{1} = e^{-\lambda_{total}(t)}$.

This assumes that the total number of goals remaining follows a Poisson distribution. The challenge lies in accurately estimating $\lambda_{total}(t)$, which should ideally depend on the current time $t$, the current score $(s_H, s_A)$, and the characteristics of the teams involved. A common approach is to estimate an average goal rate per minute for the remaining duration and multiply it by the remaining minutes.

More advanced models might consider separate Poisson processes for home and away goals, with rates $\lambda_H(t)$ and $\lambda_A(t)$, respectively. In such a case, the total rate would be $\lambda_{total}(t) = \lambda_H(t) + \lambda_A(t)$, and the derivation remains the same for the aggregate process.

## Variables

```json
[
  {
    "name": "$P(\\text{No More Goals} | t, s_H, s_A)$",
    "meaning": "Probability of no more goals being scored from the current time $t$ until the end of the match, given the current score $s_H$ (home goals) and $s_A$ (away goals).",
    "unit": "dimensionless"
  },
  {
    "name": "$t$",
    "meaning": "Current time elapsed in the match.",
    "unit": "minutes"
  },
  {
    "name": "$s_H$",
    "meaning": "Current score for the home team.",
    "unit": "goals"
  },
  {
    "name": "$s_A$",
    "meaning": "Current score for the away team.",
    "unit": "goals"
  },
  {
    "name": "$G$",
    "meaning": "Random variable representing the number of goals scored from time $t$ until the end of the match.",
    "unit": "goals"
  },
  {
    "name": "$\\lambda_{total}(t)$",
    "meaning": "Expected total number of goals to be scored from time $t$ until the end of the match. This is the parameter of the Poisson distribution for remaining goals.",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. Determine the total duration of the match, $T_{full}$ (e.g., 90 minutes plus average injury time).
- 2. Identify the current time $t$ and the remaining time $T_{rem} = T_{full} - t$.
- 3. Estimate the expected total goal rate for the remaining duration of the match, $\lambda_{total}(t)$. This is the most critical step and can involve various methods:
-    a.  **Simple Average:** Use a historical average goal rate per minute for similar matches and multiply by $T_{rem}$.
-    b.  **Pre-match Odds Adjustment:** Infer pre-match expected goals from over/under odds and adjust based on elapsed time and current score. For example, if pre-match expected goals were $EG_{pre}$, and $t$ minutes have passed, a naive adjustment might be $EG_{pre} \times (T_{rem} / T_{full})$.
-    c.  **Live Data Integration:** Incorporate live match statistics (e.g., shots on target, possession, dangerous attacks) to dynamically adjust the goal rate. This often involves a more complex model (e.g., a time-varying Poisson process or a Cox process).
-    d.  **Team-Specific Rates:** Estimate separate home and away goal rates, $\lambda_H(t)$ and $\lambda_A(t)$, based on team strengths, current form, and match context. Then, $\lambda_{total}(t) = \lambda_H(t) + \lambda_A(t)$.
- 4. Calculate the probability of no more goals using the Poisson probability mass function for $k=0$: $P(G=0 | \lambda_{total}(t)) = e^{-\lambda_{total}(t)}$.
- 5. The result is the desired probability.

## Numeric examples

```json
[
  {
    "setup": "Consider a football match at 75 minutes ($t=75$). The total match duration is assumed to be 95 minutes ($T_{full}=95$). The current score is 1-0. Based on pre-match analysis and live match statistics, the estimated average goal rate for the remaining 20 minutes is 0.02 goals per minute. We need to calculate the probability of no more goals.",
    "steps": "1. Remaining time $T_{rem} = T_{full} - t = 95 - 75 = 20$ minutes.\n2. Estimated average goal rate per minute = 0.02 goals/minute.\n3. Calculate $\\lambda_{total}(t)$: $\\lambda_{total}(t) = \\text{average goal rate} \\times T_{rem} = 0.02 \\text{ goals/minute} \\times 20 \\text{ minutes} = 0.4$ goals.\n4. Apply the Poisson formula for $k=0$: $P(\\text{No More Goals}) = e^{-\\lambda_{total}(t)} = e^{-0.4}$.\n5. Calculate the exponential value.",
    "expected": "$e^{-0.4} \\approx 0.6703$. So, there is approximately a 67.03% chance of no more goals being scored in the remaining 20 minutes."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inferences on Match Outcomes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Carlin, J.A.", "doi": "", "status": "pending_verification"}
- {"title": "Taylor, J.M.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00031305.2000.10677930", "doi": "10.1080/00031305.2000.10677930", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Bayesian Approach to Predicting Soccer Matches", "doi": "", "status": "pending_verification"}
- {"title": "Carlson, A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11009-006-9008-9", "doi": "10.1007/s11009-006-9008-9", "status": "pending_verification"}
- {"title": "Modelling Football Results Using the Poisson Distribution", "authors": "Maher, M. J.", "year": 1982, "doi": "10.2307/2347352", "url": "https://www.jstor.org/stable/2347352", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Predicting the outcomes of football matches", "authors": "Dixon, M. J., Coles, S. G.", "year": 1997, "doi": "10.1111/1467-9876.00065", "url": "https://onlinelibrary.wiley.com/doi/abs/10.1111/1467-9876.00065", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A hierarchical Bayesian model for forecasting results of football matches", "authors": "Rue, H., Held, L.", "year": 2005, "doi": "10.1111/j.1467-9876.2005.00492.x", "url": "https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1467-9876.2005.00492.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P(\\text{No More Goals} | t, s_H, s_A) &= P(G=0 | t, s_H, s_A) \\\\ &= e^{-\\lambda_{total}(t)} \\end{aligned}",
    "formula_name": "P(No More Goals dato stato corrente)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}p(\\text{nomoregoals}\\midn(t)=kt)&=p(n(t)-n(t)=0\\midn(t)=k)\\\\&=p(n(t)-n(t)=0)\\\\&=e^{-int_{t}^{t}lambda(\\tau)\\d\\tau}\\end{aligned}",
      "google/gemini-2.5-flash": "\\begin{aligned}p(\\text{nomoregoals}|ts_hs_a)&=p(g=0|ts_hs_a)\\\\&=e^{-lambda_{total}(t)}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda(ab)",
        "lambda(t)",
        "n(t)",
        "t"
      ],
      "google/gemini-2.5-flash": [
        "$g$",
        "$lambda_{total}(t)$",
        "$p(\\text{nomoregoals}|ts_hs_a)$",
        "$s_a$",
        "$s_h$",
        "$t$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11009-006-9008-9",
        "10.1080/00031305.2000.10677930",
        "abayesianapproachtopredictingsoccermatches",
        "authors",
        "carlinj.a.",
        "carlsona.",
        "doi",
        "https://doi.org/10.1007/s11009-006-9008-9",
        "https://doi.org/10.1080/00031305.2000.10677930",
        "modellingassociationfootballscoresandinferencesonmatchoutcomes",
        "taylorj.m.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1111/1467-9876.00065",
        "10.1111/j.1467-9876.2005.00492.x",
        "10.2307/2347352"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "P \\approx 0.6376 (63.76%)",
      "google/gemini-2.5-flash": "$e^{-0.4} \\approx 0.6703$. So, there is approximately a 67.03% chance of no more goals being scored in the remaining 20 minutes."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


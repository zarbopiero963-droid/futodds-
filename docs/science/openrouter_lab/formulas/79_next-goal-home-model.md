# 79 — Next Goal Home Model

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
$P(\text{Home Scores Next}) = \frac{\lambda_H}{\lambda_H + \lambda_A}$
$$

## Derivation

The 'Next Goal Home Model' is fundamentally a probabilistic model that estimates the likelihood of the home team scoring the next goal in a match, given the current state of the game. This model often relies on the assumption that goal-scoring events follow a Poisson process, or more generally, that the inter-arrival times between goals follow an exponential distribution. If we assume that the rate at which the home team scores goals is $\lambda_H$ and the rate at which the away team scores goals is $\lambda_A$, and these processes are independent, then the probability of the home team scoring the *next* goal can be derived from the properties of competing exponential distributions.

Let $T_H$ be the time until the home team scores its next goal, and $T_A$ be the time until the away team scores its next goal. We assume $T_H \sim \text{Exp}(\lambda_H)$ and $T_A \sim \text{Exp}(\lambda_A)$. The probability density functions (PDFs) are $f_{T_H}(t) = \lambda_H e^{-\lambda_H t}$ for $t \ge 0$ and $f_{T_A}(t) = \lambda_A e^{-\lambda_A t}$ for $t \ge 0$.

The event 'Home Scores Next' means that $T_H < T_A$. We can calculate this probability by integrating over the joint probability density function of $T_H$ and $T_A$. Since $T_H$ and $T_A$ are independent, their joint PDF is $f_{T_H, T_A}(t_H, t_A) = f_{T_H}(t_H) f_{T_A}(t_A) = \lambda_H e^{-\lambda_H t_H} \lambda_A e^{-\lambda_A t_A}$.

$P(T_H < T_A) = \int_0^{\infty} \int_0^{t_A} f_{T_H, T_A}(t_H, t_A) \, dt_H \, dt_A$
$P(T_H < T_A) = \int_0^{\infty} \lambda_A e^{-\lambda_A t_A} \left( \int_0^{t_A} \lambda_H e^{-\lambda_H t_H} \, dt_H \right) \, dt_A$

First, evaluate the inner integral:
$\int_0^{t_A} \lambda_H e^{-\lambda_H t_H} \, dt_H = [-e^{-\lambda_H t_H}]_0^{t_A} = -e^{-\lambda_H t_A} - (-e^0) = 1 - e^{-\lambda_H t_A}$

Now, substitute this back into the outer integral:
$P(T_H < T_A) = \int_0^{\infty} \lambda_A e^{-\lambda_A t_A} (1 - e^{-\lambda_H t_A}) \, dt_A$
$P(T_H < T_A) = \int_0^{\infty} (\lambda_A e^{-\lambda_A t_A} - \lambda_A e^{-(\lambda_A + \lambda_H) t_A}) \, dt_A$

Integrate term by term:
$\int_0^{\infty} \lambda_A e^{-\lambda_A t_A} \, dt_A = [-e^{-\lambda_A t_A}]_0^{\infty} = 0 - (-1) = 1$
$\int_0^{\infty} \lambda_A e^{-(\lambda_A + \lambda_H) t_A} \, dt_A = \lambda_A \left[ -\frac{1}{\lambda_A + \lambda_H} e^{-(\lambda_A + \lambda_H) t_A} \right]_0^{\infty} = \lambda_A \left( 0 - \left(-\frac{1}{\lambda_A + \lambda_H}\right) \right) = \frac{\lambda_A}{\lambda_A + \lambda_H}$

Therefore,
$P(T_H < T_A) = 1 - \frac{\lambda_A}{\lambda_A + \lambda_H} = \frac{\lambda_A + \lambda_H - \lambda_A}{\lambda_A + \lambda_H} = \frac{\lambda_H}{\lambda_H + \lambda_A}$

This derivation shows that the probability of the home team scoring the next goal is proportional to its scoring rate relative to the sum of both teams' scoring rates.

## Variables

```json
[
  {
    "name": "$P(\\text{Home Scores Next})$",
    "meaning": "Probability that the home team scores the next goal.",
    "unit": "dimensionless"
  },
  {
    "name": "$\\lambda_H$",
    "meaning": "Estimated instantaneous goal-scoring rate for the home team.",
    "unit": "goals per unit time (e.g., goals/minute)"
  },
  {
    "name": "$\\lambda_A$",
    "meaning": "Estimated instantaneous goal-scoring rate for the away team.",
    "unit": "goals per unit time (e.g., goals/minute)"
  }
]
```

## Theoretical algorithm

- 1. Estimate the instantaneous goal-scoring rate for the home team, $\lambda_H$. This typically involves analyzing historical performance, adjusting for opponent strength, home advantage, current form, and potentially real-time match events (e.g., shots on target, possession, time elapsed).
- 2. Estimate the instantaneous goal-scoring rate for the away team, $\lambda_A$. Similar to step 1, this involves historical data, opponent strength, away disadvantage, current form, and real-time match events.
- 3. Ensure both rates $\lambda_H$ and $\lambda_A$ are positive. If either is zero, the probability calculation becomes trivial (0 or 1).
- 4. Calculate the sum of the rates: $\text{Total Rate} = \lambda_H + \lambda_A$.
- 5. Compute the probability of the home team scoring the next goal using the formula: $P(\text{Home Scores Next}) = \frac{\lambda_H}{\lambda_H + \lambda_A}$.

## Numeric examples

```json
[
  {
    "setup": "Consider a football match where, based on pre-match analysis and initial live statistics, the home team (Team H) is estimated to have a goal-scoring rate of $\\lambda_H = 0.015$ goals per minute, and the away team (Team A) is estimated to have a goal-scoring rate of $\\lambda_A = 0.010$ goals per minute.",
    "steps": "1. Identify $\\lambda_H = 0.015$ goals/minute.\n2. Identify $\\lambda_A = 0.010$ goals/minute.\n3. Calculate the sum of rates: $\\lambda_H + \\lambda_A = 0.015 + 0.010 = 0.025$ goals/minute.\n4. Apply the formula: $P(\\text{Home Scores Next}) = \\frac{0.015}{0.025}$.",
    "expected": "$P(\\text{Home Scores Next}) = 0.60$ (or 60%)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football scores and in-play probabilities", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00073", "doi": "10.1111/1467-9876.00073", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Bayesian Approach to Predicting the Outcomes of Major League Baseball Postseason Games", "doi": "", "status": "pending_verification"}
- {"title": "Karol, J., & Bartoszynski, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.ijforecast.2005.11.008", "doi": "10.1016/j.ijforecast.2005.11.008", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and In-Play Betting", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H., & Salvesen, Ø.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-9876.2007.00592.x", "doi": "10.1111/j.1467-9876.2007.00592.x", "status": "pending_verification"}
- {"title": "Modelling football results using the Skellam distribution", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347355", "doi": "10.2307/2347355", "status": "pending_verification"}
- {"title": "A Bayesian hierarchical model for forecasting association football scores", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF02693220", "doi": "10.1007/BF02693220", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "$P(\\text{Home Scores Next}) = \\frac{\\lambda_H}{\\lambda_H + \\lambda_A}$",
    "formula_name": "Next Goal Home Model"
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
      "qwen/qwen3.7-flash": "p_{\\text{home}}(t\\midd)=frac{lambda_h}{lambda_h+lambda_a}[1-\\exp(-(lambda_h+lambda_a)(t-t))]",
      "google/gemini-2.5-flash": "$p(\\text{homescoresnext})=frac{lambda_h}{lambda_h+lambda_a}$"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda_a",
        "lambda_h",
        "t"
      ],
      "google/gemini-2.5-flash": [
        "$lambda_a$",
        "$lambda_h$",
        "$p(\\text{homescoresnext})$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.ijforecast.2005.11.008",
        "10.1111/1467-9876.00073",
        "abayesianapproachtopredictingtheoutcomesofmajorleaguebaseballpostseasongames",
        "authors",
        "dixonm.j.&coless.g.",
        "doi",
        "https://doi.org/10.1016/j.ijforecast.2005.11.008",
        "https://doi.org/10.1111/1467-9876.00073",
        "karolj.&bartoszynskir.",
        "modellingassociationfootballscoresandin-playprobabilities",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/bf02693220",
        "10.1111/j.1467-9876.2007.00592.x",
        "10.2307/2347355",
        "abayesianhierarchicalmodelforforecastingassociationfootballscores",
        "authors",
        "dixonm.j.&coless.g.",
        "doi",
        "https://doi.org/10.1007/bf02693220",
        "https://doi.org/10.1111/j.1467-9876.2007.00592.x",
        "https://doi.org/10.2307/2347355",
        "maherm.j.",
        "modellingassociationfootballscoresandin-playbetting",
        "modellingfootballresultsusingtheskellamdistribution",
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
      "qwen/qwen3.7-flash": "P_{\\text{Home}} \\approx 0.4115 (41.2%)",
      "google/gemini-2.5-flash": "$P(\\text{Home Scores Next}) = 0.60$ (or 60%)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


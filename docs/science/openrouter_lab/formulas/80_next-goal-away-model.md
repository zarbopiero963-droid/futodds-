# 80 — Next Goal Away Model

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
$P(\text{Away Scores Next}) = \frac{\lambda_A}{\lambda_H + \lambda_A}$
$$

## Derivation

The 'Next Goal Away Model' is the direct counterpart to the 'Next Goal Home Model'. It calculates the probability of the away team scoring the next goal in a match. The underlying theoretical framework is identical, relying on the assumption that goal-scoring events for both teams follow independent Poisson processes, or equivalently, that the inter-arrival times between goals follow independent exponential distributions.

Let $T_H$ be the time until the home team scores its next goal, and $T_A$ be the time until the away team scores its next goal. We assume $T_H \sim \text{Exp}(\lambda_H)$ and $T_A \sim \text{Exp}(\lambda_A)$, where $\lambda_H$ is the home team's goal-scoring rate and $\lambda_A$ is the away team's goal-scoring rate.

The event 'Away Scores Next' means that $T_A < T_H$. We can calculate this probability by integrating over the joint probability density function of $T_H$ and $T_A$. Since $T_H$ and $T_A$ are independent, their joint PDF is $f_{T_H, T_A}(t_H, t_A) = f_{T_H}(t_H) f_{T_A}(t_A) = \lambda_H e^{-\lambda_H t_H} \lambda_A e^{-\lambda_A t_A}$.

$P(T_A < T_H) = \int_0^{\infty} \int_0^{t_H} f_{T_H, T_A}(t_H, t_A) \, dt_A \, dt_H$
$P(T_A < T_H) = \int_0^{\infty} \lambda_H e^{-\lambda_H t_H} \left( \int_0^{t_H} \lambda_A e^{-\lambda_A t_A} \, dt_A \right) \, dt_H$

First, evaluate the inner integral:
$\int_0^{t_H} \lambda_A e^{-\lambda_A t_A} \, dt_A = [-e^{-\lambda_A t_A}]_0^{t_H} = -e^{-\lambda_A t_H} - (-e^0) = 1 - e^{-\lambda_A t_H}$

Now, substitute this back into the outer integral:
$P(T_A < T_H) = \int_0^{\infty} \lambda_H e^{-\lambda_H t_H} (1 - e^{-\lambda_A t_H}) \, dt_H$
$P(T_A < T_H) = \int_0^{\infty} (\lambda_H e^{-\lambda_H t_H} - \lambda_H e^{-(\lambda_H + \lambda_A) t_H}) \, dt_H$

Integrate term by term:
$\int_0^{\infty} \lambda_H e^{-\lambda_H t_H} \, dt_H = [-e^{-\lambda_H t_H}]_0^{\infty} = 0 - (-1) = 1$
$\int_0^{\infty} \lambda_H e^{-(\lambda_H + \lambda_A) t_H} \, dt_H = \lambda_H \left[ -\frac{1}{\lambda_H + \lambda_A} e^{-(\lambda_H + \lambda_A) t_H} \right]_0^{\infty} = \lambda_H \left( 0 - \left(-\frac{1}{\lambda_H + \lambda_A}\right) \right) = \frac{\lambda_H}{\lambda_H + \lambda_A}$

Therefore,
$P(T_A < T_H) = 1 - \frac{\lambda_H}{\lambda_H + \lambda_A} = \frac{\lambda_H + \lambda_A - \lambda_H}{\lambda_H + \lambda_A} = \frac{\lambda_A}{\lambda_H + \lambda_A}$

This derivation confirms that the probability of the away team scoring the next goal is proportional to its scoring rate relative to the sum of both teams' scoring rates.

## Variables

```json
[
  {
    "name": "$P(\\text{Away Scores Next})$",
    "meaning": "Probability that the away team scores the next goal.",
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
- 5. Compute the probability of the away team scoring the next goal using the formula: $P(\text{Away Scores Next}) = \frac{\lambda_A}{\lambda_H + \lambda_A}$.

## Numeric examples

```json
[
  {
    "setup": "Consider a football match where, based on pre-match analysis and initial live statistics, the home team (Team H) is estimated to have a goal-scoring rate of $\\lambda_H = 0.015$ goals per minute, and the away team (Team A) is estimated to have a goal-scoring rate of $\\lambda_A = 0.010$ goals per minute.",
    "steps": "1. Identify $\\lambda_H = 0.015$ goals/minute.\n2. Identify $\\lambda_A = 0.010$ goals/minute.\n3. Calculate the sum of rates: $\\lambda_H + \\lambda_A = 0.015 + 0.010 = 0.025$ goals/minute.\n4. Apply the formula: $P(\\text{Away Scores Next}) = \\frac{0.010}{0.025}$.",
    "expected": "$P(\\text{Away Scores Next}) = 0.40$ (or 40%).\nNote that $P(\\text{Home Scores Next}) + P(\\text{Away Scores Next}) = 0.60 + 0.40 = 1.00$, assuming no other outcome for the 'next goal' (e.g., own goal not explicitly modeled as a separate entity, or no more goals)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Modelling association football scores and in-play probabilities", "authors": "Dixon, M. J., & Coles, S. G.", "year": 1997, "doi": "10.1111/1467-9876.00073", "url": "https://doi.org/10.1111/1467-9876.00073", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bayesian Hierarchical Modeling of Football Match Outcomes", "authors": "Pollard, R.", "year": 2008, "doi": "10.1007/978-0-387-77631-7_12", "url": "https://doi.org/10.1007/978-0-387", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and In-Play Betting", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H., & Salvesen, Ø.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-9876.2007.00592.x", "doi": "10.1111/j.1467-9876.2007.00592.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling football results using the Skellam distribution", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347355", "doi": "10.2307/2347355", "status": "pending_verification"}
- {"title": "A Bayesian hierarchical model for forecasting association football scores", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF02693220", "doi": "10.1007/BF02693220", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "$P(\\text{Away Scores Next}) = \\frac{\\lambda_A}{\\lambda_H + \\lambda_A}$",
    "formula_name": "Next Goal Away Model"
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
      "qwen/qwen3.7-flash": "p_{\\text{away}}(t\\midd)=frac{lambda_a}{lambda_h+lambda_a}[1-\\exp(-(lambda_h+lambda_a)(t-t))]",
      "google/gemini-2.5-flash": "$p(\\text{awayscoresnext})=frac{lambda_a}{lambda_h+lambda_a}$"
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
        "$p(\\text{awayscoresnext})$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-77631-7_12",
        "10.1111/1467-9876.00073"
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
      "qwen/qwen3.7-flash": "P_{\\text{Away}} \\approx 0.3292 (32.9%)",
      "google/gemini-2.5-flash": "$P(\\text{Away Scores Next}) = 0.40$ (or 40%).\nNote that $P(\\text{Home Scores Next}) + P(\\text{Away Scores Next}) = 0.60 + 0.40 = 1.00$, assuming no other outcome for the 'next goal' (e.g., own goal not explicitly modeled as a separate entity, or no more goals)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


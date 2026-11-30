# I88 — Time Decay Pressure

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{Pressure}(t) = \sum_{i=1}^{N} w_i \cdot f(x_i, t_i, t)
$$

## Derivation

The concept of 'pressure' in live sports analytics often relates to the accumulation and recency of events or actions that contribute to a team's or player's performance or likelihood of scoring. A time decay function is introduced to reflect the diminishing relevance of past events as time progresses. Events that occurred more recently should contribute more significantly to the current 'pressure' metric than events that occurred further in the past. This can be modeled as a weighted sum, where each event $i$ (e.g., a shot, an attack, a corner) has an associated 'impact' $x_i$ and occurred at time $t_i$. The current time is $t$. The weight $w_i$ for each event is determined by a time decay function $f(x_i, t_i, t)$, which typically decreases as the time difference $(t - t_i)$ increases. A common form for $f$ is an exponential decay, $f(x_i, t_i, t) = x_i \cdot e^{-\lambda (t - t_i)}$, where $\lambda$ is a decay constant. The sum aggregates the decayed impact of all relevant events up to the current time $t$. The 'pressure' is thus a dynamic, time-weighted aggregate of past impactful events.

## Variables

```json
[
  {
    "name": "\\text{Pressure}(t)",
    "meaning": "The calculated pressure metric at time $t$",
    "unit": "dimensionless or event-specific units (e.g., 'expected goals equivalent')"
  },
  {
    "name": "N",
    "meaning": "Total number of relevant events considered up to time $t$",
    "unit": "dimensionless"
  },
  {
    "name": "w_i",
    "meaning": "Weight assigned to event $i$, incorporating time decay and event impact",
    "unit": "dimensionless"
  },
  {
    "name": "f(x_i, t_i, t)",
    "meaning": "Time decay function for event $i$, dependent on event impact $x_i$, event time $t_i$, and current time $t$",
    "unit": "dimensionless or event-specific units"
  },
  {
    "name": "x_i",
    "meaning": "Impact or significance of event $i$",
    "unit": "dimensionless (e.g., 0-1 for shot quality, or 1 for any event)"
  },
  {
    "name": "t_i",
    "meaning": "Time at which event $i$ occurred",
    "unit": "seconds or minutes"
  },
  {
    "name": "t",
    "meaning": "Current time of observation",
    "unit": "seconds or minutes"
  },
  {
    "name": "\\lambda",
    "meaning": "Decay constant, determining the rate at which past events lose influence",
    "unit": "1/time (e.g., 1/minute)"
  }
]
```

## Theoretical algorithm

- 1. Define the set of 'pressure-contributing' events (e.g., shots, dangerous attacks, corners, possession in attacking third).
- 2. For each event type, define a method to quantify its 'impact' $x_i$. This could be a simple binary (1 if event occurred, 0 otherwise) or a more sophisticated metric (e.g., xG for shots).
- 3. Choose a time decay function $f(\Delta t)$ and a decay constant $\lambda$. A common choice is $f(\Delta t) = e^{-\lambda \Delta t}$, where $\Delta t = t - t_i$.
- 4. At any given current time $t$, identify all relevant events $i$ that have occurred up to $t$.
- 5. For each identified event $i$, calculate its decayed impact: $w_i = x_i \cdot e^{-\lambda (t - t_i)}$.
- 6. Sum the decayed impacts of all events to obtain the total pressure at time $t$: $\text{Pressure}(t) = \sum_{i=1}^{N} w_i$.
- 7. Continuously update this sum as new events occur or as time progresses.

## Numeric examples

```json
[
  {
    "setup": "Consider a football match. We want to calculate 'attacking pressure' using an exponential decay with $\\lambda = 0.1 \\text{ min}^{-1}$. Events are 'dangerous attacks' (impact $x_i=0.5$) and 'shots on target' (impact $x_i=1.0$). Current time $t = 60 \\text{ minutes}$.",
    "steps": "Events occurred:\n- Event 1: Dangerous attack at $t_1 = 50 \\text{ min}$, $x_1 = 0.5$.\n- Event 2: Shot on target at $t_2 = 55 \\text{ min}$, $x_2 = 1.0$.\n- Event 3: Dangerous attack at $t_3 = 58 \\text{ min}$, $x_3 = 0.5$.\n\nCalculate decayed impact for each event:\n- $w_1 = x_1 \\cdot e^{-\\lambda (t - t_1)} = 0.5 \\cdot e^{-0.1 \\cdot (60 - 50)} = 0.5 \\cdot e^{-0.1 \\cdot 10} = 0.5 \\cdot e^{-1} \\approx 0.5 \\cdot 0.36788 = 0.18394$\n- $w_2 = x_2 \\cdot e^{-\\lambda (t - t_2)} = 1.0 \\cdot e^{-0.1 \\cdot (60 - 55)} = 1.0 \\cdot e^{-0.1 \\cdot 5} = 1.0 \\cdot e^{-0.5} \\approx 1.0 \\cdot 0.60653 = 0.60653$\n- $w_3 = x_3 \\cdot e^{-\\lambda (t - t_3)} = 0.5 \\cdot e^{-0.1 \\cdot (60 - 58)} = 0.5 \\cdot e^{-0.1 \\cdot 2} = 0.5 \\cdot e^{-0.2} \\approx 0.5 \\cdot 0.81873 = 0.409365$\n\nSum the decayed impacts:\n$\\text{Pressure}(60) = w_1 + w_2 + w_3 = 0.18394 + 0.60653 + 0.409365$",
    "expected": "$\\text{Pressure}(60) \\approx 1.299835$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Modelling in Sport: With Special Reference to Soccer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Carlin, J., & Barton, T.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b17188", "doi": "10.1201/b17188", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Data-Driven Sports Analytics: A Survey", "doi": "", "status": "pending_verification"}
- {"title": "L. Bornn, J. G. Z. Li, R. Fernandez, H. Van Der Broeck", "doi": "", "status": "pending_verification"}
- {"title": "10.1145/3132779", "doi": "10.1145/3132779", "status": "pending_verification"}
- {"title": "An Introduction to Statistical Learning with Applications in R", "doi": "", "status": "pending_verification"}
- {"title": "G. James, D. Witten, T. Hastie, R. Tibshirani", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4614-7138-7", "doi": "10.1007/978-1-4614-7138-7", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{Pressure}(t) = \\sum_{i=1}^{N} w_i \\cdot f(x_i, t_i, t)",
    "formula_name": "Time Decay Pressure"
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
      "qwen/qwen3.7-flash": "lambda(t)=lambda_0e^{-\\betat}+mu",
      "google/gemini-2.5-flash": "\\text{pressure}(t)=sum_{i=1}^{n}w_i\\cdotf(x_it_it)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\beta",
        "lambda(t)",
        "lambda_0",
        "mu",
        "t"
      ],
      "google/gemini-2.5-flash": [
        "\\text{pressure}(t)",
        "f(x_it_it)",
        "lambda",
        "n",
        "t",
        "t_i",
        "w_i",
        "x_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1201/b17188",
        "authors",
        "carlinj.&bartont.",
        "doi",
        "https://doi.org/10.1201/b17188",
        "statisticalmodellinginsport:withspecialreferencetosoccer",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-1-4614-7138-7",
        "10.1145/3132779",
        "anintroductiontostatisticallearningwithapplicationsinr",
        "authors",
        "data-drivensportsanalytics:asurvey",
        "doi",
        "g.jamesd.wittent.hastier.tibshirani",
        "https://dl.acm.org/doi/abs/10.1145/3132779",
        "https://link.springer.com/book/10.1007/978-1-4614-7138-7",
        "l.bornnj.g.z.lir.fernandezh.vanderbroeck",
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
      "qwen/qwen3.7-flash": "Instantaneous intensity $\\approx 0.088$ events/min; cumulative pressure $\\approx 8.40$ events.",
      "google/gemini-2.5-flash": "$\\text{Pressure}(60) \\approx 1.299835$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


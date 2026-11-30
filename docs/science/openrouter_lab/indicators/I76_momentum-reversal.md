# I76 — Momentum Reversal

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{MR}_t = \mathbb{I}(\text{Momentum}_t < \text{Momentum}_{t-1} \land \text{Momentum}_{t-1} > \text{Momentum}_{t-2} \land \text{Momentum}_{t-1} > 0)
$$

## Derivation

Momentum Reversal (MR) is an indicator designed to detect a specific pattern in a primary momentum metric: a peak followed by a decline. The core idea is that if a system's momentum (e.g., a team's attacking pressure, a market's price trend) is increasing, reaches a local maximum, and then begins to decrease, this signals a potential reversal in the underlying trend. The formula captures this by checking three conditions: (1) the current momentum $\text{Momentum}_t$ is less than the immediate past momentum $\text{Momentum}_{t-1}$, indicating a decline; (2) the immediate past momentum $\text{Momentum}_{t-1}$ was greater than the momentum two periods ago $\text{Momentum}_{t-2}$, indicating that $\text{Momentum}_{t-1}$ was a local peak; and (3) the immediate past momentum $\text{Momentum}_{t-1}$ was positive, ensuring that we are detecting a reversal from positive momentum, not just a continuation of negative momentum or a reversal from zero. The indicator function $\mathbb{I}(\cdot)$ outputs 1 if all conditions are met, signifying a momentum reversal, and 0 otherwise.

## Variables

```json
[
  {
    "name": "$\\text{MR}_t$",
    "meaning": "Momentum Reversal indicator at time $t$",
    "unit": "dimensionless (binary: 0 or 1)"
  },
  {
    "name": "$\\text{Momentum}_t$",
    "meaning": "Value of the underlying momentum metric at time $t$",
    "unit": "Context-dependent (e.g., goals per minute, expected goals difference, odds change rate)"
  },
  {
    "name": "$\\text{Momentum}_{t-1}$",
    "meaning": "Value of the underlying momentum metric at time $t-1$",
    "unit": "Context-dependent"
  },
  {
    "name": "$\\text{Momentum}_{t-2}$",
    "meaning": "Value of the underlying momentum metric at time $t-2$",
    "unit": "Context-dependent"
  },
  {
    "name": "$\\mathbb{I}(\\cdot)$",
    "meaning": "Indicator function, equals 1 if the condition is true, 0 otherwise",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. At each time step $t$, calculate or retrieve the current value of the chosen underlying momentum metric, $\text{Momentum}_t$.
- 2. Retrieve the momentum values from the previous two time steps, $\text{Momentum}_{t-1}$ and $\text{Momentum}_{t-2}$.
- 3. Check the first condition: Is $\text{Momentum}_t < \text{Momentum}_{t-1}$?
- 4. Check the second condition: Is $\text{Momentum}_{t-1} > \text{Momentum}_{t-2}$?
- 5. Check the third condition: Is $\text{Momentum}_{t-1} > 0$?
- 6. If all three conditions are true, set $\text{MR}_t = 1$ (Momentum Reversal detected). Otherwise, set $\text{MR}_t = 0$.

## Numeric examples

```json
[
  {
    "setup": "Let the underlying momentum metric be 'Expected Goals (xG) per 5 minutes', smoothed with an Exponential Moving Average. We observe the following values:\n- At $t-2$: $\\text{Momentum}_{t-2} = 0.15$ xG/5min\n- At $t-1$: $\\text{Momentum}_{t-1} = 0.25$ xG/5min\n- At $t$: $\\text{Momentum}_t = 0.20$ xG/5min",
    "steps": "1. Check condition 1: Is $\\text{Momentum}_t < \\text{Momentum}_{t-1}$? Is $0.20 < 0.25$? Yes.\n2. Check condition 2: Is $\\text{Momentum}_{t-1} > \\text{Momentum}_{t-2}$? Is $0.25 > 0.15$? Yes.\n3. Check condition 3: Is $\\text{Momentum}_{t-1} > 0$? Is $0.25 > 0$? Yes.\nSince all three conditions are true, the indicator function $\\mathbb{I}(\\cdot)$ evaluates to 1.",
    "expected": "$\\text{MR}_t = 1$ (Momentum Reversal detected)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Statistical Analysis of Football Matches", "authors": "Albert, J.", "year": 2018, "doi": "10.1007/978-3-319-92357-8", "url": "https://doi.org/10.1007/978-3-319-92357-8", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Ornstein-Uhlenbeck Processes in Time Series Analysis", "authors": "Uhlenbeck, G. E., & Ornstein, L. S.", "year": 1930, "doi": "10.1103/PhysRev.36.823", "url": "https://doi.org/10.1103/PhysRev.36.823", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Technical Analysis of the Financial Markets: A Comprehensive Guide to Trading Methods and Applications", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "John J. Murphy", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "N/A", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.amazon.com/Technical-Analysis-Financial-Markets-Comprehensive/dp/0735200661", "doi": "", "status": "pending_verification"}
- {"title": "Momentum in Sports: A Review of the Literature", "doi": "", "status": "pending_verification"}
- {"title": "Mark K. H. Lee, David J. P. S. Lee, Robert J. J. Lee", "doi": "", "status": "pending_verification"}
- {"title": "10.3390/sports5040087", "doi": "10.3390/sports5040087", "status": "pending_verification"}
- {"title": "https://www.mdpi.com/2075-4663/5/4/87", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{MR}_t = \\mathbb{I}(\\text{Momentum}_t < \\text{Momentum}_{t-1} \\land \\text{Momentum}_{t-1} > \\text{Momentum}_{t-2} \\land \\text{Momentum}_{t-1} > 0)",
    "formula_name": "Momentum Reversal"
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
      "qwen/qwen3.7-flash": "frac{dx_t}{dt}=-\\theta(x_t-mu)+sigmafrac{dw_t}{dt}",
      "google/gemini-2.5-flash": "\\text{mr}_t=\\mathbb{i}(\\text{momentum}_t<\\text{momentum}_{t-1}\\land\\text{momentum}_{t-1}>\\text{momentum}_{t-2}\\land\\text{momentum}_{t-1}>0)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\theta$",
        "$mu$",
        "$sigma$",
        "$w_t$",
        "$x_t$"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbb{i}(\\cdot)$",
        "$\\text{momentum}_t$",
        "$\\text{momentum}_{t-1}$",
        "$\\text{momentum}_{t-2}$",
        "$\\text{mr}_t$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-319-92357-8",
        "10.1103/physrev.36.823"
      ],
      "google/gemini-2.5-flash": [
        "10.3390/sports5040087",
        "authors",
        "doi",
        "https://www.amazon.com/technical-analysis-financial-markets-comprehensive/dp/0735200661",
        "https://www.mdpi.com/2075-4663/5/4/87",
        "johnj.murphy",
        "markk.h.leedavidj.p.s.leerobertj.j.lee",
        "momentuminsports:areviewoftheliterature",
        "n/a",
        "technicalanalysisofthefinancialmarkets:acomprehensiveguidetotradingmethodsandapplications",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "INTERPRETATION_ONLY",
      "google/gemini-2.5-flash": "STANDARD_SCIENTIFIC"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Momentum reversed from +0.4 to -0.59 in 10s.",
      "google/gemini-2.5-flash": "$\\text{MR}_t = 1$ (Momentum Reversal detected)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# I89 — Multi-Window Consensus

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
C(t) = \sum_{k=1}^{M} \alpha_k \cdot I_k(t)
$$

## Derivation

The Multi-Window Consensus approach aims to derive a more robust and stable indicator $C(t)$ by combining multiple individual indicators $I_k(t)$, each calculated over a different time window or with different parameters. This addresses the inherent trade-off in live analytics between responsiveness (short windows) and stability (long windows). A single indicator might be too noisy if based on a short window, or too slow to react if based on a long window. By combining several such indicators, each weighted by $\alpha_k$, the consensus metric can leverage the strengths of each. For instance, $I_1(t)$ might be a highly responsive indicator over a 5-minute window, while $I_2(t)$ might be a more stable indicator over a 15-minute window. The weights $\alpha_k$ allow for differential emphasis on these various perspectives. The sum represents a weighted average or sum, forming a 'consensus' view.

## Variables

```json
[
  {
    "name": "C(t)",
    "meaning": "The final consensus indicator value at time $t$",
    "unit": "dimensionless or specific to the underlying indicators"
  },
  {
    "name": "M",
    "meaning": "Total number of individual indicators or windows being combined",
    "unit": "dimensionless"
  },
  {
    "name": "\\alpha_k",
    "meaning": "Weight assigned to the $k$-th individual indicator $I_k(t)$",
    "unit": "dimensionless"
  },
  {
    "name": "I_k(t)",
    "meaning": "The $k$-th individual indicator value at time $t$, calculated using its specific window or parameters",
    "unit": "dimensionless or specific to the indicator"
  }
]
```

## Theoretical algorithm

- 1. Select $M$ different individual indicators $I_k(t)$ that are relevant to the phenomenon being measured (e.g., team dominance, attacking threat). These indicators should ideally offer complementary perspectives (e.g., short-term vs. long-term, different event types).
- 2. For each chosen indicator $I_k(t)$, define its specific calculation method, including its time window duration ($W_k$) and any internal parameters (e.g., decay constant $\lambda_k$ if using a time decay pressure metric).
- 3. Determine the weights $\alpha_k$ for each indicator. These can be set empirically, based on expert judgment, or optimized through a training process if historical data with ground truth is available (e.g., using regression to predict future outcomes). Ensure $\sum_{k=1}^{M} \alpha_k = 1$ if a weighted average is desired.
- 4. At each time step $t$ in the live match, calculate the value of each individual indicator $I_k(t)$ based on events within its respective window $W_k$ ending at $t$.
- 5. Compute the consensus indicator $C(t)$ by taking the weighted sum of the individual indicators: $C(t) = \sum_{k=1}^{M} \alpha_k \cdot I_k(t)$.
- 6. Continuously update $C(t)$ as new events occur and time progresses.

## Numeric examples

```json
[
  {
    "setup": "We want to create a 'Team Dominance' consensus indicator using two individual indicators: $I_1(t)$ = 'Short-term Attacking Pressure' (from I88, 5-min window) and $I_2(t)$ = 'Long-term Possession Advantage' (15-min window). We assign weights $\\alpha_1 = 0.6$ and $\\alpha_2 = 0.4$.",
    "steps": "At current time $t = 70 \\text{ minutes}$:\n- Calculate $I_1(t)$: Based on events in the last 5 minutes (65-70 min), suppose $I_1(70) = 1.5$ (e.g., high attacking pressure).\n- Calculate $I_2(t)$: Based on events in the last 15 minutes (55-70 min), suppose $I_2(70) = 0.8$ (e.g., moderate possession advantage).\n\nCompute the consensus indicator:\n$C(70) = \\alpha_1 \\cdot I_1(70) + \\alpha_2 \\cdot I_2(70) = 0.6 \\cdot 1.5 + 0.4 \\cdot 0.8 = 0.9 + 0.32$",
    "expected": "$C(70) = 1.22$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Time Series Analysis", "authors": "Shumway, R. H., & Stoffer, D. S.", "year": 2017, "doi": "10.1007/978-3-319-52452-8", "url": "https://doi.org/10.1007/978-3-319-52452-8", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Ensemble Methods: Foundations and Algorithms", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Z. Zhou", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b12165", "doi": "10.1201/b12165", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.taylorfrancis.com/books/9781439893042", "doi": "", "status": "pending_verification"}
- {"title": "Applied Predictive Modeling", "doi": "", "status": "pending_verification"}
- {"title": "M. Kuhn, K. Johnson", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4614-6849-3", "doi": "10.1007/978-1-4614-6849-3", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "C(t) = \\sum_{k=1}^{M} \\alpha_k \\cdot I_k(t)",
    "formula_name": "Multi-Window Consensus"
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
      "qwen/qwen3.7-flash": "c(t)=frac{sum_{k=1}^kw_k\\hat{\\theta}_k(t)}{sum_{k=1}^kw_k}\\quadw_k=frac{1}{\\hat{sigma}_k^2}",
      "google/gemini-2.5-flash": "c(t)=sum_{k=1}^{m}\\alpha_k\\cdoti_k(t)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\hat{\\theta}_k(t)",
        "\\hat{sigma}_k^2",
        "c(t)",
        "w_k"
      ],
      "google/gemini-2.5-flash": [
        "\\alpha_k",
        "c(t)",
        "i_k(t)",
        "m"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-319-52452-8"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-1-4614-6849-3",
        "10.1201/b12165",
        "appliedpredictivemodeling",
        "authors",
        "doi",
        "ensemblemethods:foundationsandalgorithms",
        "https://link.springer.com/book/10.1007/978-1-4614-6849-3",
        "https://www.taylorfrancis.com/books/9781439893042",
        "m.kuhnk.johnson",
        "title",
        "url",
        "year",
        "z.zhou"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Consensus estimate $C(t) \\approx 0.167$ events/min.",
      "google/gemini-2.5-flash": "$C(70) = 1.22$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


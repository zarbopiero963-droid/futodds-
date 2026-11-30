# 94 — Live Pressure Model (Markov-chain formulation)

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{Name catalogued as ``Live Pressure Model'' in category ``Markov e pressione live''; no documentary formula or original source has been supplied.}
$$

## Derivation

\text{No formula card can be derived from the catalogue entry alone. The following is a conditional scaffold, not a claim about any specific implementation: if the category is interpreted as a finite-state, time-homogeneous Markov chain } X_t \in \mathcal{S}, \; P(X_{t+1}=j \mid X_t=i)=P_{ij}, \; \sum_j P_{ij}=1,\text{ then the stationary distribution } \pi \text{ solves } \pi P=\pi,\; \textstyle\sum_i \pi_i=1.

## Variables

```json
[
  {
    "name": "X_t",
    "meaning": "state at discrete time t (interpretation only)",
    "unit": "dimensionless (categorical)"
  },
  {
    "name": "P_{ij}",
    "meaning": "one-step transition probability from state i to state j",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "\\pi_i",
    "meaning": "stationary probability of state i",
    "unit": "dimensionless in [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Obtain the documentary definition of the 'Live Pressure Model'; without it, stop.
- 2. If a Markov structure is confirmed, enumerate states and transition probabilities.
- 3. Verify row-stochasticity of P.
- 4. Solve pi P = pi with sum constraint for the stationary distribution.

## Numeric examples

```json
[
  {
    "setup": "Not applicable: formula unresolved.",
    "steps": "None.",
    "expected": "No numeric result can be stated without a documented model."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Goal Scoring Rates in Soccer Using Inhomogeneous Poisson Processes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Reimer, M., & Rapp, H.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10463-018-00668-9", "doi": "10.1007/s10463-018-00668-9", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Markov Chains", "doi": "", "status": "pending_verification"}
- {"title": "J. R. Norris", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511810633", "doi": "10.1017/CBO9780511810633", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Name catalogued as ``Live Pressure Model'' in category ``Markov e pressione live''; no documentary formula or original source has been supplied.}",
    "formula_name": "Live Pressure Model (Markov-chain formulation)"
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
      "qwen/qwen3.7-flash": "lambda_i(t)=lambda_{i0}\\cdot(1+\\alpha\\cdot\\mathbb{i}_{\\text{scored}}(t^-)+\\beta\\cdotint_{t-\\tau}^{t}\\mathbb{i}_{\\text{attack}}(u)du)\\cdote^{-\\gamma(t-t)}",
      "anthropic/claude-haiku-5.5": "\\text{namecataloguedas``livepressuremodel''incategory``markovepressionelive''nodocumentaryformulaororiginalsourcehasbeensupplied.}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha",
        "\\beta",
        "\\gamma",
        "\\tau",
        "lambda_i(t)",
        "lambda_{i0}",
        "t"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\pi_i",
        "p_{ij}",
        "x_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10463-018-00668-9",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/s10463-018-00668-9",
        "modelinggoalscoringratesinsoccerusinginhomogeneouspoissonprocesses",
        "reimerm.&rapph.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1017/cbo9780511810633",
        "authors",
        "doi",
        "https://doi.org/10.1017/cbo9780511810633",
        "j.r.norris",
        "markovchains",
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
      "qwen/qwen3.7-flash": "STANDARD_SCIENTIFIC",
      "anthropic/claude-haiku-5.5": "STILL_UNRESOLVED"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Adjusted scoring rate $\\lambda_A(75) = 0.024$ goals/min.",
      "anthropic/claude-haiku-5.5": "No numeric result can be stated without a documented model."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


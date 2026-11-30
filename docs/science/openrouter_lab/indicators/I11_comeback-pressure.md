# I11 — Comeback Pressure

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{No documentary original formula or vendor specification is supplied for this slot. The name alone is insufficient to fix an equation.}
$$

## Derivation

\text{Not derived. Any equation written here would be a guess presented as fact, which the protocol forbids.}

## Variables

```json
[
  {
    "name": "—",
    "meaning": "No variables can be defined without a documented formula.",
    "unit": "—"
  }
]
```

## Theoretical algorithm

- 1. Obtain a documentary original (vendor specification, publication, or internal definition) that states the quantity called Comeback Pressure.
- 2. Confirm that the documented quantity is a scalar or time series over match state, and identify its inputs.
- 3. Only after step 2, derive the mathematical form and its estimator.

## Numeric examples

```json
[
  {
    "setup": "Not computable without a formula.",
    "steps": "N/A",
    "expected": "N/A"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A two-parameter version of the Poisson distribution", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M.J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF01942040", "doi": "10.1007/BF01942040", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling draw probabilities in football matches", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00031305.1997.10474488", "doi": "10.1080/00031305.1997.10474488", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{No documentary original formula or vendor specification is supplied for this slot. The name alone is insufficient to fix an equation.}",
    "formula_name": "Comeback Pressure"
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
      "qwen/qwen3.7-flash": "$$cp(t\\deltas)=sum_{k=0}^{\\infty}sum_{j=k+\\deltas}^{\\infty}frac{e^{-lambda_{trail}(tt)}lambda_{trail}(tt)^k}{k!}\\cdotfrac{e^{-lambda_{lead}(tt)}lambda_{lead}(tt)^j}{j!}$$",
      "anthropic/claude-haiku-5.5": "\\text{nodocumentaryoriginalformulaorvendorspecificationissuppliedforthisslot.thenamealoneisinsufficienttofixanequation.}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\deltas",
        "lambda_i(\\tau)",
        "lambda_i(tt)",
        "t"
      ],
      "anthropic/claude-haiku-5.5": [
        "-"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/bf01942040",
        "10.1080/00031305.1997.10474488",
        "atwo-parameterversionofthepoissondistribution",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1007/bf01942040",
        "https://doi.org/10.1080/00031305.1997.10474488",
        "maherm.j.",
        "modellingdrawprobabilitiesinfootballmatches",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": []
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
      "qwen/qwen3.7-flash": "CP \\approx 0.38",
      "anthropic/claude-haiku-5.5": "N/A"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


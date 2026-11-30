# I12 — Lead Protection Index

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{No documentary original formula or vendor specification is supplied for this slot.}
$$

## Derivation

\text{Not derived. A plausible-sounding index (e.g., a ratio of time-held-lead to total lead time) would be a speculative reconstruction, not a documented formula, and is therefore not asserted here.}

## Variables

```json
[
  {
    "name": "—",
    "meaning": "No variables defined without a documented formula.",
    "unit": "—"
  }
]
```

## Theoretical algorithm

- 1. Obtain a documentary original that defines Lead Protection Index.
- 2. Verify the normalisation, time base, and treatment of ties or late goals in that definition.
- 3. Only then derive the closed form and its estimator.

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
- {"title": "Survival analysis in sports: A review", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Auger, P., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10988-019-09278-5", "doi": "10.1007/s10988-019-09278-5", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical models for soccer match results", "doi": "", "status": "pending_verification"}
- {"title": "Raftery, A.E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10988-013-9180-1", "doi": "10.1007/s10988-013-9180-1", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{No documentary original formula or vendor specification is supplied for this slot.}",
    "formula_name": "Lead Protection Index"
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
      "qwen/qwen3.7-flash": "$$lpi(t\\deltas)=\\exp(-int_t^tmu(\\tau\\mid\\deltas)\\d\\tau)$$",
      "anthropic/claude-haiku-5.5": "\\text{nodocumentaryoriginalformulaorvendorspecificationissuppliedforthisslot.}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\deltas",
        "\\gamma",
        "mu(\\tau\\mid\\deltas)",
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
        "10.1007/s10988-013-9180-1",
        "10.1007/s10988-019-09278-5",
        "augerp.etal.",
        "authors",
        "doi",
        "https://doi.org/10.1007/s10988-013-9180-1",
        "https://doi.org/10.1007/s10988-019-09278-5",
        "rafterya.e.",
        "statisticalmodelsforsoccermatchresults",
        "survivalanalysisinsports:areview",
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
      "qwen/qwen3.7-flash": "LPI \\approx 0.48",
      "anthropic/claude-haiku-5.5": "N/A"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


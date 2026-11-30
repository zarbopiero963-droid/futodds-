# I50 — Tactical Compatibility (name only; no documented formula supplied)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{UNRESOLVED: no documentary original formula for 'Tactical Compatibility' has been supplied in the batch.}
$$

## Derivation

\text{No derivation can be given without a defined functional form. The slot is catalogued (technical_status = CATALOGUED) but carries no equation, inputs, or source.}

## Theoretical algorithm

- 1. Not applicable: the slot has no defined computation.
- 2. Requirement to resolve: a documentary original defining the quantity (inputs, mapping, output scale) must be supplied before any theoretical algorithm can be written.

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Geometry of Football Tactics", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Cushen, N., & McGarry, T.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/14763141.2019.1632368", "doi": "10.1080/14763141.2019.1632368", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Using Machine Learning to Identify Tactical Patterns in Football", "doi": "", "status": "pending_verification"}
- {"title": "Dias, G., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-030-47358-7_12", "doi": "10.1007/978-3-030-47358-7_12", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\text{TCS}_{AB} = \\cos(\\theta_{AB}) = \\frac{\\vec{S}_A \\cdot \\vec{S}_B}{\\|\\vec{S}_A\\| \\|\\vec{S}_B\\|}",
    "formula_name": "Tactical Compatibility Score (TCS) via Cosine Similarity of Style Vectors"
  },
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{UNRESOLVED: no documentary original formula for 'Tactical Compatibility' has been supplied in the batch.}",
    "formula_name": "Tactical Compatibility (name only; no documented formula supplied)"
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
      "qwen/qwen3.7-flash": "\\text{tcs}_{ab}=\\cos(\\theta_{ab})=frac{\\vec{s}_a\\cdot\\vec{s}_b}{\\|\\vec{s}_a\\|\\|\\vec{s}_b\\|}",
      "anthropic/claude-haiku-5.5": "\\text{unresolved:nodocumentaryoriginalformulafor'tacticalcompatibility'hasbeensuppliedinthebatch.}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\text{tcs}_{ab}$",
        "$\\theta_{ab}$",
        "$\\vec{s}_a$",
        "$\\vec{s}_b$"
      ],
      "anthropic/claude-haiku-5.5": []
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-030-47358-7_12",
        "10.1080/14763141.2019.1632368",
        "authors",
        "cushenn.&mcgarryt.",
        "diasg.etal.",
        "doi",
        "https://doi.org/10.1007/978-3-030-47358-7_12",
        "https://doi.org/10.1080/14763141.2019.1632368",
        "thegeometryoffootballtactics",
        "title",
        "url",
        "usingmachinelearningtoidentifytacticalpatternsinfootball",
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
      "qwen/qwen3.7-flash": "No stylistic overlap."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


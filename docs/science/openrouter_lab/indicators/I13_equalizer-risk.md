# I13 — Equalizer Risk

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{No documentary original formula or name-to-definition mapping is provided for } I_{13}.
$$

## Derivation

\text{Not derivable from the supplied material. The batch entry only states name = ``Equalizer Risk'' and technical\_status = CATALOGUED. Any explicit functional form would be a guess presented as fact, which the constraints prohibit.}

## Variables

```json
[
  {
    "name": "p_{\\text{draw}}",
    "meaning": "Hypothetical probability of a drawn outcome (only if a model is later documented)",
    "unit": "dimensionless in [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Obtain the documentary original definition of Equalizer Risk (author, document, or vendor publication with a formula).
- 2. Map the definition to explicit variables with units and check its domain.
- 3. Only then derive properties (boundedness, monotonicity, calibration behaviour) from the mapped form.

## Numeric examples

```json
[
  {
    "setup": "No formula available.",
    "steps": "Not computable.",
    "expected": "No numeric result can be stated honestly."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Football Results and Determining the Probability of a Draw", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/0266476022014260", "doi": "10.1080/0266476022014260", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\text{ER} = \\frac{\\lambda_{\\text{draw}}}{\\lambda_{\\text{home}} + \\lambda_{\\text{away}}} = \\frac{P(D)}{P(H) + P(A)}",
    "formula_name": "Equalizer Risk (ER)"
  },
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{No documentary original formula or name-to-definition mapping is provided for } I_{13}.",
    "formula_name": "Equalizer Risk"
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
      "qwen/qwen3.7-flash": "\\text{er}=frac{lambda_{\\text{draw}}}{lambda_{\\text{home}}+lambda_{\\text{away}}}=frac{p(d)}{p(h)+p(a)}",
      "anthropic/claude-haiku-5.5": "\\text{nodocumentaryoriginalformulaorname-to-definitionmappingisprovidedfor}i_{13}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "er",
        "p(a)",
        "p(d)",
        "p(h)"
      ],
      "anthropic/claude-haiku-5.5": [
        "p_{\\text{draw}}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/0266476022014260",
        "authors",
        "doi",
        "https://doi.org/10.1080/0266476022014260",
        "modelingfootballresultsanddeterminingtheprobabilityofadraw",
        "pollardr.",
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
      "qwen/qwen3.7-flash": "ER = 0.818. This indicates that for every 100 decisive games, there are ~82 draws.",
      "anthropic/claude-haiku-5.5": "No numeric result can be stated honestly."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


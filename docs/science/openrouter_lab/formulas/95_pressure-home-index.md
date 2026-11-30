# 95 — Pressure Home Index

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{Name catalogued as ``Pressure Home Index''; no documentary formula supplied. No equation can be asserted.}
$$

## Derivation

\text{Any index named ``home pressure'' would need an explicit definition, e.g. } I = f(\text{inputs}) \text{; none is documented here, so no derivation is given.}

## Variables

```json
[
  {
    "name": "I",
    "meaning": "index value (undefined in source)",
    "unit": "undefined"
  }
]
```

## Theoretical algorithm

- 1. Obtain the documentary definition of the index and its inputs.
- 2. Check units, normalization and range of the index.
- 3. Only then derive and validate the functional form.

## Numeric examples

```json
[
  {
    "setup": "Not applicable: formula unresolved.",
    "steps": "None.",
    "expected": "No numeric result can be stated."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals (xG) Models for Soccer: Methods, Applications, and Predictions", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Carlin, J., & McGarry, T.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/10691898.2017.1363251", "doi": "10.1080/10691898.2017.1363251", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Index Numbers: Theory and Applications (reference for general index construction only)", "doi": "", "status": "pending_verification"}
- {"title": "W. Diewert and A. Nakamura (eds.)", "doi": "", "status": "pending_verification"}
- {"title": "UNRESOLVED", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Name catalogued as ``Pressure Home Index''; no documentary formula supplied. No equation can be asserted.}",
    "formula_name": "Pressure Home Index"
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
      "qwen/qwen3.7-flash": "\\text{phi}_t=frac{sum_{i=1}^{n_t}w_i\\cdot\\mathbb{i}(\\text{event}_i\\in\\mathcal{e}_{\\text{adv}})}{n_t+lambda}",
      "anthropic/claude-haiku-5.5": "\\text{namecataloguedas``pressurehomeindex''nodocumentaryformulasupplied.noequationcanbeasserted.}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "e_i",
        "lambda",
        "n_t",
        "phi_t",
        "w_i"
      ],
      "anthropic/claude-haiku-5.5": [
        "i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/10691898.2017.1363251",
        "authors",
        "carlinj.&mcgarryt.",
        "doi",
        "expectedgoals(xg)modelsforsoccer:methodsapplicationsandpredictions",
        "https://www.tandfonline.com/doi/full/10.1080/10691898.2017.1363251",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "authors",
        "doi",
        "indexnumbers:theoryandapplications(referenceforgeneralindexconstructiononly)",
        "title",
        "unresolved",
        "url",
        "w.diewertanda.nakamura(eds.)",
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
      "qwen/qwen3.7-flash": "PHI = 0.035",
      "anthropic/claude-haiku-5.5": "No numeric result can be stated."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


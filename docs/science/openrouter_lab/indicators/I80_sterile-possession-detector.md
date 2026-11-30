# I80 — Sterile Possession Detector

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
UNRESOLVED — no documentary original formula or definition has been supplied for 'Sterile Possession Detector' in the FUTODDS catalogue. The slot is catalogued (technical_status: CATALOGUED) but no equation, derivation or algorithm text is attached to the name.
$$

## Derivation

Not derivable. Any formula offered here would be a guess presented as fact, which the mandate forbids. Interpretive candidate only (see open_questions): a possession-share style indicator of the form P_t = \frac{\text{poss}_{\text{team}}}{\text{poss}_{\text{team}}+\text{poss}_{\text{opp}}} computed over a window, with 'sterile' presumably referring to possession episodes that end without a shot. This is a documented interpretation of the name only, not a sourced formula.

## Variables

```json
[
  {
    "name": "poss_team",
    "meaning": "Time in possession of focal team within window (interpretive)",
    "unit": "seconds"
  },
  {
    "name": "poss_opp",
    "meaning": "Time in possession of opponent within window (interpretive)",
    "unit": "seconds"
  }
]
```

## Theoretical algorithm

- 1. UNRESOLVED: the algorithm cannot be specified without the original definition of 'sterile' and of the possession episode boundary.
- 2. Open question must be answered by the originating document before any algorithm is stated.

## Numeric examples

```json
[
  {
    "setup": "Not provided — no definition to instantiate.",
    "steps": "UNRESOLVED",
    "expected": "UNRESOLVED"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Possession-based metrics in football analytics (general background; not the source of I80)", "authors": "UNKNOWN", "year": 0, "doi": "UNKNOWN", "url": "UNKNOWN", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "UNRESOLVED — no documentary original formula or definition has been supplied for 'Sterile Possession Detector' in the FUTODDS catalogue. The slot is catalogued (technical_status: CATALOGUED) but no equation, derivation or algorithm text is attached to the name.",
    "formula_name": "Sterile Possession Detector"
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
      "qwen/qwen3.7-flash": "$$s_p(t)=1-frac{h(o_t\\midp_t)}{h_{\\max}}$$",
      "anthropic/claude-haiku-5.5": "unresolved-nodocumentaryoriginalformulaordefinitionhasbeensuppliedfor'sterilepossessiondetector'inthefutoddscatalogue.theslotiscatalogued(technical_status:catalogued)butnoequationderivationoralgorithmtextisattachedtothename."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathcal{o}",
        "h(o_t\\midp_t)",
        "h_{\\max}",
        "s_p"
      ],
      "anthropic/claude-haiku-5.5": [
        "poss_opp",
        "poss_team"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "anthropic/claude-haiku-5.5": [
        "unknown"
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
      "qwen/qwen3.7-flash": "S_P ≈ 0.52 (mod",
      "anthropic/claude-haiku-5.5": "UNRESOLVED"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


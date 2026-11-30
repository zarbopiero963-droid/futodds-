# I14 — Next Goal Bias

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{No documentary original formula or name-to-definition mapping is provided for } I_{14}.
$$

## Derivation

\text{Not derivable from the supplied material. The batch entry only states name = ``Next Goal Bias'' and technical\_status = CATALOGUED. No explicit form is documented, so none is asserted here.}

## Variables

```json
[
  {
    "name": "b_{\\text{next}}",
    "meaning": "Hypothetical directional bias toward the next scoring team (only if a model is later documented)",
    "unit": "dimensionless (scale to be defined)"
  }
]
```

## Theoretical algorithm

- 1. Obtain the documentary original definition of Next Goal Bias.
- 2. Map the definition to explicit variables, units, and output range.
- 3. Derive properties only from the mapped form, and test internal consistency against a stated probabilistic model.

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
- {"title": "The Timing of Goals in Soccer: A Statistical Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Feldman G., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11009-018-9638-5", "doi": "10.1007/s11009-018-9638-5", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{No documentary original formula or name-to-definition mapping is provided for } I_{14}.",
    "formula_name": "Next Goal Bias"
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
      "qwen/qwen3.7-flash": "\\text{ngb}_{t}=frac{lambda_{\\text{next}}(t)}{lambda_{\\text{total}}(t)}=frac{mu_{\\text{scored}}(t)\\cdote^{-mu_{\\text{scored}}(t)}}{mu_{\\text{scored}}(t)+mu_{\\text{conceded}}(t)}",
      "anthropic/claude-haiku-5.5": "\\text{nodocumentaryoriginalformulaorname-to-definitionmappingisprovidedfor}i_{14}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\deltat$",
        "$lambda_{\\text{next}}$",
        "$lambda_{\\text{total}}$",
        "ngb"
      ],
      "anthropic/claude-haiku-5.5": [
        "b_{\\text{next}}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11009-018-9638-5",
        "authors",
        "doi",
        "feldmang.etal.",
        "https://doi.org/10.1007/s11009-018-9638-5",
        "thetimingofgoalsinsoccer:astatisticalanalysis",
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
      "qwen/qwen3.7-flash": "NGB = 0.15. The team/match has a 25% higher propensity for immediate secondary goals than the league average.",
      "anthropic/claude-haiku-5.5": "No numeric result can be stated honestly."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


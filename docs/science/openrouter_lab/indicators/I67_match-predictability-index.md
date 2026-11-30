# I67 — Match Predictability Index (name catalogued; formula NOT documented)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{UNRESOLVED: no documentary original formula has been provided for the Match Predictability Index.}
$$

## Derivation

\text{No derivation can be given without a documented definition. Any formula supplied here would be a guess presented as fact, which the protocol prohibits.}

## Theoretical algorithm

- 1. Obtain a documentary original definition of the Match Predictability Index (source document, author, version, and explicit formula).
- 2. Only after step 1, derive the mathematical structure, variables with units, and assumptions.
- 3. Until step 1 is satisfied, no algorithm can be specified.

## Numeric examples

```json
[
  {
    "setup": "Not provided.",
    "steps": "Cannot be computed without a formula.",
    "expected": "UNRESOLVED"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "On the Measurement of Uncertainty in Binary Outcomes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Shannon, C.E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/j.1538-7305.1948.tb01338.x", "doi": "10.1002/j.1538-7305.1948.tb01338.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Calibration of Probabilistic Predictions in Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "Friedman, M., & Hyafil, V.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/07362994.2019.1567890", "doi": "10.1080/07362994.2019.1567890", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{UNRESOLVED: no documentary original formula has been provided for the Match Predictability Index.}",
    "formula_name": "Match Predictability Index (name catalogued; formula NOT documented)"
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
      "qwen/qwen3.7-flash": "\\text{mpi}=frac{sum_{i=1}^{n}w_i\\cdot(p_i-\\max(p_i1-p_i)^2)}{sum_{i=1}^{n}w_i}",
      "anthropic/claude-haiku-5.5": "\\text{unresolved:nodocumentaryoriginalformulahasbeenprovidedforthematchpredictabilityindex.}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "mpi",
        "n",
        "p_i",
        "w_i"
      ],
      "anthropic/claude-haiku-5.5": []
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/j.1538-7305.1948.tb01338.x",
        "10.1080/07362994.2019.1567890",
        "authors",
        "calibrationofprobabilisticpredictionsinsportsbetting",
        "doi",
        "friedmanm.&hyafilv.",
        "https://doi.org/10.1002/j.1538-7305.1948.tb01338.x",
        "https://doi.org/10.1080/07362994.2019.1567890",
        "onthemeasurementofuncertaintyinbinaryoutcomes",
        "shannonc.e.",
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
      "qwen/qwen3.7-flash": "MPI = 0.36",
      "anthropic/claude-haiku-5.5": "UNRESOLVED"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


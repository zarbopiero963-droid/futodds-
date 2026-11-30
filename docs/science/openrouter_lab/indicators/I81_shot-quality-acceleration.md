# I81 — Shot Quality Acceleration

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
UNRESOLVED — no documentary original formula has been supplied for 'Shot Quality Acceleration'. Only the catalogue name and status are given.
$$

## Derivation

Not derivable from the supplied material. The name suggests a time-derivative of a shot-quality quantity q(t) (e.g., xG per shot), i.e. a candidate form \dot{q}(t)=\frac{dq}{dt} or a discrete difference \Delta q_k = q_k - q_{k-1} over successive shots. This is interpretation of the name only and is not attributed to any source or vendor.

## Variables

```json
[
  {
    "name": "q_k",
    "meaning": "Shot quality value of the k-th shot (interpretive; e.g., xG)",
    "unit": "dimensionless probability in [0,1]"
  },
  {
    "name": "t_k",
    "meaning": "Timestamp of the k-th shot (interpretive)",
    "unit": "seconds"
  }
]
```

## Theoretical algorithm

- 1. UNRESOLVED: the underlying shot-quality metric q(t) is not defined in the batch.
- 2. Once q(t) is fixed, the acceleration operator (first or second difference/derivative) must be specified by the originating document.

## Numeric examples

```json
[
  {
    "setup": "Not provided — no metric q(t) or operator defined.",
    "steps": "UNRESOLVED",
    "expected": "UNRESOLVED"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: A Statistical Method for Evaluating Shot Quality", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Andrew Silverman", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.statsbomb.com/wp-content/uploads/2016/05/Expected-Goals.pdf", "doi": "", "status": "pending_verification"}
- {"title": "The Physics of Soccer: Modeling Shot Probability", "doi": "", "status": "pending_verification"}
- {"title": "Reep, C., & Lewis, B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02640417700030011", "doi": "10.1080/02640417700030011", "status": "pending_verification"}
- {"title": "Expected goals (xG) model background (general; not the source of I81)", "authors": "UNKNOWN", "year": 0, "doi": "UNKNOWN", "url": "UNKNOWN", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "UNRESOLVED — no documentary original formula has been supplied for 'Shot Quality Acceleration'. Only the catalogue name and status are given.",
    "formula_name": "Shot Quality Acceleration"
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
      "qwen/qwen3.7-flash": "\\text{sqa}_t=frac{d}{dt}(\\mathbb{e}[xg|\\mathcal{h}_t])\\approxfrac{xg_t-xg_{t-\\deltat}}{\\deltat}",
      "anthropic/claude-haiku-5.5": "unresolved-nodocumentaryoriginalformulahasbeensuppliedfor'shotqualityacceleration'.onlythecataloguenameandstatusaregiven."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\deltat",
        "q_i",
        "t",
        "w_i",
        "xg"
      ],
      "anthropic/claude-haiku-5.5": [
        "q_k",
        "t_k"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/02640417700030011",
        "andrewsilverman",
        "authors",
        "doi",
        "expectedgoals:astatisticalmethodforevaluatingshotquality",
        "https://www.statsbomb.com/wp-content/uploads/2016/05/expected-goals.pdf",
        "https://www.tandfonline.com/doi/abs/10.1080/02640417700030011",
        "reepc.&lewisb.",
        "thephysicsofsoccer:modelingshotprobability",
        "title",
        "url",
        "year"
      ],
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
      "qwen/qwen3.7-flash": "Positive acceleration of 0.02 indicates increasing offensive threat.",
      "anthropic/claude-haiku-5.5": "UNRESOLVED"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


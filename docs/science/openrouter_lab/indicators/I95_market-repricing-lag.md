# I95 — Market Repricing Lag

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{No documentary original formula supplied for slot I95.}\quad\text{Candidate (interpretation only):}\quad \Lambda_t \equiv \tau^{*}_t = \inf\{\tau \ge 0 : |p^{\text{mkt}}_{t+\tau}-p^{\text{fair}}_{t}| \le \varepsilon\}
$$

## Derivation

\text{Interpretation sketch only. Let } p^{\text{fair}}_t \text{ be a model-implied probability at event time } t, \text{ and } p^{\text{mkt}}_s \text{ the observed market-implied probability. The lag is the first time at which the market price enters an } \varepsilon\text{-band around the fair value after the information shock at } t. \text{No derivation is authorised as a Futodds formula because no documentary definition was provided.}

## Variables

```json
[
  {
    "name": "p^{fair}_t",
    "meaning": "Model-implied fair probability after information arrival",
    "unit": "dimensionless probability in [0,1]"
  },
  {
    "name": "p^{mkt}_s",
    "meaning": "Market-implied probability at time s",
    "unit": "dimensionless probability in [0,1]"
  },
  {
    "name": "\\tau",
    "meaning": "Elapsed time since the information event",
    "unit": "seconds or minutes"
  },
  {
    "name": "\\varepsilon",
    "meaning": "Tolerance band for convergence",
    "unit": "probability units"
  }
]
```

## Theoretical algorithm

- 1. Obtain the documentary definition of the slot (name, formula, inputs) before any theoretical treatment.
- 2. Until supplied, record the slot as STILL_UNRESOLVED and do not infer a proprietary formula.

## Numeric examples

```json
[
  {
    "setup": "Illustrative only: p^{fair}=0.60, p^{mkt} jumps from 0.50 to 0.55 at t=0, tolerance eps=0.01.",
    "steps": "Lag is the first tau where |p^{mkt}_tau − 0.60| ≤ 0.01; the market must reach ≥0.59.",
    "expected": "Result depends entirely on the unsupplied price path; no certified value."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Measuring the informativeness of stock trades", "authors": ["Easley, D., Lopez de Prado, M., O'Hara, M."], "year": 2012, "doi": "10.1093/rfs/hhr146", "url": "https://doi.org/10.1093/rfs/hhr146", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The measurement of stock market efficiency", "authors": ["Garman, M. B."], "year": 1976, "doi": "10.1086/295857", "url": "https://doi.org/10.1086/295857", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Efficient Capital Markets: A Review of Theory and Empirical Work", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Fama, E. F.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2325486", "doi": "10.2307/2325486", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{No documentary original formula supplied for slot I95.}\\quad\\text{Candidate (interpretation only):}\\quad \\Lambda_t \\equiv \\tau^{*}_t = \\inf\\{\\tau \\ge 0 : |p^{\\text{mkt}}_{t+\\tau}-p^{\\text{fair}}_{t}| \\le \\varepsilon\\}",
    "formula_name": "Market Repricing Lag"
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
      "qwen/qwen3.7-flash": "\\tau_{lag}=frac{\\ln2}{\\theta}\\quad\\text{where}\\theta\\text{solves}frac{d\\epsilon_t}{dt}=-\\theta\\epsilon_t+sigma\\xi_t",
      "anthropic/claude-haiku-5.5": "\\text{nodocumentaryoriginalformulasuppliedforsloti95.}\\quad\\text{candidate(interpretationonly):}\\quadlambda_t\\equiv\\tau^{*}_t=\\inf\\{\\tau\\ge0:|p^{\\text{mkt}}_{t+\\tau}-p^{\\text{fair}}_{t}|\\le\\varepsilon\\}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\epsilon_t",
        "\\tau_{lag}",
        "\\theta",
        "\\xi_t",
        "sigma"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\tau",
        "\\varepsilon",
        "p^{fair}_t",
        "p^{mkt}_s"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1086/295857",
        "10.1093/rfs/hhr146"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.2307/2325486",
        "authors",
        "doi",
        "efficientcapitalmarkets:areviewoftheoryandempiricalwork",
        "famae.f.",
        "https://doi.org/10.2307/2325486",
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
      "qwen/qwen3.7-flash": "Market Repricing Lag = 135 seconds. Prices take roughly 2.25 minutes to recover half of a shock.",
      "anthropic/claude-haiku-5.5": "Result depends entirely on the unsupplied price path; no certified value."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


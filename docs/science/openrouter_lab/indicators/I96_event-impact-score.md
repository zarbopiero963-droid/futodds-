# I96 — Event Impact Score

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{No documentary original formula supplied for slot I96.}\quad\text{Candidate (interpretation only):}\quad S_e = \frac{\Delta p_e}{\sigma_p}, \quad \Delta p_e = p^{\text{post}}_e - p^{\text{pre}}_e
$$

## Derivation

\text{Interpretation sketch only. A standardised event impact is the abnormal price move } \Delta p_e \text{ divided by a volatility scale } \sigma_p \text{ estimated from a pre-event window, yielding a dimensionless z-type score. This mirrors the abnormal-return standardisation used in event studies: } AR_{e,t} = R_{e,t} - E[R_{e,t}],\quad t_e = \frac{\overline{AR}}{\hat{\sigma}_{AR}/\sqrt{N}}. \text{ No Futodds-specific form is asserted.}

## Variables

```json
[
  {
    "name": "p^{pre}_e",
    "meaning": "Market-implied probability immediately before event e",
    "unit": "probability in [0,1]"
  },
  {
    "name": "p^{post}_e",
    "meaning": "Market-implied probability after the event settles",
    "unit": "probability in [0,1]"
  },
  {
    "name": "\\Delta p_e",
    "meaning": "Signed probability jump caused by event e",
    "unit": "probability units"
  },
  {
    "name": "\\sigma_p",
    "meaning": "Pre-event volatility scale of the probability series",
    "unit": "probability units"
  },
  {
    "name": "S_e",
    "meaning": "Standardised event impact score",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Obtain the documentary definition of the slot before any theoretical treatment.
- 2. Until supplied, record the slot as STILL_UNRESOLVED and do not present the candidate form as the FUTODDS formula.

## Numeric examples

```json
[
  {
    "setup": "Interpretation only: p^{pre}=0.40, p^{post}=0.52, so Delta p=0.12; sigma_p=0.04.",
    "steps": "S = 0.12 / 0.04 = 3.0.",
    "expected": "A 3-sigma move under the candidate form; not a certified FUTODDS value."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals (xG): How Wrong Are We?", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Barrett, J., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/1750984X.2019.1696888", "doi": "10.1080/1750984X.2019.1696888", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Event Studies in Economics and Finance", "doi": "", "status": "pending_verification"}
- {"title": "MacKinlay, A. C.", "doi": "", "status": "pending_verification"}
- {"title": "10.1257/jel.35.1.13", "doi": "10.1257/jel.35.1.13", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{No documentary original formula supplied for slot I96.}\\quad\\text{Candidate (interpretation only):}\\quad S_e = \\frac{\\Delta p_e}{\\sigma_p}, \\quad \\Delta p_e = p^{\\text{post}}_e - p^{\\text{pre}}_e",
    "formula_name": "Event Impact Score"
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
      "qwen/qwen3.7-flash": "\\text{eis}(e)=sigma(e)\\cdot(frac{p_{\\text{post}}(g|e)-p_{\\text{pre}}(g)}{p_{\\text{pre}}(g)(1-p_{\\text{pre}}(g))})",
      "anthropic/claude-haiku-5.5": "\\text{nodocumentaryoriginalformulasuppliedforsloti96.}\\quad\\text{candidate(interpretationonly):}\\quads_e=frac{\\deltap_e}{sigma_p}\\quad\\deltap_e=p^{\\text{post}}_e-p^{\\text{pre}}_e"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "eis(e)",
        "p_post(g|e)",
        "p_pre(g)",
        "sigma(e)"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\deltap_e",
        "p^{post}_e",
        "p^{pre}_e",
        "s_e",
        "sigma_p"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/1750984x.2019.1696888",
        "authors",
        "barrettj.etal.",
        "doi",
        "expectedgoals(xg):howwrongarewe?",
        "https://doi.org/10.1080/1750984x.2019.1696888",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1257/jel.35.1.13",
        "authors",
        "doi",
        "eventstudiesineconomicsandfinance",
        "https://doi.org/10.1257/jel.35.1.13",
        "mackinlaya.c.",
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
      "qwen/qwen3.7-flash": "EIS ≈ 1.66",
      "anthropic/claude-haiku-5.5": "A 3-sigma move under the candidate form; not a certified FUTODDS value."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


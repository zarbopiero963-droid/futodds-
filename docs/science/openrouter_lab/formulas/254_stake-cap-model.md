# 254 — Stake Cap Model

- Family: `MATH_CALCULATION`
- Category: Money Management e matematica del rischio
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
s_{\text{final}} = \min\!\left(s_{\text{raw}},\; c_{\max}\cdot B\right)
$$

## Derivation

A stake cap is a deterministic clipping operator applied after any sizing rule. Given a raw stake s_raw produced by a sizing formula (for example f_lambda times bankroll B) and a cap expressed as a fraction c_max of bankroll, the constrained stake is the minimum of the two. This is a projection onto the feasible set {s : 0 <= s <= c_max B}. Because the operator is piecewise linear and non-smooth at the boundary, it preserves the sign and monotonicity of the raw rule but truncates tail exposure, bounding the maximum loss per bet by c_max B times the loss ratio. No standard optimality result from the literature is attributed to this specific form in this card; the name and the precise definition are not documented in a verifiable original source supplied to this batch.

## Variables

```json
[
  {
    "name": "s_raw",
    "meaning": "Unconstrained stake from the upstream sizing rule",
    "unit": "currency units"
  },
  {
    "name": "s_final",
    "meaning": "Stake after applying the cap",
    "unit": "currency units"
  },
  {
    "name": "c_max",
    "meaning": "Maximum allowed fraction of bankroll per bet",
    "unit": "dimensionless (0 to 1)"
  },
  {
    "name": "B",
    "meaning": "Current bankroll",
    "unit": "currency units"
  }
]
```

## Theoretical algorithm

- 1. Compute s_raw from the upstream rule.
- 2. Compute the cap value c_max * B.
- 3. Set s_final = min(s_raw, c_max * B).

## Numeric examples

```json
[
  {
    "setup": "B = 1000, s_raw = 60, c_max = 0.05.",
    "steps": "cap = 0.05*1000 = 50; s_final = min(60, 50) = 50.",
    "expected": "Stake is capped at 50 (5% of bankroll)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Kelly Criterion in Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Ziemba, William T.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4419-6115-0", "doi": "10.1007/978-1-4419-6115-0", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "s_{\\text{final}} = \\min\\!\\left(s_{\\text{raw}},\\; c_{\\max}\\cdot B\\right)",
    "formula_name": "Stake Cap Model"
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
      "qwen/qwen3.7-flash": "s^*=\\min(f^*\\cdotbc_{max})",
      "anthropic/claude-haiku-5.5": "s_{\\text{final}}=\\min\\!(s_{\\text{raw}}\\c_{\\max}\\cdotb)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "b",
        "c_{max}",
        "f^*",
        "s^*"
      ],
      "anthropic/claude-haiku-5.5": [
        "b",
        "c_max",
        "s_final",
        "s_raw"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4419-6115-0",
        "authors",
        "doi",
        "https://doi.org/10.1007/978-1-4419-6115-0",
        "thekellycriterioninsportsbetting",
        "title",
        "url",
        "year",
        "ziembawilliamt."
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
      "qwen/qwen3.7-flash": "Stake = $2,000. Note: The bettor is leaving $3,000 of potential value on the table due to the cap.",
      "anthropic/claude-haiku-5.5": "Stake is capped at 50 (5% of bankroll)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


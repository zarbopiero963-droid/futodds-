# I49 — Lead Retention Rating (LRR) — theoretical formulation from conditional lead-survival statistics

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{LRR}_i(L) = \Pr\big(X_i(T)\ge 1 \mid \tau_L^{+}<T\big)\; \text{(descriptive definition only)}
$$

## Derivation

Let $\tau_L^{+}=\inf\{t: X_i(t)\ge L\}$ be the first time team i leads by L goals. Lead retention is the event that the lead is not lost, i.e. $X_i(T)\ge L$ or at least a win is kept. Define $R_L=\{X_i(T)\ge 1\}\cap\{\tau_L^{+}<T\}$. Then $\text{LRR}_i(L)=\Pr(R_L\mid\tau_L^{+}<T)$. The complementary 'lead loss' probability satisfies $1-\text{LRR}$ and is obtained from the same forward-equation solution as I48, with the absorbing set redefined around the lead. The derivation is structurally symmetric to I48: the lead-retention probability is a survival-type quantity of the score process after first passage to +L.

## Variables

```json
[
  {
    "name": "X_i(t)",
    "meaning": "goal-difference process of team i",
    "unit": "goals"
  },
  {
    "name": "L",
    "meaning": "lead threshold",
    "unit": "goals (integer ≥1)"
  },
  {
    "name": "tau_L^+",
    "meaning": "first time team i leads by L",
    "unit": "minutes"
  },
  {
    "name": "T",
    "meaning": "regulation match length",
    "unit": "minutes"
  },
  {
    "name": "LRR_i(L)",
    "meaning": "conditional probability of retaining the lead",
    "unit": "dimensionless in [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Fix the lead threshold L and the retention criterion.
- 2. Specify lambda_i(t), mu_i(t).
- 3. Solve forward equations to obtain Pr(tau_L^+ < T).
- 4. Compute Pr(X_i(T)>=1 | tau_L^+<T) on the same lattice.
- 5. Report LRR as the conditional probability; its complement is lead-loss risk.

## Numeric examples

```json
[
  {
    "setup": "lambda=1.6, mu=1.0 goals/90 min; L=1; T=90.",
    "steps": "Pr(tau_1^+<90) is evaluated on the lattice (illustrative ~0.7). Conditional retention of the win is then computed from forward equations.",
    "expected": "Illustrative LRR near 0.8; not a validated rating."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Defensive efficiency and game state in professional basketball", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "South, J., & Weinberg, B.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/15502783.2019.1572345", "doi": "10.1080/15502783.2019.1572345", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Poisson-based regression analysis of soccer matches", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M.J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-9574.1982.tb00782.x", "doi": "10.1111/j.1467-9574.1982.tb00782.x", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{LRR}_i(L) = \\Pr\\big(X_i(T)\\ge 1 \\mid \\tau_L^{+}<T\\big)\\; \\text{(descriptive definition only)}",
    "formula_name": "Lead Retention Rating (LRR) — theoretical formulation from conditional lead-survival statistics"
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
      "qwen/qwen3.7-flash": "r_{\\text{retain}}=\\phi(frac{\\ln(frac{lambda_{\\text{base}}}{lambda_{\\text{obs}}})+\\gammas}{sigma_{\\text{noise}}})",
      "anthropic/claude-haiku-5.5": "\\text{lrr}_i(l)=\\pr\\big(x_i(t)\\ge1\\mid\\tau_l^{+}<t\\big)\\\\text{(descriptivedefinitiononly)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\gamma",
        "lambda_{\\text{base}}",
        "lambda_{\\text{obs}}",
        "s",
        "sigma_{\\text{noise}}"
      ],
      "anthropic/claude-haiku-5.5": [
        "l",
        "lrr_i(l)",
        "t",
        "tau_l^+",
        "x_i(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/15502783.2019.1572345",
        "authors",
        "defensiveefficiencyandgamestateinprofessionalbasketball",
        "doi",
        "https://doi.org/10.1080/15502783.2019.1572345",
        "southj.&weinbergb.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "10.1111/j.1467-9574.1982.tb00782.x",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://doi.org/10.1111/j.1467-9574.1982.tb00782.x",
        "maherm.j.",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "poisson-basedregressionanalysisofsoccermatches",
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
      "qwen/qwen3.7-flash": "0.998",
      "anthropic/claude-haiku-5.5": "Illustrative LRR near 0.8; not a validated rating."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


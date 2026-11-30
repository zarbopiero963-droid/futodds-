# I48 — Comeback Ability Rating (CAR) — theoretical formulation from conditional score-process statistics

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{CAR}_i = \Pr\big(\text{team } i \text{ obtains} \ge 1 \text{ point or goal-difference} \ge 0 \mid \text{trailing at some } t_0\big)\; \text{(descriptive definition only)}
$$

## Derivation

The catalogued name 'Comeback Ability Rating' has no documentary original formula in the sources available to this consultant. The only mathematically well-defined candidate consistent with the name is the conditional probability of recovery given a deficit. Let $X_i(t)$ denote team $i$'s goal difference process on $[0,T]$, with $X_i(0)=0$. Define the first-passage time to a deficit $D\ge 1$: $\tau_D=\inf\{t: X_i(t)\le -D\}$. A comeback event is $C_D=\{X_i(T)\ge 0\}\cap\{\tau_D<T\}$. Then $\text{CAR}_i(D)=\Pr(C_D\mid\tau_D<T)$. Under an independent Poisson goal model with rates $\lambda_i(t),\mu_i(t)$ for scoring and conceding, the process is a difference of two independent counting processes; $\tau_D$ and the post-deficit increment are computable by Kolmogorov forward equations on the lattice of score states. This is a derivation of a *candidate* quantity, not of any vendor formula.

## Variables

```json
[
  {
    "name": "X_i(t)",
    "meaning": "goal-difference process of team i",
    "unit": "goals"
  },
  {
    "name": "D",
    "meaning": "deficit threshold defining trailing state",
    "unit": "goals (integer ≥1)"
  },
  {
    "name": "tau_D",
    "meaning": "first time team i is trailing by D",
    "unit": "minutes"
  },
  {
    "name": "T",
    "meaning": "regulation match length",
    "unit": "minutes (typically 90)"
  },
  {
    "name": "CAR_i(D)",
    "meaning": "conditional recovery probability",
    "unit": "dimensionless in [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Fix a definition of trailing (deficit D) and of comeback (final goal difference ≥ 0 or ≥ 1 point).
- 2. Specify goal-intensity functions lambda_i(t), mu_i(t) from a pre-match model.
- 3. Solve Kolmogorov forward equations for the score-state distribution to obtain Pr(tau_D < T).
- 4. Compute the post-deficit conditional distribution of final difference.
- 5. Report CAR_i(D) as the ratio in step 4 divided by step 3.

## Numeric examples

```json
[
  {
    "setup": "lambda=1.4, mu=1.1 goals/90 min, constant; D=1; T=90; ignore red cards.",
    "steps": "Difference rate r=lambda-mu=0.3 is not directly used; by independent Poisson structure the conditional probabilities are evaluated numerically on the score lattice. Illustrative only: with pre-match intensities one obtains Pr(tau_1<90) of roughly 0.6 and conditional recovery near 0.3.",
    "expected": "Illustrative CAR of order 0.3; not a validated rating."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling the dynamics of football matches using a bivariate Poisson model", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karl, M., Bornn, L., & Blazquez, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/08038198.2017.1313888", "doi": "10.1080/08038198.2017.1313888", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Dynamic modelling of football match results and the ability of betting markets", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Robinson, M.E.", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{CAR}_i = \\Pr\\big(\\text{team } i \\text{ obtains} \\ge 1 \\text{ point or goal-difference} \\ge 0 \\mid \\text{trailing at some } t_0\\big)\\; \\text{(descriptive definition only)}",
    "formula_name": "Comeback Ability Rating (CAR) — theoretical formulation from conditional score-process statistics"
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
      "qwen/qwen3.7-flash": "r_{\\text{comeback}}=frac{\\mathbb{e}[g\\midd<0]}{\\mathbb{e}[g\\midd\\geq0]}\\cdot(1+\\alpha\\cdotfrac{t_{\\text{rem}}}{t})",
      "anthropic/claude-haiku-5.5": "\\text{car}_i=\\pr\\big(\\text{team}i\\text{obtains}\\ge1\\text{pointorgoal-difference}\\ge0\\mid\\text{trailingatsome}t_0\\big)\\\\text{(descriptivedefinitiononly)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha",
        "d",
        "g",
        "t",
        "t_rem"
      ],
      "anthropic/claude-haiku-5.5": [
        "car_i(d)",
        "d",
        "t",
        "tau_d",
        "x_i(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/08038198.2017.1313888",
        "authors",
        "doi",
        "https://doi.org/10.1080/08038198.2017.1313888",
        "karlm.bornnl.&blazquezj.",
        "modellingthedynamicsoffootballmatchesusingabivariatepoissonmodel",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "authors",
        "dixonm.j.coless.g.",
        "dixonm.j.robinsonm.e.",
        "doi",
        "dynamicmodellingoffootballmatchresultsandtheabilityofbettingmarkets",
        "https://doi.org/10.1111/1467-9876.00065",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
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
      "qwen/qwen3.7-flash": "0.656",
      "anthropic/claude-haiku-5.5": "Illustrative CAR of order 0.3; not a validated rating."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


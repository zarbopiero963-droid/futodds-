# 325 — Complementary Market Consistency (no-arbitrage and probability-sum coherence across complementary binary and multi-outcome markets)

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\sum_{k=1}^{n} \pi_k = 1+\sum_{k=1}^{n}\mathrm{overround}_k, \qquad \pi_k = \frac{1}{o_k}, \quad \mathrm{OR}=\sum_{k=1}^{n}\frac{1}{o_k}-1 \ge 0.
\qquad
\text{Complementarity: } \Pr(A)+\Pr(\bar A)=1 \;\Rightarrow\; \frac{1}{o_A}+\frac{1}{o_{\bar A}}\ge 1.
\qquad
\text{Consistency residual: } R=\sum_{\text{pairs }(A,B)}\big|\Pr_{\mathrm{impl}}(A\cup B)-\Pr_{\mathrm{impl}}(A)-\Pr_{\mathrm{impl}}(B)+\Pr_{\mathrm{impl}}(A\cap B)\big|.
$$

## Derivation

1) For a mutually exclusive, exhaustive set of outcomes {A_1,...,A_n} the true probabilities satisfy sum p_k = 1. 2) Quoted decimal odds o_k imply raw probabilities pi_k=1/o_k whose sum exceeds 1 by the overround. 3) Normalisation (proportional, Shin, or power method) maps pi_k to p_k with sum p_k=1. 4) For complementary markets (e.g. Over/Under a line L and the same total in a different market), inclusion-exclusion gives Pr(A cup B)=Pr(A)+Pr(B)-Pr(A cap B). 5) Consistency across markets requires that the implied probabilities of derived events (e.g. total goals >=3 derived from Over 2.5 combined with Over 3.5 cutoffs) respect the set-inclusion inequalities, which are linear constraints on the probability vector.

## Variables

```json
[
  {
    "name": "o_k",
    "meaning": "quoted decimal odds for outcome k",
    "unit": "decimal odds (dimensionless, >1)"
  },
  {
    "name": "pi_k",
    "meaning": "raw implied probability 1/o_k",
    "unit": "dimensionless"
  },
  {
    "name": "p_k",
    "meaning": "normalised (de-vigged) probability",
    "unit": "dimensionless"
  },
  {
    "name": "OR",
    "meaning": "overround (bookmaker margin)",
    "unit": "dimensionless"
  },
  {
    "name": "R",
    "meaning": "cross-market inclusion-exclusion residual",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. For each market, compute pi_k=1/o_k and overround OR.
- 2. Apply a de-vigging map (proportional: p_k=pi_k/sum pi; or Shin/power) to obtain p_k summing to 1.
- 3. Identify complementary pairs and derived events across markets.
- 4. For each pair, compute the inclusion-exclusion residual R using the de-vigged probabilities.
- 5. Check monotonicity: for nested events A subset B, require p(A)<=p(B).
- 6. Aggregate violations into a consistency score and flag those exceeding tau.
- 7. Report which constraint family (sum, complement, inclusion-exclusion, monotonicity) fails.

## Numeric examples

```json
[
  {
    "setup": "Two-way market Over 2.5 at o=1.90, Under 2.5 at o=1.95.",
    "steps": "pi_O=1/1.90=0.5263, pi_U=1/1.95=0.5128, sum=1.0391, OR=0.0391. Proportional de-vig: p_O=0.5263/1.0391=0.5065, p_U=0.4935.",
    "expected": "Normalised probabilities sum to 1; margin 3.91% is removed; R=0 for the single-market check."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Information Theory and Statistical Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Cover, T. M.", "doi": "", "status": "pending_verification"}
- {"title": "Thomas, J. A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/0471755726", "doi": "10.1002/0471755726", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Insider trading and market microstructure / Shin model of bookmaker pricing", "doi": "", "status": "pending_verification"}
- {"title": "Shin, H. S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1468-0084.1993.tb00768.x", "doi": "10.1111/j.1468-0084.1993.tb00768.x", "status": "pending_verification"}
- {"title": "Efficiency in betting markets: a survey and applications to football", "doi": "", "status": "pending_verification"}
- {"title": "Vaughan Williams, L., and Paton, D. (eds.)", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9485.00033", "doi": "10.1111/1467-9485.00033", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\mathcal{C}(\\mathbf{p}) = \\sum_{i=1}^{N} p_i \\ln\\left(\\frac{p_i}{q_i}\\right) + \\lambda \\cdot \\max\\left(0, \\sum_{i=1}^{N} q_i - 1\\right)^2",
    "formula_name": "Complementary Market Consistency (Shannon Entropy Distance)"
  },
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\sum_{k=1}^{n} \\pi_k = 1+\\sum_{k=1}^{n}\\mathrm{overround}_k, \\qquad \\pi_k = \\frac{1}{o_k}, \\quad \\mathrm{OR}=\\sum_{k=1}^{n}\\frac{1}{o_k}-1 \\ge 0.\n\\qquad\n\\text{Complementarity: } \\Pr(A)+\\Pr(\\bar A)=1 \\;\\Rightarrow\\; \\frac{1}{o_A}+\\frac{1}{o_{\\bar A}}\\ge 1.\n\\qquad\n\\text{Consistency residual: } R=\\sum_{\\text{pairs }(A,B)}\\big|\\Pr_{\\mathrm{impl}}(A\\cup B)-\\Pr_{\\mathrm{impl}}(A)-\\Pr_{\\mathrm{impl}}(B)+\\Pr_{\\mathrm{impl}}(A\\cap B)\\big|.",
    "formula_name": "Complementary Market Consistency (no-arbitrage and probability-sum coherence across complementary binary and multi-outcome markets)"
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
      "qwen/qwen3.7-flash": "\\mathcal{c}(\\mathbf{p})=sum_{i=1}^{n}p_i\\ln(frac{p_i}{q_i})+lambda\\cdot\\max(0sum_{i=1}^{n}q_i-1)^2",
      "anthropic/claude-haiku-5.5": "sum_{k=1}^{n}\\pi_k=1+sum_{k=1}^{n}\\mathrm{overround}_k\\qquad\\pi_k=frac{1}{o_k}\\quad\\mathrm{or}=sum_{k=1}^{n}frac{1}{o_k}-1\\ge0.\\qquad\\text{complementarity:}\\pr(a)+\\pr(\\bara)=1\\arrow\\frac{1}{o_a}+frac{1}{o_{\\bara}}\\ge1.\\qquad\\text{consistencyresidual:}r=sum_{\\text{pairs}(ab)}\\big|\\pr_{\\mathrm{impl}}(a\\cupb)-\\pr_{\\mathrm{impl}}(a)-\\pr_{\\mathrm{impl}}(b)+\\pr_{\\mathrm{impl}}(a\\capb)\\big|."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathbf{p}$",
        "$\\mathbf{q}$",
        "$lambda$",
        "$n$"
      ],
      "anthropic/claude-haiku-5.5": [
        "o_k",
        "or",
        "p_k",
        "pi_k",
        "r"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/0471755726",
        "authors",
        "covert.m.",
        "doi",
        "https://doi.org/10.1002/0471755726",
        "informationtheoryandstatisticallearning",
        "thomasj.a.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9485.00033",
        "10.1111/j.1468-0084.1993.tb00768.x",
        "authors",
        "doi",
        "efficiencyinbettingmarkets:asurveyandapplicationstofootball",
        "https://doi.org/10.1111/1467-9485.00033",
        "https://doi.org/10.1111/j.1468-0084.1993.tb00768.x",
        "insidertradingandmarketmicrostructure/shinmodelofbookmakerpricing",
        "shinh.s.",
        "title",
        "url",
        "vaughanwilliamsl.andpatond.(eds.)",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Consistency Score = 0",
      "anthropic/claude-haiku-5.5": "Normalised probabilities sum to 1; margin 3.91% is removed; R=0 for the single-market check."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


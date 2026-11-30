# PB12 — Handicap-Adjusted Outcome Probability via Skellam Distribution

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(\text{Handicap } h \text{ Covered}) = \sum_{k=\lfloor h \rfloor +1}^{\infty} \frac{e^{-(\lambda_h + \lambda_a)} (\lambda_h / \lambda_a)^{k/2} I_{|k|}(2\sqrt{\lambda_h \lambda_a})}{\text{normalization}} \\ \text{where } I_k \text{ is modified Bessel function of first kind}
$$

## Derivation

1. \text{Model goals scored by home (X) and away (Y) as independent Poisson: } X \sim \text{Pois}(\lambda_h), Y \sim \text{Pois}(\lambda_a) \\ 2. \text{Goal difference } D = X - Y \text{ follows Skellam distribution } \\ 3. \text{Probability home covers handicap } h: P(D > h) = \sum_{d=h+1}^{\infty} \text{Skellam}(d | \lambda_h, \lambda_a) \\ 4. \text{Skellam PMF: } f(d; \lambda_h, \lambda_a) = e^{-(\lambda_h + \lambda_a)} \left( \frac{\lambda_h}{\lambda_a} \right)^{d/2} I_{|d|}(2\sqrt{\lambda_h \lambda_a})

## Variables

```json
[
  {
    "name": "\\lambda_h",
    "meaning": "Home team goal scoring rate",
    "unit": "goals/match"
  },
  {
    "name": "\\lambda_a",
    "meaning": "Away team goal scoring rate",
    "unit": "goals/match"
  },
  {
    "name": "h",
    "meaning": "Handicap line (positive favors home)",
    "unit": "goals"
  },
  {
    "name": "D",
    "meaning": "Goal difference (home - away)",
    "unit": "goals"
  },
  {
    "name": "I_k",
    "meaning": "Modified Bessel function of first kind",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Estimate λ_h and λ_a using historical data or in-match observations
- 2. Determine handicap line h (e.g., -1.5 means home must win by ≥2 goals)
- 3. Compute Skellam PMF for all d > h using Bessel function evaluation
- 4. Sum probabilities: P(D > h) = Σ_{d=h+1}^{∞} f(d; λ_h, λ_a)
- 5. Apply continuity correction for half-integer handicaps (e.g., P(D > 1.5) = P(D ≥ 2))
- 6. Normalize probabilities across all handicap outcomes

## Numeric examples

```json
[
  {
    "setup": "λ_h = 1.8, λ_a = 1.2, h = -0.5 (away team given +0.5 goal handicap)",
    "steps": "Compute P(D > -0.5) = P(D ≥ 0) = P(home wins or draw) \\\\ Using Skellam: P(D=0)≈0.22, P(D≥1)≈0.58 → Total=0.80",
    "expected": "Home covers handicap (wins or draws) with 80% probability"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Skellam Distribution", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Scott, J.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00031305.2015.1038148", "doi": "10.1080/00031305.2015.1038148", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Methods for Sports: Tennis and Football", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-71773-9", "doi": "10.1007/978-0-387-71773-9", "status": "pending_verification"}
- {"title": "The Skellam distribution and its applications", "authors": "J. G. Skellam", "year": 1946, "doi": "10.2307/3006540", "url": "https://www.jstor.org/stable/3006540", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling association and scoring rates in football", "authors": "D. Dixon and S. Coles", "year": 1997, "doi": "10.1111/1467-985X.00095", "url": "https://doi.org/10.1111/1467-985X.00095", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bivariate Poisson and models for association in contingency tables", "authors": "J. Kocherlakota and K. Kocherlakota", "year": 1992, "doi": "10.1007/978-1-4899-2370-7", "url": "https://doi.org/10.1007/978-1-4899-2370-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A model for football scores and margins of victory", "authors": "A. Karlis and J. Ntzoufras", "year": 2003, "doi": "10.1007/s001840300160", "url": "https://doi.org/10.1007/s001840300160", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Skellam Distribution and Its Applications in Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D.; Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.2139/ssrn.1338157", "doi": "10.2139/ssrn.1338157", "status": "pending_verification"}
- {"title": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1338157", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664769723828", "doi": "10.1080/02664769723828", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{HPE: }\\\\\n\\begin{aligned}\n&\\text{Let }\\lambda_A,\\lambda_B\\\\\n&\\lambda_A = \\mu \\cdot \\exp\\big(\\beta (E_A - E_B)\\big)\\\\\n&\\lambda_B = \\mu \\cdot \\exp\\big(\\beta (E_B - E_A)\\big)\\\\\n&\\Delta = N_A - N_B\\\\\n&P(\\Delta = k) = e^{-(\\lambda_A+\\lambda_B)} \\sum_{j=0}^{\\infty} \\frac{\\lambda_A^{k+j} \\lambda_B^{j}}{(k+j)!\\, j!},\\\\\n&\\text{(Skellam distribution for integer score difference)}\\\\\n&\\text{Handicap H (integer or half-integer) applied to team A: }\\\\\n&P(\\text{A covers handicap }H) = P(\\Delta > H) + \\tfrac12 P(\\Delta = H)\\\\\n&\\text{If independent goal counts approximated by Poisson: } P(N_A=n)=e^{-\\lambda_A}\\frac{\\lambda_A^{n}}{n!},\\;P(N_B=m)=e^{-\\lambda_B}\\frac{\\lambda_B^{m}}{m!}.\\\\\n\\end{aligned}",
    "formula_name": "Handicap Probability Engine (HPE) — Poisson-Binomial/Skellam hybrid with Elo-based intensity priors"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(\\text{Handicap } h \\text{ Covered}) = \\sum_{k=\\lfloor h \\rfloor +1}^{\\infty} \\frac{e^{-(\\lambda_h + \\lambda_a)} (\\lambda_h / \\lambda_a)^{k/2} I_{|k|}(2\\sqrt{\\lambda_h \\lambda_a})}{\\text{normalization}} \\\\ \\text{where } I_k \\text{ is modified Bessel function of first kind}",
    "formula_name": "Handicap-Adjusted Outcome Probability via Skellam Distribution"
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
      "qwen/qwen3.7-flash": "p(\\text{handicap}_a>h)=sum_{k=0}^{\\infty}p(x_a=k+h)p(x_b=k)=sum_{k=0}^{\\infty}frac{mu_a^{k+h}e^{-mu_a}}{(k+h)!}frac{mu_b^ke^{-mu_b}}{k!}",
      "openai/gpt-5-mini": "\\text{hpe:}\\\\\\begin{aligned}&\\text{let}lambda_alambda_b\\\\&lambda_a=mu\\cdot\\exp\\big(\\beta(e_a-e_b)\\big)\\\\&lambda_b=mu\\cdot\\exp\\big(\\beta(e_b-e_a)\\big)\\\\&\\delta=n_a-n_b\\\\&p(\\delta=k)=e^{-(lambda_a+lambda_b)}sum_{j=0}^{\\infty}frac{lambda_a^{k+j}lambda_b^{j}}{(k+j)!\\j!}\\\\&\\text{(skellamdistributionforintegerscoredifference)}\\\\&\\text{handicaph(integerorhalf-integer)appliedtoteama:}\\\\&p(\\text{acovershandicap}h)=p(\\delta>h)+\\tfrac12p(\\delta=h)\\\\&\\text{ifindependentgoalcountsapproximatedbypoisson:}p(n_a=n)=e^{-lambda_a}frac{lambda_a^{n}}{n!}\\p(n_b=m)=e^{-lambda_b}frac{lambda_b^{m}}{m!}.\\\\\\end{aligned}",
      "deepseek/deepseek-r1-0528": "p(\\text{handicap}h\\text{covered})=sum_{k=\\lfloorh\\rfloor+1}^{\\infty}frac{e^{-(lambda_h+lambda_a)}(lambda_h/lambda_a)^{k/2}i_{|k|}(2\\sqrt{lambda_hlambda_a})}{\\text{normalization}}\\\\\\text{where}i_k\\text{ismodifiedbesselfunctionoffirstkind}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "d",
        "h",
        "mu_amu_b",
        "x_ax_b"
      ],
      "openai/gpt-5-mini": [
        "\\beta",
        "\\delta",
        "e_ae_b",
        "h",
        "i_{\\nu}(\\cdot)",
        "lambda_alambda_b",
        "mu",
        "n_an_b"
      ],
      "deepseek/deepseek-r1-0528": [
        "d",
        "h",
        "i_k",
        "lambda_a",
        "lambda_h"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-71773-9",
        "10.1080/00031305.2015.1038148",
        "authors",
        "doi",
        "https://doi.org/10.1007/978-0-387-71773-9",
        "https://doi.org/10.1080/00031305.2015.1038148",
        "pollardg.",
        "scottj.g.",
        "statisticalmethodsforsports:tennisandfootball",
        "theskellamdistribution",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4899-2370-7",
        "10.1007/s001840300160",
        "10.1111/1467-985x.00095",
        "10.2307/3006540"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1080/02664769723828",
        "10.2139/ssrn.1338157",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1080/02664769723828",
        "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1338157",
        "karlisd.ntzoufrasi.",
        "modellingassociationfootballscores",
        "theskellamdistributionanditsapplicationsinsportsbetting",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Handicap win probability $\\approx 48\\%$.",
      "openai/gpt-5-mini": "HPE outputs P(A covers 0) ~ 0.58, fair decimal odds ~ 1/0.58 = 1.72 before margin.",
      "deepseek/deepseek-r1-0528": "Home covers handicap (wins or draws) with 80% probability"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


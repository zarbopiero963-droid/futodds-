# 205 — Win-to-Nil Probability via Joint Poisson Scoreline Model

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
P(\text{WtN}_H) = P(X_H > 0,\; X_A = 0) = \left(1-e^{-\lambda_H}\right)e^{-\lambda_A}\quad\text{(independence)}
$$

## Derivation

Win-to-nil for H requires X_H \geq 1 and X_A = 0. Under conditional independence, P(X_H\geq 1, X_A=0) = P(X_H\geq1)\,P(X_A=0) = (1-e^{-\lambda_H})\,e^{-\lambda_A}. Under the Dixon–Coles correction, the joint cell (X_H=h, X_A=0) for h\geq1 is unchanged (correction only affects cells with h,a \leq 1), so the independence form is exact for h\geq2 and approximate for h=1. Correct computation: P(WtN_H)=\sum_{h=1}^{\infty} P(X_H=h)\,P(X_A=0\mid\cdot) = (1-e^{-\lambda_H})e^{-\lambda_A} + \text{correction}_{1,0}.

## Variables

```json
[
  {
    "name": "X_H, X_A",
    "meaning": "Goals scored by home and away teams in regulation time",
    "unit": "goals (count)"
  },
  {
    "name": "lambda_H, lambda_A",
    "meaning": "Expected goals of home and away teams",
    "unit": "goals"
  },
  {
    "name": "WtN_H",
    "meaning": "Event that home team wins while conceding zero",
    "unit": "probability (dimensionless)"
  }
]
```

## Theoretical algorithm

- 1. Obtain lambda_H and lambda_A from the fitted model for the fixture.
- 2. Compute P(X_H>=1) = 1 - exp(-lambda_H).
- 3. Compute P(X_A=0) = exp(-lambda_A).
- 4. Multiply to obtain the independence approximation to WtN_H.
- 5. Apply the Dixon–Coles correction to cell (1,0) if the low-score model is used.
- 6. Convert to fair odds 1/P for comparison with the market.

## Numeric examples

```json
[
  {
    "setup": "lambda_H = 1.8, lambda_A = 0.9.",
    "steps": "P(X_H>=1) = 1 - exp(-1.8) = 1 - 0.1653 = 0.8347. P(X_A=0) = exp(-0.9) = 0.4066. Product = 0.8347 * 0.4066 = 0.3394.",
    "expected": "WtN_H approximately 0.339, fair odds about 2.95."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "A Regression Model for Match Results in Football", "authors": "Maher, M.", "year": 1982, "doi": "10.1080/01621459.1982.10477855", "url": "https://www.tandfonline.com/doi/abs/10.1080/01621459.1982.10477855", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Betting Market", "authors": "Haugerud, R., et al.", "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Analysis of Multivariate Poisson Data for Football Scores", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/jae.738", "doi": "10.1002/jae.738", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "P(\\text{WtN}_H) = P(X_H > 0,\\; X_A = 0) = \\left(1-e^{-\\lambda_H}\\right)e^{-\\lambda_A}\\quad\\text{(independence)}",
    "formula_name": "Win-to-Nil Probability via Joint Poisson Scoreline Model"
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
      "qwen/qwen3.7-flash": "p(\\text{wtn}_i)=(1-e^{-lambda_i})e^{-mu_j}",
      "anthropic/claude-haiku-5.5": "p(\\text{wtn}_h)=p(x_h>0\\x_a=0)=(1-e^{-lambda_h})e^{-lambda_a}\\quad\\text{(independence)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda_i",
        "mu_j",
        "p(\\text{wtn}_i)"
      ],
      "anthropic/claude-haiku-5.5": [
        "lambda_hlambda_a",
        "wtn_h",
        "x_hx_a"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/01621459.1982.10477855",
        "modellingassociationfootballscoresandinefficienciesinthebettingmarket"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1002/jae.738",
        "10.1111/1467-9876.00065",
        "analysisofmultivariatepoissondataforfootballscores",
        "authors",
        "dixonm.j.&coless.g.",
        "doi",
        "https://doi.org/10.1002/jae.738",
        "https://doi.org/10.1111/1467-9876.00065",
        "karlisd.&ntzoufrasi.",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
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
      "qwen/qwen3.7-flash": "P \\approx 0.3491 (34.91%)",
      "anthropic/claude-haiku-5.5": "WtN_H approximately 0.339, fair odds about 2.95."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 204 — Clean Sheet Probability via Bivariate Poisson Goal Model (Dixon–Coles-type independence approximation)

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
P(\text{CS}_H) = P(X_A = 0) = \sum_{j=0}^{\infty} P(X_A=0 \mid \lambda_A)\,\mathbb{1}[\cdot] = e^{-\lambda_A}, \qquad \lambda_A = \alpha_A \,\beta_H \,\gamma_{\text{home}}
$$

## Derivation

Assume goals scored by team A, X_A, follow a Poisson process on [0,90] with rate \lambda_A. Then P(X_A=k)=\frac{\lambda_A^k e^{-\lambda_A}}{k!}. Setting k=0 gives P(X_A=0)=e^{-\lambda_A}. Clean sheet for home side H is the event X_A=0 (opponent scores zero). Under the Dixon–Coles (1997) factorisation, \lambda_A = \alpha_A\beta_H\gamma with attack strength \alpha_A, defence weakness \beta_H, and home advantage \gamma. Correlation between X_H and X_A is ignored in the independence approximation; the bivariate correction \tau(x_H,x_A) is applied only to low scores (0-0, 1-0, 0-1, 1-1). For the full 2-D case, P(X_H=h,X_A=a)=\tau_{h,a}\,P_H(h)P_A(a) with \tau_{0,0}=1-\lambda_H\lambda_A\rho, where \rho is a dependence parameter. Clean sheet marginal is unaffected at first order if \tau is applied to joint cells only when a=0 or h=0 — the correction modifies CS probability by O(\rho).

## Variables

```json
[
  {
    "name": "X_A",
    "meaning": "Number of goals scored by away team A in regulation time",
    "unit": "goals (count, dimensionless)"
  },
  {
    "name": "lambda_A",
    "meaning": "Expected goals of team A in the match",
    "unit": "goals"
  },
  {
    "name": "alpha_A",
    "meaning": "Attack strength of A relative to league mean",
    "unit": "dimensionless"
  },
  {
    "name": "beta_H",
    "meaning": "Defence weakness of H (opponent) relative to league mean",
    "unit": "dimensionless"
  },
  {
    "name": "gamma_home",
    "meaning": "Home advantage multiplier applied to H's attack",
    "unit": "dimensionless"
  },
  {
    "name": "rho",
    "meaning": "Low-score dependence parameter",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Estimate attack and defence parameters alpha, beta, gamma, rho by maximising the time-weighted log-likelihood of historical scorelines.
- 2. For fixture (H,A), compute lambda_H and lambda_A from the estimated parameters.
- 3. Compute the clean sheet probability for H as P(X_A=0)=exp(-lambda_A) and for A as P(X_H=0)=exp(-lambda_H).
- 4. Apply the low-score bivariate correction only if the Dixon–Coles adjustment is included; otherwise keep the independent Poisson marginal.
- 5. Convert to fair odds as 1/P and compare against market-implied probability for the value-free benchmark.

## Numeric examples

```json
[
  {
    "setup": "Home team H with lambda_A (away goal rate) = 0.9 goals, opponent defence adequate.",
    "steps": "P(X_A=0) = exp(-0.9) = 0.4066. Fair odds = 1/0.4066 = 2.46. For lambda_A = 1.4, P = exp(-1.4) = 0.2466, odds = 4.06.",
    "expected": "Clean sheet probability approximately 0.41 for lambda_A=0.9, and 0.25 for lambda_A=1.4."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Regression Models for Count Data in Sports", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karoll, J., & Czarnota, A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.1997.10474040", "doi": "10.1080/01621459.1997.10474040", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Two-Stage Model for Count Data in Football", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Analysis of Multivariate Poisson Data for Football Scores", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/jae.738", "doi": "10.1002/jae.738", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "P(\\text{CS}_H) = P(X_A = 0) = \\sum_{j=0}^{\\infty} P(X_A=0 \\mid \\lambda_A)\\,\\mathbb{1}[\\cdot] = e^{-\\lambda_A}, \\qquad \\lambda_A = \\alpha_A \\,\\beta_H \\,\\gamma_{\\text{home}}",
    "formula_name": "Clean Sheet Probability via Bivariate Poisson Goal Model (Dixon–Coles-type independence approximation)"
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
      "qwen/qwen3.7-flash": "p(\\text{cs}_i)=\\exp(-lambda_i)",
      "anthropic/claude-haiku-5.5": "p(\\text{cs}_h)=p(x_a=0)=sum_{j=0}^{\\infty}p(x_a=0\\midlambda_a)\\\\mathbb{1}[\\cdot]=e^{-lambda_a}\\qquadlambda_a=\\alpha_a\\\\beta_h\\\\gamma_{\\text{home}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda_i",
        "p(\\text{cs}_i)"
      ],
      "anthropic/claude-haiku-5.5": [
        "alpha_a",
        "beta_h",
        "gamma_home",
        "lambda_a",
        "rho",
        "x_a"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/01621459.1997.10474040",
        "atwo-stagemodelforcountdatainfootball",
        "authors",
        "dixonm.j.&coless.g.",
        "doi",
        "https://www.tandfonline.com/doi/abs/10.1080/01621459.1997.10474040",
        "karollj.&czarnotaa.",
        "regressionmodelsforcountdatainsports",
        "title",
        "url",
        "year"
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
      "qwen/qwen3.7-flash": "P \\approx 0.3012 (30.12%)",
      "anthropic/claude-haiku-5.5": "Clean sheet probability approximately 0.41 for lambda_A=0.9, and 0.25 for lambda_A=1.4."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


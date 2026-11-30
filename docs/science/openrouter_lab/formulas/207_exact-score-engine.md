# 207 — Exact Score Engine

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
P(X_A=x, X_B=y) = \tau_{xy}(\lambda_A,\lambda_B,\rho)\,\frac{\lambda_A^{x}e^{-\lambda_A}}{x!}\,\frac{\lambda_B^{y}e^{-\lambda_B}}{y!}\,\Big/\,\sum_{i,j\le K}(\cdot)
$$

## Derivation

Step 1: The exact-score event {X_A=x, X_B=y} has probability given by the bivariate pmf. Step 2: Under independence, the product of Poisson pmfs gives P(x,y)=p_x(\lambda_A)p_y(\lambda_B). Step 3: Apply the Dixon–Coles correction \tau_{xy} for the four low-score cells to capture the observed excess of 0-0 and 1-1 and deficit of 1-0 and 0-1. Step 4: Renormalise over the truncated grid {0,...,K}^2 so that the sum equals 1. Step 5: Price exact-score markets as 1/P(x,y) for fair odds, with margin applied separately.

## Variables

```json
[
  {
    "name": "x, y",
    "meaning": "Final score of team A and team B in regulation time",
    "unit": "goals (dimensionless integer)"
  },
  {
    "name": "\\lambda_A, \\lambda_B",
    "meaning": "Expected goals for each team",
    "unit": "goals per match"
  },
  {
    "name": "\\rho",
    "meaning": "Dixon–Coles dependence parameter",
    "unit": "dimensionless"
  },
  {
    "name": "K",
    "meaning": "Truncation bound for score grid",
    "unit": "goals (integer)"
  }
]
```

## Theoretical algorithm

- 1. Obtain \lambda_A, \lambda_B and \rho from the pre-match model (see slot 206).
- 2. For each (x,y) in {0..K}^2, compute the raw Poisson product and multiply by \tau_{xy}.
- 3. Sum all raw cells to obtain the normalising constant S.
- 4. Divide each cell by S to obtain P(x,y).
- 5. Verify that residual mass beyond K is below a tolerance \varepsilon.
- 6. Report fair decimal odds O(x,y)=1/P(x,y) for each exact score.

## Numeric examples

```json
[
  {
    "setup": "\\lambda_A=1.5, \\lambda_B=1.2, \\rho=-0.1, K=6.",
    "steps": "Raw P(1,1)=e^{-1.5}*1.5*e^{-1.2}*1.2 = 0.2231*1.5*0.3012*1.2 ≈ 0.1210 ; \\tau_{11}=1-\\rho=1.1 gives 0.1331. Raw P(0,0)=0.2231*0.3012=0.0672 with \\tau_{00}=1-\\lambda_A\\lambda_B\\rho=1.18 gives 0.0793. Normalising constant S ≈ 1.0 after summing (approximately 0.99 before renormalisation).",
    "expected": "P(1-1) ≈ 0.13, P(0-0) ≈ 0.08 after normalisation; fair odds ≈ 7.5 and ≈ 12.6 respectively (order-of-magnitude)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A bivariate Poisson model for assessing performance in football", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Carling, K., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.jmp.2007.06.001", "doi": "10.1016/j.jmp.2007.06.001", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/science/article/pii/S0022249607000668", "doi": "", "status": "pending_verification"}
- {"title": "Statistical models for football results", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/03068374.1997.9992835", "doi": "10.1080/03068374.1997.9992835", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Bayesian Modelling of Football Outcomes: Using the Skellam's Distribution for the Goal Difference", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/0266476022000018475", "doi": "10.1080/0266476022000018475", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "P(X_A=x, X_B=y) = \\tau_{xy}(\\lambda_A,\\lambda_B,\\rho)\\,\\frac{\\lambda_A^{x}e^{-\\lambda_A}}{x!}\\,\\frac{\\lambda_B^{y}e^{-\\lambda_B}}{y!}\\,\\Big/\\,\\sum_{i,j\\le K}(\\cdot)",
    "formula_name": "Exact Score Engine"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&p(x_a=ix_b=j)=e^{-(lambda_1+lambda_2+lambda_3)}sum_{k=0}^{\\min(ij)}frac{lambda_1^{i-k}}{(i-k)!}frac{lambda_2^{j-k}}{(j-k)!}frac{lambda_3^k}{k!}\\\\&\\text{where:}\\\\&lambda_a=lambda_1+lambda_3\\\\&lambda_b=lambda_2+lambda_3\\\\&lambda_3\\text{representscommonshock/correlationcomponent.}\\end{aligned}",
      "anthropic/claude-haiku-5.5": "p(x_a=xx_b=y)=\\tau_{xy}(lambda_alambda_b\\rho)\\frac{lambda_a^{x}e^{-lambda_a}}{x!}\\frac{lambda_b^{y}e^{-lambda_b}}{y!}\\\\big/\\sum_{ij\\lek}(\\cdot)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$ij$",
        "$lambda_1$",
        "$lambda_2$",
        "$lambda_3$",
        "$lambda_a$",
        "$lambda_b$"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\rho",
        "k",
        "lambda_alambda_b",
        "xy"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.jmp.2007.06.001",
        "10.1080/03068374.1997.9992835",
        "abivariatepoissonmodelforassessingperformanceinfootball",
        "authors",
        "carlingk.etal.",
        "dixonm.j.&coless.g.",
        "doi",
        "https://www.sciencedirect.com/science/article/pii/s0022249607000668",
        "https://www.tandfonline.com/doi/abs/10.1080/03068374.1997.9992835",
        "statisticalmodelsforfootballresults",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1080/0266476022000018475",
        "10.1111/1467-9876.00065",
        "authors",
        "bayesianmodellingoffootballoutcomes:usingtheskellam'sdistributionforthegoaldifference",
        "dixonm.j.&coless.g.",
        "doi",
        "https://doi.org/10.1080/0266476022000018475",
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
      "qwen/qwen3.7-flash": "0.1302 (13.02%)",
      "anthropic/claude-haiku-5.5": "P(1-1) ≈ 0.13, P(0-0) ≈ 0.08 after normalisation; fair odds ≈ 7.5 and ≈ 12.6 respectively (order-of-magnitude)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 206 — Team to Score (Team-to-Score / Per-Team Scoring Probability) Engine

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
P(\text{Team } A \text{ scores} \ge 1) = 1 - P(X_A = 0) = 1 - e^{-\lambda_A}, \qquad P(\text{Team } A \text{ scores} \ge 1 \mid \text{Team } B \text{ scores}) \text{ handled via the joint bivariate model below.}
\\ \text{Under independent Poisson: } P(X_A=0)=e^{-\lambda_A},\quad P(\text{Team to Score, Yes}) = (1-e^{-\lambda_A})(1-e^{-\lambda_B}),\\ \text{Dixon–Coles adjusted: } P(X_A=x,X_B=y)=\tau_{xy}(\lambda_A,\lambda_B,\rho)\,\frac{\lambda_A^x e^{-\lambda_A}}{x!}\frac{\lambda_B^y e^{-\lambda_B}}{y!}
$$

## Derivation

Step 1: Model goals as counts X_A, X_B ~ Poisson(\lambda_A), Poisson(\lambda_B) for the expected goals of each side over 90 minutes. Step 2: The event 'Team A scores at least once' is the complement of X_A=0, so P(A\geq1)=1-P(X_A=0). Step 3: Under independence, P(\text{BTTS}) = P(X_A\ge1)P(X_B\ge1). Step 4: Dixon and Coles (1997) introduce a correction \tau_{xy} for low scores (0-0,1-0,0-1,1-1) to fix underestimation of draws and 0-0 results: \tau_{00}=1-\lambda_A\lambda_B\rho, \tau_{01}=1+\lambda_A\rho, \tau_{10}=1+\lambda_B\rho, \tau_{11}=1-\rho, and \tau_{xy}=1 otherwise. Step 5: Renormalise so that probabilities sum to one over the truncated grid.

## Variables

```json
[
  {
    "name": "X_A, X_B",
    "meaning": "Goals scored by team A (home) and team B (away) in regulation time",
    "unit": "goals (count, dimensionless)"
  },
  {
    "name": "\\lambda_A, \\lambda_B",
    "meaning": "Expected goals (Poisson intensities) for each team",
    "unit": "goals per match (dimensionless rate)"
  },
  {
    "name": "\\rho",
    "meaning": "Dixon–Coles low-score dependence parameter",
    "unit": "dimensionless"
  },
  {
    "name": "\\tau_{xy}",
    "meaning": "Dependence correction multiplier for score (x,y)",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Estimate attack a_i and defence d_i strengths per team, plus home advantage \gamma, via weighted likelihood maximisation.
- 2. Compute \lambda_A = \exp(\mu + a_A + d_B + \gamma) and \lambda_B = \exp(\mu + a_B + d_A) (log-linear form).
- 3. Build the joint score probability matrix P(x,y) for x,y in {0,...,K} using Poisson pmfs and \tau.
- 4. Renormalise the matrix so its entries sum to 1.
- 5. Compute P(Team A to score) = 1 - sum_y P(0,y); P(Team B to score) = 1 - sum_x P(x,0).
- 6. Compute BTTS-Yes = 1 - P(X_A=0) - P(X_B=0) + P(0,0).

## Numeric examples

```json
[
  {
    "setup": "\\lambda_A=1.6, \\lambda_B=1.1, \\rho=-0.1.",
    "steps": "P(X_A=0)=e^{-1.6}=0.2019; P(X_B=0)=e^{-1.1}=0.3329. Independent Team A to score: 1-0.2019=0.7981. Team B: 1-0.3329=0.6671. Under independence P(0,0)=0.2019*0.3329=0.0672; with \\tau_{00}=1-\\lambda_A\\lambda_B\\rho=1+0.176=1.176, adjusted P(0,0)=0.0790 before renormalisation.",
    "expected": "Team A to score ≈ 0.80; Team B to score ≈ 0.67; BTTS-Yes ≈ 0.53 after renormalisation (order-of-magnitude estimate)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football scores and in-play winnings", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11009-008-9128-8", "doi": "10.1007/s11009-008-9128-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Bayesian Modelling of Football Outcomes: Using the Skellam's Distribution for the Goal Difference", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/0266476022000018475", "doi": "10.1080/0266476022000018475", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "P(\\text{Team } A \\text{ scores} \\ge 1) = 1 - P(X_A = 0) = 1 - e^{-\\lambda_A}, \\qquad P(\\text{Team } A \\text{ scores} \\ge 1 \\mid \\text{Team } B \\text{ scores}) \\text{ handled via the joint bivariate model below.}\n\\\\ \\text{Under independent Poisson: } P(X_A=0)=e^{-\\lambda_A},\\quad P(\\text{Team to Score, Yes}) = (1-e^{-\\lambda_A})(1-e^{-\\lambda_B}),\\\\ \\text{Dixon–Coles adjusted: } P(X_A=x,X_B=y)=\\tau_{xy}(\\lambda_A,\\lambda_B,\\rho)\\,\\frac{\\lambda_A^x e^{-\\lambda_A}}{x!}\\frac{\\lambda_B^y e^{-\\lambda_B}}{y!}",
    "formula_name": "Team to Score (Team-to-Score / Per-Team Scoring Probability) Engine"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{let}lambda_alambda_b\\text{betheexpectedgoalsforteamaandteamb.}\\\\&p(\\text{teamascores}\\geq1)=1-p(x_a=0)\\\\&\\text{underindependentpoisson:}p(x_a=0)=e^{-lambda_a}\\\\&\\thereforep(\\text{teamascores})=1-e^{-lambda_a}\\\\&\\text{undercorrelatedbivariatepoissonwithcorrelation}\\rho:\\quad\\\\&p(x_a=0)=\\exp(-lambda_a-lambda_b+\\sqrt{lambda_alambda_b}(1-\\rho))\\timesi_0(2\\sqrt{lambda_alambda_b}\\rho)\\quad\\text{(approximation)}\\\\&\\text{standardimplementationusesmarginalizationofjointdistribution:}\\\\&p(\\text{ascores})=sum_{k=1}^{\\infty}sum_{j=0}^{\\infty}p(x_a=kx_b=j)\\end{aligned}",
      "anthropic/claude-haiku-5.5": "p(\\text{team}a\\text{scores}\\ge1)=1-p(x_a=0)=1-e^{-lambda_a}\\qquadp(\\text{team}a\\text{scores}\\ge1\\mid\\text{team}b\\text{scores})\\text{handledviathejointbivariatemodelbelow.}\\\\\\text{underindependentpoisson:}p(x_a=0)=e^{-lambda_a}\\quadp(\\text{teamtoscoreyes})=(1-e^{-lambda_a})(1-e^{-lambda_b})\\\\\\text{dixon-colesadjusted:}p(x_a=xx_b=y)=\\tau_{xy}(lambda_alambda_b\\rho)\\frac{lambda_a^xe^{-lambda_a}}{x!}frac{lambda_b^ye^{-lambda_b}}{y!}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$lambda_a$",
        "$lambda_b$",
        "$p(\\text{ascores})$"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\rho",
        "\\tau_{xy}",
        "lambda_alambda_b",
        "x_ax_b"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11009-008-9128-8",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/s11009-008-9128-8",
        "karlisd.&ntzoufrasi.",
        "modellingassociationfootballscoresandin-playwinnings",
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
      "qwen/qwen3.7-flash": "0.8347 (or 83.47%)",
      "anthropic/claude-haiku-5.5": "Team A to score ≈ 0.80; Team B to score ≈ 0.67; BTTS-Yes ≈ 0.53 after renormalisation (order-of-magnitude estimate)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 142 — Referee Card Rate Model

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\lambda_{cards, r, m} = \exp(\alpha_r + \beta_1 \cdot \text{TeamA\_Aggression}_m + \beta_2 \cdot \text{TeamB\_Aggression}_m + \beta_3 \cdot \text{Match\_Intensity}_m + \gamma \cdot \text{Home\_Advantage}_m + \epsilon_{r,m})
$$

## Derivation

The Referee Card Rate Model aims to predict the expected number of cards (yellow or red) a specific referee is likely to issue in a given match, taking into account the referee's individual strictness and match-specific characteristics. This is often modeled using a Poisson regression framework, as card counts are non-negative integers and often exhibit a mean-variance relationship. \newline\newline Let $Y_{cards, r, m}$ be the number of cards issued by referee $r$ in match $m$. We assume $Y_{cards, r, m}$ follows a Poisson distribution with rate parameter $\lambda_{cards, r, m}$. The Poisson distribution is suitable for modeling counts of events occurring in a fixed interval of time or space. The rate parameter $\lambda_{cards, r, m}$ is modeled using a log-linear link function to ensure positivity, incorporating various explanatory variables. \newline\newline The core idea is that a referee has an intrinsic 'strictness' level (captured by $\alpha_r$), which is then modified by the characteristics of the specific match. These characteristics include the aggression levels of the participating teams, the overall intensity of the match, and potentially a home advantage effect (where referees might be more lenient towards home teams or stricter towards away teams). The exponential function ensures that the predicted rate $\lambda_{cards, r, m}$ is always positive, which is a requirement for the Poisson distribution. The term $\epsilon_{r,m}$ represents unobserved random error.

## Variables

```json
[
  {
    "name": "$Y_{cards, r, m}$",
    "meaning": "Total number of cards (yellow and/or red) issued by referee $r$ in match $m$.",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$\\lambda_{cards, r, m}$",
    "meaning": "Expected rate of cards issued by referee $r$ in match $m$.",
    "unit": "cards per match"
  },
  {
    "name": "$\\text{TeamA\\_Aggression}_m$",
    "meaning": "A quantitative measure of the aggression level of Team A in match $m$. This could be based on historical foul rates, disciplinary records, or tactical styles.",
    "unit": "dimensionless (e.g., average fouls per game, normalized disciplinary points)"
  },
  {
    "name": "$\\text{TeamB\\_Aggression}_m$",
    "meaning": "A quantitative measure of the aggression level of Team B in match $m$.",
    "unit": "dimensionless (e.g., average fouls per game, normalized disciplinary points)"
  },
  {
    "name": "$\\text{Match\\_Intensity}_m$",
    "meaning": "A measure of the expected intensity or importance of match $m$. This could be derived from league position differences, derby status, or championship implications.",
    "unit": "dimensionless (e.g., normalized league position difference, binary indicator for derby)"
  },
  {
    "name": "$\\text{Home\\_Advantage}_m$",
    "meaning": "A binary indicator (1 if Team A is home, 0 if Team B is home) or a continuous measure of home advantage effect.",
    "unit": "dimensionless (binary or continuous)"
  }
]
```

## Theoretical algorithm

- 1. Data Collection: Gather historical match data including referee identity, total cards issued in each match, and relevant match characteristics (e.g., team aggression metrics, match importance, home/away status).
- 2. Feature Engineering: Define and calculate the explanatory variables for each match. For example, 'Team Aggression' could be the average fouls committed by each team in their last 5 matches, or their season-to-date average.
- 3. Model Specification: Formulate the Poisson regression model with a log link function, including referee-specific intercepts (fixed or random effects) and match-specific covariates.
- 4. Parameter Estimation: Estimate the model parameters ($\alpha_r$, $\beta_1$, $\beta_2$, $\beta_3$, $\gamma$) using Maximum Likelihood Estimation (MLE). This involves iteratively finding the parameter values that maximize the likelihood of observing the actual card counts given the model.
- 5. Model Evaluation: Assess the model's fit using metrics like AIC, BIC, deviance, or by comparing predicted vs. actual card counts. Check for overdispersion.
- 6. Prediction: For a new match with a known referee and defined match characteristics, plug the values into the estimated model to predict the expected card rate $\lambda_{cards, r, m}$.
- 7. Interpretation: The predicted $\lambda_{cards, r, m}$ represents the expected number of cards. This can be used for betting markets (e.g., over/under total cards) or for assessing referee performance.

## Numeric examples

```json
[
  {
    "setup": "Assume a simplified model: $\\lambda_{cards, r, m} = \\exp(\\alpha_r + \\beta_1 \\cdot \\text{TeamA\\_Aggression}_m + \\beta_2 \\cdot \\text{TeamB\\_Aggression}_m)$. \nEstimated parameters: $\\alpha_{\\text{RefereeX}} = 0.8$ (Referee X is strict), $\\beta_1 = 0.1$, $\\beta_2 = 0.05$. \nFor an upcoming match (m): Team A's aggression metric is 10 (e.g., 10 fouls/game), Team B's aggression metric is 12 (e.g., 12 fouls/game).",
    "steps": "1. Identify parameters: $\\alpha_{\\text{RefereeX}} = 0.8$, $\\beta_1 = 0.1$, $\\beta_2 = 0.05$. \n2. Identify match variables: $\\text{TeamA\\_Aggression}_m = 10$, $\\text{TeamB\\_Aggression}_m = 12$. \n3. Calculate the linear predictor: $0.8 + (0.1 \\cdot 10) + (0.05 \\cdot 12) = 0.8 + 1.0 + 0.6 = 2.4$. \n4. Exponentiate to get the rate: $\\lambda_{cards, \\text{RefereeX}, m} = \\exp(2.4)$.",
    "expected": "The expected card rate for Referee X in this match is $\\exp(2.4) \\approx 11.02$ cards. This value represents the average number of cards expected if this match were to be played many times under these conditions."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling the number of cards in football matches using negative binomial regression", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10479-007-0238-9", "doi": "10.1007/s10479-007-0238-9", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling football match outcomes using a Poisson regression model", "authors": "Maher, Michael J.", "year": 1982, "doi": "10.1007/BF01011913", "url": "https://doi.org/10.1007/BF01011913", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling the number of goals in association football matches", "authors": "Dixon, Mark J. and Coles, Stuart G.", "year": 1997, "doi": "10.1111/j.1467-9876.1997.tb00355.x", "url": "https://doi.org/10.1111/j.1467-9876.1997.tb00355.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Referee bias in the English Premier League: Evidence from penalty kicks", "authors": "Garicano, Luis and Palacios-Huerta, Ignacio and Prendergast, Canice", "year": 2005, "doi": "10.1016/j.jpubeco.2004.09.004", "url": "https://doi.org/10.1016/j.jpubeco.2004.09.004", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\lambda_{cards, r, m} = \\exp(\\alpha_r + \\beta_1 \\cdot \\text{TeamA\\_Aggression}_m + \\beta_2 \\cdot \\text{TeamB\\_Aggression}_m + \\beta_3 \\cdot \\text{Match\\_Intensity}_m + \\gamma \\cdot \\text{Home\\_Advantage}_m + \\epsilon_{r,m})",
    "formula_name": "Referee Card Rate Model"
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
      "qwen/qwen3.7-flash": "p(k=k|lambda_r\\theta)=int_0^\\inftyfrac{e^{-lambda_rt}(lambda_rt)^k}{k!}f(t\\alpha\\beta)dt\\approx\\text{negbin}(kp=frac{\\beta}{\\beta+lambda_r})",
      "google/gemini-2.5-flash": "lambda_{cardsrm}=\\exp(\\alpha_r+\\beta_1\\cdot\\text{teama\\_aggression}_m+\\beta_2\\cdot\\text{teamb\\_aggression}_m+\\beta_3\\cdot\\text{match\\_intensity}_m+\\gamma\\cdot\\text{home\\_advantage}_m+\\epsilon_{rm})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha\\beta",
        "k",
        "lambda_r",
        "t"
      ],
      "google/gemini-2.5-flash": [
        "$\\text{home\\_advantage}_m$",
        "$\\text{match\\_intensity}_m$",
        "$\\text{teama\\_aggression}_m$",
        "$\\text{teamb\\_aggression}_m$",
        "$lambda_{cardsrm}$",
        "$y_{cardsrm}$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10479-007-0238-9",
        "authors",
        "doi",
        "https://doi.org/10.1007/s10479-007-0238-9",
        "modellingthenumberofcardsinfootballmatchesusingnegativebinomialregression",
        "pollardg.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/bf01011913",
        "10.1016/j.jpubeco.2004.09.004",
        "10.1111/j.1467-9876.1997.tb00355.x"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Probability of exactly 3 cards is 0.25.",
      "google/gemini-2.5-flash": "The expected card rate for Referee X in this match is $\\exp(2.4) \\approx 11.02$ cards. This value represents the average number of cards expected if this match were to be played many times under these conditions."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


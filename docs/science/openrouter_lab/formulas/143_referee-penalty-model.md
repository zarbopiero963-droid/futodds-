# 143 — Referee Penalty Model

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\lambda_{P}(R, M, T) = \exp(\alpha_0 + \sum_{i=1}^{N_R} \alpha_i R_i + \sum_{j=1}^{N_M} \beta_j M_j + \sum_{k=1}^{N_T} \gamma_k T_k + \delta_1 \text{HomeAdvantage} + \delta_2 \text{MatchImportance} + \epsilon)
$$

## Derivation

The Referee Penalty Model aims to quantify the expected rate of penalties (e.g., yellow cards, red cards, fouls awarded) influenced by specific referee characteristics, match context, and team attributes. A common approach for modeling count data, such as the number of penalties, is a Poisson regression model. The Poisson distribution is suitable for events occurring at a constant average rate, independently over time or space. The expected value of a Poisson distribution, $\lambda$, is linked to a linear combination of predictors via a log link function to ensure that $\lambda$ remains positive.

Let $Y$ be the number of penalties awarded in a match. We assume $Y \sim \text{Poisson}(\lambda_P)$. The log link function connects the expected rate $\lambda_P$ to the linear predictor:

$\log(\lambda_P) = \alpha_0 + \sum_{i=1}^{N_R} \alpha_i R_i + \sum_{j=1}^{N_M} \beta_j M_j + \sum_{k=1}^{N_T} \gamma_k T_k + \delta_1 \text{HomeAdvantage} + \delta_2 \text{MatchImportance} + \epsilon$

Exponentiating both sides yields the equation for $\lambda_P$:

$\lambda_P = \exp(\alpha_0 + \sum_{i=1}^{N_R} \alpha_i R_i + \sum_{j=1}^{N_M} \beta_j M_j + \sum_{k=1}^{N_T} \gamma_k T_k + \delta_1 \text{HomeAdvantage} + \delta_2 \text{MatchImportance} + \epsilon)$

Here, $R_i$ represent dummy variables or continuous features related to the referee, $M_j$ represent match-specific features, and $T_k$ represent team-specific features (e.g., aggression levels of the participating teams). The error term $\epsilon$ accounts for unobserved variability.

## Variables

```json
[
  {
    "name": "$\\lambda_P(R, M, T)$",
    "meaning": "Expected rate of penalties (e.g., total fouls, yellow cards, red cards) in a match, given referee R, match context M, and team attributes T.",
    "unit": "dimensionless (count per match)"
  },
  {
    "name": "$R_i$",
    "meaning": "Feature $i$ describing the referee (e.g., average cards given per match, strictness index, experience level).",
    "unit": "various (e.g., cards/match, years, dimensionless index)"
  },
  {
    "name": "$M_j$",
    "meaning": "Feature $j$ describing the match context (e.g., derby match indicator, weather conditions, stadium capacity).",
    "unit": "various (e.g., binary, temperature in °C, dimensionless)"
  },
  {
    "name": "$T_k$",
    "meaning": "Feature $k$ describing the teams involved (e.g., average fouls committed by Team A, average cards received by Team B, team aggression index).",
    "unit": "various (e.g., fouls/match, cards/match, dimensionless index)"
  },
  {
    "name": "HomeAdvantage",
    "meaning": "Binary indicator (1 if home team, 0 if away team) or a continuous measure of home team's historical advantage in receiving fewer penalties.",
    "unit": "dimensionless (binary or ratio)"
  },
  {
    "name": "MatchImportance",
    "meaning": "A quantitative measure of the match's importance (e.g., league position difference, cup final indicator, relegation battle).",
    "unit": "dimensionless (e.g., ordinal scale, binary)"
  }
]
```

## Theoretical algorithm

- 1. **Data Collection:** Gather historical match data including referee assignments, match outcomes, team statistics (fouls committed, cards received), and match context (e.g., league, importance).
- 2. **Feature Engineering:** Extract or create relevant features for referees ($R_i$), match context ($M_j$), and teams ($T_k$). This may involve calculating average cards per referee, creating binary indicators for derby matches, or aggregating team aggression metrics.
- 3. **Model Specification:** Define the specific set of predictor variables to be included in the linear predictor. This often involves domain expertise and exploratory data analysis.
- 4. **Parameter Estimation:** Use maximum likelihood estimation (MLE) to estimate the coefficients ($\alpha_0, \alpha_i, \beta_j, \gamma_k, \delta_1, \delta_2$) of the Poisson regression model. This involves iteratively finding the parameters that maximize the likelihood of observing the actual penalty counts given the predictors.
- 5. **Model Evaluation:** Assess the model's fit using metrics such as AIC, BIC, deviance, and residual analysis. Check for overdispersion (variance exceeding the mean), which might suggest using a Negative Binomial regression instead.
- 6. **Prediction:** For a new match, gather the relevant referee, match, and team features. Plug these values into the estimated model to calculate the expected penalty rate $\lambda_P$.
- 7. **Interpretation:** Interpret the coefficients to understand the marginal effect of each predictor on the log-expected penalty rate. For example, a positive $\alpha_i$ for a referee's strictness index indicates that stricter referees are associated with a higher expected penalty rate.

## Numeric examples

```json
[
  {
    "setup": "Consider a simplified Poisson regression model for yellow cards: $\\log(\\lambda_P) = \\alpha_0 + \\alpha_1 R_{\\text{strictness}} + \\beta_1 M_{\\text{derby}} + \\gamma_1 T_{\\text{aggression}}$. Assume estimated coefficients: $\\alpha_0 = 1.5$, $\\alpha_1 = 0.2$ (for referee strictness index), $\\beta_1 = 0.5$ (for derby match), $\\gamma_1 = 0.1$ (for team aggression index).",
    "steps": "We want to predict the expected yellow cards for a match with:\n- Referee strictness index ($R_{\\text{strictness}}$) = 3.0\n- Not a derby match ($M_{\\text{derby}}$) = 0\n- Combined team aggression index ($T_{\\text{aggression}}$) = 5.0\n\nCalculate the linear predictor:\n$\\text{Linear Predictor} = 1.5 + (0.2 \\times 3.0) + (0.5 \\times 0) + (0.1 \\times 5.0)$\n$\\text{Linear Predictor} = 1.5 + 0.6 + 0 + 0.5 = 2.6$\n\nCalculate the expected penalty rate:\n$\\lambda_P = \\exp(2.6)$",
    "expected": "$\\lambda_P \\approx 13.46$ yellow cards. This suggests an expected rate of approximately 13.46 yellow cards for this specific match scenario."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The impact of referee decisions on football match outcomes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dimitris Karlis, Ioannis Ntzoufras", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.csda.2007.06.018", "doi": "10.1016/j.csda.2007.06.018", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical analysis of football refereeing decisions", "doi": "", "status": "pending_verification"}
- {"title": "Gianluca Baio, Marta Blangiardo", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/sim.3835", "doi": "10.1002/sim.3835", "status": "pending_verification"}
- {"title": "Generalized Linear Models", "authors": "P. McCullagh, J.A. Nelder", "year": 1989, "doi": "10.1007/978-1-4899-3242-2", "url": "https://doi.org/10.1007/978-1-4899-3242-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Regression Analysis of Count Data", "authors": "A. Colin Cameron, Pravin K. Trivedi", "year": 1998, "doi": "10.1017/CBO9780511810055", "url": "https://doi.org/10.1017/CBO9780511810055", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Referee Bias in European Football: Evidence from the English Premier League", "authors": "Carl M. H. S. Swartz, David J. Forrest", "year": 2011, "doi": "10.1080/00036846.2011.583685", "url": "https://doi.org/10.1080/00036846.2011.583685", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\lambda_{P}(R, M, T) = \\exp(\\alpha_0 + \\sum_{i=1}^{N_R} \\alpha_i R_i + \\sum_{j=1}^{N_M} \\beta_j M_j + \\sum_{k=1}^{N_T} \\gamma_k T_k + \\delta_1 \\text{HomeAdvantage} + \\delta_2 \\text{MatchImportance} + \\epsilon)",
    "formula_name": "Referee Penalty Model"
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
      "qwen/qwen3.7-flash": "lambda_{i}=mu_{ref}\\cdot\\exp(\\beta_{home}\\mathbb{i}_{home}+\\beta_{context}c_{t})\\cdot\\epsilon_{i}",
      "google/gemini-2.5-flash": "lambda_{p}(rmt)=\\exp(\\alpha_0+sum_{i=1}^{n_r}\\alpha_ir_i+sum_{j=1}^{n_m}\\beta_jm_j+sum_{k=1}^{n_t}\\gamma_kt_k+\\delta_1\\text{homeadvantage}+\\delta_2\\text{matchimportance}+\\epsilon)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\beta_{home}$",
        "$\\epsilon_{i}$",
        "$\\mathbb{i}_{home}$",
        "$c_{t}$",
        "$lambda_{i}$",
        "$mu_{ref}$"
      ],
      "google/gemini-2.5-flash": [
        "$lambda_p(rmt)$",
        "$m_j$",
        "$r_i$",
        "$t_k$",
        "homeadvantage",
        "matchimportance"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/sim.3835",
        "10.1016/j.csda.2007.06.018",
        "authors",
        "dimitriskarlisioannisntzoufras",
        "doi",
        "gianlucabaiomartablangiardo",
        "https://doi.org/10.1002/sim.3835",
        "https://doi.org/10.1016/j.csda.2007.06.018",
        "statisticalanalysisoffootballrefereeingdecisions",
        "theimpactofrefereedecisionsonfootballmatchoutcomes",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-1-4899-3242-2",
        "10.1017/cbo9780511810055",
        "10.1080/00036846.2011.583685"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Expected penalties for home team: 0.33. For away team: 0.3 / 1.1 ≈ 0.27 (if symmetric bias applies inversely).",
      "google/gemini-2.5-flash": "$\\lambda_P \\approx 13.46$ yellow cards. This suggests an expected rate of approximately 13.46 yellow cards for this specific match scenario."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


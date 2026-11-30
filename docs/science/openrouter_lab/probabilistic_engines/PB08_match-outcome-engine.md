# PB08 — Bivariate Poisson Match Outcome Model

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(X=x, Y=y) = e^{-(\lambda_h + \lambda_a + \lambda_c)} \frac{\lambda_h^x}{x!} \frac{\lambda_a^y}{y!} \sum_{k=0}^{\min(x,y)} \binom{x}{k} \binom{y}{k} k! \left( \frac{\lambda_c}{\lambda_h \lambda_a} \right)^k
$$

## Derivation

The model decomposes goals into independent ($\lambda_h$, $\lambda_a$) and correlated ($\lambda_c$) components. The joint distribution is derived from the convolution of three Poisson processes: \\ $X = X_h + X_c$, $Y = X_a + X_c$ \\ where $X_h \sim \text{Pois}(\lambda_h)$, $X_a \sim \text{Pois}(\lambda_a)$, $X_c \sim \text{Pois}(\lambda_c)$ are independent. The probability mass function results from marginalizing over the latent correlated goals $k$.

## Variables

```json
[
  {
    "name": "X, Y",
    "meaning": "Home and away team goals",
    "unit": "Count"
  },
  {
    "name": "\\lambda_h",
    "meaning": "Home team goal expectancy",
    "unit": "Goals/match"
  },
  {
    "name": "\\lambda_a",
    "meaning": "Away team goal expectancy",
    "unit": "Goals/match"
  },
  {
    "name": "\\lambda_c",
    "meaning": "Correlation parameter",
    "unit": "Goals/match"
  },
  {
    "name": "P(\\cdot)",
    "meaning": "Match outcome probability",
    "unit": "[0,1]"
  }
]
```

## Theoretical algorithm

- 1. Estimate $\lambda_h$, $\lambda_a$ from historical data (e.g., attack/defense ratings)
- 2. Calibrate $\lambda_c$ via maximum likelihood on draw frequencies
- 3. Compute outcome probabilities: \\ $P(\text{Home win}) = \sum_{x=0}^M \sum_{y=0}^{x-1} P(X=x,Y=y)$ \\ $P(\text{Draw}) = \sum_{z=0}^M P(X=z,Y=z)$ \\ $P(\text{Away win}) = 1 - P(\text{Home win}) - P(\text{Draw})$
- 4. Truncate sums at M goals (M≥10 suffices for λ<3)
- 5. Incorporate team-specific home/away effects

## Numeric examples

```json
[
  {
    "setup": "λ_h=1.8, λ_a=1.2, λ_c=0.15. Compute P(Home win) for x>y",
    "steps": "Calculate P(X=1,Y=0)=0.099, P(X=2,Y=0)=0.080, P(X=2,Y=1)=0.145, ... \\\\ Cumulative P(Home win)=0.483",
    "expected": "P(Home win)=48.3%, Draw=24.1%, Away win=27.6%"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football scores and in-play profits", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00075", "doi": "10.1111/1467-9876.00075", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modeling association between counts: A bivariate Poisson model", "authors": "Kocherlakota, Kocherlakota", "year": 1992, "doi": "10.1007/978-1-4612-4582-9_3", "url": "https://doi.org/10.1007/978-1-4612-4582-9_3", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Statistical modelling of association between home and away goals in soccer", "authors": "Dixon, Coles", "year": 1997, "doi": "10.2307/3070413", "url": "https://doi.org/10.2307/3070413", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bivariate Poisson distribution and models with application to soccer scores", "authors": "Karlis, Ntzoufras", "year": 2003, "doi": "10.1002/sta.", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "A Bivariate Poisson Model for Forecasting Soccer Results", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/0266476022000018557", "doi": "10.1080/0266476022000018557", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle \\begin{aligned} &Y_{home},Y_{away}\\sim\\text{Bivariate Poisson}(\\lambda_h,\\lambda_a,\\theta),\\\\ &\\log\\lambda_h = \\alpha_h + X_h\\beta + u_{h,team} + s_{home\\,adv},\\\\ &\\log\\lambda_a = \\alpha_a + X_a\\beta + u_{a,team} + s_{away},\\\\ &P(\\text{home win})=\\sum_{i>j} P(Y_{home}=i,Y_{away}=j),\\\\ &P(\\text{draw})=\\sum_{i=j} P(Y_{home}=i,Y_{away}=j). \\end{aligned}",
    "formula_name": "Match Outcome Probabilistic Engine (MOPE) — Hierarchical Bivariate Poisson-Logistic Model"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(X=x, Y=y) = e^{-(\\lambda_h + \\lambda_a + \\lambda_c)} \\frac{\\lambda_h^x}{x!} \\frac{\\lambda_a^y}{y!} \\sum_{k=0}^{\\min(x,y)} \\binom{x}{k} \\binom{y}{k} k! \\left( \\frac{\\lambda_c}{\\lambda_h \\lambda_a} \\right)^k",
    "formula_name": "Bivariate Poisson Match Outcome Model"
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
      "qwen/qwen3.7-flash": "$p(x=iy=j)=frac{lambda^ie^{-lambda}}{i!}frac{mu^je^{-mu}}{j!}\\times\\begin{cases}1+\\rho&\\text{if}i=j=0\\\\1+\\rhofrac{ij}{lambdamu}&\\text{if}ij\\leq2\\\\1&\\text{otherwise}\\end{cases}$",
      "openai/gpt-5-mini": "\\displaystyle\\begin{aligned}&y_{home}y_{away}\\sim\\text{bivariatepoisson}(lambda_hlambda_a\\theta)\\\\&\\loglambda_h=\\alpha_h+x_h\\beta+u_{hteam}+s_{home\\adv}\\\\&\\loglambda_a=\\alpha_a+x_a\\beta+u_{ateam}+s_{away}\\\\&p(\\text{homewin})=sum_{i>j}p(y_{home}=iy_{away}=j)\\\\&p(\\text{draw})=sum_{i=j}p(y_{home}=iy_{away}=j).\\end{aligned}",
      "deepseek/deepseek-r1-0528": "p(x=xy=y)=e^{-(lambda_h+lambda_a+lambda_c)}frac{lambda_h^x}{x!}frac{lambda_a^y}{y!}sum_{k=0}^{\\min(xy)}\\binom{x}{k}\\binom{y}{k}k!(frac{lambda_c}{lambda_hlambda_a})^k"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha\\delta",
        "\\rho",
        "lambdamu",
        "xy"
      ],
      "openai/gpt-5-mini": [
        "\\beta",
        "\\theta",
        "lambda_hlambda_a",
        "s_{homeadv}",
        "u_{team}",
        "x_hx_a",
        "y_{home}y_{away}"
      ],
      "deepseek/deepseek-r1-0528": [
        "lambda_a",
        "lambda_c",
        "lambda_h",
        "p(\\cdot)",
        "xy"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1111/1467-9876.00075",
        "authors",
        "dixonm.j.&coless.g.",
        "doi",
        "https://doi.org/10.1111/1467-9876.00075",
        "modellingassociationfootballscoresandin-playprofits",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/sta.",
        "10.1007/978-1-4612-4582-9_3",
        "10.2307/3070413"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1080/0266476022000018557",
        "10.1111/1467-9876.00065",
        "abivariatepoissonmodelforforecastingsoccerresults",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "karlisd.ntzoufrasi.",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "title",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "P(Draw) ≈ 0.18–0.20 depending on truncation",
      "openai/gpt-5-mini": "Categorical probabilities as computed by summing bivariate pmf: home win ~72%, draw ~10%, away ~18% (illustrative).",
      "deepseek/deepseek-r1-0528": "P(Home win)=48.3%, Draw=24.1%, Away win=27.6%"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


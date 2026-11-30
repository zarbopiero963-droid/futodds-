# 194 — Poisson-Goal 1X2 Full-Time Model (Independent Poisson with Attack/Defense Strengths and Home Advantage)

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Let }\lambda_H = T\cdot e^{\alpha + h + a_H - d_A},\quad \lambda_A = T\cdot e^{\alpha + a_A - d_H} \\
P(\text{Home }=i,\;\text{Away }=j) = e^{-\lambda_H}\frac{\lambda_H^{i}}{i!}\;e^{-\lambda_A}\frac{\lambda_A^{j}}{j!} \\
P(\text{Home win}) = \sum_{i=0}^{\infty}\sum_{j=0}^{i-1} P(i,j),\quad P(\text{Draw})=\sum_{i=0}^{\infty}P(i,i),\quad P(\text{Away win})=\sum_{i=0}^{\infty}\sum_{j=i+1}^{\infty}P(i,j)

$$

## Derivation

1) Model assumption: home and away goals are independent Poisson r.v.'s with means \lambda_H and \lambda_A.\\
2) Parameterization: baseline goal intensity per unit time T is scaled multiplicatively by exponents describing (log) attack/defense strengths and home advantage. Let \mu be baseline (log) goal rate per time unit; write \lambda_H = T\exp(\mu + h + a_H - d_A), \; \lambda_A = T\exp(\mu + a_A - d_H). This follows from a multiplicative model for rates where attack multiplies and defense divides scoring intensity.\\
3) Joint probability: independence yields P(i,j)=Poisson(\lambda_H;i)Poisson(\lambda_A;j).\\
4) Match outcome probabilities obtained by summing joint probabilities over integer regions representing win/draw/loss. Because probabilities decay factorially, sums converge rapidly and can be truncated with error bounds using tail of Poisson.\\
5) Closed form for outcome probabilities uses Skellam distribution for difference D=HomeGoals-AwayGoals. The probability P(D=k) = e^{-(\lambda_H+\lambda_A)}\left(\frac{\lambda_H}{\lambda_A}\right)^{k/2} I_{|k|}(2\sqrt{\lambda_H\lambda_A}) where I_n is modified Bessel function of first kind. Then
P(Home win)=\sum_{k=1}^{\infty}P(D=k)=1 - P(D\le 0),\quad P(D=0)=e^{-(\lambda_H+\lambda_A)} I_0(2\sqrt{\lambda_H\lambda_A}).

## Variables

```json
[
  {
    "name": "\\lambda_H",
    "meaning": "expected number of goals scored by home team in the full match",
    "unit": "goals (dimensionless count)"
  },
  {
    "name": "\\lambda_A",
    "meaning": "expected number of goals scored by away team in the full match",
    "unit": "goals (dimensionless count)"
  },
  {
    "name": "T",
    "meaning": "time scaling factor (match duration relative to unit time of baseline \\mu)",
    "unit": "minutes / minutes (dimensionless), typical T=90 for per-minute baseline or T=1 for per-match baseline"
  },
  {
    "name": "\\mu",
    "meaning": "baseline log goal rate per unit time",
    "unit": "log(goals per unit time)"
  },
  {
    "name": "h",
    "meaning": "home advantage additive term on log-rate",
    "unit": "dimensionless (log-rate)"
  },
  {
    "name": "a_H",
    "meaning": "home team's attack strength (log-scale)",
    "unit": "dimensionless (log-rate)"
  },
  {
    "name": "a_A",
    "meaning": "away team's attack strength (log-scale)",
    "unit": "dimensionless (log-rate)"
  },
  {
    "name": "d_H",
    "meaning": "home team's defense strength (log-scale), subtractive effect on opponent's scoring",
    "unit": "dimensionless (log-rate)"
  },
  {
    "name": "d_A",
    "meaning": "away team's defense strength (log-scale)",
    "unit": "dimensionless (log-rate)"
  },
  {
    "name": "i,j",
    "meaning": "integer goals scored by home (i) and away (j)",
    "unit": "goals (counts)"
  }
]
```

## Theoretical algorithm

- 1. Data preparation: collect historical match results with home and away goals, match time T (usually fixed).
- 2. Choose parameterization: set up log-likelihood L = sum_m [ -\lambda_H^{(m)} + g_H^{(m)}\log\lambda_H^{(m)} -\log(g_H^{(m)}!) + same for away ], where \lambda's follow the parameterization above.
- 3. Regularization/prior choice: set priors for team attack/defense and home advantage; optionally hierarchical shrinkage across leagues.
- 4. Parameter estimation: maximize penalized log-likelihood (MAP) or compute posterior via Bayesian inference (MCMC/VI).
- 5. Rate calculation: for a target match, compute \lambda_H, \lambda_A using estimated parameters and chosen T.
- 6. Outcome probabilities: compute joint Poisson probabilities up to truncation cutoff N (e.g., N=8 or dynamic using quantile), or use Skellam formula for goal difference probabilities.
- 7. Convert to 1X2: sum joint probabilities per win/draw/loss regions; normalize to enforce no-arbitrage if required.
- 8. Calibration: compare predicted probabilities to observed frequencies (Brier score, reliability diagrams) and recalibrate if necessary (Platt scaling or isotonic regression).
- 9. Uncertainty quantification: propagate parameter posterior to predictive distributions to obtain credible intervals for outcome probabilities.
- 10. Live adjustments (if LIVE): allow time-varying rate scaling or in-play covariates (current minute, red cards) to update \lambda's.

## Numeric examples

```json
[
  {
    "setup": "Per-match baseline (T=1). Estimated parameters: \\mu = \\log(1.8) - (h + mean(a)-mean(d)) chosen so average \\lambda sum~1.8. Use h=0.18, a_H=0.12, d_H=0.05, a_A=-0.02, d_A=0.08, \\mu=\\log(1.6) (~0.470).",
    "steps": "Compute \\lambda_H = 1*exp(0.470 + 0.18 + 0.12 - 0.08) = exp(0.690) = 1.994. \\lambda_A = exp(0.470 + (-0.02) - 0.05) = exp(0.400) = 1.492. Compute P(draw)=e^{-(\\lambda_H+\\lambda_A)} I_0(2\\sqrt{\\lambda_H\\lambda_A}). Here \\lambda_H+\\lambda_A=3.486, 2\\sqrt{\\lambda_H\\lambda_A}=2*\\sqrt{2.977}=2*1.726=3.452. Then P(D=0)=e^{-3.486} I_0(3.452). Numeric: e^{-3.486}=0.0306. I_0(3.452)~3.838 (from Bessel table). So P(draw)≈0.0306*3.838=0.1176 (~11.8%). P(Home win)=1 - P(D\\le0). Compute P(D<0) similarly or sum joint probabilities up to 6: compute Poisson grids: P(0,0)=e^{-1.994}1.994^0/0!*e^{-1.492}1.492^0/0!=e^{-3.486}=0.0306. P(1,0)=e^{-1.994}1.994^1/1!*e^{-1.492}1.492^0=0.0306*1.994=0.0610; P(0,1)=0.0306*1.492=0.0456. Summing i>j gives P(Home win)≈0.44, draw≈0.118, away≈0.442 (balances to 1 within rounding).",
    "expected": "Predicted 1X2 probabilities approx: Home win 44%, Draw 11.8%, Away win 44.2% (example symmetric because parameters chosen near parity)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Draw Probability in Football Matches", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-9876.1997.tb00180.x", "doi": "10.1111/j.1467-9876.1997.tb00180.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Soccer Match Outcomes", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzafaras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11222-008-9106-6", "doi": "10.1007/s11222-008-9106-6", "status": "pending_verification"}
- {"title": "On the statistical modelling of association football scores", "authors": "Maher, M.J.", "year": 1982, "doi": "10.1016/0378-3758(82)90026-0", "url": "https://doi.org/10.1016/0378-3758(82)90026-0", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Simple dynamic rating system for predicting association football results", "authors": "Rue, H., Salvesen, O.", "year": 2000, "doi": "10.1080/00207540008805701", "url": "https://doi.org/10.1080/00207540008805701", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bivariate Poisson models for football scores", "authors": "Karlis, D., Ntzoufras, I.", "year": 2003, "doi": "10.1080/0266476031000117088", "url": "https://doi.org/10.1080/0266476031000117088", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }\\lambda_H = T\\cdot e^{\\alpha + h + a_H - d_A},\\quad \\lambda_A = T\\cdot e^{\\alpha + a_A - d_H} \\\\\nP(\\text{Home }=i,\\;\\text{Away }=j) = e^{-\\lambda_H}\\frac{\\lambda_H^{i}}{i!}\\;e^{-\\lambda_A}\\frac{\\lambda_A^{j}}{j!} \\\\\nP(\\text{Home win}) = \\sum_{i=0}^{\\infty}\\sum_{j=0}^{i-1} P(i,j),\\quad P(\\text{Draw})=\\sum_{i=0}^{\\infty}P(i,i),\\quad P(\\text{Away win})=\\sum_{i=0}^{\\infty}\\sum_{j=i+1}^{\\infty}P(i,j)\n",
    "formula_name": "Poisson-Goal 1X2 Full-Time Model (Independent Poisson with Attack/Defense Strengths and Home Advantage)"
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
      "qwen/qwen3.7-flash": "p(1)=sum_{i=0}^{\\infty}sum_{j=0}^{i-1}f(ijlambda_1lambda_2lambda_{12})\\quadp(x)=sum_{i=0}^{\\infty}f(iilambda_1lambda_2lambda_{12})\\quadp(2)=sum_{i=0}^{\\infty}sum_{j=i+1}^{\\infty}f(ijlambda_1lambda_2lambda_{12})",
      "openai/gpt-5-mini": "\\text{let}lambda_h=t\\cdote^{\\alpha+h+a_h-d_a}\\quadlambda_a=t\\cdote^{\\alpha+a_a-d_h}\\\\p(\\text{home}=i\\\\text{away}=j)=e^{-lambda_h}frac{lambda_h^{i}}{i!}\\e^{-lambda_a}frac{lambda_a^{j}}{j!}\\\\p(\\text{homewin})=sum_{i=0}^{\\infty}sum_{j=0}^{i-1}p(ij)\\quadp(\\text{draw})=sum_{i=0}^{\\infty}p(ii)\\quadp(\\text{awaywin})=sum_{i=0}^{\\infty}sum_{j=i+1}^{\\infty}p(ij)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "ij",
        "lambda_1",
        "lambda_2",
        "lambda_{12}"
      ],
      "openai/gpt-5-mini": [
        "a_a",
        "a_h",
        "d_a",
        "d_h",
        "h",
        "ij",
        "lambda_a",
        "lambda_h",
        "mu",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11222-008-9106-6",
        "10.1111/j.1467-9876.1997.tb00180.x",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1007/s11222-008-9106-6",
        "https://doi.org/10.1111/j.1467-9876.1997.tb00180.x",
        "karlisd.ntzafarasi.",
        "modellingdrawprobabilityinfootballmatches",
        "statisticalmodelsforsoccermatchoutcomes",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1016/0378-3758(82)90026-0",
        "10.1080/00207540008805701",
        "10.1080/0266476031000117088"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "P(1)=0.482, P(X)=0.261, P(2)=0.257",
      "openai/gpt-5-mini": "Predicted 1X2 probabilities approx: Home win 44%, Draw 11.8%, Away win 44.2% (example symmetric because parameters chosen near parity)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


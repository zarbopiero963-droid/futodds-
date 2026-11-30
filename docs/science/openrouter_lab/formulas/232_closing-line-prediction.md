# 232 — Closing-Line Prediction Model (Bayesian time-series with market-impact and public-information drift)

- Family: `MATH_CALCULATION`
- Category: Analisi matematica delle quote
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\begin{aligned}
&\text{Observable: }\;\tilde p_i(t)\;\text{(vig-corrected implied probability for outcome }i\text{ at time }t).\\
&\text{State-space model (logit-transformed probabilities): }\quad y_i(t)=\log\frac{\tilde p_i(t)}{\tilde p_K(t)}\quad(\text{choose K as reference}),\\
&\text{Latent dynamics: }\quad y_i(t+\Delta t)=y_i(t)+\mu_i(\Delta t; x(t)) + \gamma_i\,\Delta L(t)+\epsilon_i(t),\\
&\epsilon_i(t)\sim\mathcal{N}(0,\sigma_i^2\Delta t),\\
&\mu_i(\Delta t; x)=\alpha_i + \beta_i^T x\,\Delta t\quad\text{(public-information drift)},\\
&\Delta L(t)=\text{net large-money flow impact during }[t,t+\Delta t],\quad\text{impact modeled as }\gamma_i\Delta L(t)\\
&\text{Prediction of closing price at }T:\quad y_i(T)=y_i(t_0)+\int_{t_0}^T\mu_i(\tau; x(\tau))\,d\tau + \gamma_i\int_{t_0}^T dL(\tau) + W_i(T),\\
&W_i(T)\sim\mathcal{N}(0,\sigma_i^2 (T-t_0)).\end{aligned}
$$

## Derivation

\textbf{Derivation / theoretical justification}\\
\textbf{1. Working in logit space.} Implied probabilities are constrained to (0,1) and must sum to 1; working in log-odds y_i=log(p_i/p_K) (with K a chosen reference) linearizes multiplicative updates and is standard in compositional time series analysis.\\
\textbf{2. Decompose drivers.} Prices move because of (a) arrival of public information that shifts beliefs deterministically (drift \mu_i), (b) liquidity-driven price impact from large bets \Delta L(t) that pushes prices transiently or permanently in direction of stake, and (c) residual noise \epsilon from microstructure and small bets. This yields an additive stochastic differential equation in y-space.\\
\textbf{3. Continuous-time approximation.} For small \Delta t, model as diffusion:
\\
y_i(t+\Delta t)-y_i(t)=\mu_i(\Delta t)+\gamma_i\Delta L(t)+\epsilon_i(t).\\
With assumptions of independent Gaussian increments for noise we obtain a linear-Gaussian state-space model suitable for Kalman filtering/smoothing.\\
\textbf{4. Closing prediction.} Integrate drift and predictable flows from current time t_0 to closing time T; the conditional distribution of y_i(T) is Gaussian with mean given by path integral of drifts and variance growing linearly with horizon under constant volatility.\\
\textbf{5. Estimation.} Parameters (\alpha_i,\beta_i,\gamma_i,\sigma_i) estimated by maximizing likelihood from time series of y or via Bayesian inference with priors. If trading-flow signals L(t) are unobserved, approximate via volume proxies or infer as latent using an augmented state vector and expectation-maximization (Kalman EM).

## Variables

```json
[
  {
    "name": "\\tilde p_i(t)",
    "meaning": "vig-corrected implied probability for outcome i at time t",
    "unit": "dimensionless in (0,1)"
  },
  {
    "name": "y_i(t)",
    "meaning": "log-odds transform: log(\\tilde p_i/\\tilde p_K)",
    "unit": "dimensionless"
  },
  {
    "name": "t, T",
    "meaning": "current time and closing time",
    "unit": "seconds (or consistent time units)"
  },
  {
    "name": "\\mu_i(\\Delta t; x)",
    "meaning": "deterministic drift over interval due to public information covariates x",
    "unit": "dimensionless per unit time"
  },
  {
    "name": "x(t)",
    "meaning": "vector of public-information covariates (news, injuries, lineup changes)",
    "unit": "various (normalized)"
  },
  {
    "name": "\\gamma_i",
    "meaning": "price-impact coefficient mapping net large-money flow to log-odds change",
    "unit": "dimensionless per unit money"
  },
  {
    "name": "\\Delta L(t)",
    "meaning": "net signed large-money flow in interval [t,t+\\Delta t]",
    "unit": "monetary units (e.g., USD, EUR)"
  },
  {
    "name": "\\epsilon_i(t)",
    "meaning": "stochastic microstructure noise",
    "unit": "dimensionless (log-odds)"
  },
  {
    "name": "\\sigma_i",
    "meaning": "volatility parameter for residual noise",
    "unit": "dimensionless per sqrt(time)"
  }
]
```

## Theoretical algorithm

- 1. Preprocess odds: collect time series of market odds for each outcome and convert to vig-corrected probabilities \tilde p_i(t); compute log-odds y_i(t)=log(\tilde p_i/\tilde p_K).
- 2. Choose discretization \Delta t and resample or aggregate data to that cadence; compute aggregate volume and large-flow proxies \Delta L(t) per interval if available.
- 3. Specify drift model: choose covariates x(t) and parametric form \mu_i(\Delta t; x)=\alpha_i\Delta t + \beta_i^T x(t)\Delta t.
- 4. Formulate linear state-space model y(t+\Delta t)=y(t)+\mu(\Delta t;x)+\gamma\Delta L(t)+\epsilon(t).
- 5. Estimate parameters: if \Delta L observed, use maximum likelihood via Kalman filter (linear-Gaussian). If \Delta L unobserved, augment state with L and use Kalman-EM or full Bayesian filtering (e.g., particle filter if non-Gaussian flows).
- 6. Predict closing: propagate state forward to T using estimated parameters and observed or forecasted covariates and flows to obtain predictive distribution y(T) ~ Normal(mean, variance). Convert back to probabilities via inverse logit and renormalize.
- 7. Uncertainty quantification: compute predictive intervals for each p_i(T) using Gaussian propagation; if flows uncertain, integrate over their posterior predictive distribution.
- 8. Validation: backtest on historical events, compute proper scoring rules (log score, Brier score), and calibration plots.

## Numeric examples

```json
[
  {
    "setup": "Single-outcome log-odds forecasting for home-team win in a soccer match. Observed at t0=48 hours before match: implied p_home=0.60 (vig-corrected), p_away=0.40; choose reference K=away: y(t0)=log(0.60/0.40)=log(1.5)=0.4055. Assume \\alpha= -0.02 per day (small drift toward market balancing), \\gamma=0.0005 log-odds per $1000 of net sharp flow, expected net large-money flow over 48h is $-2000 (more away money), \\sigma=0.05 per sqrt(day).",
    "steps": "1) Integrate drift over 2 days: mean drift contribution = \\alpha*(2)= -0.04. 2) Impact contribution = \\gamma * \\Delta L = 0.0005 * (-2000/1000) = -0.001 (since \\gamma per $1000). 3) Total mean change = -0.041. 4) Predicted y(T)=0.4055 - 0.041 = 0.3645. 5) Variance over horizon: Var = \\sigma^2 * (2) = (0.05)^2 *2 =0.005. Standard deviation ~0.0707. 6) Convert back: predicted p_home = exp(y)/(1+exp(y)) = exp(0.3645)/(1+exp(0.3645)) = 0.5901. 95% predictive interval in y: 0.3645 ±1.96*0.0707 => [0.2258,0.5032] => p in [0.556,0.622].",
    "expected": "Predicted closing implied probability for home win ~0.590 (odds ~1.695), with 95% interval [0.556,0.622]."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Efficiency of the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dimitriadis, T., & Stergiou, E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.jbankfin.2005.05.006", "doi": "10.1016/j.jbankfin.2005.05.006", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Prediction and Profit in Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "Woolf, D.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-030-17808-5", "doi": "10.1007/978-3-030-17808-5", "status": "pending_verification"}
- {"title": "Price impact and trading strategies in limit order markets", "authors": "Almgren, R., Chriss, N.", "year": 2000, "doi": "10.1093/oxfordjournals.qje.a036366", "url": "https://doi.org/10.1093/oxfordjournals.qje.a036366", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Forecasting market probabilities: predictive markets and market microstructure", "authors": "J. M. Snowberg, J. Wolfers", "year": 2010, "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "The microstructure of the 'thin' limit-order book: Evidence and models", "authors": "Cont, R., de Larrard, A.", "year": 2013, "doi": "10.2139/ssrn.1707616", "url": "https://doi.org/10.2139/ssrn.1707616", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n&\\text{Observable: }\\;\\tilde p_i(t)\\;\\text{(vig-corrected implied probability for outcome }i\\text{ at time }t).\\\\\n&\\text{State-space model (logit-transformed probabilities): }\\quad y_i(t)=\\log\\frac{\\tilde p_i(t)}{\\tilde p_K(t)}\\quad(\\text{choose K as reference}),\\\\\n&\\text{Latent dynamics: }\\quad y_i(t+\\Delta t)=y_i(t)+\\mu_i(\\Delta t; x(t)) + \\gamma_i\\,\\Delta L(t)+\\epsilon_i(t),\\\\\n&\\epsilon_i(t)\\sim\\mathcal{N}(0,\\sigma_i^2\\Delta t),\\\\\n&\\mu_i(\\Delta t; x)=\\alpha_i + \\beta_i^T x\\,\\Delta t\\quad\\text{(public-information drift)},\\\\\n&\\Delta L(t)=\\text{net large-money flow impact during }[t,t+\\Delta t],\\quad\\text{impact modeled as }\\gamma_i\\Delta L(t)\\\\\n&\\text{Prediction of closing price at }T:\\quad y_i(T)=y_i(t_0)+\\int_{t_0}^T\\mu_i(\\tau; x(\\tau))\\,d\\tau + \\gamma_i\\int_{t_0}^T dL(\\tau) + W_i(T),\\\\\n&W_i(T)\\sim\\mathcal{N}(0,\\sigma_i^2 (T-t_0)).\\end{aligned}",
    "formula_name": "Closing-Line Prediction Model (Bayesian time-series with market-impact and public-information drift)"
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
      "qwen/qwen3.7-flash": "\\hat{p}_{close}=sigma(\\beta_0+sum_{k=1}^{k}\\beta_kx_k)",
      "openai/gpt-5-mini": "\\begin{aligned}&\\text{observable:}\\\\tildep_i(t)\\\\text{(vig-correctedimpliedprobabilityforoutcome}i\\text{attime}t).\\\\&\\text{state-spacemodel(logit-transformedprobabilities):}\\quady_i(t)=\\logfrac{\\tildep_i(t)}{\\tildep_k(t)}\\quad(\\text{choosekasreference})\\\\&\\text{latentdynamics:}\\quady_i(t+\\deltat)=y_i(t)+mu_i(\\deltatx(t))+\\gamma_i\\\\deltal(t)+\\epsilon_i(t)\\\\&\\epsilon_i(t)\\sim\\mathcal{n}(0sigma_i^2\\deltat)\\\\&mu_i(\\deltatx)=\\alpha_i+\\beta_i^tx\\\\deltat\\quad\\text{(public-informationdrift)}\\\\&\\deltal(t)=\\text{netlarge-moneyflowimpactduring}[tt+\\deltat]\\quad\\text{impactmodeledas}\\gamma_i\\deltal(t)\\\\&\\text{predictionofclosingpriceat}t:\\quady_i(t)=y_i(t_0)+int_{t_0}^tmu_i(\\taux(\\tau))\\d\\tau+\\gamma_iint_{t_0}^tdl(\\tau)+w_i(t)\\\\&w_i(t)\\sim\\mathcal{n}(0sigma_i^2(t-t_0)).\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\beta_k$",
        "$\\hat{p}_{close}$",
        "$o_{close}$",
        "$sigma(z)$",
        "$x_k$"
      ],
      "openai/gpt-5-mini": [
        "\\deltal(t)",
        "\\epsilon_i(t)",
        "\\gamma_i",
        "\\tildep_i(t)",
        "mu_i(\\deltatx)",
        "sigma_i",
        "tt",
        "x(t)",
        "y_i(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-030-17808-5",
        "10.1016/j.jbankfin.2005.05.006",
        "authors",
        "dimitriadist.&stergioue.",
        "doi",
        "https://doi.org/10.1016/j.jbankfin.2005.05.006",
        "https://link.springer.com/book/10.1007/978-3-030-17808-5",
        "predictionandprofitinsportsbetting",
        "theefficiencyofthefootballbettingmarket",
        "title",
        "url",
        "woolfd.",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1093/oxfordjournals.qje.a036366",
        "10.2139/ssrn.1707616",
        "forecastingmarketprobabilities:predictivemarketsandmarketmicrostructure"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Predicted Closing Odds: ~1.91. This implies the market will tighten slightly from the open of 2.00, indicating value if one can bet at 2.00 pre-match.",
      "openai/gpt-5-mini": "Predicted closing implied probability for home win ~0.590 (odds ~1.695), with 95% interval [0.556,0.622]."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 229 — Odds Movement Model (Stochastic Drift with Event Impact)

- Family: `MATH_CALCULATION`
- Category: Analisi matematica delle quote
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle dO_t = \mu(O_t,t)\,dt + \sigma(O_t,t)\,dW_t + \sum_{i=1}^{N_t} J_i\,dN_t^{(i)}
$$

## Derivation

We model the quoted odds O_t as a one-dimensional stochastic process on t \ge 0. Start from the continuous It\^o SDE with jump component to capture discrete information shocks (bets, news). Let W_t be a standard Brownian motion. Let N_t^{(i)} be point processes (counting processes) representing different classes of jumps (e.g., high-stake bet, injury news). The general form is:

\begin{align*}
O_t &= O_0 + \int_0^t \mu(O_s,s)\,ds + \int_0^t \sigma(O_s,s)\,dW_s + \sum_{i}\sum_{k: T_k^{(i)}\le t} J_{i,k},
\end{align*}

where jumps J_{i,k} are random variables drawn from a distribution conditioned on pre-jump state; equivalently in differential form:

\displaystyle dO_t = \mu(O_t,t)\,dt + \sigma(O_t,t)\,dW_t + \sum_{i} J_i\,dN_t^{(i)}.

A common parametric specialization (log-odds or odds-ratio space) uses multiplicative dynamics to preserve positivity. Let X_t=\log O_t. Then by It\^o's lemma:

\displaystyle dX_t = \left(\frac{\mu(O_t,t)}{O_t} - \tfrac12\frac{\sigma^2(O_t,t)}{O_t^2}\right)dt + \frac{\sigma(O_t,t)}{O_t}dW_t + \sum_i \log\left(1+\frac{J_i}{O_{t-}}\right) dN_t^{(i)}.

For tractable estimation use parametric forms: \mu(O_t,t)=\alpha_0 + \alpha_1 O_t + \alpha_2 I_t (information flow rate), \sigma(O_t,t)=\sigma_0 +\sigma_1 O_t, and jumps with intensities \lambda_i(t) possibly depending on state and exogenous covariates C_t.

Estimation often proceeds via maximum likelihood for discretely sampled observations or via particle filtering for state-dependent intensities and unobserved jumps.

## Variables

```json
[
  {
    "name": "O_t",
    "meaning": "Quoted decimal odds at time t",
    "unit": "dimensionless (decimal odds)"
  },
  {
    "name": "t",
    "meaning": "Time (relative to match start or market time)",
    "unit": "seconds or minutes (choose consistent unit)"
  },
  {
    "name": "\\mu(O_t,t)",
    "meaning": "Deterministic drift of odds",
    "unit": "odds / time"
  },
  {
    "name": "\\sigma(O_t,t)",
    "meaning": "Diffusion (volatility) coefficient",
    "unit": "odds / sqrt(time)"
  },
  {
    "name": "W_t",
    "meaning": "Standard Brownian motion",
    "unit": "unitless stochastic process"
  },
  {
    "name": "N_t^{(i)}",
    "meaning": "Counting process for jump class i (e.g., big bets, news)",
    "unit": "counts"
  },
  {
    "name": "J_i or J_{i,k}",
    "meaning": "Jump size for class i (absolute change in odds)",
    "unit": "odds (positive or negative)"
  },
  {
    "name": "X_t",
    "meaning": "Log-odds, X_t=\\log O_t",
    "unit": "natural log of odds"
  },
  {
    "name": "\\lambda_i(t)",
    "meaning": "Intensity (rate) of jumps of class i",
    "unit": "1 / time"
  },
  {
    "name": "C_t",
    "meaning": "Exogenous covariates (volume, time-to-start, injuries)",
    "unit": "various (normalized)"
  }
]
```

## Theoretical algorithm

- 1. Data preprocessing: convert raw market quotes to consistent time series O_{t_k} with timestamps; remove obvious outliers and locked markets.
- 2. Choose representation: raw odds O_t or log-odds X_t=\log O_t (recommended to preserve positivity and model multiplicative effects).
- 3. Specify parametric forms for \mu,\sigma and jump intensities \lambda_i(t|C_t).
- 4. Initialize parameter priors or starting values (MLE, moment estimates, or Bayesian priors).
- 5. Identify candidate jumps: apply thresholding on increments (|\Delta X|>h_{th}) or use filtering for latent jumps (EM or particle smoother).
- 6. Estimate continuous part parameters using likelihood for discretized SDE (Euler approximation) conditional on no-jump intervals, or via quasi-maximum likelihood.
- 7. Estimate jump intensity and jump size distribution parameters using point-process likelihood conditioned on identified events or via joint likelihood factoring continuous and jump parts.
- 8. Iterate: refine jump classification and re-estimate parameters (EM algorithm or Bayesian posterior sampling).
- 9. Validate: goodness-of-fit via residual diagnostics on continuous part (standardized increments should be approx. N(0,1)), time-rescaling tests for point processes, and out-of-sample predictive checks.
- 10. Use fitted model for forecasting, scenario simulation, or anomaly detection by simulating paths of the SDE with jumps.

## Numeric examples

```json
[
  {
    "setup": "Use log-odds X_t with parametric SDE: dX_t = ( -0.02 + 0.01 X_t ) dt + 0.05 dW_t + J dN_t, where N_t is Poisson with rate \\lambda=0.02 per minute and J~Normal(\\mu_J=-0.1,\\sigma_J=0.05). Initial odds O_0=2.0 => X_0=ln2=0.6931. Time unit = minutes. Simulate 60 minutes.",
    "steps": "1) Continuous drift small: on average drift term over 1 minute approx (-0.02+0.01*0.6931)=-0.01307. 2) Diffusive std over 1 minute =0.05. 3) Expected number of jumps in 60 minutes = 1.2; typical 1 or 2 jumps. 4) If one jump at t=30 with J=-0.12 then X_{30+}=X_{30-}+\\log(1+J/e^{X_{30-}}) approx X_{30-}+\\log(1-0.12/O_{30-}). For O_{30-}\\approx2, jump in X approx \\log(1-0.06)\\approx -0.0618, so odds drop from ~2 to ~1.88.",
    "expected": "After 60 min expected X_{60}\\approx X_0 + 60*(-0.01307)+0 + E[number of jumps]*E[log(1+J/O)] ~0.6931 -0.7842 + 1.2*(-0.062) ~ -0.0534 => O_{60}\\approx exp(-0.0534)=0.948 => indicates strong drift-down scenario; realistic calibration needed. The example shows mechanics and relative magnitudes."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Time and Trades: Market Microstructure Effects on Asset Returns", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Easley, D., & O'Hara, M.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.jfineco.2003.11.001", "doi": "10.1016/j.jfineco.2003.11.001", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modeling asset price jumps: A review", "authors": "A. Cont, P. Tankov", "year": 2004, "doi": "10.1007/978-3-540-36145-8", "url": "https://link.springer.com/book/10.1007/978-3-540-36145-8", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Hawkes processes in finance", "authors": "F. Bacry, I. Mastromatteo, J.-F. Muzy", "year": 2015, "doi": "10.1016/j.physa.2015.05.038", "url": "https://doi.org/10.1016/j.physa.2015.05.038", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Inference for jump-diffusion models", "authors": "Y. Aït-Sahalia, J. Jacod", "year": 2012, "doi": "10.1093/acprof:oso/9780199641199.001.0001", "url": "https://doi.org/10.1093/acprof:oso/9780199641199.001.0001", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle dO_t = \\mu(O_t,t)\\,dt + \\sigma(O_t,t)\\,dW_t + \\sum_{i=1}^{N_t} J_i\\,dN_t^{(i)}",
    "formula_name": "Odds Movement Model (Stochastic Drift with Event Impact)"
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
      "qwen/qwen3.7-flash": "p_t=frac{p_{t-1}\\exp(\\alpha\\cdot\\deltav_t)}{p_{t-1}\\exp(\\alpha\\cdot\\deltav_t)+(1-p_{t-1})}",
      "openai/gpt-5-mini": "\\displaystyledo_t=mu(o_tt)\\dt+sigma(o_tt)\\dw_t+sum_{i=1}^{n_t}j_i\\dn_t^{(i)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha",
        "\\deltav_t",
        "p_t",
        "p_{t-1}"
      ],
      "openai/gpt-5-mini": [
        "c_t",
        "j_iorj_{ik}",
        "lambda_i(t)",
        "mu(o_tt)",
        "n_t^{(i)}",
        "o_t",
        "sigma(o_tt)",
        "t",
        "w_t",
        "x_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.jfineco.2003.11.001",
        "authors",
        "doi",
        "easleyd.&o'haram.",
        "https://doi.org/10.1016/j.jfineco.2003.11.001",
        "timeandtrades:marketmicrostructureeffectsonassetreturns",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-540-36145-8",
        "10.1016/j.physa.2015.05.038",
        "10.1093/acprof:oso/9780199641199.001.0001"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Updated probability p_1 ≈ 0.5374, corresponding to odds drop from 2.00 to ~1.86 (vig-adjusted).",
      "openai/gpt-5-mini": "After 60 min expected X_{60}\\approx X_0 + 60*(-0.01307)+0 + E[number of jumps]*E[log(1+J/O)] ~0.6931 -0.7842 + 1.2*(-0.062) ~ -0.0534 => O_{60}\\approx exp(-0.0534)=0.948 => indicates strong drift-down scenario; realistic calibration needed. The example shows mechanics and relative magnitudes."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


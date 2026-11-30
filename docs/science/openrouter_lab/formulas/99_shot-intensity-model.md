# 99 — Shot Intensity Model (Hawkes-augmented Markov Intensity)

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\lambda_t = \lambda( X_t, S_t, H_t ) = \underbrace{\mu( X_t, S_t )}_{\text{baseline intensity}} + \underbrace{\int_{0}^{t^-} g(t - s)\,dN_s}_{\text{self-exciting component}} + \underbrace{\beta^\top Z_t}_{\text{covariate linear term}}, \\ 
\text{where } X_t \text{ is the possession-structure Markov state, } S_t \text{ is score/time state, } H_t \text{ is recent history. \\
}

\text{A commonly used parametric choice: } 
\mu( X_t, S_t ) = \alpha_{X_t,S_t}, \quad g(u)=\sum_{k=1}^K \gamma_k e^{-\delta_k u} .
$$

## Derivation

1. Start from the conditional intensity (point-process) definition: \\
\quad \lambda_t = \lim_{\Delta t\downarrow 0} \frac{\mathbb{P}[ N_{t+\Delta t}-N_t =1 \mid \mathcal{F}_{t^-} ]}{\Delta t}. \\
2. Decompose intensity into baseline that depends on coarse Markov state X_t (possession/zone/pressure) and score/time S_t and additive terms for observed covariates Z_t: \\
\quad \lambda_t = \mu(X_t,S_t)+\beta^\top Z_t + r_t, \\
where r_t is residual driven by past events. \\
3. Model r_t as a linear functional of past jumps (Hawkes): r_t=\int_{0}^{t^-} g(t-s)\,dN_s. For exponential kernels: \\
\quad r_t=\sum_{i: t_i<t} \sum_{k=1}^K \gamma_k e^{-\delta_k (t-t_i)} = \sum_{k=1}^K \gamma_k I_{k,t}, \\
where I_{k,t} follow ODEs dI_{k,t}/dt = -\delta_k I_{k,t} + \sum_{i} \delta_{t=t_i}. \\
4. Thus the full model is: \\
\quad \lambda_t = \alpha_{X_t,S_t} + \beta^\top Z_t + \sum_{k=1}^K \gamma_k \sum_{t_i<t} e^{-\delta_k (t-t_i)}. \\
5. Likelihood for observed event times {t_i}_{i=1}^n on interval [0,T]: \\
\quad L = \exp\left( -\int_0^T \lambda_s ds \right) \prod_{i=1}^n \lambda_{t_i}. \\
6. Parameter estimation by maximizing log-likelihood or penalized likelihood; gradients are obtainable in closed form given exponential kernels.

## Variables

```json
[
  {
    "name": "t",
    "meaning": "continuous time since match start",
    "unit": "seconds"
  },
  {
    "name": "\\lambda_t",
    "meaning": "instantaneous shot event intensity (rate)",
    "unit": "events per second"
  },
  {
    "name": "N_t",
    "meaning": "count process: number of shot events up to time t",
    "unit": "count"
  },
  {
    "name": "X_t",
    "meaning": "discrete Markov possession/pressure state at time t (e.g., {attacking, neutral, defending})",
    "unit": "categorical index"
  },
  {
    "name": "S_t",
    "meaning": "match-context state (scoreline, minute-bucket)",
    "unit": "categorical/continuous"
  },
  {
    "name": "Z_t",
    "meaning": "vector of exogenous covariates (e.g., location, distance, manpower)",
    "unit": "various (see components)"
  },
  {
    "name": "\\alpha_{X_t,S_t}",
    "meaning": "baseline intensity for state (X_t,S_t)",
    "unit": "events per second"
  },
  {
    "name": "g(u)",
    "meaning": "kernel function describing excitation from a past event u seconds ago",
    "unit": "1/second"
  },
  {
    "name": "\\gamma_k, \\delta_k",
    "meaning": "amplitude and decay rate of exponential kernel component k",
    "unit": "events per second; 1/seconds"
  },
  {
    "name": "t_i",
    "meaning": "observed times of prior shot events",
    "unit": "seconds"
  }
]
```

## Theoretical algorithm

- 1. Define discrete Markov state-space for X_t and estimate transition matrix P from possession/pressure sequence data (MLE with counts or Bayesian Dirichlet priors).
- 2. Choose covariates Z_t and discretization for S_t (minute-buckets, score-difference bins).
- 3. Select kernel family g(u); for computational efficiency choose exponential mixture with K components.
- 4. Construct log-likelihood for observed shot times {t_i} on each game interval [0,T]: \n   log L = -\int_0^T \lambda_s ds + \sum_{i=1}^n \log \lambda_{t_i}.
- 5. Evaluate integral term analytically: for exponential kernels and piecewise-constant \alpha and Z, \int_0^T \lambda_s ds = \sum_{segments} \alpha_{x,s} \Delta + \beta^\top \int Z_s ds + \sum_{k} \frac{\gamma_k}{\delta_k} \sum_{i} (1 - e^{-\delta_k (T-t_i)}).
- 6. Maximize log-likelihood w.r.t parameters {\alpha, \beta, \gamma, \delta} using gradient-based optimization or perform Bayesian posterior sampling (e.g., HMC) with priors given above.
- 7. If X_t is latent, embed within a hidden Markov model and perform EM or full Bayesian inference (forward-backward for state posteriors).
- 8. Validate by residual analysis (time-rescaling theorem) and goodness-of-fit tests (KS on transformed inter-event times).
- 9. For online/live use, update intensity recursively: maintain state variables I_{k,t} with ODE update between events and jump increments at events.

## Numeric examples

```json
[
  {
    "setup": "Single-match segment 0–5400s (90 min). Observed shot times at t = {300, 780, 1200, 3600}. States: X_t = attacking for all events so \\alpha_{att}=0.0008 s^{-1}. No covariates (\\beta=0). Use single exponential kernel (K=1) with \\gamma=0.002 s^{-1}, \\delta=0.01 s^{-1}.",
    "steps": "Compute r_t at each event time: r_{t_i}=\\sum_{j<t_i} \\gamma e^{-\\delta (t_i - t_j)}. \nFor t1=300: r=0. For t2=780: r=0.002 e^{-0.01*(780-300)}=0.002 e^{-4.8}=0.002*0.008229=1.6458e-05. \nFor t3=1200: r=0.002[e^{-0.01*(1200-300)}+e^{-0.01*(1200-780)}] =0.002[e^{-9}+e^{-4.2}]=0.002[0.000123+0.0149]=0.002*0.015023=3.0046e-05. \nFor t4=3600: similar sum across three prior events -> numerically ~0.002*(e^{-33}+e^{-28.2}+e^{-24}) approx 0.002*(~4e-15+6e-13+3.8e-11)~7.6e-14 ~0.",
    "expected": "Intensities at event times: \\lambda_{t1}=0.0008, \\lambda_{t2}=0.0008165, \\lambda_{t3}=0.0008300, \\lambda_{t4}=0.0008. Log-likelihood can be computed; excitation effects are tiny due to small \\gamma and large \\delta (fast decay)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Football Events Using Inhomogeneous Poisson Processes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "O'Brien, D.", "doi": "", "status": "pending_verification"}
- {"title": "Raftery, A.E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.2018.1503768", "doi": "10.1080/01621459.2018.1503768", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Hawkes processes in finance and social systems", "authors": "A. Bacry, I. Mastromatteo, J.-F. Muzy", "year": 2015, "doi": "10.1016/j.physa.2015.06.010", "url": "https://doi.org/10.1016/j.physa.2015.06.010", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Multivariate Hawkes processes and their application to modeling interaction networks", "authors": "E. Bacry, J.F. Muzy", "year": 2014, "doi": "10.1214/14-STS494", "url": "https://doi.org/10.1214/14-STS494", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The time-rescaling theorem and its applications to point processes", "authors": "S. Brown, R. Barbieri, N. Ventura, R. Kass, L. Frank", "year": 2002, "doi": "10.1007/s101070200088", "url": "https://doi.org/10.1007/s101070200088", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\lambda_t = \\lambda( X_t, S_t, H_t ) = \\underbrace{\\mu( X_t, S_t )}_{\\text{baseline intensity}} + \\underbrace{\\int_{0}^{t^-} g(t - s)\\,dN_s}_{\\text{self-exciting component}} + \\underbrace{\\beta^\\top Z_t}_{\\text{covariate linear term}}, \\\\ \n\\text{where } X_t \\text{ is the possession-structure Markov state, } S_t \\text{ is score/time state, } H_t \\text{ is recent history. \\\\\n}\n\n\\text{A commonly used parametric choice: } \n\\mu( X_t, S_t ) = \\alpha_{X_t,S_t}, \\quad g(u)=\\sum_{k=1}^K \\gamma_k e^{-\\delta_k u} .",
    "formula_name": "Shot Intensity Model (Hawkes-augmented Markov Intensity)"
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
      "qwen/qwen3.7-flash": "lambda(t)=\\alpha\\cdotp_{\\text{pressure}}(t)+\\beta\\cdot\\mathbb{i}_{\\text{momentum}}(t)+\\gamma\\cdotmu_{\\text{base}}",
      "openai/gpt-5-mini": "lambda_t=lambda(x_ts_th_t)=\\underbrace{mu(x_ts_t)}_{\\text{baselineintensity}}+\\underbrace{int_{0}^{t^-}g(t-s)\\dn_s}_{\\text{self-excitingcomponent}}+\\underbrace{\\beta^\\topz_t}_{\\text{covariatelinearterm}}\\\\\\text{where}x_t\\text{isthepossession-structuremarkovstate}s_t\\text{isscore/timestate}h_t\\text{isrecenthistory.\\\\}\\text{acommonlyusedparametricchoice:}mu(x_ts_t)=\\alpha_{x_ts_t}\\quadg(u)=sum_{k=1}^k\\gamma_ke^{-\\delta_ku}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\alpha\\beta\\gamma$",
        "$\\mathbb{i}_{\\text{momentum}}(t)$",
        "$lambda(t)$",
        "$mu_{\\text{base}}$",
        "$p_{\\text{pressure}}(t)$"
      ],
      "openai/gpt-5-mini": [
        "\\alpha_{x_ts_t}",
        "\\gamma_k\\delta_k",
        "g(u)",
        "lambda_t",
        "n_t",
        "s_t",
        "t",
        "t_i",
        "x_t",
        "z_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/01621459.2018.1503768",
        "authors",
        "doi",
        "https://www.tandfonline.com/doi/full/10.1080/01621459.2018.1503768",
        "modelingfootballeventsusinginhomogeneouspoissonprocesses",
        "o'briend.",
        "rafterya.e.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/s101070200088",
        "10.1016/j.physa.2015.06.010",
        "10.1214/14-sts494"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Intensity spikes to 1.49 shots/min, implying ~1 shot every 40 seconds during this period.",
      "openai/gpt-5-mini": "Intensities at event times: \\lambda_{t1}=0.0008, \\lambda_{t2}=0.0008165, \\lambda_{t3}=0.0008300, \\lambda_{t4}=0.0008. Log-likelihood can be computed; excitation effects are tiny due to small \\gamma and large \\delta (fast decay)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


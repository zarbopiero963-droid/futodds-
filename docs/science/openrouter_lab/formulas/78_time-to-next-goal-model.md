# 78 — Time-to-Next-Goal via Inhomogeneous Poisson / Renewal Competing-Risks with Marked Point Process

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Instantaneous scoring intensity for team }k:\quad \lambda_k(t\mid H_t)=\lambda_{0k}(t)\exp\{X_t^T\theta_k\},
\\
\text{Total intensity }\lambda(t\mid H_t)=\sum_{k}\lambda_k(t\mid H_t),
\\
\text{Conditional density of time to next goal }\tau\text{ (from current time 0):}\quad f_{\tau}(s\mid H_0)=\lambda(s\mid H_0)\exp\Big(-\int_0^s\lambda(u\mid H_0)du\Big),
\\
\text{and probability next goal by team k: }P(C=k\mid \tau=s,H_0)=\frac{\lambda_k(s\mid H_0)}{\lambda(s\mid H_0)}.

$$

## Derivation

1) Model formation as marked inhomogeneous Poisson process: treat goal events as points with marks k (which team). At time t conditional on history H_t (past events and covariate paths), events follow an intensity process \lambda_k(t|H_t). The inhomogeneous Poisson property (conditional intensity) defines point-process likelihood.
\\
2) Under the conditional intensity formulation (Daley & Vere-Jones), given history H_0 at time 0 (current state) the conditional waiting-time density for the next event (goal) is
\\
\displaystyle f_\tau(s|H_0)=\lambda(s|H_0)\exp\Big(-\int_0^s\lambda(u|H_0)du\Big),
\\
where \lambda(u|H_0)=\sum_k\lambda_k(u|H_0). This follows because for small \Delta, P(\text{no event in }[0,s))=exp(-\int_0^s\lambda(u)du) and hazard at s is \lambda(s).
\\
3) The mark (which team scores) conditional on a goal at time s is given by the normalized team intensities: P(C=k|\tau=s,H_0)=\lambda_k(s|H_0)/\lambda(s|H_0).\\
4) Parametrization choices: choose \lambda_{0k}(t) as baseline time function (e.g., increasing later in match), and covariate vector X_t (scoreline, manpower, possession) with coefficients \theta_k. Time-varying covariates are accommodated because intensity depends on H_t.
\\
5) Estimation: maximize point-process log-likelihood or perform Bayesian inference on coefficients and baseline intensity (piecewise-constant, splines, or parametric forms). Log-likelihood for observed event times {t_i, k_i} in observation window [0,T] with exposure censorship is
\\
\displaystyle \ell(\theta,\lambda_0)=\sum_{i:\,event}\log\lambda_{k_i}(t_i|H_{t_i^-}) - \int_0^T\lambda(u|H_u)du.


## Variables

```json
[
  {
    "name": "t",
    "meaning": "absolute match time from origin or current time",
    "unit": "minutes or seconds"
  },
  {
    "name": "\\tau",
    "meaning": "time until next goal from current time (a random variable)",
    "unit": "minutes or seconds"
  },
  {
    "name": "k",
    "meaning": "team index scoring the goal (home, away)",
    "unit": "none"
  },
  {
    "name": "H_t",
    "meaning": "history up to time t (past events and covariates)",
    "unit": "none"
  },
  {
    "name": "\\lambda_k(t|H_t)",
    "meaning": "conditional intensity (hazard) of a goal by team k at time t",
    "unit": "1/time"
  },
  {
    "name": "\\lambda(t|H_t)",
    "meaning": "total intensity for any goal at time t",
    "unit": "1/time"
  },
  {
    "name": "\\lambda_{0k}(t)",
    "meaning": "baseline intensity function for team k",
    "unit": "1/time"
  },
  {
    "name": "X_t",
    "meaning": "time-varying covariates at time t",
    "unit": "varies"
  },
  {
    "name": "\\theta_k",
    "meaning": "log-intensity coefficients for covariates",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Specify form of team intensities \lambda_k(t|H_t): choose baseline \lambda_{0k}(t) (parametric/spline/piecewise-constant) and covariates X_t with coefficients \theta_k. Optionally include history kernels for self-excitation: \lambda_k(t)=\lambda_{0k}(t)\exp(X_t^T\theta_k)+\sum_{t_i<t}g_k(t-t_i).
- 2. Assemble observed event history within window [0,T]: event times t_i and marks k_i; construct predictor paths X_t on a grid or as functions.
- 3. Write log-likelihood: \ell=\sum_{i}\log\lambda_{k_i}(t_i|H_{t_i^-}) - \int_0^T\lambda(u|H_u)du. For piecewise-constant baseline integrate analytically per interval.
- 4. Estimate parameters by maximizing \ell (frequentist) or specify priors and compute posterior (Bayesian). For Bayesian inference choose priors on \theta_k and baseline parameters.
- 5. Compute conditional survival for waiting time to next goal: S(s)=\exp(-\int_0^s\lambda(u|H_0)du) and density f_\tau(s)=\lambda(s)S(s). Evaluate numerically using chosen baseline and covariate trajectories.
- 6. Compute probability next goal by team k at time s: p_k(s)=\lambda_k(s)/\lambda(s). Integrate or marginalize across s to get unconditional probability the next goal within horizon H is by k: P(C=k,\tau\le H)=\int_0^H p_k(s)f_\tau(s) ds = \int_0^H S(s)\lambda_k(s) ds.
- 7. For live updates: at each new observation time update H_t and recompute intensities and conditional waiting-time distribution; use sequential estimation or online updating if parameters are time-varying.
- 8. Validation: compare predicted waiting-time distribution to held-out empirical inter-event times (KS tests on transformed times via time-rescaling theorem), and calibration of mark probabilities.

## Numeric examples

```json
[
  {
    "setup": "Estimate time-to-next-goal at minute 30 in a soccer match where current covariates X_0: home attacking =1, home strong=1. Use two-team model with piecewise-constant baseline over minutes [0,45] with baseline rates per minute: \\lambda_{0,home}=0.02, \\lambda_{0,away}=0.015. Coefficients \\theta_home=[0.4] (for attacking), \\theta_away=[-0.1]. No history kernel.",
    "steps": "Compute instantaneous intensities at s (from current time 0): \\lambda_home(s)=0.02*exp(0.4*1)=0.02*1.4918=0.02984 per minute. \\lambda_away(s)=0.015*exp(-0.1*1)=0.015*0.9048=0.01357. Total \\lambda=0.04341. Assuming constant in short horizon, S(s)=exp(-\\lambda s). The density for time to next goal f_\\tau(s)=\\lambda e^{-\\lambda s}. The probability next goal within 10 minutes =1-e^{-0.4341}=1-0.6475=0.3525. Probability that next goal is by home within 10 min: integrate S(s)\\lambda_home ds from 0..10 = (\\lambda_home/\\lambda)*(1-e^{-\\lambda*10}) = (0.02984/0.04341)*0.3525=0.6875*0.3525=0.2425.",
    "expected": "Predicted probability that a goal occurs within 10 minutes ≈0.3525; conditional probability that this next goal is home ≈0.6875, so joint ≈0.2425; away joint ≈0.11."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Self-Exciting Point Processes: Modeling, Estimation and Applications", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Zhang N, et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.2020.1717345", "doi": "10.1080/01621459.2020.1717345", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Point Processes and Time Series Analysis: Theory and Applications", "authors": "D. Daley, D. Vere-Jones", "year": 2003, "doi": "10.1007/0-387-21568-2", "url": "https://doi.org/10.1007/0-387-21568-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Statistical models for earthquake occurrences and applications to soccer scoring (Hawkes processes examples)", "authors": "O. Ogata", "year": 1988, "doi": "10.1111/j.1365-246X.1988.tb01311.x", "url": "https://doi.org/10.1111/j.1365-246X.1988.tb01311.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modeling goal scoring in soccer as a renewal process", "authors": "J. Dixon, S. Coles", "year": 1997, "doi": "10.1016/S0167-9473(97)00033-7", "url": "https://doi.org/10.1016/S0167-9473(97)00033-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Instantaneous scoring intensity for team }k:\\quad \\lambda_k(t\\mid H_t)=\\lambda_{0k}(t)\\exp\\{X_t^T\\theta_k\\},\n\\\\\n\\text{Total intensity }\\lambda(t\\mid H_t)=\\sum_{k}\\lambda_k(t\\mid H_t),\n\\\\\n\\text{Conditional density of time to next goal }\\tau\\text{ (from current time 0):}\\quad f_{\\tau}(s\\mid H_0)=\\lambda(s\\mid H_0)\\exp\\Big(-\\int_0^s\\lambda(u\\mid H_0)du\\Big),\n\\\\\n\\text{and probability next goal by team k: }P(C=k\\mid \\tau=s,H_0)=\\frac{\\lambda_k(s\\mid H_0)}{\\lambda(s\\mid H_0)}.\n",
    "formula_name": "Time-to-Next-Goal via Inhomogeneous Poisson / Renewal Competing-Risks with Marked Point Process"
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
      "qwen/qwen3.7-flash": "lambda(t|\\mathcal{h}_t)=mu(t)+sum_{t_i<t}\\alphae^{-\\beta(t-t_i)}",
      "openai/gpt-5-mini": "\\text{instantaneousscoringintensityforteam}k:\\quadlambda_k(t\\midh_t)=lambda_{0k}(t)\\exp\\{x_t^t\\theta_k\\}\\\\\\text{totalintensity}lambda(t\\midh_t)=sum_{k}lambda_k(t\\midh_t)\\\\\\text{conditionaldensityoftimetonextgoal}\\tau\\text{(fromcurrenttime0):}\\quadf_{\\tau}(s\\midh_0)=lambda(s\\midh_0)\\exp\\big(-int_0^slambda(u\\midh_0)du\\big)\\\\\\text{andprobabilitynextgoalbyteamk:}p(c=k\\mid\\tau=sh_0)=frac{lambda_k(s\\midh_0)}{lambda(s\\midh_0)}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "alpha",
        "beta",
        "h_t",
        "mu(t)",
        "t"
      ],
      "openai/gpt-5-mini": [
        "\\tau",
        "\\theta_k",
        "h_t",
        "k",
        "lambda(t|h_t)",
        "lambda_k(t|h_t)",
        "lambda_{0k}(t)",
        "t",
        "x_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/01621459.2020.1717345",
        "authors",
        "doi",
        "https://doi.org/10.1080/01621459.2020.1717345",
        "self-excitingpointprocesses:modelingestimationandapplications",
        "title",
        "url",
        "year",
        "zhangnetal."
      ],
      "openai/gpt-5-mini": [
        "10.1007/0-387-21568-2",
        "10.1016/s0167-9473(97)00033-7",
        "10.1111/j.1365-246x.1988.tb01311.x"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Conditional Intensity ~ 0.2137 per minute",
      "openai/gpt-5-mini": "Predicted probability that a goal occurs within 10 minutes ≈0.3525; conditional probability that this next goal is home ≈0.6875, so joint ≈0.2425; away joint ≈0.11."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


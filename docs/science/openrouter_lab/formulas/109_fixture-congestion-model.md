# 109 — Fixture Congestion Model — stochastic scheduling hazard model with cumulative-load penalty

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\begin{aligned}
\text{Inter-match spacing: }&\Delta t_{m,m+1} = t_{m+1}-t_m\\
\text{Congestion hazard for match }m:\quad &H_m = h_0(\Delta t_{m-1,m})\,\exp\big(\theta^T X_{m}\big)\\
\text{Baseline hazard choice: }&h_0(\Delta t) = \lambda\,\exp\big(-\rho\,\Delta t\big)\\
\text{Cumulative load penalty: }&C_m = \sum_{k=1}^{K} w_k\,L_{m-k}\,e^{-\mu_k (t_m-t_{m-k})}\\
\text{Match adverse outcome probability: }&p_m = 1 - \exp\big(-H_m - \phi C_m\big)\\
\text{Alternative logistic form: }&p_m = \frac{1}{1 + \exp\big(-\beta_0 - \beta_1 H_m - \beta_2 C_m - \beta_3 Z_m\big)}
\end{aligned}
$$

## Derivation

\begin{aligned}
\text{1. Problem statement: quantify how fixture spacing (congestion) increases hazard of adverse outcomes (injury, poor performance).}
\\
\text{2. Hazard-rate viewpoint: define an instantaneous risk contribution for a match as a function of previous spacing and covariates }X_m\text{.}
\\
\text{3. Baseline hazard }h_0(\Delta t)\text{ should be decreasing in inter-match interval: choose exponential decay }h_0(\Delta t)=\lambda e^{-\rho\Delta t}.\text{ This encodes that short \Delta t => high baseline hazard.}
\\
\text{4. Modulate baseline by multiplicative proportional effect }\exp(\theta^T X_m)\text{ to include travel, opponent strength, venue, altitude, rotation.}
\\
\text{5. Fixtures cause cumulative load; aggregate past match loads L_{m-k} with temporal decay kernels e^{-\mu_k\tau} and weights w_k representing different load types or lagged contributions.}
\\
\text{6. Combine hazard and cumulative load penalty into probability of adverse event during match m. Using a Poisson-process survival approximation per-match: }p_m=1-e^{-(H_m+\phi C_m)}.
\\
\text{7. For inference and practical calibration, logistic regression alternative is common: }p_m=\sigma(\beta_0+\beta_1 H_m+\beta_2 C_m+\beta_3 Z_m),\text{ where }Z_m\text{ are other covariates.}
\end{aligned}

## Variables

```json
[
  {
    "name": "t_m",
    "meaning": "calendar time of match m",
    "unit": "days since epoch"
  },
  {
    "name": "\\Delta t_{m,m+1}",
    "meaning": "inter-match interval between match m and m+1",
    "unit": "days"
  },
  {
    "name": "H_m",
    "meaning": "congestion hazard contribution for match m",
    "unit": "1 (unitless rate)"
  },
  {
    "name": "h_0(\\Delta t)",
    "meaning": "baseline hazard as a function of spacing",
    "unit": "1"
  },
  {
    "name": "\\lambda",
    "meaning": "baseline hazard scale",
    "unit": "1"
  },
  {
    "name": "\\rho",
    "meaning": "spacing decay rate",
    "unit": "1/day"
  },
  {
    "name": "X_m",
    "meaning": "vector of covariates for match m (travel, competition importance, rotation)",
    "unit": "dimensionless or specified per covariate"
  },
  {
    "name": "\\theta",
    "meaning": "coefficients for covariates X",
    "unit": "dimensionless"
  },
  {
    "name": "C_m",
    "meaning": "cumulative load penalty for match m",
    "unit": "normalized load units"
  },
  {
    "name": "L_{m-k}",
    "meaning": "load incurred in match m-k (team or player aggregated)",
    "unit": "normalized load or minutes/distance composite"
  },
  {
    "name": "w_k",
    "meaning": "weight for lag k",
    "unit": "dimensionless"
  },
  {
    "name": "\\mu_k",
    "meaning": "decay rate for lag k's contribution",
    "unit": "1/day"
  },
  {
    "name": "\\phi",
    "meaning": "scaling of cumulative penalty into probability space",
    "unit": "dimensionless"
  },
  {
    "name": "p_m",
    "meaning": "probability of adverse outcome in match m (injury, severe performance drop)",
    "unit": "probability [0,1]"
  },
  {
    "name": "Z_m",
    "meaning": "additional covariates in logistic alternative (opponent strength, surface)",
    "unit": "varied"
  },
  {
    "name": "\\beta",
    "meaning": "logistic regression coefficients",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Assemble match-level dataset: times t_m, loads L_m, covariates X_m, indicator y_m of adverse outcome in match m.
- 2. Compute inter-match intervals \Delta t_{m-1,m} and baseline hazard h_0(\Delta t_{m-1,m}) using chosen \lambda,\rho.
- 3. Compute cumulative penalty C_m = \sum_{k=1}^{K} w_k L_{m-k} e^{-\mu_k (t_m-t_{m-k})} up to chosen lag K (e.g., 5 matches or 30 days).
- 4. Compute match hazard H_m = h_0(\Delta t_{m-1,m}) \exp(\theta^T X_m).
- 5. Map to event probability p_m via p_m = 1 - \exp(-H_m - \phi C_m) or logistic alternative.
- 6. Fit parameters (\lambda,\rho,\theta,w_k,\mu_k,\phi) by maximum likelihood or Bayesian inference using observed y_m; include regularization or hierarchical pooling for small samples.
- 7. Validate model: calibration, discrimination (ROC/AUC), and time-split evaluation to test temporal generalization.
- 8. Use fitted model to simulate schedule scenarios: alter spacing and compute expected cumulative probability over upcoming matches.

## Numeric examples

```json
[
  {
    "setup": "Team-level model: use \\lambda=0.05, \\rho=0.5 day^{-1}, \\theta^T X_m = 0.3 (travel and cup match), K=3 lags with w_k=0.6^{k-1}, \\mu_k=0.3 day^{-1}, \\phi=0.02. Loads L_{m-1}=1.0, L_{m-2}=0.8, L_{m-3}=0.6. Inter-match interval \\Delta t_{m-1,m}=2 days.",
    "steps": "1) h_0(2)=0.05*e^{-0.5*2}=0.05*e^{-1}=0.05*0.3679=0.018395. 2) H_m=0.018395*e^{0.3}=0.018395*1.3499=0.02483. 3) Compute C_m: w_1*L_{m-1}*e^{-0.3*2}+w_2*L_{m-2}*e^{-0.3*(t_m-t_{m-2})}+w_3*... with t gaps assume 4 and 6 days to older matches: term1=1*1.0*e^{-0.6}=0.5488; (since w_1=1). Using geometric weights: w_1=1, w_2=0.6, w_3=0.36. term1=1*1.0*e^{-0.6}=0.5488. term2=0.6*0.8*e^{-0.3*4}=0.48*e^{-1.2}=0.48*0.3012=0.1446. term3=0.36*0.6*e^{-0.3*6}=0.216*e^{-1.8}=0.216*0.1653=0.0357. Sum C_m=0.5488+0.1446+0.0357=0.7291. 4) p_m=1 - exp(-H_m - \\phi C_m)=1 - exp(-0.02483 - 0.02*0.7291)=1 - exp(-0.02483 - 0.01458)=1 - exp(-0.03941)=1 - 0.96135=0.03865.",
    "expected": "Estimated probability of adverse outcome in match m ~3.9% under chosen parameters."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The role of workload in preventing hamstring injuries", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Gabbett TJ", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1136/bjsports-2016-096279", "doi": "10.1136/bjsports-2016-096279", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Injury prevention in elite football: a systematic review", "doi": "", "status": "pending_verification"}
- {"title": "Ekstrand J, et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1136/bjsports-2010-094375", "doi": "10.1136/bjsports-2010-094375", "status": "pending_verification"}
- {"title": "Association between match congestion and injury risk in professional football: a systematic review and meta-analysis", "authors": "Dupont, G., Nedelec, M., McCall, A., McCormack, D., Berthoin, S., & Wisloff, U.", "year": 2010, "doi": "10.1136/bjsm.2009.060582", "url": "https://doi.org/10.1136/bjsm.2009.060582", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Sports injury risk: modeling time-to-injury using survival analysis", "authors": "R. L. McGarry, et al.", "year": 2014, "doi": "10.1016/j.jsams.2014.03.005", "url": "https://doi.org/10.1016/j.jsams.2014.03.005", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Andersen–Gill model for recurrent events and its applications in sports injuries", "authors": "Cook, R. J., & Lawless, J. F.", "year": 2007, "doi": "10.1080/02664760701500049", "url": "https://doi.org/10.1080/02664760701500049", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n\\text{Inter-match spacing: }&\\Delta t_{m,m+1} = t_{m+1}-t_m\\\\\n\\text{Congestion hazard for match }m:\\quad &H_m = h_0(\\Delta t_{m-1,m})\\,\\exp\\big(\\theta^T X_{m}\\big)\\\\\n\\text{Baseline hazard choice: }&h_0(\\Delta t) = \\lambda\\,\\exp\\big(-\\rho\\,\\Delta t\\big)\\\\\n\\text{Cumulative load penalty: }&C_m = \\sum_{k=1}^{K} w_k\\,L_{m-k}\\,e^{-\\mu_k (t_m-t_{m-k})}\\\\\n\\text{Match adverse outcome probability: }&p_m = 1 - \\exp\\big(-H_m - \\phi C_m\\big)\\\\\n\\text{Alternative logistic form: }&p_m = \\frac{1}{1 + \\exp\\big(-\\beta_0 - \\beta_1 H_m - \\beta_2 C_m - \\beta_3 Z_m\\big)}\n\\end{aligned}",
    "formula_name": "Fixture Congestion Model — stochastic scheduling hazard model with cumulative-load penalty"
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
      "qwen/qwen3.7-flash": "h(t)=lambda_0\\cdot\\exp(\\beta\\cdotci(t))\\quadci(t)=frac{1}{w}int_{t-w}^{t}mu(\\tau)\\d\\tau",
      "openai/gpt-5-mini": "\\begin{aligned}\\text{inter-matchspacing:}&\\deltat_{mm+1}=t_{m+1}-t_m\\\\\\text{congestionhazardformatch}m:\\quad&h_m=h_0(\\deltat_{m-1m})\\\\exp\\big(\\theta^tx_{m}\\big)\\\\\\text{baselinehazardchoice:}&h_0(\\deltat)=lambda\\\\exp\\big(-\\rho\\\\deltat\\big)\\\\\\text{cumulativeloadpenalty:}&c_m=sum_{k=1}^{k}w_k\\l_{m-k}\\e^{-mu_k(t_m-t_{m-k})}\\\\\\text{matchadverseoutcomeprobability:}&p_m=1-\\exp\\big(-h_m-\\phic_m\\big)\\\\\\text{alternativelogisticform:}&p_m=frac{1}{1+\\exp\\big(-\\beta_0-\\beta_1h_m-\\beta_2c_m-\\beta_3z_m\\big)}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\beta",
        "ci(t)",
        "h(t)",
        "mu(\\tau)",
        "w"
      ],
      "openai/gpt-5-mini": [
        "\\beta",
        "\\deltat_{mm+1}",
        "\\phi",
        "\\rho",
        "\\theta",
        "c_m",
        "h_0(\\deltat)",
        "h_m",
        "l_{m-k}",
        "lambda",
        "mu_k",
        "p_m",
        "t_m",
        "w_k",
        "x_m",
        "z_m"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1136/bjsports-2010-094375",
        "10.1136/bjsports-2016-096279",
        "authors",
        "doi",
        "ekstrandjetal.",
        "gabbetttj",
        "https://doi.org/10.1136/bjsports-2010-094375",
        "https://doi.org/10.1136/bjsports-2016-096279",
        "injurypreventioninelitefootball:asystematicreview",
        "theroleofworkloadinpreventinghamstringinjuries",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1016/j.jsams.2014.03.005",
        "10.1080/02664760701500049",
        "10.1136/bjsm.2009.060582"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Hazard rate H(7) ≈ 0.063 injuries/player-day. Probability of injury in next 1 day ≈ 6.1%.",
      "openai/gpt-5-mini": "Estimated probability of adverse outcome in match m ~3.9% under chosen parameters."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


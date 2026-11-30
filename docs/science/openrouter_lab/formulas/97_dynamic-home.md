# 97 — Dynamic λ Home

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\lambda_H(t) = \lambda_{H,0} \; e^{\beta_H \, S_H(t) + \gamma_H \, P(t) + \delta_H \, X_H(t)}
$$

## Derivation

We model the instantaneous scoring intensity (hazard) for the home team as a time-varying multiplicative exponential GLM driven by Markov state and pressure variables. Start from an inhomogeneous Poisson process with intensity \lambda_H(t). Let the baseline intensity be \lambda_{H,0}. Define a vector of additive drivers Z_H(t) = [S_H(t), P(t), X_H(t)] where S_H(t) is a discrete Markov chain state indicator mapped to a real score-pressure index, P(t) is a continuous pressure variable (e.g., aggregate game pressure), and X_H(t) are optional covariates (possession, fatigue). Using a log-link to ensure positivity: 

\begin{align*}
\log \lambda_H(t) &= \log \lambda_{H,0} + \beta_H S_H(t) + \gamma_H P(t) + \delta_H X_H(t) \\
\Rightarrow \lambda_H(t) &= \lambda_{H,0} \exp\left(\beta_H S_H(t) + \gamma_H P(t) + \delta_H X_H(t)\right).
\end{align*}

Justification: exponential link is the canonical choice for Poisson intensity GLM and yields multiplicative effects consistent with rate modeling. Markovian dependence enters through S_H(t), which itself evolves according to a finite-state Markov chain with transition rate matrix Q(t) possibly dependent on pressure P(t) (see cross-slot assumptions).

## Variables

```json
[
  {
    "name": "\\lambda_H(t)",
    "meaning": "Home-team instantaneous scoring intensity at time t",
    "unit": "events per unit time (e.g., goals per minute)"
  },
  {
    "name": "\\lambda_{H,0}",
    "meaning": "baseline home-team intensity (time-invariant)",
    "unit": "events per unit time"
  },
  {
    "name": "S_H(t)",
    "meaning": "Markov state index for home team at time t (see state mapping)",
    "unit": "dimensionless"
  },
  {
    "name": "P(t)",
    "meaning": "aggregate pressure at time t (captures crowd, score urgency)",
    "unit": "dimensionless or standardized z-score"
  },
  {
    "name": "X_H(t)",
    "meaning": "vector of additional covariates for home team (possession fraction, fatigue)",
    "unit": "varies by covariate; standardized where appropriate"
  },
  {
    "name": "\\beta_H",
    "meaning": "sensitivity coefficient of home intensity to Markov state S_H",
    "unit": "per unit S_H"
  },
  {
    "name": "\\gamma_H",
    "meaning": "sensitivity coefficient to pressure P",
    "unit": "per unit P"
  },
  {
    "name": "\\delta_H",
    "meaning": "vector of coefficients for X_H covariates",
    "unit": "per unit covariate"
  }
]
```

## Theoretical algorithm

- 1. Define Markov state space \mathcal{S} (e.g., {defensive, neutral, attacking}) and map observed discrete states to numerical S_H(t) values (e.g., -1,0,1).
- 2. Specify baseline \lambda_{H,0} from historical unconditional home scoring rate or set prior.
- 3. Specify covariate processes P(t), X_H(t); standardize if necessary.
- 4. Estimate parameters (\beta_H, \gamma_H, \delta_H) by maximum likelihood under a Poisson log-likelihood for event times or by Bayesian posterior using priors above. The log-likelihood for observed event times {t_i} on interval [0,T] is: 
   L = \sum_{i} \log \lambda_H(t_i) - \int_0^T \lambda_H(u) du.
- 5. For inference or prediction, compute \lambda_H(t) pointwise using the estimated parameters and observed Markov path S_H(t).
- 6. If S_H(t) uncertain, marginalize over Markov chain posterior: compute E[\lambda_H(t)] = \lambda_{H,0} E[\exp(\beta_H S_H(t)+...)] via forward filtering.
- 7. For live updates, update S_H(t) and covariates in real time and recompute \lambda_H(t) per step 5.

## Numeric examples

```json
[
  {
    "setup": "Consider a 90-minute match; time unit = minute. Baseline \\lambda_{H,0}=0.02 goals/min (1.8 per 90). Let S_H(t) be +1 when attacking, 0 neutral, -1 defensive. At t=70 min, team is attacking S_H=1, pressure P(t)=1.0 (standardized), X_H=0 (no extra covariates). Coefficients: \\beta_H=0.7, \\gamma_H=0.3, \\delta_H=0.",
    "steps": "Compute exponent = \\beta_H*S_H + \\gamma_H*P + \\delta_H*X = 0.7*1 + 0.3*1 + 0 = 1.0. Then \\lambda_H(70)=0.02 * e^{1.0} = 0.02 * 2.7182818 = 0.0543656 goals/min.",
    "expected": "Probability of scoring in the next 5 minutes ≈ 1 - exp(-5*0.0543656) = 1 - exp(-0.271828) ≈ 0.2387 (23.9%)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Continuous-time Markov models for football match dynamics", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "R. Turner, J. King, M. Wilson", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664763.2018.1481321", "doi": "10.1080/02664763.2018.1481321", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical analysis of soccer match data", "authors": "Dixon, M.J., Coles, S.G.", "year": 1997, "doi": "10.1002/9781118156903.ch18", "url": "https://doi.org/10.1002/9781118156903.ch18", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Hawkes processes in finance", "authors": "Bacry, E., Mastromatteo, I., Muzy, J.-F.", "year": 2015, "doi": "10.1142/S0219024915500101", "url": "https://doi.org/10.1142/S0219024915500101", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Point Processes and their Statistical Inference", "authors": "Daley, D.J., Vere-Jones, D.", "year": 2003, "doi": "10.1007/978-1-4757-4015-8", "url": "https://doi.org/10.1007/978-1-4757-4015-8", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\lambda_H(t) = \\lambda_{H,0} \\; e^{\\beta_H \\, S_H(t) + \\gamma_H \\, P(t) + \\delta_H \\, X_H(t)}",
    "formula_name": "Dynamic λ Home"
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
      "qwen/qwen3.7-flash": "lambda_h(t)=sum_{k=0}^{k}\\pi_k(t)\\lambda_{hk}",
      "openai/gpt-5-mini": "lambda_h(t)=lambda_{h0}\\e^{\\beta_h\\s_h(t)+\\gamma_h\\p(t)+\\delta_h\\x_h(t)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\pi_k(t)",
        "k",
        "lambda_h(t)",
        "lambda_{hk}",
        "t"
      ],
      "openai/gpt-5-mini": [
        "\\beta_h",
        "\\delta_h",
        "\\gamma_h",
        "lambda_h(t)",
        "lambda_{h0}",
        "p(t)",
        "s_h(t)",
        "x_h(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/02664763.2018.1481321",
        "authors",
        "continuous-timemarkovmodelsforfootballmatchdynamics",
        "doi",
        "https://doi.org/10.1080/02664763.2018.1481321",
        "r.turnerj.kingm.wilson",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/9781118156903.ch18",
        "10.1007/978-1-4757-4015-8",
        "10.1142/s0219024915500101"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "\\lambda_H(30) \\approx 0.099 \\text{ goals/min}",
      "openai/gpt-5-mini": "Probability of scoring in the next 5 minutes ≈ 1 - exp(-5*0.0543656) = 1 - exp(-0.271828) ≈ 0.2387 (23.9%)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


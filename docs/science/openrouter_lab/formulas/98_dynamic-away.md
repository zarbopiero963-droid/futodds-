# 98 — Dynamic λ Away

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\lambda_A(t) = \lambda_{A,0} \; e^{\beta_A \, S_A(t) + \gamma_A \, P(t) + \delta_A \, X_A(t)}
$$

## Derivation

Symmetric to the home-team derivation, the away-team instantaneous intensity is modeled as an inhomogeneous Poisson process with log-linear dependence on its Markov state and pressure. Starting from baseline \lambda_{A,0}, and covariate vector Z_A(t) = [S_A(t), P(t), X_A(t)]:

\begin{align*}
\log \lambda_A(t) &= \log \lambda_{A,0} + \beta_A S_A(t) + \gamma_A P(t) + \delta_A X_A(t) \\
\Rightarrow \lambda_A(t) &= \lambda_{A,0} \exp\left(\beta_A S_A(t) + \gamma_A P(t) + \delta_A X_A(t)\right).
\end{align*}

Notes on cross-dependence: pressure P(t) is shared between teams (e.g., score urgency). Markov chains S_H and S_A may be coupled; coupling can be represented by a joint CTMC or by using cross-covariates such as opponent state in X_A(t). For joint likelihood, events from both teams contribute: L = sum_{events} log lambda_{team}(t_i) - \int_0^T [\lambda_H(u)+\lambda_A(u)] du.

## Variables

```json
[
  {
    "name": "\\lambda_A(t)",
    "meaning": "Away-team instantaneous scoring intensity at time t",
    "unit": "events per unit time"
  },
  {
    "name": "\\lambda_{A,0}",
    "meaning": "baseline away-team intensity",
    "unit": "events per unit time"
  },
  {
    "name": "S_A(t)",
    "meaning": "Markov state index for away team at time t",
    "unit": "dimensionless"
  },
  {
    "name": "P(t)",
    "meaning": "aggregate pressure at time t (shared)",
    "unit": "dimensionless or standardized"
  },
  {
    "name": "X_A(t)",
    "meaning": "vector of additional away covariates",
    "unit": "varies; standardized where appropriate"
  },
  {
    "name": "\\beta_A",
    "meaning": "sensitivity coefficient to S_A",
    "unit": "per unit S_A"
  },
  {
    "name": "\\gamma_A",
    "meaning": "sensitivity coefficient to pressure P",
    "unit": "per unit P"
  },
  {
    "name": "\\delta_A",
    "meaning": "vector of coefficients for X_A",
    "unit": "per unit covariate"
  }
]
```

## Theoretical algorithm

- 1. Define away state space \mathcal{S}_A and mapping to numerical S_A(t). If coupling desired, define joint state space for (S_H,S_A).
- 2. Choose baseline \lambda_{A,0} from historical away rates or prior.
- 3. Prepare covariate streams P(t), X_A(t); standardize and align timestamps with event data.
- 4. Fit parameters by maximizing joint log-likelihood for both teams: 
   \ell(\theta)=\sum_{i \in H} \log \lambda_H(t_i)+\sum_{j \in A} \log \lambda_A(t_j) - \int_0^T (\lambda_H(u)+\lambda_A(u)) du, where \theta contains all parameters.
- 5. If Markov states unobserved, perform HMM inference jointly for both teams or marginalize as in slot 97.
- 6. For live predictions, update covariates and states and compute pointwise \lambda_A(t).

## Numeric examples

```json
[
  {
    "setup": "90-minute match, \\lambda_{A,0}=0.015 goals/min (1.35 per 90). At t=70 min, away is attacking S_A=1, pressure P=1.0, coefficients \\beta_A=0.5, \\gamma_A=0.2, \\delta_A=0.",
    "steps": "Exponent = 0.5*1 + 0.2*1 = 0.7. \\lambda_A(70)=0.015 * e^{0.7} = 0.015 * 2.01375 = 0.0302063 goals/min. Probability of scoring in next 5 minutes = 1 - exp(-5 * 0.0302063) = 1 - exp(-0.1510315) ≈ 0.1399 (14.0%).",
    "expected": "Lower than home example due to lower baseline and sensitivity."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Markov model for team possession and transitions in soccer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Franks, A., Miller, A., Bornn, L., Goldsberry, K.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.jstatsoft.2016.02.006", "doi": "10.1016/j.jstatsoft.2016.02.006", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The Hawkes process and its applications to sports events", "doi": "", "status": "pending_verification"}
- {"title": "Møller, J., Rasmussen, C.E. (chapter)", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-20928-4_10", "doi": "10.1007/978-3-642-20928-4_10", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\lambda_A(t) = \\lambda_{A,0} \\; e^{\\beta_A \\, S_A(t) + \\gamma_A \\, P(t) + \\delta_A \\, X_A(t)}",
    "formula_name": "Dynamic λ Away"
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
      "qwen/qwen3.7-flash": "lambda_a(t)=sum_{k=0}^{k}\\pi_k(t)\\lambda_{ak}",
      "openai/gpt-5-mini": "lambda_a(t)=lambda_{a0}\\e^{\\beta_a\\s_a(t)+\\gamma_a\\p(t)+\\delta_a\\x_a(t)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\pi_k(t)",
        "k",
        "lambda_a(t)",
        "lambda_{ak}",
        "t"
      ],
      "openai/gpt-5-mini": [
        "\\beta_a",
        "\\delta_a",
        "\\gamma_a",
        "lambda_a(t)",
        "lambda_{a0}",
        "p(t)",
        "s_a(t)",
        "x_a(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "openai/gpt-5-mini": [
        "10.1007/978-3-642-20928-4_10",
        "10.1016/j.jstatsoft.2016.02.006",
        "amarkovmodelforteampossessionandtransitionsinsoccer",
        "authors",
        "doi",
        "franksa.millera.bornnl.goldsberryk.",
        "https://doi.org/10.1007/978-3-642-20928-4_10",
        "https://doi.org/10.1016/j.jstatsoft.2016.02.006",
        "møllerj.rasmussenc.e.(chapter)",
        "thehawkesprocessanditsapplicationstosportsevents",
        "title",
        "url",
        "year"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


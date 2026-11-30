# 84 — Goal Next 15 Minutes — same intensity family over a 15-minute horizon

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
P(N_{[t,t+15)}\ge 1\mid\mathcal{F}_t)=1-\exp\!\left(-\int_t^{t+15}\lambda(s\mid\mathcal{F}_{s^-})\,ds\right),\qquad \Lambda_{15}=\tfrac{15}{10}\,\Lambda_{10}\ \text{(constant-rate case)}
$$

## Derivation

The derivation is identical to slot 83 with \Delta=15 instead of 10. Under a piecewise-constant intensity \lambda_k on intervals I_k of length \ell_k, \Lambda_{15}=\sum_k \lambda_k\,\ell_k over the subintervals covering [t,t+15). The Gamma-mixed predictive becomes P(\ge1)=1-\big(\beta'/(\beta'+15)\big)^{\alpha'} by the negative-binomial zero-probability. Because the horizon is longer, the posterior intensity may change within the window, so the time-varying integral must be computed rather than assumed constant.

## Variables

```json
[
  {
    "name": "\\Delta",
    "meaning": "horizon length (15 minutes)",
    "unit": "minutes"
  },
  {
    "name": "\\Lambda_{15}",
    "meaning": "expected goal count over 15 minutes",
    "unit": "goals"
  },
  {
    "name": "\\lambda_k",
    "meaning": "piecewise-constant intensity on interval k",
    "unit": "goals per minute"
  },
  {
    "name": "\\ell_k",
    "meaning": "length of interval k",
    "unit": "minutes"
  }
]
```

## Theoretical algorithm

- 1. Partition the 15-minute horizon into bins consistent with the intensity specification.
- 2. Compute \Lambda_{15}=\sum_k\lambda_k\ell_k using the current posterior mean or posterior draws.
- 3. Obtain P(\ge1)=1-\mathbb{E}[e^{-\Lambda_{15}}] over parameter uncertainty.
- 4. Use the closed form 1-(\beta'/(\beta'+15))^{\alpha'} when the rate is constant within the window.
- 5. Re-evaluate at every state change within the window.

## Numeric examples

```json
[
  {
    "setup": "Constant \\lambda=0.03 goals/min, horizon 15 min.",
    "steps": "\\Lambda_{15}=0.45; P(\\ge1)=1-e^{-0.45}=1-0.6376=0.3624.",
    "expected": "About 36.2% probability of at least one goal in the next 15 minutes."
  },
  {
    "setup": "Gamma posterior \\alpha'=5, \\beta'=180 min (as in slot 83).",
    "steps": "P(\\ge1)=1-(180/195)^5=1-0.6774^{...}\\approx 1-0.6584\\approx 0.3416.",
    "expected": "About 34.2% predictive probability over 15 minutes."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling the time between goals in football using survival analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Raftery, A. E., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/jbes.2011.11035", "doi": "10.1198/jbes.2011.11035", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Fatigue and performance decay in professional football: A Poisson regression approach", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M., & Coles, S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664769723347", "doi": "10.1080/02664769723347", "status": "pending_verification"}
- {"title": "Point Processes: Theory and Applications (Point Processes and Queues)", "doi": "", "status": "pending_verification"}
- {"title": "Pierre Brémaud", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4612-5947-1", "doi": "10.1007/978-1-4612-5947-1", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Mark J. Dixon, Stuart G. Coles", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "P(N_{[t,t+15)}\\ge 1\\mid\\mathcal{F}_t)=1-\\exp\\!\\left(-\\int_t^{t+15}\\lambda(s\\mid\\mathcal{F}_{s^-})\\,ds\\right),\\qquad \\Lambda_{15}=\\tfrac{15}{10}\\,\\Lambda_{10}\\ \\text{(constant-rate case)}",
    "formula_name": "Goal Next 15 Minutes — same intensity family over a 15-minute horizon"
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
      "qwen/qwen3.7-flash": "p(\\text{goal}_{[tt+15]})=1-\\exp(-int_{t}^{t+15}lambda(s\\mid\\mathbf{x}_s)\\ds)",
      "anthropic/claude-haiku-5.5": "p(n_{[tt+15)}\\ge1\\mid\\mathcal{f}_t)=1-\\exp\\!(-int_t^{t+15}lambda(s\\mid\\mathcal{f}_{s^-})\\ds)\\qquadlambda_{15}=\\tfrac{15}{10}\\lambda_{10}\\\\text{(constant-ratecase)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\gamma",
        "g(s)",
        "p",
        "t"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\delta",
        "\\ell_k",
        "lambda_k",
        "lambda_{15}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/02664769723347",
        "10.1198/jbes.2011.11035",
        "authors",
        "dixonm.&coless.",
        "doi",
        "fatigueandperformancedecayinprofessionalfootball:apoissonregressionapproach",
        "https://doi.org/10.1080/02664769723347",
        "https://doi.org/10.1198/jbes.2011.11035",
        "modellingthetimebetweengoalsinfootballusingsurvivalanalysis",
        "rafterya.e.etal.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-1-4612-5947-1",
        "10.1111/1467-9876.00065",
        "authors",
        "doi",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://link.springer.com/book/10.1007/978-1-4612-5947-1",
        "markj.dixonstuartg.coles",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "pierrebrémaud",
        "pointprocesses:theoryandapplications(pointprocessesandqueues)",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "P(Goal Next 15 Min) ≈ 0.299",
      "anthropic/claude-haiku-5.5": "About 34.2% predictive probability over 15 minutes."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


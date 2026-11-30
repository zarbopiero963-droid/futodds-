# I26 — Second Goal Risk

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `INTERPRETATION_ONLY`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
R_{2G}(t, \mathbf{x}) = \Pr\big(N_{\text{team}}(T) - N_{\text{team}}(t) \ge 1 \;\big|\; \mathcal{F}_t,\ \text{lead}(t)=\ell\big) \quad\text{with}\quad \text{lead}(t)=\ell \ge 1,\; \text{i.e. } R_{2G}(t)=1-\Pr\big(\text{no further goal by opponent before }T\big)
$$

## Derivation

Let N_A(t), N_B(t) be counting processes for goals of teams A and B. Let D(t)=N_A(t)-N_B(t) be the score differential. Model each team's goals as an inhomogeneous Poisson process with intensity \lambda_A(t)=\exp(\alpha_A+\beta_A D(t)+\gamma^\top \mathbf{x}_t), similarly for B. Conditional on the lead state D(t)=\ell, the probability that the leading team (say A) scores at least once in [t,T] is 1-\exp\big(-\int_t^T \lambda_A(s)\,ds\big); the 'second goal risk' in the sense of a second goal by the leader is defined analogously with the leading team's intensity, and a 'second goal by either side' is 1-\exp\big(-\int_t^T(\lambda_A+\lambda_B)\,ds\big). Step 1: specify the intensity model. Step 2: integrate the intensity over the remaining time. Step 3: condition on the current state \mathcal{F}_t.

## Variables

```json
[
  {
    "name": "t",
    "meaning": "current match minute",
    "unit": "minutes"
  },
  {
    "name": "T",
    "meaning": "full-time horizon (typically 90 plus stoppage)",
    "unit": "minutes"
  },
  {
    "name": "N_A, N_B",
    "meaning": "cumulative goal counts for teams A and B",
    "unit": "goals (dimensionless counts)"
  },
  {
    "name": "D(t)",
    "meaning": "score differential N_A(t)-N_B(t)",
    "unit": "goals"
  },
  {
    "name": "lambda_A(t)",
    "meaning": "instantaneous goal intensity of team A",
    "unit": "goals per minute"
  },
  {
    "name": "x_t",
    "meaning": "covariate vector (e.g. red cards, xG rate, time)",
    "unit": "mixed; see parameters"
  },
  {
    "name": "R_2G",
    "meaning": "probability of at least one further goal in the window",
    "unit": "probability in [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Define the state at time t: score differential ell and covariates x_t.
- 2. Specify the conditional intensity lambda_A(s) for s in [t,T].
- 3. Compute the integrated intensity Lambda_A = integral from t to T of lambda_A(s) ds.
- 4. Compute R_2G = 1 - exp(-Lambda_A) (or the either-team variant with lambda_A+lambda_B).
- 5. Report the probability together with its parameter uncertainty propagated through the intensity.

## Numeric examples

```json
[
  {
    "setup": "Leader intensity lambda_A = 0.025 goals/min constant, remaining window T-t = 30 min",
    "steps": "Lambda_A = 0.025 x 30 = 0.75; R_2G = 1 - exp(-0.75) = 1 - 0.472 = 0.528",
    "expected": "About 0.53 probability the leader scores again before full time under this constant-intensity assumption"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Football (Soccer) Data", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Dynamic Modelling of Goals in Football (Dixon-Robinson framework)", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Robinson, M.E.", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "R_{2G}(t, \\mathbf{x}) = \\Pr\\big(N_{\\text{team}}(T) - N_{\\text{team}}(t) \\ge 1 \\;\\big|\\; \\mathcal{F}_t,\\ \\text{lead}(t)=\\ell\\big) \\quad\\text{with}\\quad \\text{lead}(t)=\\ell \\ge 1,\\; \\text{i.e. } R_{2G}(t)=1-\\Pr\\big(\\text{no further goal by opponent before }T\\big)",
    "formula_name": "Second Goal Risk"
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
      "qwen/qwen3.7-flash": "$r_2(t_1)=1-\\exp(-int_{t_1}^{t_{\\text{end}}}lambda(u)[1+\\delta\\cdot\\mathbb{i}(u>t_1)]du)$",
      "anthropic/claude-haiku-5.5": "r_{2g}(t\\mathbf{x})=\\pr\\big(n_{\\text{team}}(t)-n_{\\text{team}}(t)\\ge1\\\\big|\\\\mathcal{f}_t\\\\text{lead}(t)=\\ell\\big)\\quad\\text{with}\\quad\\text{lead}(t)=\\ell\\ge1\\\\text{i.e.}r_{2g}(t)=1-\\pr\\big(\\text{nofurthergoalbyopponentbefore}t\\big)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\delta",
        "lambda(u)",
        "r_2",
        "t_1",
        "t_end"
      ],
      "anthropic/claude-haiku-5.5": [
        "d(t)",
        "lambda_a(t)",
        "n_an_b",
        "r_2g",
        "t",
        "x_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "authors",
        "dixonm.j.coless.g.",
        "dixonm.j.robinsonm.e.",
        "doi",
        "dynamicmodellingofgoalsinfootball(dixon-robinsonframework)",
        "https://doi.org/10.1111/1467-9876.00065",
        "modellingfootball(soccer)data",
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


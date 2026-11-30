# I02 — Goal Pressure (GP)

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle GP_{t}^{(p)} = \Pr\big( G_{t:t+H} =1 \mid \mathcal{F}_t \big) = 1-\exp\left(-\int_t^{t+H} \lambda(s;\mathbf{x}_s,\theta)\,ds\right),
$$

## Derivation

Goal Pressure (GP) is defined as the short-horizon hazard-derived probability of at least one goal occurring in the future horizon [t,t+H] conditional on observed history \mathcal{F}_t. Model the instantaneous goal event as an inhomogeneous Poisson process with intensity (hazard) \lambda(s;\mathbf{x}_s,\theta) driven by pressure-related covariates \mathbf{x}_s (which may include PI_t from slot I01). For an inhomogeneous Poisson process, the probability of zero events in [t,t+H] is \exp\big(-\int_t^{t+H} \lambda(s) ds\big). Therefore the probability of at least one goal is complement: GP=1-\exp(-\Lambda_{t,H}) where \Lambda_{t,H}=\int_t^{t+H} \lambda(s;\mathbf{x}_s,\theta) ds. \n\nCommon parametric form: log-linear hazard (Cox/Poisson regression-style) \lambda(s;\mathbf{x}_s,\theta)=\exp(\beta_0 + \beta^\top \mathbf{x}_s). If covariates are approximated constant over short horizon, \Lambda_{t,H} \approx H\cdot \exp(\beta_0+\beta^\top\mathbf{x}_t). Then GP=1-\exp\big(-H\,e^{\beta_0+\beta^\top\mathbf{x}_t}\big).

## Variables

```json
[
  {
    "name": "GP_{t}^{(p)}",
    "meaning": "Goal Pressure: probability of at least one goal in horizon H from time t",
    "unit": "probability (0-1)"
  },
  {
    "name": "G_{t:t+H}",
    "meaning": "indicator that at least one goal occurs in [t,t+H]",
    "unit": "binary"
  },
  {
    "name": "\\mathcal{F}_t",
    "meaning": "filtration: information available up to time t",
    "unit": "information set"
  },
  {
    "name": "\\lambda(s;\\mathbf{x}_s,\\theta)",
    "meaning": "instantaneous event intensity (hazard) at time s given covariates and parameters",
    "unit": "events per unit time"
  },
  {
    "name": "H",
    "meaning": "prediction horizon length",
    "unit": "time (minutes, seconds)"
  },
  {
    "name": "\\mathbf{x}_s",
    "meaning": "vector of covariates at time s (may include PI, location, manpower)",
    "unit": "feature-specific"
  },
  {
    "name": "\\theta,\\beta",
    "meaning": "model parameters",
    "unit": "parameter units consistent with linear predictor"
  }
]
```

## Theoretical algorithm

- 1. Specify covariates \mathbf{x}_s to include pressure indicators (e.g., PI_t), contextual variables (score, manpower), and time features (elapsed time).
- 2. Choose parametric hazard form: typical choice \lambda(s;\mathbf{x}_s,\theta)=\exp(\beta_0+\beta^\top\mathbf{x}_s).
- 3. Fit parameters \theta via maximum likelihood using historical timestamped goal events: log-likelihood for inhomogeneous Poisson over observed events times {t_j} is L=\sum_j \log\lambda(t_j;\mathbf{x}_{t_j}) - \int_{0}^{T} \lambda(s;\mathbf{x}_s) ds, or use partial likelihood if Cox model chosen.
- 4. Assess goodness-of-fit and check residuals (e.g., time-rescaling theorem / randomized quantile residuals).
- 5. For real-time prediction at time t, approximate \Lambda_{t,H}=\int_t^{t+H} \lambda(s;\mathbf{x}_s,\theta) ds. If covariates constant: \Lambda\approx H\,e^{\beta_0+\beta^\top\mathbf{x}_t}. If time-varying, integrate numerically.
- 6. Compute GP_t = 1-\exp(-\Lambda_{t,H}).
- 7. Provide uncertainty bands by propagating parameter uncertainty using delta method or sampling from parameter posterior if Bayesian estimation used.
- 8. If event clustering/self-excitation suspected, extend model: let \lambda(s)=\mu(\mathbf{x}_s)+\sum_{t_j<s} g(s-t_j) (Hawkes addition) and recompute GP via numerically integrating conditional intensity. 

## Numeric examples

```json
[
  {
    "setup": "Short-horizon H=5 minutes. Covariates: intercept and PI_t from slot I01. Fit (hypothetical) parameters \\beta_0 = -4.0, \\beta_{PI}=3.0. Observed PI_t=0.25 at time t (from previous numeric example).",
    "steps": "Linear predictor LP = \\beta_0 + \\beta_{PI} * PI_t = -4.0 + 3.0*0.25 = -4.0 + 0.75 = -3.25. Intensity per minute: \\lambda = exp(LP) = exp(-3.25) \\approx 0.0388 events per minute. For H=5, \\Lambda = H * \\lambda = 5 * 0.0388 = 0.194. GP = 1 - exp(-0.194) = 1 - 0.8239 = 0.1761.",
    "expected": "Probability of at least one goal in next 5 minutes GP \\approx 0.176 (17.6%)."
  },
  {
    "setup": "Time-varying covariate: suppose PI over next 5 minutes expected to increase linearly from 0.25 to 0.50; approximate \\Lambda by trapezoidal rule. Use same \\beta.",
    "steps": "At minute s relative index u in [0,5], PI(u)=0.25 + (0.50-0.25)*u/5 = 0.25+0.05u. Integrate \\lambda(u)=exp(-4 + 3*PI(u)). Compute approximate average intensity at endpoints: \\lambda(0)=exp(-3.25)=0.0388, \\lambda(5)=exp(-4+3*0.50)=exp(-2.5)=0.0821. Trapezoid \\Lambda \\approx (5/2)*(0.0388+0.0821)=2.5*0.1209=0.3023. GP=1-exp(-0.3023)=0.259.",
    "expected": "GP \\approx 0.259 (25.9%)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Modeling the occurrence of goals in soccer matches", "authors": "D. Dixon and S. Coles", "year": 1997, "doi": "10.1111/1467-985X.00032", "url": "https://doi.org/10.1111/1467-985X.00032", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Statistical Models Based on Counting Processes", "authors": "A. Aalen, O. Borgan, H. Gjessing", "year": 2008, "doi": "10.1007/978-0-387-68505-5", "url": "https://doi.org/10.1007/978-0-387-68505-5", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Hawkes processes in finance", "authors": "R. Bacry, I. Mastromatteo, J.-F. Muzy", "year": 2015, "doi": "10.1109/TCI.2015.2421934", "url": "https://doi.org/10.1109/TCI.2015.2421934", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle GP_{t}^{(p)} = \\Pr\\big( G_{t:t+H} =1 \\mid \\mathcal{F}_t \\big) = 1-\\exp\\left(-\\int_t^{t+H} \\lambda(s;\\mathbf{x}_s,\\theta)\\,ds\\right),",
    "formula_name": "Goal Pressure (GP)"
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
      "qwen/qwen3.7-flash": "gp=frac{sum_{i=1}^{n}\\mathbb{e}[p_i]}{n\\cdotmu_{base}}",
      "openai/gpt-5-mini": "\\displaystylegp_{t}^{(p)}=\\pr\\big(g_{t:t+h}=1\\mid\\mathcal{f}_t\\big)=1-\\exp(-int_t^{t+h}lambda(s\\mathbf{x}_s\\theta)\\ds)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathbb{e}[p_i]",
        "gp",
        "mu_{base}",
        "n"
      ],
      "openai/gpt-5-mini": [
        "\\mathbf{x}_s",
        "\\mathcal{f}_t",
        "\\theta\\beta",
        "g_{t:t+h}",
        "gp_{t}^{(p)}",
        "h",
        "lambda(s\\mathbf{x}_s\\theta)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "openai/gpt-5-mini": [
        "10.1007/978-0-387-68505-5",
        "10.1109/tci.2015.2421934",
        "10.1111/1467-985x.00032"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "GP \\approx 2.12 (double the baseline chance creation rate)",
      "openai/gpt-5-mini": "GP \\approx 0.259 (25.9%)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 74 — Hazard Model (continuous-time event-intensity / proportional-hazards family, with Bayesian and temporal-forecasting extension)

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
h(t \mid \mathbf{x}) = \lim_{\Delta t \to 0^{+}} \frac{P(t \le T < t+\Delta t \mid T \ge t, \mathbf{x})}{\Delta t} = \frac{f(t \mid \mathbf{x})}{S(t \mid \mathbf{x})}, \qquad S(t \mid \mathbf{x}) = \exp\!\left(-\int_0^{t} h(u \mid \mathbf{x})\,du\right)
\quad\text{(Cox PH)}:\quad h(t \mid \mathbf{x}) = h_0(t)\,\exp(\boldsymbol{\beta}^{\top}\mathbf{x})
\quad\text{(Bayesian)}:\quad \boldsymbol{\beta} \sim \pi(\boldsymbol{\beta}),\ \ p(\boldsymbol{\beta}\mid\mathcal{D}) \propto \pi(\boldsymbol{\beta})\prod_{i} \left[h(t_i\mid\mathbf{x}_i)^{\delta_i} S(t_i\mid\mathbf{x}_i)\right]
$$

## Derivation

Start from the definition of the conditional density f(t|x) of the event time T and the survival function S(t|x)=P(T>t|x). By the chain rule of conditional probability, P(t\le T<t+\Delta t\mid T\ge t)=\frac{S(t)-S(t+\Delta t)}{S(t)}. Dividing by \Delta t and letting \Delta t\to 0 gives h(t)=-\frac{d}{dt}\ln S(t)=f(t)/S(t), hence S(t)=\exp(-\int_0^t h). For the Cox model, the hazard factorises as h_0(t)\exp(\beta^\top x); the partial likelihood L(\beta)=\prod_{i:\delta_i=1}\frac{\exp(\beta^\top x_i)}{\sum_{j\in R(t_i)}\exp(\beta^\top x_j)} eliminates h_0 because baseline cancels in each risk-set ratio. For the Bayesian version, the right-censored individual-level likelihood is L_i=h(t_i)^{\delta_i}S(t_i), with \delta_i\in\{0,1\} the event indicator; the posterior follows by Bayes' rule. For a piecewise-constant baseline h_0(t)=\lambda_k on intervals (s_{k-1},s_k], the cumulative hazard is linear in exposure, which yields conjugate Gamma updates for \lambda_k given the exposures and event counts. Temporal forecasting uses the posterior predictive P(T>t+s\mid T>t,\mathcal{D})=\int \frac{S(t+s\mid x,\theta)}{S(t\mid x,\theta)}\,p(\theta\mid\mathcal{D})\,d\theta.

## Variables

```json
[
  {
    "name": "T",
    "meaning": "non-negative random event time",
    "unit": "time units (e.g. s, min, match-minute)"
  },
  {
    "name": "t",
    "meaning": "elapsed time since origin",
    "unit": "time units"
  },
  {
    "name": "h(t|x)",
    "meaning": "instantaneous hazard rate (event intensity)",
    "unit": "1/time"
  },
  {
    "name": "S(t|x)",
    "meaning": "survival function",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "f(t|x)",
    "meaning": "event-time density",
    "unit": "1/time"
  },
  {
    "name": "x",
    "meaning": "covariate vector",
    "unit": "covariate-specific"
  },
  {
    "name": "beta",
    "meaning": "regression coefficients",
    "unit": "log-hazard ratio per covariate unit"
  },
  {
    "name": "h_0(t)",
    "meaning": "baseline hazard",
    "unit": "1/time"
  },
  {
    "name": "delta_i",
    "meaning": "event indicator (1 = observed event, 0 = censored)",
    "unit": "binary"
  },
  {
    "name": "D",
    "meaning": "observed data {(t_i, delta_i, x_i)}",
    "unit": "-"
  }
]
```

## Theoretical algorithm

- 1. Specify the hazard parametrisation (Cox, parametric Weibull/log-logistic, or piecewise-constant).
- 2. Choose priors pi(beta) and pi(lambda_k) (Gaussian for beta, Gamma for baseline levels).
- 3. Build the likelihood from event and censoring contributions L_i = h(t_i|x_i)^{delta_i} S(t_i|x_i).
- 4. Compute the posterior p(theta|D) analytically when conjugate, otherwise by MCMC or Laplace approximation.
- 5. Evaluate the posterior predictive survival P(T>t+s | T>t, D) by averaging over posterior draws.
- 6. Check proportional hazards via scaled Schoenfeld residuals and posterior predictive checks.
- 7. Produce calibrated forecasts and assess them with the Brier score at horizon s and the concordance index.

## Numeric examples

```json
[
  {
    "setup": "Piecewise-constant baseline with two intervals; exposures E1=10, E2=5 time units; observed events d1=4, d2=2; Gamma(a=1,b=1) prior on each lambda_k; ignoring covariates.",
    "steps": "Posterior shape a_k + d_k, rate b_k + E_k. Interval 1: Gamma(5, 11), mean 5/11 = 0.4545. Interval 2: Gamma(3, 6), mean 3/6 = 0.5000. Cumulative hazard to t=15: 10*0.4545 + 5*0.5000 = 7.045.",
    "expected": "Posterior mean survival S(15) approx exp(-7.045) approx 0.00087 under the averaged hazard; posterior predictive of surviving a further 2 units from t=15 depends on the final-interval rate 0.5000, giving approx exp(-1.0) = 0.368."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Regression Models and Life Tables", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "David R. Cox", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.2517-6161.1972.tb00899.x", "doi": "10.1111/j.2517-6161.1972.tb00899.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Partial Likelihood", "authors": "D. R. Cox", "year": 1975, "doi": "10.1093/biomet/62.2.269", "url": "https://doi.org/10.1093/biomet/62.2.269", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bayesian Survival Analysis", "authors": "J. G. Ibrahim, M.-H. Chen, D. Sinha", "year": 2001, "doi": "10.1007/978-1-4757-3447-8", "url": "https://doi.org/10.1007/978-1-4757-3447-8", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "h(t \\mid \\mathbf{x}) = \\lim_{\\Delta t \\to 0^{+}} \\frac{P(t \\le T < t+\\Delta t \\mid T \\ge t, \\mathbf{x})}{\\Delta t} = \\frac{f(t \\mid \\mathbf{x})}{S(t \\mid \\mathbf{x})}, \\qquad S(t \\mid \\mathbf{x}) = \\exp\\!\\left(-\\int_0^{t} h(u \\mid \\mathbf{x})\\,du\\right)\n\\quad\\text{(Cox PH)}:\\quad h(t \\mid \\mathbf{x}) = h_0(t)\\,\\exp(\\boldsymbol{\\beta}^{\\top}\\mathbf{x})\n\\quad\\text{(Bayesian)}:\\quad \\boldsymbol{\\beta} \\sim \\pi(\\boldsymbol{\\beta}),\\ \\ p(\\boldsymbol{\\beta}\\mid\\mathcal{D}) \\propto \\pi(\\boldsymbol{\\beta})\\prod_{i} \\left[h(t_i\\mid\\mathbf{x}_i)^{\\delta_i} S(t_i\\mid\\mathbf{x}_i)\\right]",
    "formula_name": "Hazard Model (continuous-time event-intensity / proportional-hazards family, with Bayesian and temporal-forecasting extension)"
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
      "qwen/qwen3.7-flash": "h(t|x)=h_0(t)\\exp(\\beta^tx)",
      "anthropic/claude-haiku-5.5": "h(t\\mid\\mathbf{x})=\\lim_{\\deltat\\to0^{+}}frac{p(t\\let<t+\\deltat\\midt\\get\\mathbf{x})}{\\deltat}=frac{f(t\\mid\\mathbf{x})}{s(t\\mid\\mathbf{x})}\\qquads(t\\mid\\mathbf{x})=\\exp\\!(-int_0^{t}h(u\\mid\\mathbf{x})\\du)\\quad\\text{(coxph)}:\\quadh(t\\mid\\mathbf{x})=h_0(t)\\\\exp(\\boldsymbol{\\beta}^{\\top}\\mathbf{x})\\quad\\text{(bayesian)}:\\quad\\boldsymbol{\\beta}\\sim\\pi(\\boldsymbol{\\beta})\\\\p(\\boldsymbol{\\beta}\\mid\\mathcal{d})\\propto\\pi(\\boldsymbol{\\beta})\\prod_{i}[h(t_i\\mid\\mathbf{x}_i)^{\\delta_i}s(t_i\\mid\\mathbf{x}_i)]"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\beta$",
        "$h(t|x)$",
        "$h_0(t)$",
        "$t$",
        "$x$"
      ],
      "anthropic/claude-haiku-5.5": [
        "beta",
        "d",
        "delta_i",
        "f(t|x)",
        "h(t|x)",
        "h_0(t)",
        "s(t|x)",
        "t",
        "x"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1111/j.2517-6161.1972.tb00899.x",
        "authors",
        "davidr.cox",
        "doi",
        "https://rss.onlinelibrary.wiley.com/doi/10.1111/j.2517-6161.1972.tb00899.x",
        "regressionmodelsandlifetables",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-1-4757-3447-8",
        "10.1093/biomet/62.2.269",
        "10.1111/j.2517-6161.1972.tb00899.x"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Treatment reduces hazard by 50% compared to control.",
      "anthropic/claude-haiku-5.5": "Posterior mean survival S(15) approx exp(-7.045) approx 0.00087 under the averaged hazard; posterior predictive of surviving a further 2 units from t=15 depends on the final-interval rate 0.5000, giving approx exp(-1.0) = 0.368."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


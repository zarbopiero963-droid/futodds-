# 83 — Goal Next 10 Minutes — time-inhomogeneous Poisson / Bayesian goal-intensity model over a fixed horizon

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
N_{[t,t+\Delta)} \sim \mathrm{Poisson}\!\left(\Lambda(t,\Delta)\right),\qquad \Lambda(t,\Delta)=\int_{t}^{t+\Delta}\lambda(s\mid\mathcal{F}_{s^-})\,ds,\qquad P(N_{[t,t+\Delta)}\ge 1\mid\mathcal{F}_t)=1-\exp\!\big(-\Lambda(t,\Delta)\big)
$$

## Derivation

Let the goal process for one team be a counting process N(t) with intensity \lambda(t\mid\mathcal{F}_{t^-}) (Brémaud, 1981). Partition [t,t+\Delta) into n sub-intervals of width h=\Delta/n. Conditionally on the past, the number of events in each sub-interval is Bernoulli with success probability \approx \lambda h as h\to 0. The product of independent Bernoulli factors converges to a Poisson distribution with mean \int_t^{t+\Delta}\lambda(s)\,ds, giving P(N=k)=\Lambda^k e^{-\Lambda}/k!. Setting k=0 yields P(\text{no goal})=e^{-\Lambda}, hence P(\text{goal in }10\text{ min})=1-e^{-\Lambda}. Two teams are modelled by independent (or jointly dependent, via a shared Poisson/bivariate component) intensities; the match-level mixture is obtained by integrating over the score state.\n\nBayesian treatment: place a Gamma prior on a baseline rate \mu\sim\mathrm{Gamma}(\alpha,\beta) and a log-linear covariate model \log\lambda(t)=\mu+\mathbf{x}(t)^\top\boldsymbol\gamma. Posterior predictive for \Lambda uses the conjugate update \alpha'=\alpha+\sum N_i, \beta'=\beta+\sum \Delta_i (for piecewise-constant rates), so the predictive count is negative-binomial with pmf NB(r=\alpha',p=\beta'/(\beta'+\Delta)).

## Variables

```json
[
  {
    "name": "N(t)",
    "meaning": "cumulative goal count of the team up to time t",
    "unit": "goals (dimensionless count)"
  },
  {
    "name": "\\lambda(t\\mid\\mathcal{F}_{t^-})",
    "meaning": "conditional goal intensity given match history",
    "unit": "goals per minute"
  },
  {
    "name": "\\Delta",
    "meaning": "prediction horizon (e.g. 10 minutes)",
    "unit": "minutes"
  },
  {
    "name": "\\Lambda(t,\\Delta)",
    "meaning": "expected number of goals in the horizon",
    "unit": "goals (dimensionless)"
  },
  {
    "name": "\\mathcal{F}_t",
    "meaning": "filtration: all match information observed up to t",
    "unit": "—"
  }
]
```

## Theoretical algorithm

- 1. Specify the intensity \lambda(t\mid\mathcal{F}_{t^-}) through a log-linear or piecewise-constant form in time and state covariates.
- 2. Place priors on baseline and covariate parameters; write the posterior given the observed past event history.
- 3. At time t, compute the posterior-predictive distribution of \Lambda(t,\Delta)=\int_t^{t+\Delta}\lambda(s)\,ds, integrating over parameter uncertainty.
- 4. Convert to the event probability P(\geq 1\text{ goal})=1-\mathbb{E}[e^{-\Lambda}] (Gamma-mixed Poisson gives closed form via negative binomial).
- 5. Update the intensity whenever a state change (goal, card, substitution) occurs, using the filtration.
- 6. Report the predictive probability with its posterior credible interval.

## Numeric examples

```json
[
  {
    "setup": "Baseline intensity \\lambda=0.03 goals/min, horizon \\Delta=10 min, no covariates.",
    "steps": "\\Lambda=0.03\\times 10=0.30. P(\\ge1)=1-e^{-0.30}=1-0.7408=0.2592.",
    "expected": "Approximately 25.9% probability of at least one goal in the next 10 minutes."
  },
  {
    "setup": "Gamma prior \\alpha=2, \\beta=60 min; observed 3 goals over 120 min of history.",
    "steps": "\\alpha'=2+3=5, \\beta'=60+120=180. Posterior mean rate =5/180=0.0278 goals/min. \\Lambda_{10}=0.278; P(\\ge1)=1-(\\beta'/(\\beta'+10))^{\\alpha'}=1-(180/190)^5\\approx 0.2468.",
    "expected": "About 24.7% predictive probability, slightly below the baseline due to shrinkage."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Bayesian hierarchical model for predicting the number of goals in football matches", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Baio, G., & Blangiardo, M.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11222-009-9142-2", "doi": "10.1007/s11222-009-9142-2", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Non-homogeneous Poisson processes for modelling goal arrivals in football", "doi": "", "status": "pending_verification"}
- {"title": "Kharroubi, I., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664763.2015.1088858", "doi": "10.1080/02664763.2015.1088858", "status": "pending_verification"}
- {"title": "Point Processes: Theory and Applications (Point Processes and Queues)", "doi": "", "status": "pending_verification"}
- {"title": "Pierre Brémaud", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4612-5947-1", "doi": "10.1007/978-1-4612-5947-1", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Mark J. Dixon, Stuart G. Coles", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis, 3rd ed.", "doi": "", "status": "pending_verification"}
- {"title": "Andrew Gelman et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b16018", "doi": "10.1201/b16018", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "N_{[t,t+\\Delta)} \\sim \\mathrm{Poisson}\\!\\left(\\Lambda(t,\\Delta)\\right),\\qquad \\Lambda(t,\\Delta)=\\int_{t}^{t+\\Delta}\\lambda(s\\mid\\mathcal{F}_{s^-})\\,ds,\\qquad P(N_{[t,t+\\Delta)}\\ge 1\\mid\\mathcal{F}_t)=1-\\exp\\!\\big(-\\Lambda(t,\\Delta)\\big)",
    "formula_name": "Goal Next 10 Minutes — time-inhomogeneous Poisson / Bayesian goal-intensity model over a fixed horizon"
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
      "qwen/qwen3.7-flash": "p(\\text{goal}_{[tt+10]})=1-\\exp(-int_{t}^{t+10}lambda(s\\mid\\mathbf{x}_s)\\ds)",
      "anthropic/claude-haiku-5.5": "n_{[tt+\\delta)}\\sim\\mathrm{poisson}\\!(lambda(t\\delta))\\qquadlambda(t\\delta)=int_{t}^{t+\\delta}lambda(s\\mid\\mathcal{f}_{s^-})\\ds\\qquadp(n_{[tt+\\delta)}\\ge1\\mid\\mathcal{f}_t)=1-\\exp\\!\\big(-lambda(t\\delta)\\big)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathbf{x}_s",
        "lambda(s)",
        "p",
        "t"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\delta",
        "\\mathcal{f}_t",
        "lambda(t\\delta)",
        "lambda(t\\mid\\mathcal{f}_{t^-})",
        "n(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11222-009-9142-2",
        "10.1080/02664763.2015.1088858",
        "abayesianhierarchicalmodelforpredictingthenumberofgoalsinfootballmatches",
        "authors",
        "baiog.&blangiardom.",
        "doi",
        "https://doi.org/10.1007/s11222-009-9142-2",
        "https://doi.org/10.1080/02664763.2015.1088858",
        "kharroubii.etal.",
        "non-homogeneouspoissonprocessesformodellinggoalarrivalsinfootball",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-1-4612-5947-1",
        "10.1111/1467-9876.00065",
        "10.1201/b16018",
        "andrewgelmanetal.",
        "authors",
        "bayesiandataanalysis3rded.",
        "doi",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://doi.org/10.1201/b16018",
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
      "qwen/qwen3.7-flash": "P(Goal Next 10 Min) ≈ 0.234",
      "anthropic/claude-haiku-5.5": "About 24.7% predictive probability, slightly below the baseline due to shrinkage."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


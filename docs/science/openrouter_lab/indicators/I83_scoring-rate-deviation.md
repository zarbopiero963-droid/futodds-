# I83 — Scoring Rate Deviation

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\Delta r_t = r_t - \hat{r}_{t|t-1}
$$

## Derivation

We define r_t as the observed instantaneous scoring rate (goals per unit time) for a team or market at time t. The one-step-ahead forecast \hat{r}_{t|t-1} is produced by a conditional intensity model: \\\\ 
\text{Model (Hawkes-type with exogenous baseline): }\quad \lambda(t) = \mu(t;\theta) + \int_{0}^{t^-} g(t-s;\phi) \, dN(s) \\\\ 
where N(t) is the counting process of goals; the instantaneous scoring rate (observed) r_t is estimated by kernel smoothing of increments of N(t) over a short window \delta: \\\\ 
 r_t \approx \frac{N(t)-N(t-\delta)}{\delta}. 
\\\\ 
The forecast \hat{r}_{t|t-1} is the conditional expectation of \lambda(t) given history H_{t-1}: 
\\\\ 
\hat{r}_{t|t-1} = E[\lambda(t)\mid H_{t-1}] = \mu(t;\theta) + \sum_{t_i < t} g(t-t_i;\phi) ,
\\\\ 
so the scoring rate deviation (residual) is: 
\\\\ 
\Delta r_t = \frac{N(t)-N(t-\delta)}{\delta} - \left(\mu(t;\theta) + \sum_{t_i < t} g(t-t_i;\phi)\right).

## Variables

```json
[
  {
    "name": "\\Delta r_t",
    "meaning": "Scoring rate deviation (residual) at time t",
    "unit": "goals per unit time (e.g., goals per minute)"
  },
  {
    "name": "r_t",
    "meaning": "Observed scoring rate at time t estimated empirically",
    "unit": "goals per unit time"
  },
  {
    "name": "\\hat{r}_{t|t-1}",
    "meaning": "One-step-ahead forecasted scoring rate given history up to t-1",
    "unit": "goals per unit time"
  },
  {
    "name": "\\lambda(t)",
    "meaning": "Conditional intensity (instantaneous scoring rate) of the point process",
    "unit": "goals per unit time"
  },
  {
    "name": "\\mu(t;\\theta)",
    "meaning": "Deterministic baseline intensity (exogenous/time-varying) parameterized by \\theta",
    "unit": "goals per unit time"
  },
  {
    "name": "g(\\tau;\\phi)",
    "meaning": "Excitation kernel (influence of past events after lag \\tau) parameterized by \\phi",
    "unit": "goals per unit time"
  },
  {
    "name": "N(t)",
    "meaning": "Counting process giving cumulative goals up to time t",
    "unit": "count (goals)"
  },
  {
    "name": "\\delta",
    "meaning": "Smoothing window length for empirical rate estimate",
    "unit": "time (minutes or seconds)"
  },
  {
    "name": "t_i",
    "meaning": "Times of past scoring events (goals) with t_i < t",
    "unit": "time"
  }
]
```

## Theoretical algorithm

- 1. Collect event times {t_i} and current time t; choose smoothing window \delta.
- 2. Compute empirical observed rate r_t = (N(t)-N(t-\delta))/\delta.
- 3. Specify baseline \mu(t;\theta) (e.g., parametric time-of-game spline or constant) and excitation kernel g(\tau;\phi) (e.g., exponential).
- 4. Estimate parameters (\theta,\phi) from historical match data via maximum likelihood for point processes: maximize L = \prod_i \lambda(t_i) e^{-\int \lambda(s) ds}, or Bayesian posterior.
- 5. Compute forecasted rate \hat{r}_{t|t-1} = \mu(t;\hat{\theta}) + \sum_{t_i < t} g(t-t_i;\hat{\phi}).
- 6. Compute deviation \Delta r_t = r_t - \hat{r}_{t|t-1}.
- 7. Optionally, standardize residuals by estimated conditional variance: z_t = \Delta r_t / \sqrt{\widehat{Var}(r_t\mid H_{t-1})} for statistical testing.
- 8. Interpret positive \Delta r_t as unexpectedly high scoring intensity (use for live signal generation).

## Numeric examples

```json
[
  {
    "setup": "Football match, time t=63 min. Historical events: goals at t_1=12, t_2=45. Live window \\delta=5 min. Kernel g(\\tau)=\\alpha e^{-\\beta\\tau} with \\alpha=0.02 goals/min, \\beta=0.5 /min. Baseline \\mu(t)=0.01 goals/min (estimated).",
    "steps": "1) Observed N(63)=2, N(58)=2 => r_{63}=(2-2)/5=0 goals/min. 2) Compute kernel sum: g(63-45)=0.02 e^{-0.5*18}=0.02 e^{-9}=0.02*1.23e-4=2.46e-6; g(63-12)=0.02 e^{-0.5*51}=~0. 3) \\hat{r}_{63|62}=\\mu+sum\\approx 0.01 + 2.46e-6 \\approx 0.01000246. 4) Deviation \\Delta r_{63}=0 - 0.01000246 = -0.01000246 goals/min.",
    "expected": "A small negative deviation ~ -0.01 goals/min indicates scoring intensity below expectation."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical analysis of point processes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Aalen, O., Borgan, Ø., Gjessing, H.K.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-75974-9", "doi": "10.1007/978-0-387-75974-9", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling and forecasting persistence in high-frequency financial markets with Hawkes processes", "doi": "", "status": "pending_verification"}
- {"title": "Bacry, E., Mastromatteo, I., Muzy, J.-F.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.physrep.2015.03.002", "doi": "10.1016/j.physrep.2015.03.002", "status": "pending_verification"}
- {"title": "Parameter estimation for nonstationary Hawkes processes with application to earthquakes and high-frequency finance", "doi": "", "status": "pending_verification"}
- {"title": "Ogata, Y.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF00668774", "doi": "10.1007/BF00668774", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\Delta r_t = r_t - \\hat{r}_{t|t-1}",
    "formula_name": "Scoring Rate Deviation"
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
      "qwen/qwen3.7-flash": "d_{\\text{sr}}(t)=frac{\\hat{lambda}_{\\text{obs}}(t)-lambda_{\\text{exp}}}{\\sqrt{lambda_{\\text{exp}}/t}}",
      "openai/gpt-5-mini": "\\deltar_t=r_t-\\hat{r}_{t|t-1}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\hat{lambda}_{obs}",
        "d_sr",
        "g(t)",
        "lambda_{exp}",
        "t"
      ],
      "openai/gpt-5-mini": [
        "\\delta",
        "\\deltar_t",
        "\\hat{r}_{t|t-1}",
        "g(\\tau\\phi)",
        "lambda(t)",
        "mu(t\\theta)",
        "n(t)",
        "r_t",
        "t_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "openai/gpt-5-mini": [
        "10.1007/978-0-387-75974-9",
        "10.1007/bf00668774",
        "10.1016/j.physrep.2015.03.002",
        "aaleno.borganø.gjessingh.k.",
        "authors",
        "bacrye.mastromatteoi.muzyj.-f.",
        "doi",
        "https://doi.org/10.1007/978-0-387-75974-9",
        "https://doi.org/10.1007/bf00668774",
        "https://doi.org/10.1016/j.physrep.2015.03.002",
        "modellingandforecastingpersistenceinhigh-frequencyfinancialmarketswithhawkesprocesses",
        "ogatay.",
        "parameterestimationfornonstationaryhawkesprocesseswithapplicationtoearthquakesandhigh-frequencyfinance",
        "statisticalanalysisofpointprocesses",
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


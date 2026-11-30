# QR05 — Hawkes Process Intensity Function

- Family: `SCIENTIFIC_COMPONENT`
- Category: Quantitative Research
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
\lambda(t) = \mu + \sum_{t_i < t} \phi(t - t_i)
$$

## Derivation

1. Define baseline intensity \mu \geq 0\\
2. Add self-exciting term: each event at $t_i$ increases intensity by \phi(\Delta t)\\ 
3. Ensure causality: \phi(\tau) = 0 \, \forall \tau < 0\\
4. Specify decay kernel (e.g., exponential): $\phi(\tau) = \alpha e^{-\beta \tau}$

## Variables

```json
[
  {
    "name": "\\lambda(t)",
    "meaning": "Instantaneous event occurrence rate",
    "unit": "events/unit_time"
  },
  {
    "name": "\\mu",
    "meaning": "Baseline intensity",
    "unit": "events/unit_time"
  },
  {
    "name": "\\phi(\\tau)",
    "meaning": "Excitation kernel",
    "unit": "events/unit_time"
  },
  {
    "name": "t_i",
    "meaning": "Timestamps of past events",
    "unit": "time"
  }
]
```

## Theoretical algorithm

- 1. Initialize parameters (\mu, \alpha, \beta)
- 2. Compute log-likelihood: $\mathcal{L} = \sum_{i=1}^n \log\lambda(t_i) - \int_0^T \lambda(t) dt$
- 3. Optimize parameters via maximum likelihood estimation
- 4. Simulate events using thinning algorithm

## Numeric examples

```json
[
  {
    "setup": "Football match: \\mu=0.05, \\alpha=0.3, \\beta=1.0 (per minute). Goal at t=20min",
    "steps": "Intensity at t=21min: \\lambda=0.05 + 0.3*e^{-1} \\approx 0.05 + 0.110 = 0.160",
    "expected": "160% baseline intensity 1min after goal"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Self-Exciting Point Processes: The Hawkes Process and Its Applications", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Limit, M., Giesecke, K., and Horvath, A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1137/1.9781611976762", "doi": "10.1137/1.9781611976762", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Analysis of Hawkes Process Using Maximum Likelihood Estimation", "doi": "", "status": "pending_verification"}
- {"title": "Zhang, X., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/07474938.2019.1632345", "doi": "10.1080/07474938.2019.1632345", "status": "pending_verification"}
- {"title": "Modelling self-exciting point processes in time", "doi": "", "status": "pending_verification"}
- {"title": "Alan G. Hawkes", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2346612", "doi": "10.2307/2346612", "status": "pending_verification"}
- {"title": "An Introduction to Point Processes: With Applications to Finance and Other Fields", "doi": "", "status": "pending_verification"}
- {"title": "Emmanuel Bacry, Jean-François Muzy, Marc Delattre", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-12344-9", "doi": "10.1007/978-3-319-12344-9", "status": "pending_verification"}
- {"title": "Hawkes Processes", "doi": "", "status": "pending_verification"}
- {"title": "Jonathan E. Taylor, Robert L. Smith", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-030-24473-1_1", "doi": "10.1007/978-3-030-24473-1_1", "status": "pending_verification"}
- {"title": "Spectra of some self-exciting and mutually exciting point processes", "doi": "", "status": "pending_verification"}
- {"title": "Hawkes, A.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/biomet/58.1.83", "doi": "10.1093/biomet/58.1.83", "status": "pending_verification"}
- {"title": "Modeling the Spread of Disease with Hawkes Processes", "doi": "", "status": "pending_verification"}
- {"title": "Rizoiu, M.A. et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1140/epjds/s13688-017-0115-7", "doi": "10.1140/epjds/s13688-017-0115-7", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "$$\\lambda(t) = \\mu + \\sum_{t_i < t} \\alpha e^{-\\beta(t - t_i)}$$",
    "formula_name": "Hawkes Process Engine"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\lambda(t) = \\mu + \\sum_{t_i < t} \\phi(t - t_i)",
    "formula_name": "Hawkes Process Intensity Function"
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
      "qwen/qwen3.7-flash": "lambda_i(t)=mu_i+sum_{j=1}^{m}sum_{t_k<tk\\in\\mathcal{h}_j}\\alpha_{ij}\\exp(-\\beta(t-t_k))",
      "google/gemini-2.5-flash": "$$lambda(t)=mu+sum_{t_i<t}\\alphae^{-\\beta(t-t_i)}$$",
      "deepseek/deepseek-r1-0528": "lambda(t)=mu+sum_{t_i<t}\\phi(t-t_i)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\alpha_{ij}$",
        "$\\beta$",
        "$\\mathcal{h}_j$",
        "$lambda_i(t)$",
        "$mu_i$",
        "$t_k$"
      ],
      "google/gemini-2.5-flash": [
        "$\\alpha$",
        "$\\beta$",
        "$lambda(t)$",
        "$mu$",
        "$t$",
        "$t_i$"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\phi(\\tau)",
        "lambda(t)",
        "mu",
        "t_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/07474938.2019.1632345",
        "10.1137/1.9781611976762",
        "authors",
        "doi",
        "https://epubs.siam.org/doi/book/10.1137/1.9781611976762",
        "https://www.tandfonline.com/doi/full/10.1080/07474938.2019.1632345",
        "limitm.gieseckek.andhorvatha.",
        "self-excitingpointprocesses:thehawkesprocessanditsapplications",
        "statisticalanalysisofhawkesprocessusingmaximumlikelihoodestimation",
        "title",
        "url",
        "year",
        "zhangx.etal."
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-3-030-24473-1_1",
        "10.1007/978-3-319-12344-9",
        "10.2307/2346612",
        "alang.hawkes",
        "anintroductiontopointprocesses:withapplicationstofinanceandotherfields",
        "authors",
        "doi",
        "emmanuelbacryjean-françoismuzymarcdelattre",
        "hawkesprocesses",
        "https://doi.org/10.1007/978-3-030-24473-1_1",
        "https://doi.org/10.1007/978-3-319-12344-9",
        "https://doi.org/10.2307/2346612",
        "jonathane.taylorrobertl.smith",
        "modellingself-excitingpointprocessesintime",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1093/biomet/58.1.83",
        "10.1140/epjds/s13688-017-0115-7",
        "authors",
        "doi",
        "hawkesa.g.",
        "https://doi.org/10.1093/biomet/58.1.83",
        "modelingthespreadofdiseasewithhawkesprocesses",
        "rizoium.a.etal.",
        "spectraofsomeself-excitingandmutuallyexcitingpointprocesses",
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
      "qwen/qwen3.7-flash": "Intensity drops from peak $1.3$ at $t=0^+$ towards baseline $0.5$.",
      "google/gemini-2.5-flash": "Intensity at $t=5.5$ is approximately $0.40325$ events/unit time. Intensity at $t=6.0$ is approximately $0.28395$ events/unit time.",
      "deepseek/deepseek-r1-0528": "160% baseline intensity 1min after goal"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


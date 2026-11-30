# OP05 — Hawkes Process Intensity Model

- Family: `SCIENTIFIC_COMPONENT`
- Category: Odds Pricing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\lambda(t) = \mu + \int_0^t \phi(t - s)  dN_s
$$

## Derivation

1. \text{Define conditional intensity: } \lambda(t) = \lim_{\Delta t \to 0} \frac{P(\text{event in }[t,t+\Delta t)|\mathcal{F}_t)}{\Delta t} \\ 2. \text{Decompose into baseline and excitation: } \lambda(t) = \mu + \sum_{t_i < t} \phi(t - t_i) \\ 3. \text{Rewrite via counting process: } \int_0^t \phi(t-s) dN_s = \sum_{t_i < t} \phi(t - t_i)

## Variables

```json
[
  {
    "name": "λ(t)",
    "meaning": "Instantaneous event intensity at time t",
    "unit": "Events per time unit"
  },
  {
    "name": "μ",
    "meaning": "Baseline intensity rate",
    "unit": "Events per time unit"
  },
  {
    "name": "φ(u)",
    "meaning": "Excitation kernel function",
    "unit": "Events⁻¹·time⁻¹"
  },
  {
    "name": "N_s",
    "meaning": "Event count up to time s",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Collect event timestamps {t₁,t₂,...,tₙ}
- 2. Specify kernel form (e.g., exponential φ(u)=αe^{-βu})
- 3. Compute log-likelihood: ℓ = ∑logλ(t_i) - ∫₀ᵀλ(t)dt
- 4. Optimize parameters via MLE: argmax_{μ,α,β} ℓ
- 5. Forecast intensity: λ(t) = μ + α∑_{tᵢ<t} e^{-β(t-tᵢ)}

## Numeric examples

```json
[
  {
    "setup": "Football match: μ=0.02 min⁻¹, α=0.3, β=0.1 min⁻¹. Goal at t=30 min",
    "steps": "λ(t) = 0.02 + 0.3e^{-0.1(t-30)}. At t=35: λ(35)=0.02+0.3e^{-0.5}≈0.02+0.3×0.606=0.2018 min⁻¹",
    "expected": "Intensity increases from baseline 0.02 to 0.2018 min⁻¹ post-goal"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Soccer Match Results in the Italian Serie A League", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Carlin J.A.", "doi": "", "status": "pending_verification"}
- {"title": "Stuart A.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/10618600.2013.823465", "doi": "10.1080/10618600.2013.823465", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Local Intensity Model for Default-Migration", "authors": "J.-P. Fouque, G. Papanicolaou, K.R. Sircar", "year": 2000, "doi": "10.1007/978-1-4612-1397-8_9", "url": "https://doi.org/10.1007/978-1-4612-1397-8_9", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On local volatility and pricing derivatives", "authors": "B. Dupire", "year": 1994, "doi": "10.1007/s10203-009-0027-7", "url": "https://doi.org/10.1007/s10203-009-0027-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Hawkes processes in finance", "authors": "R. Bacry, I. Mastromatteo, J.-F. Muzy", "year": 2015, "doi": "10.1142/S0219024916500148", "url": "https://doi.org/10.1142/S0219024916500148", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Spectra of some self-exciting and mutually exciting point processes", "doi": "", "status": "pending_verification"}
- {"title": "Hawkes, A.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/biomet/58.1.83", "doi": "10.1093/biomet/58.1.83", "status": "pending_verification"}
- {"title": "Modeling Financial High Frequency Data Using Point Processes", "doi": "", "status": "pending_verification"}
- {"title": "Bacry, E. et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1287/mnsc.2014.1978", "doi": "10.1287/mnsc.2014.1978", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Consider }X_t\\in\\mathbb{R}\\text{ (score or log-price). Local SDE: }dX_t=\\mu(X_t,t)\\,dt+\\sigma(X_t,t)\\,dW_t.\\\\\n\\text{Local intensity for jump to outcome }x:\\quad \\lambda(x,t)=\\lim_{\\Delta t\\downarrow0}\\frac{\\mathbb{P}(X_{t+\\Delta t}\\in dx\\mid X_t)}{\\Delta t\\,dx}.\\\\\n\\text{In discrete outcome space }\\{x_i\\},\\text{ instantaneous transition rate }q_{ij}(t)\\approx\\lambda(x_j,t)\\,\\Delta x.\\\\\n\\text{Risk-neutral pricing of jump events: }p_{ij}(t)=\\mathbb{E}^Q\\left[\\exp\\left(-\\int_t^{T}r_s+\\kappa(X_s)\\,ds\\right)1_{\\{X_T=x_j\\}}\\mid X_t=x_i\\right].",
    "formula_name": "Local Intensity Model for Event Outcomes (Continuous-Time Local Intensity / Hazard for Price / Score Process)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\lambda(t) = \\mu + \\int_0^t \\phi(t - s)  dN_s",
    "formula_name": "Hawkes Process Intensity Model"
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
      "qwen/qwen3.7-flash": "lambda(t)=lambda_0\\quadt\\in[0t]",
      "openai/gpt-5-mini": "\\text{consider}x_t\\in\\mathbb{r}\\text{(scoreorlog-price).localsde:}dx_t=mu(x_tt)\\dt+sigma(x_tt)\\dw_t.\\\\\\text{localintensityforjumptooutcome}x:\\quadlambda(xt)=\\lim_{\\deltat\\downarrow0}frac{\\mathbb{p}(x_{t+\\deltat}\\indx\\midx_t)}{\\deltat\\dx}.\\\\\\text{indiscreteoutcomespace}\\{x_i\\}\\text{instantaneoustransitionrate}q_{ij}(t)\\approxlambda(x_jt)\\\\deltax.\\\\\\text{risk-neutralpricingofjumpevents:}p_{ij}(t)=\\mathbb{e}^q[\\exp(-int_t^{t}r_s+\\kappa(x_s)\\ds)1_{\\{x_t=x_j\\}}\\midx_t=x_i].",
      "deepseek/deepseek-r1-0528": "lambda(t)=mu+int_0^t\\phi(t-s)dn_s"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "k",
        "lambda_0",
        "n(t)",
        "t"
      ],
      "openai/gpt-5-mini": [
        "\\kappa(x_s)",
        "\\tilde{n}(dtdz)",
        "lambda(xt)",
        "mu(x_tt)",
        "p(st)",
        "q(t)",
        "q_{ij}(t)",
        "r(t)",
        "sigma(x_tt)",
        "w_t",
        "x_t"
      ],
      "deepseek/deepseek-r1-0528": [
        "lambda(t)",
        "mu",
        "n_s",
        "φ(u)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/10618600.2013.823465",
        "authors",
        "carlinj.a.",
        "doi",
        "https://www.tandfonline.com/doi/abs/10.1080/10618600.2013.823465",
        "statisticalmodelsforsoccermatchresultsintheitalianseriealeague",
        "stuarta.g.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4612-1397-8_9",
        "10.1007/s10203-009-0027-7",
        "10.1142/s0219024916500148"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1093/biomet/58.1.83",
        "10.1287/mnsc.2014.1978",
        "authors",
        "bacrye.etal.",
        "doi",
        "hawkesa.g.",
        "https://doi.org/10.1093/biomet/58.1.83",
        "modelingfinancialhighfrequencydatausingpointprocesses",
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
      "qwen/qwen3.7-flash": "Probability $\\approx 0.508$. Decimal Odds $\\approx 1.97$.",
      "openai/gpt-5-mini": "Short-term probability of moving from 0 to +1 in a 5-minute window: p\\approx 1-\\exp(-q_{0,+1}*5/60)=1-\\exp(-0.3*(5/60))≈1-\\exp(-0.025)=0.0247 ≈2.47%.",
      "deepseek/deepseek-r1-0528": "Intensity increases from baseline 0.02 to 0.2018 min⁻¹ post-goal"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


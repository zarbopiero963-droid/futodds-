# SP07 — Ornstein-Uhlenbeck Process

- Family: `SCIENTIFIC_COMPONENT`
- Category: Statistical Physics
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
dX_t = \theta (\mu - X_t) dt + \sigma dW_t
$$

## Derivation

Derived from Langevin equation: \frac{dv}{dt} = -\gamma v + \sqrt{D} \xi(t) \text{ where } \xi(t) \text{ is Gaussian white noise. For position } X_t\text{:} \\ dX_t = -\beta X_t dt + \sigma dW_t \text{ (simplified form). Generalized to include mean reversion to } \mu\text{:} \\ \theta = \beta, \quad \mathbb{E}[dW_t] = 0, \quad \mathbb{E}[(dW_t)^2] = dt. \text{ Fokker-Planck equation yields stationary distribution.}

## Variables

```json
[
  {
    "name": "X_t",
    "meaning": "State variable at time t",
    "unit": "Dimensionless or context-specific (e.g., position in meters)"
  },
  {
    "name": "\\mu",
    "meaning": "Long-term mean",
    "unit": "Same as X_t"
  },
  {
    "name": "\\theta",
    "meaning": "Mean reversion rate",
    "unit": "s⁻¹ (per second)"
  },
  {
    "name": "\\sigma",
    "meaning": "Volatility/diffusion coefficient",
    "unit": "Units of X_t · s⁻¹/²"
  },
  {
    "name": "dW_t",
    "meaning": "Wiener process increment",
    "unit": "s¹/²"
  }
]
```

## Theoretical algorithm

- 1. Discretize time: Δt = t_{n+1} - t_n
- 2. Euler-Maruyama step: X_{n+1} = X_n + \theta (\mu - X_n) Δt + \sigma \sqrt{Δt} η_n
- 3. Generate η_n ∼ 𝒩(0,1) i.i.d. Gaussian
- 4. Iterate for n = 0,1,...,N to simulate path
- 5. For parameter estimation: maximize log-likelihood L = -\frac{1}{2}\sum \left[ \frac{(ΔX_n - \theta(\mu - X_n)Δt)^2}{\sigma^2 Δt} + \ln(2\pi \sigma^2 Δt) \right]

## Numeric examples

```json
[
  {
    "setup": "μ = 5.0, θ = 0.5 s⁻¹, σ = 0.2, X_0 = 6.0, Δt = 0.1 s, η = 0.32 (from 𝒩(0,1))",
    "steps": "X_1 = 6.0 + 0.5×(5.0 - 6.0)×0.1 + 0.2×√0.1×0.32 = 6.0 - 0.05 + 0.0203 ≈ 5.9703",
    "expected": "After 10 steps (t=1s), E[X] ≈ 5.0 ± 0.1; simulated variance converges to σ²/(2θ) = 0.04"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Fluctuations and Irreversibility", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "L. Onsager, S. Machlup", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1103/PhysRev.91.150", "doi": "10.1103/PhysRev.91.150", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Mechanics: A Selective Rise to Success", "doi": "", "status": "pending_verification"}
- {"title": "R. Kubo", "doi": "", "status": "pending_verification"}
- {"title": "10.1088/0034-4885/29/1/304", "doi": "10.1088/0034-4885/29/1/304", "status": "pending_verification"}
- {"title": "Statistical mechanics of nonequilibrium systems: Close to equilibrium and beyond", "authors": "C. Maes, K. Netočný", "year": 2003, "doi": "10.1088/0305-4470/37/44/S01", "url": "https://iopscience.iop.org/article/10.1088/0305-4470/37/44/S01", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Violation of the fluctuation–dissipation theorem in nonequilibrium steady states", "authors": "T. Harada, S.-i. Sasa", "year": 2005, "doi": "10.1103/PhysRevLett.95.130602", "url": "https://doi.org/10.1103/PhysRevLett.95.130602", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Linear response, susceptibility and Kubo formula for nonequilibrium statistical mechanics", "authors": "C. Maes, E. Boksenbojm", "year": 2010, "doi": "10.1088/1751-8113/43/1/012001", "url": "https://doi.org/10.1088/1751-8113/43/1/012001", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On the Theory of the Brownian Motion", "doi": "", "status": "pending_verification"}
- {"title": "Uhlenbeck, G.E.; Ornstein, L.S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1103/PhysRev.36.823", "doi": "10.1103/PhysRev.36.823", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }X(t)\\in\\mathbb{R}^n\\text{ be a Markov stochastic process with stationary measure }\\rho(x).\\\\\n\\text{Define the covariance (power) spectrum }S_{ij}(\\omega) = \\int_{-\\infty}^{\\infty} e^{i\\omega t}\\,C_{ij}(t)\\,dt,\\quad C_{ij}(t)=\\mathbb{E}\\left[\\left(X_i(t)-\\bar X_i\\right)\\left(X_j(0)-\\bar X_j\\right)\\right].\\\\\n\\text{For small perturbation }h(t)\\text{ coupling linearly to observable }A(x),\\text{ the linear response of observable }B\\text{ is }\\\\\n\\chi_{BA}(t)=\\left.\\frac{\\delta\\mathbb{E}[B(t)]}{\\delta h(0)}\\right|_{h=0} = \\beta\\,\\theta_{BA}(t) + R_{BA}^{\\text{neq}}(t),\\\\\n\\text{with the equilibrium term }\\theta_{BA}(t)=\\frac{d}{dt}C_{BA}(t)\\text{ and }\\\\\nS_{BA}(\\omega)=\\int_{-\\infty}^{\\infty}e^{i\\omega t}C_{BA}(t)\\,dt,\\\\\n\\text{so that in equilibrium: }\\operatorname{Im}\\chi_{BA}(\\omega)=\\frac{\\beta\\omega}{2}S_{BA}(\\omega).\\\\\n\\text{In a nonequilibrium steady state (NESS), an exact decomposition (Maes et al.) yields }\\\\\n\\chi_{BA}(t)=\\beta\\,\\theta_{BA}(t)+\\frac{1}{2}\\langle B(t)\\;\\mathcal{J}_A(0)\\rangle_{\\rho},\\\\\n\\text{where }\\mathcal{J}_A(0)\\text{ is the excess dynamical activity (traffic) conjugate to }A.\\\\\n\\text{Equivalently in frequency domain: }\\operatorname{Im}\\chi_{BA}(\\omega)=\\frac{\\beta\\omega}{2}S_{BA}(\\omega)+\\Delta_{BA}(\\omega),\\\\\n\\Delta_{BA}(\\omega)=\\frac{1}{2}\\operatorname{Im}\\mathcal{F}_{t\\to\\omega}\\langle B(t)\\,\\mathcal{J}_A(0)\\rangle_{\\rho}.",
    "formula_name": "Fluctuation Spectrum and Response (Generalized Fluctuation–Dissipation for Nonequilibrium Stationary States)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "dX_t = \\theta (\\mu - X_t) dt + \\sigma dW_t",
    "formula_name": "Ornstein-Uhlenbeck Process"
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
      "qwen/qwen3.7-flash": "\\chi''(\\omega)=frac{\\omega}{2k_bt}s_{aa}(\\omega)",
      "openai/gpt-5-mini": "\\text{let}x(t)\\in\\mathbb{r}^n\\text{beamarkovstochasticprocesswithstationarymeasure}\\rho(x).\\\\\\text{definethecovariance(power)spectrum}s_{ij}(\\omega)=int_{-\\infty}^{\\infty}e^{i\\omegat}\\c_{ij}(t)\\dt\\quadc_{ij}(t)=\\mathbb{e}[(x_i(t)-\\barx_i)(x_j(0)-\\barx_j)].\\\\\\text{forsmallperturbation}h(t)\\text{couplinglinearlytoobservable}a(x)\\text{thelinearresponseofobservable}b\\text{is}\\\\\\chi_{ba}(t)=.frac{\\delta\\mathbb{e}[b(t)]}{\\deltah(0)}|_{h=0}=\\beta\\\\theta_{ba}(t)+r_{ba}^{\\text{neq}}(t)\\\\\\text{withtheequilibriumterm}\\theta_{ba}(t)=frac{d}{dt}c_{ba}(t)\\text{and}\\\\s_{ba}(\\omega)=int_{-\\infty}^{\\infty}e^{i\\omegat}c_{ba}(t)\\dt\\\\\\text{sothatinequilibrium:}\\operatorname{im}\\chi_{ba}(\\omega)=frac{\\beta\\omega}{2}s_{ba}(\\omega).\\\\\\text{inanonequilibriumsteadystate(ness)anexactdecomposition(maesetal.)yields}\\\\\\chi_{ba}(t)=\\beta\\\\theta_{ba}(t)+frac{1}{2}\\langleb(t)\\\\mathcal{j}_a(0)\\rangle_{\\rho}\\\\\\text{where}\\mathcal{j}_a(0)\\text{istheexcessdynamicalactivity(traffic)conjugateto}a.\\\\\\text{equivalentlyinfrequencydomain:}\\operatorname{im}\\chi_{ba}(\\omega)=frac{\\beta\\omega}{2}s_{ba}(\\omega)+\\delta_{ba}(\\omega)\\\\\\delta_{ba}(\\omega)=frac{1}{2}\\operatorname{im}\\mathcal{f}_{t\\to\\omega}\\langleb(t)\\\\mathcal{j}_a(0)\\rangle_{\\rho}.",
      "deepseek/deepseek-r1-0528": "dx_t=\\theta(mu-x_t)dt+sigmadw_t"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\chi''(\\omega)",
        "\\omega",
        "k_b",
        "s_{aa}(\\omega)",
        "t"
      ],
      "openai/gpt-5-mini": [
        "\\barx_i",
        "\\beta",
        "\\chi_{ba}(t)",
        "\\mathcal{j}_a(t)",
        "\\rho(x)",
        "a(x)b(x)",
        "c_{ij}(t)",
        "h(t)",
        "s_{ij}(\\omega)",
        "x(t)",
        "x_i(t)x_j(t)"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\theta",
        "dw_t",
        "mu",
        "sigma",
        "x_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1088/0034-4885/29/1/304",
        "10.1103/physrev.91.150",
        "authors",
        "doi",
        "fluctuationsandirreversibility",
        "https://iopscience.iop.org/article/10.1088/0034-4885/29/1/304",
        "https://journals.aps.org/pr/abstract/10.1103/physrev.91.150",
        "l.onsagers.machlup",
        "r.kubo",
        "statisticalmechanics:aselectiverisetosuccess",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1088/0305-4470/37/44/s01",
        "10.1088/1751-8113/43/1/012001",
        "10.1103/physrevlett.95.130602"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1103/physrev.36.823",
        "authors",
        "doi",
        "https://journals.aps.org/pr/abstract/10.1103/physrev.36.823",
        "onthetheoryofthebrownianmotion",
        "title",
        "uhlenbeckg.e.ornsteinl.s.",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Diffusion coefficient D ≈ 4.14 × 10⁻¹³ m²/s. This links the random walk (fluctuation) to the viscous drag (dissipation).",
      "openai/gpt-5-mini": "Demonstrates equilibrium FDT: Im\\chi=(\\beta\\omega/2)S with consistent sign conventions.",
      "deepseek/deepseek-r1-0528": "After 10 steps (t=1s), E[X] ≈ 5.0 ± 0.1; simulated variance converges to σ²/(2θ) = 0.04"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


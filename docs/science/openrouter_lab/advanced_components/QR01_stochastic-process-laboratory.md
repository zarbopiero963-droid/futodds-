# QR01 — Ornstein-Uhlenbeck Process

- Family: `SCIENTIFIC_COMPONENT`
- Category: Quantitative Research
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
dX_t = \theta (\mu - X_t)  dt + \sigma  dW_t
$$

## Derivation

The Ornstein-Uhlenbeck (OU) process solves the stochastic differential equation (SDE): \\ 1. Start with linear mean-reverting drift $\theta(\mu - X_t)dt$ and constant diffusion $\sigma dW_t$. \\ 2. Apply Itô's lemma to $f(t, X_t) = X_t e^{\theta t}$: \\ $df = \theta X_t e^{\theta t} dt + e^{\theta t} dX_t$ \\ Substitute $dX_t$: \\ $df = \theta X_t e^{\theta t} dt + e^{\theta t} [\theta(\mu - X_t)dt + \sigma dW_t]$ \\ Simplify: $df = \theta \mu e^{\theta t} dt + \sigma e^{\theta t} dW_t$ \\ 3. Integrate from 0 to t: \\ $f(t) - f(0) = \mu (e^{\theta t} - 1) + \sigma \int_0^t e^{\theta s} dW_s$ \\ 4. Rearrange: $X_t = \mu + (X_0 - \mu)e^{-\theta t} + \sigma \int_0^t e^{-\theta (t-s)} dW_s$.

## Variables

```json
[
  {
    "name": "$X_t$",
    "meaning": "Process value at time t",
    "unit": "Dimensionless (e.g., odds ratio)"
  },
  {
    "name": "$t$",
    "meaning": "Time",
    "unit": "Seconds (or consistent time units)"
  },
  {
    "name": "$\\theta$",
    "meaning": "Mean reversion speed",
    "unit": "$\\text{s}^{-1}$"
  },
  {
    "name": "$\\mu$",
    "meaning": "Long-term mean",
    "unit": "Same as $X_t$"
  },
  {
    "name": "$\\sigma$",
    "meaning": "Volatility",
    "unit": "$\\text{X}_t \\cdot \\text{s}^{-1/2}$"
  },
  {
    "name": "$W_t$",
    "meaning": "Wiener process (Brownian motion)",
    "unit": "$\\text{s}^{1/2}$"
  }
]
```

## Theoretical algorithm

- 1. Discretize time: $t_i = i \Delta t$ for $i=0,1,\dots,N$ with step size $\Delta t$.
- 2. Initialize $X_0$ (observed or estimated).
- 3. For each $i$ from 0 to $N-1$:
-    a. Generate $Z_i \sim \mathcal{N}(0,1)$
-    b. Update: $X_{i+1} = X_i + \theta(\mu - X_i)\Delta t + \sigma \sqrt{\Delta t}  Z_i$

## Numeric examples

```json
[
  {
    "setup": "$\\theta = 4.0  \\text{day}^{-1}$, $\\mu = 2.0$, $\\sigma = 0.2  \\text{day}^{-1/2}$, $X_0 = 2.5$, $\\Delta t = 0.01  \\text{days}$",
    "steps": "1. $Z_0 = 0.3$ (random draw) \\\\ 2. $X_1 = 2.5 + 4.0(2.0 - 2.5) \\cdot 0.01 + 0.2 \\sqrt{0.01} \\cdot 0.3 = 2.5 - 0.02 + 0.006 = 2.486$",
    "expected": "After 1 step: $X_1 \\approx 2.486$ (mean-reversion toward 2.0)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Stochastic Differential Equations: An Introduction with Applications", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Brockwell, P. J., & Davis, R. A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-662-45348-2", "doi": "10.1007/978-3-662-45348-2", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Stochastic Processes: An Introduction", "authors": "Peter W. Jones, Peter J. Smith", "year": 2001, "doi": "10.1007/978-1-4471-0672-9", "url": "https://doi.org/10.1007/978-1-4471-0672-9", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Stochastic Differential Equations: An Introduction with Applications", "authors": "Bernt Øksendal", "year": 2003, "doi": "10.1007/978-3-642-06170-6", "url": "https://doi.org/10.1007/978-3-642-06170-6", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Fokker-Planck Equation: Methods of Solution and Applications", "authors": "Hannes Risken", "year": 1989, "doi": "10.1007/978-3-642-61553-0", "url": "https://doi.org/10.1007/978-3-642-61553-0", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On the Theory of Brownian Motion", "doi": "", "status": "pending_verification"}
- {"title": "Uhlenbeck, G.E.; Ornstein, L.S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1103/PhysRev.36.823", "doi": "10.1103/PhysRev.36.823", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\frac{\\partial p(x, t)}{\\partial t} = -\\frac{\\partial}{\\partial x} [A(x, t) p(x, t)] + \\frac{1}{2} \\frac{\\partial^2}{\\partial x^2} [B(x, t) p(x, t)]",
    "formula_name": "Stochastic Process Laboratory"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "dX_t = \\theta (\\mu - X_t)  dt + \\sigma  dW_t",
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
      "qwen/qwen3.7-flash": "frac{d\\mathbf{x}_t}{dt}=\\boldsymbol{\\theta}(\\boldsymbol{mu}-\\mathbf{x}_t)+\\boldsymbol{sigma}^{1/2}\\mathbf{w}'_t",
      "google/gemini-2.5-flash": "frac{\\partialp(xt)}{\\partialt}=-frac{\\partial}{\\partialx}[a(xt)p(xt)]+frac{1}{2}frac{\\partial^2}{\\partialx^2}[b(xt)p(xt)]",
      "deepseek/deepseek-r1-0528": "dx_t=\\theta(mu-x_t)dt+sigmadw_t"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\boldsymbol{\\theta}$",
        "$\\boldsymbol{mu}$",
        "$\\boldsymbol{sigma}$",
        "$\\mathbf{w}_t$",
        "$\\mathbf{x}_t$"
      ],
      "google/gemini-2.5-flash": [
        "$a(xt)$",
        "$b(xt)$",
        "$p(xt)$",
        "$t$",
        "$x$"
      ],
      "deepseek/deepseek-r1-0528": [
        "$\\theta$",
        "$mu$",
        "$sigma$",
        "$t$",
        "$w_t$",
        "$x_t$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-662-45348-2",
        "authors",
        "brockwellp.j.&davisr.a.",
        "doi",
        "https://link.springer.com/book/10.1007/978-3-662-45348-2",
        "stochasticdifferentialequations:anintroductionwithapplications",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-1-4471-0672-9",
        "10.1007/978-3-642-06170-6",
        "10.1007/978-3-642-61553-0"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1103/physrev.36.823",
        "authors",
        "doi",
        "https://doi.org/10.1103/physrev.36.823",
        "onthetheoryofbrownianmotion",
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
      "qwen/qwen3.7-flash": "Expected deviation reduces to ~60.7% of initial value due to mean reversion.",
      "google/gemini-2.5-flash": "At $t=5 \\text{ s}$, the probability distribution $p(x, 5)$ is a Gaussian centered at approximately $6.065 \\text{ units}$ with a variance of approximately $0.7901 \\text{ units}^2$. This shows the mean-reverting behavior towards $0$ and the spreading of the probability density due to diffusion.",
      "deepseek/deepseek-r1-0528": "After 1 step: $X_1 \\approx 2.486$ (mean-reversion toward 2.0)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


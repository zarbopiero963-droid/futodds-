# SP09 — Ornstein-Uhlenbeck Process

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

Derived from Langevin equation via Itô calculus. Start with Newtonian dynamics with linear drag: $m\frac{dv}{dt} = -\gamma v + \sqrt{2\gamma k_B T}\eta(t)$. In overdamped limit ($m \to 0$), rescale variables: $\theta = \gamma/m$, $\sigma = \sqrt{2k_B T\theta}$, $\mu$ as equilibrium position. Discretize $\Delta X = \theta(\mu - X_t)\Delta t + \sigma \sqrt{\Delta t} \, Z$ where $Z \sim \mathcal{N}(0,1)$.

## Variables

```json
[
  {
    "name": "X_t",
    "meaning": "State variable at time t",
    "unit": "Dimensionless or context-specific (e.g., position in m)"
  },
  {
    "name": "\\mu",
    "meaning": "Long-term mean",
    "unit": "Same as X_t"
  },
  {
    "name": "\\theta",
    "meaning": "Mean reversion speed",
    "unit": "s⁻¹"
  },
  {
    "name": "\\sigma",
    "meaning": "Volatility parameter",
    "unit": "(Unit of X_t)⋅s⁻¹/²"
  },
  {
    "name": "W_t",
    "meaning": "Wiener process",
    "unit": "s¹/²"
  }
]
```

## Theoretical algorithm

- 1. Initialize X_0 (e.g., from stationary distribution X_0 ~ N(μ, σ²/(2θ)))
- 2. Discretize time into intervals Δt
- 3. For each timestep: Compute ΔX = θ(μ - X_t)Δt + σ√(Δt)Z_i with Z_i ~ i.i.d. N(0,1)
- 4. Update state: X_{t+Δt} = X_t + ΔX
- 5. Repeat until simulation horizon

## Numeric examples

```json
[
  {
    "setup": "μ = 100, θ = 0.5 s⁻¹, σ = 2 (units), X_0 = 105, Δt = 0.1 s",
    "steps": "Z = 0.3 → ΔX = 0.5×(100-105)×0.1 + 2×√0.1×0.3 = -0.25 + 0.1897 ≈ -0.0603",
    "expected": "X_{t+Δt} = 105 - 0.0603 = 104.9397 (partial reversion toward 100)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Stochastic Processes in Physics and Chemistry", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "N.G. van Kampen", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/B978-0-444-52965-7.X5001-6", "doi": "10.1016/B978-0-444-52965-7.X5001-6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/book/9780444529657/stochastic-processes-in-physics-and-chemistry", "doi": "", "status": "pending_verification"}
- {"title": "The Ornstein–Uhlenbeck Process: A Review", "doi": "", "status": "pending_verification"}
- {"title": "Uhlenbeck, G. E.; Ornstein, L. S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1103/PhysRev.36.823", "doi": "10.1103/PhysRev.36.823", "status": "pending_verification"}
- {"title": "Stochastic Differential Equations and Applications", "doi": "", "status": "pending_verification"}
- {"title": "Oksendal, B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-662-05368-6", "doi": "10.1007/978-3-662-05368-6", "status": "pending_verification"}
- {"title": "On the Theory of the Brownian Motion", "doi": "", "status": "pending_verification"}
- {"title": "Uhlenbeck, G.E.; Ornstein, L.S.", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "dX_t = \\kappa(\\theta - X_t)\\,dt + \\sigma\\,dW_t",
    "formula_name": "Ornstein–Uhlenbeck Mean-Reverting Process (Continuous)"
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
      "qwen/qwen3.7-flash": "frac{dx_t}{dt}=\\theta(mu-x_t)+sigmafrac{dw_t}{dt}",
      "openai/gpt-5-mini": "dx_t=\\kappa(\\theta-x_t)\\dt+sigma\\dw_t",
      "deepseek/deepseek-r1-0528": "dx_t=\\theta(mu-x_t)dt+sigmadw_t"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\theta",
        "mu",
        "sigma",
        "t",
        "w_t",
        "x_t"
      ],
      "openai/gpt-5-mini": [
        "\\kappa",
        "\\theta",
        "sigma",
        "t",
        "w_t",
        "x_t"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\theta",
        "mu",
        "sigma",
        "w_t",
        "x_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/b978-0-444-52965-7.x5001-6",
        "authors",
        "doi",
        "https://www.sciencedirect.com/book/9780444529657/stochastic-processes-in-physics-and-chemistry",
        "n.g.vankampen",
        "stochasticprocessesinphysicsandchemistry",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-662-05368-6",
        "10.1103/physrev.36.823",
        "authors",
        "doi",
        "https://doi.org/10.1007/978-3-662-05368-6",
        "https://doi.org/10.1103/physrev.36.823",
        "oksendalb.",
        "stochasticdifferentialequationsandapplications",
        "theornstein-uhlenbeckprocess:areview",
        "title",
        "uhlenbeckg.e.ornsteinl.s.",
        "url",
        "year"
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
      "qwen/qwen3.7-flash": "Mean reverts towards 10 but overshoots due to high volatility relative to reversion speed.",
      "openai/gpt-5-mini": "X_4 ~ N(1.72933, 0.981685). One standard deviation ~0.9908.",
      "deepseek/deepseek-r1-0528": "X_{t+Δt} = 105 - 0.0603 = 104.9397 (partial reversion toward 100)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


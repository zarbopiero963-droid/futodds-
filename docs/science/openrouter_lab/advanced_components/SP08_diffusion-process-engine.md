# SP08 — Fokker-Planck Equation for Diffusion

- Family: `SCIENTIFIC_COMPONENT`
- Category: Statistical Physics
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\frac{\partial p(x,t)}{\partial t} = -\frac{\partial}{\partial x} [\mu(x,t) p(x,t)] + \frac{1}{2} \frac{\partial^2}{\partial x^2} [D(x,t) p(x,t)]
$$

## Derivation

From Chapman-Kolmogorov equation for Markov processes: \\ p(x,t+\Delta t|x_0,t_0) = \int p(x,t+\Delta t|y,t) p(y,t|x_0,t_0) dy \\ Taylor expand in moments: \\ \frac{\partial p}{\partial t} = -\frac{\partial}{\partial x} [A(x,t)p] + \frac{1}{2} \frac{\partial^2}{\partial x^2} [B(x,t)p] \\ where A(x,t) = \lim_{\Delta t \to 0} \frac{\mathbb{E}[\Delta X|X_t=x]}{\Delta t} = \mu(x,t) \\ B(x,t) = \lim_{\Delta t \to 0} \frac{\mathbb{E}[(\Delta X)^2|X_t=x]}{\Delta t} = D(x,t)

## Variables

```json
[
  {
    "name": "p(x,t)",
    "meaning": "Probability density function",
    "unit": "(Units of x)⁻¹"
  },
  {
    "name": "\\mu(x,t)",
    "meaning": "Drift coefficient",
    "unit": "Units of x · s⁻¹"
  },
  {
    "name": "D(x,t)",
    "meaning": "Diffusion coefficient",
    "unit": "(Units of x)² · s⁻¹"
  },
  {
    "name": "x",
    "meaning": "State space variable",
    "unit": "Context-specific (e.g., position)"
  },
  {
    "name": "t",
    "meaning": "Time",
    "unit": "s"
  }
]
```

## Theoretical algorithm

- 1. Define drift μ(x,t) and diffusion D(x,t) from physical model
- 2. Impose initial condition p(x,0) = δ(x-x₀) or known distribution
- 3. Set boundary conditions (e.g., vanishing at ±∞)
- 4. Solve PDE via:
-    a) Separation of variables for separable μ, D
-    b) Fourier/Galerkin methods for periodic domains
-    c) Finite difference/element discretization
- 5. For time-independent μ, D: seek stationary solution ∂p/∂t=0

## Numeric examples

```json
[
  {
    "setup": "Constant drift/diffusion: μ=0.1, D=0.5, p(x,0)=δ(x=0), t=1s",
    "steps": "Solution: p(x,t) = \\frac{1}{\\sqrt{2\\pi D t}} \\exp\\left(-\\frac{(x - \\mu t)^2}{2 D t}\\right) \\\\ At x=0.1: p(0.1,1) = \\frac{1}{\\sqrt{\\pi}} e^{-(0.1-0.1)^2/1} ≈ 0.564",
    "expected": "Mean = μt = 0.1, Variance = Dt = 0.5"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "On the Theory of the Brownian Motion", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "M. Smoluchowski", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/andp.19063260502", "doi": "10.1002/andp.19063260502", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Stochastic Processes in Physics and Chemistry", "doi": "", "status": "pending_verification"}
- {"title": "N.G. van Kampen", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/B978-0-444-52965-7.X5000-6", "doi": "10.1016/B978-0-444-52965-7.X5000-6", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/book/9780444529657/stochastic-processes-in-physics-and-chemistry", "doi": "", "status": "pending_verification"}
- {"title": "From particle systems to partial differential equations. I: Diffusive scaling limits", "doi": "", "status": "pending_verification"}
- {"title": "C. Kipnis, C. Landim", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-0348-8026-7", "doi": "10.1007/978-3-0348-8026-7", "status": "pending_verification"}
- {"title": "The porous medium equation: mathematical theory", "doi": "", "status": "pending_verification"}
- {"title": "J.L. Vázquez", "doi": "", "status": "pending_verification"}
- {"title": "10.1090/mbk/081", "doi": "10.1090/mbk/081", "status": "pending_verification"}
- {"title": "Anomalous diffusion and fractional dynamics: A brief overview", "doi": "", "status": "pending_verification"}
- {"title": "R. Metzler, J. Klafter", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0370-1573(00)00070-3", "doi": "10.1016/S0370-1573(00)00070-3", "status": "pending_verification"}
- {"title": "Van Kampen, N.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/B978-0-444-52965-7.X5000-4", "doi": "10.1016/B978-0-444-52965-7.X5000-4", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Start from a Markov jump master equation on lattice sites }i:\\\\\n\\frac{d}{dt}p_i(t)=\\sum_j\\left[ w_{ji}p_j(t)-w_{ij}p_i(t)\\right].\\\\\n\\text{Under diffusive scaling (lattice spacing }\\delta\\to0,\\, t\\to t/\\delta^2),\\; x=i\\delta,\\; p_i(t)\\to p(x,t),\\\\\n\\text{and transition rates }w_{i,i\\pm1}=\\frac{1}{\\delta^2}D\\left(x\\pm\\tfrac{\\delta}{2}\\right)\\pm\\frac{1}{2\\delta}U\\left(x\\pm\\tfrac{\\delta}{2}\\right)+O(1),\\\\\n\\text{the continuum limit yields the generalized diffusion (Fokker–Planck) equation:}\\\\\n\\boxed{\\ \\partial_t p(x,t)= -\\partial_x\\big( \\mu(x) p(x,t)\\big) + \\partial_x\\big( D(x)\\,\\partial_x p(x,t) \\big).\\ }\\\\\n\\text{Equivalently, in conservative notation: }\\partial_t p= -\\partial_x J,\\; J=\\mu(x)p - D(x)\\partial_x p.\\\\\n\\text{For overdamped Langevin with state-dependent mobility }\\gamma(x)^{-1}=\\mu(x),\\text{ and Einstein relation at local temperature }T(x):\\;D(x)=\\mu(x)k_B T(x).\\\\\n\\text{Nonlinear diffusion (porous medium type) arises when }D(p)=D_0 p^{m-1}:\\\\\n\\boxed{\\partial_t p = \\partial_x\\big( D_0\\,\\partial_x p^m\\big).}",
    "formula_name": "Generalized Diffusion Equation from Master Equation (Diffusive Limit) and Nonlinear Diffusion with State-Dependent Mobility"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\frac{\\partial p(x,t)}{\\partial t} = -\\frac{\\partial}{\\partial x} [\\mu(x,t) p(x,t)] + \\frac{1}{2} \\frac{\\partial^2}{\\partial x^2} [D(x,t) p(x,t)]",
    "formula_name": "Fokker-Planck Equation for Diffusion"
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
      "qwen/qwen3.7-flash": "frac{\\partialp(xt)}{\\partialt}=dfrac{\\partial}{\\partialx}[frac{\\partialp(xt)}{\\partialx}+frac{1}{k_bt}frac{\\partialu(x)}{\\partialx}p(xt)]",
      "openai/gpt-5-mini": "\\text{startfromamarkovjumpmasterequationonlatticesites}i:\\\\frac{d}{dt}p_i(t)=sum_j[w_{ji}p_j(t)-w_{ij}p_i(t)].\\\\\\text{underdiffusivescaling(latticespacing}\\delta\\to0\\t\\tot/\\delta^2)\\x=i\\delta\\p_i(t)\\top(xt)\\\\\\text{andtransitionrates}w_{ii\\pm1}=frac{1}{\\delta^2}d(x\\pm\\tfrac{\\delta}{2})\\pmfrac{1}{2\\delta}u(x\\pm\\tfrac{\\delta}{2})+o(1)\\\\\\text{thecontinuumlimityieldsthegeneralizeddiffusion(fokker-planck)equation:}\\\\\\boxed{\\\\partial_tp(xt)=-\\partial_x\\big(mu(x)p(xt)\\big)+\\partial_x\\big(d(x)\\\\partial_xp(xt)\\big).\\}\\\\\\text{equivalentlyinconservativenotation:}\\partial_tp=-\\partial_xj\\j=mu(x)p-d(x)\\partial_xp.\\\\\\text{foroverdampedlangevinwithstate-dependentmobility}\\gamma(x)^{-1}=mu(x)\\text{andeinsteinrelationatlocaltemperature}t(x):\\d(x)=mu(x)k_bt(x).\\\\\\text{nonlineardiffusion(porousmediumtype)ariseswhen}d(p)=d_0p^{m-1}:\\\\\\boxed{\\partial_tp=\\partial_x\\big(d_0\\\\partial_xp^m\\big).}",
      "deepseek/deepseek-r1-0528": "frac{\\partialp(xt)}{\\partialt}=-frac{\\partial}{\\partialx}[mu(xt)p(xt)]+frac{1}{2}frac{\\partial^2}{\\partialx^2}[d(xt)p(xt)]"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "d",
        "k_b",
        "p(xt)",
        "t",
        "u(x)",
        "x"
      ],
      "openai/gpt-5-mini": [
        "\\delta",
        "d(x)",
        "j(xt)",
        "k_b",
        "m",
        "mu(x)",
        "p(xt)",
        "t(x)",
        "w_{ij}"
      ],
      "deepseek/deepseek-r1-0528": [
        "d(xt)",
        "mu(xt)",
        "p(xt)",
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
        "10.1002/andp.19063260502",
        "10.1016/b978-0-444-52965-7.x5000-6",
        "authors",
        "doi",
        "https://onlinelibrary.wiley.com/doi/10.1002/andp.19063260502",
        "https://www.sciencedirect.com/book/9780444529657/stochastic-processes-in-physics-and-chemistry",
        "m.smoluchowski",
        "n.g.vankampen",
        "onthetheoryofthebrownianmotion",
        "stochasticprocessesinphysicsandchemistry",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-0348-8026-7",
        "10.1016/s0370-1573(00)00070-3",
        "10.1090/mbk/081",
        "anomalousdiffusionandfractionaldynamics:abriefoverview",
        "authors",
        "c.kipnisc.landim",
        "doi",
        "fromparticlesystemstopartialdifferentialequations.i:diffusivescalinglimits",
        "https://doi.org/10.1007/978-3-0348-8026-7",
        "https://doi.org/10.1016/s0370-1573(00)00070-3",
        "https://doi.org/10.1090/mbk/081",
        "j.l.vázquez",
        "r.metzlerj.klafter",
        "theporousmediumequation:mathematicaltheory",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1016/b978-0-444-52965-7.x5000-4",
        "authors",
        "doi",
        "https://www.sciencedirect.com/book/9780444529657/stochastic-processes-in-physics-and-chemistry",
        "stochasticprocessesinphysicsandchemistry",
        "title",
        "url",
        "vankampenn.g.",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "The particle fluctuates within a region of width ~128 nm (2σ) around the origin. The Smoluchowski equation predicts this equilibrium distribution instantly relative to relaxation time $\\tau = \\gamma/k$.",
      "openai/gpt-5-mini": "Demonstrates slower spreading than linear diffusion; check mass conservation numerically via integral over compact support.",
      "deepseek/deepseek-r1-0528": "Mean = μt = 0.1, Variance = Dt = 0.5"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


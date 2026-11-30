# SP02 — Lorenz System Equations

- Family: `SCIENTIFIC_COMPONENT`
- Category: Statistical Physics
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\begin{cases} \frac{dx}{dt} = \sigma (y - x) \\ \frac{dy}{dt} = x(\rho - z) - y \\ \frac{dz}{dt} = xy - \beta z \end{cases}
$$

## Derivation

Derived from fluid convection PDEs: \\ 1. Start with Navier-Stokes + heat equations \\ 2. Apply Fourier expansion truncation \\ 3. Introduce amplitude variables (x,y,z) via Galerkin projection \\ 4. Simplify using Boussinesq approximation

## Variables

```json
[
  {
    "name": "x",
    "meaning": "Convection intensity",
    "unit": "Dimensionless"
  },
  {
    "name": "y",
    "meaning": "Temperature gradient",
    "unit": "Dimensionless"
  },
  {
    "name": "z",
    "meaning": "Deviation from linear profile",
    "unit": "Dimensionless"
  },
  {
    "name": "t",
    "meaning": "Time",
    "unit": "Dimensionless (scaled)"
  }
]
```

## Theoretical algorithm

- 1. Set parameters (σ, ρ, β) and initial state (x₀,y₀,z₀)
- 2. Choose numerical integrator (e.g., Runge-Kutta 4th order)
- 3. For each time step:
-    a. Compute derivatives f_x=σ(y-x), f_y=x(ρ-z)-y, f_z=xy-βz
-    b. Update state: x_{n+1} = x_n + (Δt/6)(k1_x+2k2_x+2k3_x+k4_x) for RK4
- 4. Repeat for N steps
- 5. Analyze attractor geometry/Lyapunov exponents

## Numeric examples

```json
[
  {
    "setup": "σ=10, ρ=28, β=8/3, (x₀,y₀,z₀)=(0,1,1.05), Δt=0.01",
    "steps": "First RK4 step: k1_x=10(1-0)=10 → k2_x=10(1+0.005-0.05)≈9.55 → ...",
    "expected": "After t=0.01: x≈0.095, y≈1.099, z≈1.048 (exhibits sensitivity to ICs)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Stochastic Processes in Physics and Chemistry", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Van Kampen NG", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/B978-0-444-52001-7.X5000-6", "doi": "10.1016/B978-0-444-52001-7.X5000-6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/book/9780444520017/stochastic-processes-in-physics-and-chemistry", "doi": "", "status": "pending_verification"}
- {"title": "Nonequilibrium Statistical Mechanics", "doi": "", "status": "pending_verification"}
- {"title": "Seifert U", "doi": "", "status": "pending_verification"}
- {"title": "10.1088/0034-4885/75/12/126001", "doi": "10.1088/0034-4885/75/12/126001", "status": "pending_verification"}
- {"title": "Field Theory of Non-Equilibrium Systems", "authors": "Uwe C. Täuber", "year": 2014, "doi": "10.1017/CBO9781139343543", "url": "https://doi.org/10.1017/CBO9781139343543", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Stochastic Processes, Large Deviations, and Statistical Mechanics", "authors": "H. Touchette", "year": 2009, "doi": "10.1016/j.physa.2008.11.005", "url": "https://doi.org/10.1016/j.physa.2008.11.005", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Martin–Siggia–Rose Formalism and Its Applications", "authors": "P. C. Martin, E. D. Siggia, H. A. Rose", "year": 1973, "doi": "10.1103/PhysRevA.8.423", "url": "https://doi.org/10.1103/PhysRevA.8.423", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Deterministic Nonperiodic Flow", "doi": "", "status": "pending_verification"}
- {"title": "Lorenz, Edward N.", "doi": "", "status": "pending_verification"}
- {"title": "10.1175/1520-0469(1963)020<0130:DNF>2.0.CO;2", "doi": "10.1175/1520-0469(1963)020", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\mathcal{P}[\\{x(t)\\}]=\\mathcal{N}\\exp\\left(-\\int_{t_0}^{t_f}dt\\;\\frac{1}{2}\\left[\\dot{x}-F(x,t)\\right]^T\\Sigma^{-1}(x,t)\\left[\\dot{x}-F(x,t)\\right]\\right),\\\\\n\\mathcal{Z}[J,\\hat{J}]=\\int\\mathcal{D}x\\mathcal{D}\\hat{x}\\; e^{-S[x,\\hat{x}]+\\int dt\\,(J^T x+\\hat{J}^T\\hat{x})},\\\\\nS[x,\\hat{x}]=\\int dt\\left\\{\\hat{x}^T\\left(\\dot{x}-F(x,t)\\right)-\\frac{1}{2}\\hat{x}^T\\Sigma(x,t)\\hat{x}\\right\\},\\\\\nR_{ij}(t,t')=\\left\\langle\\frac{\\delta x_i(t)}{\\delta h_j(t')}\\right\\rangle=\\langle x_i(t)\\hat{x}_j(t')\\rangle_{S},\\\\\n\\mathcal{M}(t)=\\left.\\frac{\\partial F}{\\partial x}\\right|_{x=\\bar{x}(t)}\\quad\\text{(Jacobian linearisation around trajectory)},\\\\\n\\text{Linear response via Green's function: }G(t,t')=\\mathcal{T}\\exp\\left(\\int_{t'}^{t}\\mathcal{M}(s)ds\\right),\\quad \\delta x(t)=\\int dt'\\;G(t,t')\\delta h(t').",
    "formula_name": "Path-Integral and Response Formalism for Stochastic Dynamical Systems (MSRJD Action and Linear Response Matrix)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\begin{cases} \\frac{dx}{dt} = \\sigma (y - x) \\\\ \\frac{dy}{dt} = x(\\rho - z) - y \\\\ \\frac{dz}{dt} = xy - \\beta z \\end{cases}",
    "formula_name": "Lorenz System Equations"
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
      "qwen/qwen3.7-flash": "mfrac{d^2x}{dt^2}=-\\gammafrac{dx}{dt}-\\nablav(x)+\\sqrt{2\\gammak_bt}\\eta(t)",
      "openai/gpt-5-mini": "\\mathcal{p}[\\{x(t)\\}]=\\mathcal{n}\\exp(-int_{t_0}^{t_f}dt\\frac{1}{2}[\\dot{x}-f(xt)]^tsigma^{-1}(xt)[\\dot{x}-f(xt)])\\\\\\mathcal{z}[j\\hat{j}]=int\\mathcal{d}x\\mathcal{d}\\hat{x}\\e^{-s[x\\hat{x}]+intdt\\(j^tx+\\hat{j}^t\\hat{x})}\\\\s[x\\hat{x}]=intdt\\{\\hat{x}^t(\\dot{x}-f(xt))-frac{1}{2}\\hat{x}^tsigma(xt)\\hat{x}\\}\\\\r_{ij}(tt')=\\langlefrac{\\deltax_i(t)}{\\deltah_j(t')}\\rangle=\\langlex_i(t)\\hat{x}_j(t')\\rangle_{s}\\\\\\mathcal{m}(t)=.frac{\\partialf}{\\partialx}|_{x=\\bar{x}(t)}\\quad\\text{(jacobianlinearisationaroundtrajectory)}\\\\\\text{linearresponseviagreen'sfunction:}g(tt')=\\mathcal{t}\\exp(int_{t'}^{t}\\mathcal{m}(s)ds)\\quad\\deltax(t)=intdt'\\g(tt')\\deltah(t').",
      "deepseek/deepseek-r1-0528": "\\begin{cases}frac{dx}{dt}=sigma(y-x)\\\\frac{dy}{dt}=x(\\rho-z)-y\\\\frac{dz}{dt}=xy-\\betaz\\end{cases}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\eta(t)$",
        "$\\gamma$",
        "$k_b$",
        "$v(x)$",
        "$v=dx/dt$",
        "$x$"
      ],
      "openai/gpt-5-mini": [
        "\\eta(t)",
        "\\hat{x}(t)",
        "\\mathcal{m}(t)",
        "f(xt)",
        "h(t)",
        "r_{ij}(tt')",
        "s[x\\hat{x}]",
        "sigma(xt)",
        "t",
        "x(t)"
      ],
      "deepseek/deepseek-r1-0528": [
        "t",
        "x",
        "y",
        "z"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/b978-0-444-52001-7.x5000-6",
        "10.1088/0034-4885/75/12/126001",
        "authors",
        "doi",
        "https://iopscience.iop.org/article/10.1088/0034-4885/75/12/126001",
        "https://www.sciencedirect.com/book/9780444520017/stochastic-processes-in-physics-and-chemistry",
        "nonequilibriumstatisticalmechanics",
        "seifertu",
        "stochasticprocessesinphysicsandchemistry",
        "title",
        "url",
        "vankampenng",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1016/j.physa.2008.11.005",
        "10.1017/cbo9781139343543",
        "10.1103/physreva.8.423"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1175/1520-0469(1963)020<0130:dnf>2.0.co2",
        "authors",
        "deterministicnonperiodicflow",
        "doi",
        "https://doi.org/10.1175/1520-0469(1963)020%3c0130:dnf%3e2.0.co2",
        "lorenzedwardn.",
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
      "qwen/qwen3.7-flash": "Trajectory oscillates around equilibrium $x=0$ with variance $\\langle x^2 \\rangle = k_B T / k = 1$.",
      "openai/gpt-5-mini": "For epsilon=0.01 (small), initial vector e_1=(1,0). Then G(0.5,0)e_1 = e^{-0.25}[\\cos(\\pi) e_1 + \\sin(\\pi) e_2] = 0.7788*(-1,0) = (-0.7788,0)*0.01 = (-0.007788,0). So predicted response is a small negative perturbation in x_1; stochastic fluctuations add zero-mean noise with variance from integrated propagator but mean response given by this deterministic Green's function.",
      "deepseek/deepseek-r1-0528": "After t=0.01: x≈0.095, y≈1.099, z≈1.048 (exhibits sensitivity to ICs)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


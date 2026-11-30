# QR02 — Lorenz System (Nonlinear Dynamics)

- Family: `SCIENTIFIC_COMPONENT`
- Category: Quantitative Research
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
\begin{align*} \frac{dx}{dt} &= \sigma (y - x) \\ \frac{dy}{dt} &= x(\rho - z) - y \\ \frac{dz}{dt} &= x y - \beta z \end{align*}
$$

## Derivation

The Lorenz system derives from fluid convection models: \\ 1. Start with Navier-Stokes equations under Boussinesq approximation. \\ 2. Truncate Fourier modes to three variables: $x$ (convection intensity), $y$ (temperature gradient), $z$ (nonlinear temperature profile). \\ 3. Apply dimensionless scaling to obtain: \\ $\dot{x} = \sigma(y - x)$ \\ $\dot{y} = x(\rho - z) - y$ \\ $\dot{z} = xy - \beta z$ \\ where $\sigma$ (Prandtl number), $\rho$ (Rayleigh number), $\beta$ (geometric factor) are parameters.

## Variables

```json
[
  {
    "name": "$x, y, z$",
    "meaning": "System state variables",
    "unit": "Dimensionless"
  },
  {
    "name": "$t$",
    "meaning": "Time",
    "unit": "Seconds (dimensionless in scaled form)"
  }
]
```

## Theoretical algorithm

- 1. Define initial state $(x_0, y_0, z_0)$ and parameters $(\sigma, \rho, \beta)$.
- 2. Choose numerical integrator (e.g., 4th-order Runge-Kutta). For step $i$:
-    a. Compute: \\ $k_1 = f(t_i, \mathbf{y}_i)$ \\ $k_2 = f(t_i + \frac{h}{2}, \mathbf{y}_i + \frac{h}{2} k_1)$ \\ $k_3 = f(t_i + \frac{h}{2}, \mathbf{y}_i + \frac{h}{2} k_2)$ \\ $k_4 = f(t_i + h, \mathbf{y}_i + h k_3)$ \\ $\mathbf{y}_{i+1} = \mathbf{y}_i + \frac{h}{6}(k_1 + 2k_2 + 2k_3 + k_4)$
-    where $\mathbf{y} = (x,y,z)$, $f$ is the Lorenz ODE system.
- 3. Iterate for $N$ steps.

## Numeric examples

```json
[
  {
    "setup": "$\\sigma=10$, $\\rho=28$, $\\beta=8/3$, $\\mathbf{y}_0=(0,1,1.05)$, $h=0.01$",
    "steps": "1. Compute first RK4 step for $dx/dt$: \\\\ $k_1^x = 10(1 - 0) = 10$ \\\\ 2. Update $x_{0.01} = 0 + \\frac{0.01}{6}(10 + 2\\cdot k_2^x + \\dots) \\approx 0.099$",
    "expected": "After $t=50$, trajectory exhibits chaotic oscillation (e.g., $z$-peaks ~40)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Simple Atmospheric Model for the Study of Temporal Chaos", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Lorenz, E. N.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-59721-3_12", "doi": "10.1007/978-3-642-59721-3_12", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Nonlinear Dynamics and Chaos: With Applications to Physics, Biology, Chemistry, and Engineering", "doi": "", "status": "pending_verification"}
- {"title": "Steven H. Strogatz", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9780429492563", "doi": "10.1201/9780429492563", "status": "pending_verification"}
- {"title": "Chaos in Dynamical Systems", "doi": "", "status": "pending_verification"}
- {"title": "Edward Ott", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511803229", "doi": "10.1017/CBO9780511803229", "status": "pending_verification"}
- {"title": "Introduction to Applied Nonlinear Dynamical Systems and Chaos", "doi": "", "status": "pending_verification"}
- {"title": "Stephen Wiggins", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/b97470", "doi": "10.1007/b97470", "status": "pending_verification"}
- {"title": "Deterministic Nonperiodic Flow", "doi": "", "status": "pending_verification"}
- {"title": "Lorenz, E.N.", "doi": "", "status": "pending_verification"}
- {"title": "10.1175/1520-0469(1963)020<0130:DNF>2.0.CO;2", "doi": "10.1175/1520-0469(1963)020", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\frac{d\\mathbf{x}}{dt} = \\mathbf{F}(\\mathbf{x}, t; \\boldsymbol{\\mu})",
    "formula_name": "Nonlinear Dynamics Engine"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\begin{align*} \\frac{dx}{dt} &= \\sigma (y - x) \\\\ \\frac{dy}{dt} &= x(\\rho - z) - y \\\\ \\frac{dz}{dt} &= x y - \\beta z \\end{align*}",
    "formula_name": "Lorenz System (Nonlinear Dynamics)"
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
      "qwen/qwen3.7-flash": "frac{dx_i}{dt}=(x_{i+1}-x_{i-2})x_{i-1}-x_i+f",
      "google/gemini-2.5-flash": "frac{d\\mathbf{x}}{dt}=\\mathbf{f}(\\mathbf{x}t\\boldsymbol{mu})",
      "deepseek/deepseek-r1-0528": "\\begin{align*}frac{dx}{dt}&=sigma(y-x)\\\\frac{dy}{dt}&=x(\\rho-z)-y\\\\frac{dz}{dt}&=xy-\\betaz\\end{align*}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$f$",
        "$n$",
        "$t$",
        "$x_i$"
      ],
      "google/gemini-2.5-flash": [
        "$\\boldsymbol{mu}$",
        "$\\mathbf{f}(\\mathbf{x}t\\boldsymbol{mu})$",
        "$\\mathbf{x}$",
        "$t$"
      ],
      "deepseek/deepseek-r1-0528": [
        "$t$",
        "$xyz$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-642-59721-3_12",
        "asimpleatmosphericmodelforthestudyoftemporalchaos",
        "authors",
        "doi",
        "https://link.springer.com/chapter/10.1007/978-3-642-59721-3_12",
        "lorenze.n.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/b97470",
        "10.1017/cbo9780511803229",
        "10.1201/9780429492563",
        "authors",
        "chaosindynamicalsystems",
        "doi",
        "edwardott",
        "https://doi.org/10.1007/b97470",
        "https://doi.org/10.1017/cbo9780511803229",
        "https://doi.org/10.1201/9780429492563",
        "introductiontoappliednonlineardynamicalsystemsandchaos",
        "nonlineardynamicsandchaos:withapplicationstophysicsbiologychemistryandengineering",
        "stephenwiggins",
        "stevenh.strogatz",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1175/1520-0469(1963)020<0130:dnf>2.0.co2",
        "authors",
        "deterministicnonperiodicflow",
        "doi",
        "https://doi.org/10.1175/1520-0469(1963)020%3c0130:dnf%3e2.0.co2",
        "lorenze.n.",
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
      "qwen/qwen3.7-flash": "Rapid growth in $x_1$ due to strong forcing, initiating chaotic oscillation.",
      "google/gemini-2.5-flash": "The populations $x(t)$ and $y(t)$ will exhibit sustained, non-linear oscillations. The prey population $x$ will initially decrease, followed by a decrease in the predator population $y$. As predators decline, prey will recover, leading to a subsequent increase in predators, completing a cycle. The phase space trajectory will be a closed orbit (limit cycle) around the non-trivial fixed point $(\\gamma/\\delta, \\alpha/\\beta) = (0.4/0.1, 1.1/0.4) = (4, 2.75)$. The exact values at a specific future time would require full numerical integration.",
      "deepseek/deepseek-r1-0528": "After $t=50$, trajectory exhibits chaotic oscillation (e.g., $z$-peaks ~40)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


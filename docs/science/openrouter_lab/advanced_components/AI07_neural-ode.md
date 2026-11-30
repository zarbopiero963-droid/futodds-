# AI07 — Neural Ordinary Differential Equation

- Family: `SCIENTIFIC_COMPONENT`
- Category: Advanced Artificial Intelligence
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
\frac{d\mathbf{h}(t)}{dt} = f(\mathbf{h}(t), t, \theta) \quad \text{with} \quad \mathbf{h}(t_1) = \mathbf{h}(t_0) + \int_{t_0}^{t_1} f(\mathbf{h}(\tau), \tau, \theta) d\tau
$$

## Derivation

1. Discretize residual network layers: \mathbf{h}_{t+1} = \mathbf{h}_t + f(\mathbf{h}_t, \theta_t). \\ 2. Take continuous limit as step size \to 0: \frac{d\mathbf{h}(t)}{dt} = f(\mathbf{h}(t), t, \theta). \\ 3. Solve initial value problem via numerical integration.

## Variables

```json
[
  {
    "name": "\\mathbf{h}(t)",
    "meaning": "Hidden state vector at time t",
    "unit": "Dimensionless (arbitrary vector space)"
  },
  {
    "name": "t",
    "meaning": "Continuous time parameter",
    "unit": "Arbitrary time units"
  },
  {
    "name": "\\theta",
    "meaning": "Neural network parameters",
    "unit": "Dimensionless"
  },
  {
    "name": "f",
    "meaning": "Parameterized vector field (neural network)",
    "unit": "State units / time units"
  }
]
```

## Theoretical algorithm

- 1. Define neural network f parametrizing the vector field
- 2. Specify initial condition \mathbf{h}(t_0) = \mathbf{x} for input \mathbf{x}
- 3. Solve ODE numerically from t_0 to t_1 using adaptive solver (e.g., Dormand-Prince)
- 4. Map final state \mathbf{h}(t_1) to output via linear layer
- 5. Compute loss L and backpropagate gradients using adjoint sensitivity method
- 6. Update parameters \theta via gradient descent

## Numeric examples

```json
[
  {
    "setup": "Model: dh/dt = -2h with h(0)=1. Neural network f(h,t) = -2h (perfectly learned). Solver: Euler method with step size 0.5.",
    "steps": "t=0: h=1 \\\\ t=0.5: h = 1 + (-2*1)*0.5 = 0 \\\\ t=1.0: h = 0 + (-2*0)*0.5 = 0",
    "expected": "Numerical error due to large step size (analytical solution h(1)=e^{-2}≈0.1353)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Neural Ordinary Differential Equations", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Chen, R. T. Q., Rubanova, Y., Bettencourt, J., & Duvenaud, D.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/3327144.3327270", "doi": "10.5555/3327144.3327270", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1806.07366", "doi": "", "status": "pending_verification"}
- {"title": "Ricky T. Q. Chen, Yulia Rubanova, Jesse Bettencourt, David Duvenaud", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.1806.07366", "doi": "10.48550/arXiv.1806.07366", "status": "pending_verification"}
- {"title": "ODE-Net: A continuous model for object detection", "doi": "", "status": "pending_verification"}
- {"title": "Yulia Rubanova, Ricky T. Q. Chen, David Duvenaud", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.1906.02359", "doi": "10.48550/arXiv.1906.02359", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1906.02359", "doi": "", "status": "pending_verification"}
- {"title": "Chen, T. Q., Rubanova, Y., Bettencourt, J., Duvenaud, D.", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\frac{d\\mathbf{h}(t)}{dt} = f(\\mathbf{h}(t), t, \\boldsymbol{\\theta})",
    "formula_name": "Neural Ordinary Differential Equations (Neural ODEs)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\frac{d\\mathbf{h}(t)}{dt} = f(\\mathbf{h}(t), t, \\theta) \\quad \\text{with} \\quad \\mathbf{h}(t_1) = \\mathbf{h}(t_0) + \\int_{t_0}^{t_1} f(\\mathbf{h}(\\tau), \\tau, \\theta) d\\tau",
    "formula_name": "Neural Ordinary Differential Equation"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}frac{d\\mathbf{h}(t)}{dt}&=f(\\mathbf{h}(t)t\\theta)\\\\\\mathbf{h}(t)&=\\mathbf{h}(0)+int_{0}^{t}f(\\mathbf{h}(t)t\\theta)\\dt\\\\\\mathcal{l}&=\\ell(\\mathbf{h}(t)y)+lambdar(\\theta)\\end{aligned}",
      "google/gemini-2.5-flash": "frac{d\\mathbf{h}(t)}{dt}=f(\\mathbf{h}(t)t\\boldsymbol{\\theta})",
      "deepseek/deepseek-r1-0528": "frac{d\\mathbf{h}(t)}{dt}=f(\\mathbf{h}(t)t\\theta)\\quad\\text{with}\\quad\\mathbf{h}(t_1)=\\mathbf{h}(t_0)+int_{t_0}^{t_1}f(\\mathbf{h}(\\tau)\\tau\\theta)d\\tau"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathbf{h}(t)",
        "\\mathcal{l}",
        "\\theta",
        "f",
        "t"
      ],
      "google/gemini-2.5-flash": [
        "$\\boldsymbol{\\theta}$",
        "$\\mathbf{h}(t)$",
        "$\\mathbf{h}(t_0)$",
        "$\\mathbf{h}(t_1)$",
        "$f(\\mathbf{h}(t)t\\boldsymbol{\\theta})$",
        "$t$"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\mathbf{h}(t)",
        "\\theta",
        "f",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.5555/3327144.3327270",
        "authors",
        "chenr.t.q.rubanovay.bettencourtj.&duvenaudd.",
        "doi",
        "https://arxiv.org/abs/1806.07366",
        "neuralordinarydifferentialequations",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.48550/arxiv.1806.07366",
        "10.48550/arxiv.1906.02359",
        "authors",
        "doi",
        "https://arxiv.org/abs/1806.07366",
        "https://arxiv.org/abs/1906.02359",
        "neuralordinarydifferentialequations",
        "ode-net:acontinuousmodelforobjectdetection",
        "rickyt.q.chenyuliarubanovajessebettencourtdavidduvenaud",
        "title",
        "url",
        "year",
        "yuliarubanovarickyt.q.chendavidduvenaud"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.48550/arxiv.1806.07366",
        "authors",
        "chent.q.rubanovay.bettencourtj.duvenaudd.",
        "doi",
        "https://arxiv.org/abs/1806.07366",
        "neuralordinarydifferentialequations",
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
      "qwen/qwen3.7-flash": "Gradient vanishes at optimum; numerical error depends on solver tolerance.",
      "google/gemini-2.5-flash": "The expected result $\\mathbf{h}(10)$ will be a point close to the origin, having spiraled inwards from the initial point $[1,0]^T$. The exact value depends on the solver's precision and the learned $f$, but it should reflect the decaying spiral trajectory.",
      "deepseek/deepseek-r1-0528": "Numerical error due to large step size (analytical solution h(1)=e^{-2}≈0.1353)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


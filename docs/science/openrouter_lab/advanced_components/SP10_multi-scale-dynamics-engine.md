# SP10 — Mori-Zwanzig Generalized Langevin Equation

- Family: `SCIENTIFIC_COMPONENT`
- Category: Statistical Physics
- Technical status: `CATALOGUED`
- Formula class: `INTERPRETATION_ONLY`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\frac{dA(t)}{dt} = \Omega A(t) + \int_0^t K(s) A(t-s)  ds + F(t)
$$

## Derivation

Start with full Liouville equation: $\partial_t \rho = \mathcal{L}\rho$. Define projection operator $\mathcal{P}$ onto slow variables. Apply Dyson formula: $e^{\mathcal{L}t} = e^{\mathcal{Q}\mathcal{L}t} + \int_0^t e^{\mathcal{L}(t-s)}\mathcal{P}\mathcal{L} e^{\mathcal{Q}\mathcal{L}s}ds$ with $\mathcal{Q}=1-\mathcal{P}$. Substitute into observable evolution $dA/dt = e^{\mathcal{L}t}\mathcal{L}A$ yields GLE.

## Variables

```json
[
  {
    "name": "A(t)",
    "meaning": "Macroscopic observable vector",
    "unit": "Context-dependent (e.g., momentum in kg·m/s)"
  },
  {
    "name": "\\Omega",
    "meaning": "Frequency matrix",
    "unit": "s⁻¹"
  },
  {
    "name": "K(s)",
    "meaning": "Memory kernel",
    "unit": "s⁻²"
  },
  {
    "name": "F(t)",
    "meaning": "Fluctuating force",
    "unit": "dA/dt units"
  }
]
```

## Theoretical algorithm

- 1. Identify slow variables A for coarse-graining
- 2. Construct projection operator 𝒫 (e.g., Mori's: 𝒫X = ⟨X,A⟩⟨A,A⟩⁻¹A)
- 3. Compute Ω = ⟨iℒA,A⟩⟨A,A⟩⁻¹
- 4. Derive memory kernel: K(s) = ⟨ℒQ e^{i𝒬ℒs}𝒬ℒA, A⟩⟨A,A⟩⁻¹
- 5. Solve integro-differential equation numerically (e.g., with recursive convolution)

## Numeric examples

```json
[
  {
    "setup": "Harmonic chain: A = center-of-mass velocity. K(s) = γδ(s) (Markovian) → Ω=0, K(s)=γe^{-λs} (exponential memory)",
    "steps": "For exponential kernel: dA/dt = -γ∫₀ᵗ e^{-λ(t-s)}A(s)ds + F(t). Discretize with trapezoidal rule.",
    "expected": "Velocity autocorrelation decays as ∼ t^{-3/2} in 3D (long-time tail)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Renormalization Group and Critical Phenomena", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "J. Cardy", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/acprof:oso/9780198517936.001.0001", "doi": "10.1093/acprof:oso/9780198517936.001.0001", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://global.oup.com/academic/product/the-renormalization-group-and-critical-phenomena-9780198517936", "doi": "", "status": "pending_verification"}
- {"title": "Multiscale Methods: Averaging and Homogenization", "doi": "", "status": "pending_verification"}
- {"title": "Pavliotis, G. A.; Stuart, A. M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-85729-201-4", "doi": "10.1007/978-0-85729-201-4", "status": "pending_verification"}
- {"title": "Diffusion approximation for multiscale systems with non-trivial centering", "doi": "", "status": "pending_verification"}
- {"title": "Khasminskii, R. Z.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF01077241", "doi": "10.1007/BF01077241", "status": "pending_verification"}
- {"title": "Homogenization and averaging for stochastic differential equations", "doi": "", "status": "pending_verification"}
- {"title": "Papanicolaou, G.; Kohler, W.; Varadhan, S. R. S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1137/0525074", "doi": "10.1137/0525074", "status": "pending_verification"}
- {"title": "Transport, Collective Motion, and Brownian Motion", "doi": "", "status": "pending_verification"}
- {"title": "Mori, H.", "doi": "", "status": "pending_verification"}
- {"title": "10.1143/PTP.33.423", "doi": "10.1143/PTP.33.423", "status": "pending_verification"}
- {"title": "https://academic.oup.com/ptp/article/33/3/423/1930030", "doi": "", "status": "pending_verification"}
- {"title": "Memory Effects in Irreversible Thermodynamics", "doi": "", "status": "pending_verification"}
- {"title": "Zwanzig, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1103/PhysRev.124.983", "doi": "10.1103/PhysRev.124.983", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{cases} dX_t = \\kappa(\\theta - X_t)\\,dt + f(Y_{t})\\,dt + \\sigma_X\\,dW^X_t, \\\\ dY_{t} = \\frac{1}{\\epsilon}b(Y_t)\\,dt + \\frac{1}{\\sqrt{\\epsilon}}\\sigma_Y\\,dW^Y_t, \\end{cases} \\quad 0<\\epsilon\\ll1",
    "formula_name": "Multi-Scale Stochastic Dynamics via Homogenized Mean-Reverting SDE (Two-Scale Model)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\frac{dA(t)}{dt} = \\Omega A(t) + \\int_0^t K(s) A(t-s)  ds + F(t)",
    "formula_name": "Mori-Zwanzig Generalized Langevin Equation"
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
      "qwen/qwen3.7-flash": "frac{dg_k}{d\\ln(k/lambda)}=\\beta(g_k)",
      "openai/gpt-5-mini": "\\begin{cases}dx_t=\\kappa(\\theta-x_t)\\dt+f(y_{t})\\dt+sigma_x\\dw^x_t\\\\dy_{t}=frac{1}{\\epsilon}b(y_t)\\dt+frac{1}{\\sqrt{\\epsilon}}sigma_y\\dw^y_t\\end{cases}\\quad0<\\epsilon\\ll1",
      "deepseek/deepseek-r1-0528": "frac{da(t)}{dt}=\\omegaa(t)+int_0^tk(s)a(t-s)ds+f(t)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "g_k",
        "k",
        "l",
        "lambda"
      ],
      "openai/gpt-5-mini": [
        "\\epsilon",
        "\\kappa",
        "\\theta",
        "b(y)",
        "f(y_t)",
        "sigma_xsigma_y",
        "t",
        "w^x_tw^y_t",
        "x_t",
        "y_t"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\omega",
        "a(t)",
        "f(t)",
        "k(s)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1093/acprof:oso/9780198517936.001.0001",
        "authors",
        "doi",
        "https://global.oup.com/academic/product/the-renormalization-group-and-critical-phenomena-9780198517936",
        "j.cardy",
        "therenormalizationgroupandcriticalphenomena",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-0-85729-201-4",
        "10.1007/bf01077241",
        "10.1137/0525074",
        "authors",
        "diffusionapproximationformultiscalesystemswithnon-trivialcentering",
        "doi",
        "homogenizationandaveragingforstochasticdifferentialequations",
        "https://doi.org/10.1007/978-0-85729-201-4",
        "https://doi.org/10.1007/bf01077241",
        "https://doi.org/10.1137/0525074",
        "khasminskiir.z.",
        "multiscalemethods:averagingandhomogenization",
        "papanicolaoug.kohlerw.varadhans.r.s.",
        "pavliotisg.a.stuarta.m.",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1103/physrev.124.983",
        "10.1143/ptp.33.423",
        "authors",
        "doi",
        "https://academic.oup.com/ptp/article/33/3/423/1930030",
        "https://journals.aps.org/pr/abstract/10.1103/physrev.124.983",
        "memoryeffectsinirreversiblethermodynamics",
        "morih.",
        "title",
        "transportcollectivemotionandbrownianmotion",
        "url",
        "year",
        "zwanzigr."
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "STANDARD_SCIENTIFIC",
      "openai/gpt-5-mini": "STANDARD_SCIENTIFIC",
      "deepseek/deepseek-r1-0528": "INTERPRETATION_ONLY"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Demonstrates flow away from critical point $K_c \\approx 0.44$ depending on initial temperature.",
      "openai/gpt-5-mini": "Because \\bar f=0 and \\epsilon small, effective mean reversion remains with \\kappa=1. Stationary variance approx (\\sigma_X^2)/(2\\kappa)=0.01/2=0.005 plus small contribution from fast forcing; so Var\\approx0.005+O(\\epsilon).",
      "deepseek/deepseek-r1-0528": "Velocity autocorrelation decays as ∼ t^{-3/2} in 3D (long-time tail)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


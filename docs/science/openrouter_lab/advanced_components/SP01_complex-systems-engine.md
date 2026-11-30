# SP01 — Ising Model Hamiltonian

- Family: `SCIENTIFIC_COMPONENT`
- Category: Statistical Physics
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
H = -J \sum_{\langle i,j \rangle} s_i s_j - h \sum_i s_i
$$

## Derivation

Derived from statistical mechanics principles: \\ 1. Define lattice with discrete spins \\ 2. Assume pairwise interactions (nearest neighbors) \\ 3. Include external field coupling \\ 4. Hamiltonian follows from energy conservation and symmetry constraints

## Variables

```json
[
  {
    "name": "J",
    "meaning": "Exchange interaction strength",
    "unit": "Joules or dimensionless (reduced units)"
  },
  {
    "name": "s_i",
    "meaning": "Spin state at site i (±1)",
    "unit": "Dimensionless"
  },
  {
    "name": "h",
    "meaning": "External magnetic field strength",
    "unit": "Joules or dimensionless"
  },
  {
    "name": "T",
    "meaning": "Temperature",
    "unit": "Kelvin"
  }
]
```

## Theoretical algorithm

- 1. Initialize lattice with random spin configuration
- 2. For each Monte Carlo step:
-    a. Randomly select spin site i
-    b. Compute energy change ΔE if flipped: ΔE = 2s_i(J ∑_{j∈nn(i)} s_j + h)
-    c. Flip with probability min(1, exp(-ΔE/k_BT))
- 3. Repeat until equilibrium (e.g., magnetization stabilizes)
- 4. Measure observables (magnetization, susceptibility)

## Numeric examples

```json
[
  {
    "setup": "2x2 lattice, J=1, h=0, T=2.5 (k_B=1), all spins up",
    "steps": "Flip corner spin: ΔE = 2(1)[(1+1) + 0] = 4 → P(flip)=exp(-4/2.5)≈0.202",
    "expected": "After flip: Energy change +4 with 20.2% acceptance"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Mechanics of Complex Networks", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Ravasz E, Barabasi AL", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1103/RevModPhys.74.47", "doi": "10.1103/RevModPhys.74.47", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Spin Glass Theory and Beyond", "doi": "", "status": "pending_verification"}
- {"title": "Mezard M, Parisi G, Virasoro MA", "doi": "", "status": "pending_verification"}
- {"title": "10.1142/0142", "doi": "10.1142/0142", "status": "pending_verification"}
- {"title": "Statistical Field Theory", "authors": "G. Mussardo", "year": 2010, "doi": "10.1093/acprof:oso/9780198525579.001.0001", "url": "https://doi.org/10.1093/acprof:oso/9780198525579.001.0001", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Non-Perturbative Renormalization Group and its Applications", "authors": "J. Berges, N. Tetradis, C. Wetterich", "year": 2002, "doi": "10.1016/S0370-1573(02)00346-3", "url": "https://doi.org/10.1016/S0370-1573(02)00346-3", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Field Theory, the Renormalization Group, and Critical Phenomena", "authors": "D. J. Amit, V. Martin-Mayor", "year": 2005, "doi": "10.1142/9789812703875", "url": "https://doi.org/10.1142/9789812703875", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Theory of the Ising Model", "doi": "", "status": "pending_verification"}
- {"title": "Brush, Stephen G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1103/RevModPhys.39.883", "doi": "10.1103/RevModPhys.39.883", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\mathcal{Z}[J]=\\int\\mathcal{D}\\phi\\;\\exp\\left(-\\mathcal{S}[\\phi]+\\int d^dx\\,J(x)\\phi(x)\\right),\\\\\n\\Gamma[\\Phi]= -\\ln\\mathcal{Z}[J]+\\int d^dx\\,J(x)\\Phi(x)\\quad\\text{with }\\Phi(x)=\\langle\\phi(x)\\rangle_J,\\\\\n\\mathcal{S}[\\phi]=\\int d^dx\\;\\left\\{\\frac{1}{2}\\phi(x)\\left(-\\nabla^2+m^2\\right)\\phi(x)+\\frac{g}{4!}\\phi^4(x)-h(x)\\phi(x)\\right\\}+\\mathcal{S}_{\\mathrm{int}}^{\\mathrm{CA}}[\\phi].",
    "formula_name": "Statistical Field Theory Representation of a Complex Adaptive System (Partition-Functional and Effective Action)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "H = -J \\sum_{\\langle i,j \\rangle} s_i s_j - h \\sum_i s_i",
    "formula_name": "Ising Model Hamiltonian"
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
      "qwen/qwen3.7-flash": "\\mathcal{h}(sigma)=-jsum_{\\langleij\\rangle}sigma_isigma_j-hsum_{i}sigma_i+\\gammasum_{i}sigma_i^2",
      "openai/gpt-5-mini": "\\mathcal{z}[j]=int\\mathcal{d}\\phi\\\\exp(-\\mathcal{s}[\\phi]+intd^dx\\j(x)\\phi(x))\\\\\\gamma[\\phi]=-\\ln\\mathcal{z}[j]+intd^dx\\j(x)\\phi(x)\\quad\\text{with}\\phi(x)=\\langle\\phi(x)\\rangle_j\\\\\\mathcal{s}[\\phi]=intd^dx\\\\{frac{1}{2}\\phi(x)(-\\nabla^2+m^2)\\phi(x)+frac{g}{4!}\\phi^4(x)-h(x)\\phi(x)\\}+\\mathcal{s}_{\\mathrm{int}}^{\\mathrm{ca}}[\\phi].",
      "deepseek/deepseek-r1-0528": "h=-jsum_{\\langleij\\rangle}s_is_j-hsum_is_i"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\beta$",
        "$h$",
        "$j$",
        "$m$",
        "$sigma_i$"
      ],
      "openai/gpt-5-mini": [
        "\\gamma[\\phi]",
        "\\mathcal{s}[\\phi]",
        "\\mathcal{s}_{\\mathrm{int}}^{\\mathrm{ca}}[\\phi]",
        "\\phi(x)",
        "g",
        "h(x)",
        "j(x)",
        "m^2",
        "x"
      ],
      "deepseek/deepseek-r1-0528": [
        "h",
        "j",
        "s_i",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1103/revmodphys.74.47",
        "10.1142/0142",
        "authors",
        "doi",
        "https://journals.aps.org/rmp/abstract/10.1103/revmodphys.74.47",
        "https://www.worldscientific.com/worldscibooks/10.1142/0142",
        "mezardmparisigvirasoroma",
        "ravaszebarabasial",
        "spinglasstheoryandbeyond",
        "statisticalmechanicsofcomplexnetworks",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1016/s0370-1573(02)00346-3",
        "10.1093/acprof:oso/9780198525579.001.0001",
        "10.1142/9789812703875"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1103/revmodphys.39.883",
        "authors",
        "brushstepheng.",
        "doi",
        "https://doi.org/10.1103/revmodphys.39.883",
        "theoryoftheisingmodel",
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
      "qwen/qwen3.7-flash": "Strong positive magnetization indicating consensus.",
      "openai/gpt-5-mini": "With numbers, \\sqrt{m^2}=\\sqrt{0.1}=0.3162, choose \\Lambda=\\pi N/L=\\pi*64/10\\approx20.106. Then \\arctan(20.106/0.3162)\\approx\\arctan(63.6)\\approx1.5539. So \\delta m^2\\approx (0.5)/(4\\pi) * (2/0.3162)*1.5539 = (0.5)/(4\\pi)* (6.283)*1.5539 \\approx (0.5)/(12.566)*9.76 \\approx 0.5*0.777 =0.3885. So renormalized mass ~ m^2+\\delta m^2=0.4885, indicating fluctuations substantially renormalize the mass in 1D with this cutoff/small m^2.",
      "deepseek/deepseek-r1-0528": "After flip: Energy change +4 with 20.2% acceptance"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


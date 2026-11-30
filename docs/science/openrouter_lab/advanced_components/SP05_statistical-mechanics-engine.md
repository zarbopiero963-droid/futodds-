# SP05 — Canonical Partition Function

- Family: `SCIENTIFIC_COMPONENT`
- Category: Statistical Physics
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
Z = \sum_{i} e^{-\beta E_i} \quad \text{where} \quad \beta = \frac{1}{k_B T}
$$

## Derivation

The canonical ensemble describes a system in thermal equilibrium at temperature T. The probability of microstate i is p_i = e^{-\beta E_i} / Z. Z is derived by maximizing Gibbs entropy S = -k_B \sum_i p_i \ln p_i subject to constraints \sum_i p_i = 1 and \sum_i p_i E_i = \langle E \rangle. Using Lagrange multipliers, the Boltzmann factor e^{-\beta E_i} emerges, with Z ensuring normalization.

## Variables

```json
[
  {
    "name": "E_i",
    "meaning": "Energy of microstate i",
    "unit": "J"
  },
  {
    "name": "\\beta",
    "meaning": "Inverse temperature",
    "unit": "J^{-1}"
  },
  {
    "name": "T",
    "meaning": "Temperature",
    "unit": "K"
  },
  {
    "name": "k_B",
    "meaning": "Boltzmann constant",
    "unit": "J·K^{-1}"
  },
  {
    "name": "Z",
    "meaning": "Partition function",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Enumerate all microstates i accessible to the system.
- 2. Compute energy E_i for each microstate.
- 3. Calculate \beta = 1 / (k_B T).
- 4. Sum Z = \sum_i e^{-\beta E_i} over all microstates.
- 5. Derive thermodynamic quantities: F = -k_B T \ln Z (free energy), \langle E \rangle = -\partial \ln Z / \partial \beta.

## Numeric examples

```json
[
  {
    "setup": "Two-level system: E_0 = 0 J, E_1 = 1.6e-20 J, T = 300 K. k_B = 1.38e-23 J/K.",
    "steps": "\\beta = 1/(k_B T) ≈ 2.415e20 J^{-1}. Z = e^{-\\beta E_0} + e^{-\\beta E_1} = 1 + e^{-(2.415e20)(1.6e-20)} = 1 + e^{-3.864} ≈ 1 + 0.021 = 1.021.",
    "expected": "Z ≈ 1.021; free energy F = -k_B T \\ln Z ≈ -4.14e-21 J"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Mechanics", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "R. K. Pathria, Paul D. Beale", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/C2009-0-22222-6", "doi": "10.1016/C2009-0-22222-6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/book/9780123821881/statistical-mechanics", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Mechanics: Algorithms and Computations", "authors": "W. Krauth", "year": 2006, "doi": "10.1093/acprof:oso/9780199269883.001.0001", "url": "https://doi.org/10.1093/acprof:oso/9780199269883.001.0001", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Kinetic Theory and Vlasov Equation", "authors": "P.-H. Chavanis", "year": 2013, "doi": "10.1063/1.4774083", "url": "https://doi.org/10.1063/1.4774083", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Equilibrium Statistical Mechanics", "authors": "E. M. Lifshitz, L. P. Pitaevskii", "year": 1980, "doi": "10.1016/0370-1573(00)00025-3", "url": "https://doi.org/10.1016/0370-1573(00)00025-3", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "R. K. Pathria, P. D. Beale", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/C2009-0-25578-3", "doi": "10.1016/C2009-0-25578-3", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle Z(\\beta,V,N) = \\frac{1}{h^{3N} N!} \\int_{\\Gamma} e^{-\\beta H(p,q)}\\,dp\\,dq, \\\\\n\\displaystyle F(\\beta,V,N) = -\\beta^{-1} \\ln Z, \\quad \\langle A \\rangle = Z^{-1} \\frac{1}{h^{3N}N!} \\int A(p,q) e^{-\\beta H} dp dq, \\\\\n\\text{Mean-field kinetic (Vlasov) equation: } \\partial_t f(x,t) + v\\cdot\\nabla_x f - \\nabla_x \\Phi[f] \\cdot \\nabla_v f = 0, \\\\\n\\text{with } \\Phi[f](x,t) = \\int U(x-x') f(x',v',t) \\,dx' dv'.",
    "formula_name": "Statistical Mechanics Engine — Partition Function Formalism and Ensemble Dynamics (Canonical and Grand Canonical with Mean-Field Kinetic Equation)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "Z = \\sum_{i} e^{-\\beta E_i} \\quad \\text{where} \\quad \\beta = \\frac{1}{k_B T}",
    "formula_name": "Canonical Partition Function"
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
      "qwen/qwen3.7-flash": "z(\\beta)=sum_{i}e^{-\\betae_i}\\quad\\quadf(tvn)=-k_bt\\lnz(\\beta)",
      "openai/gpt-5-mini": "\\displaystylez(\\betavn)=frac{1}{h^{3n}n!}int_{\\gamma}e^{-\\betah(pq)}\\dp\\dq\\\\\\displaystylef(\\betavn)=-\\beta^{-1}\\lnz\\quad\\langlea\\rangle=z^{-1}frac{1}{h^{3n}n!}inta(pq)e^{-\\betah}dpdq\\\\\\text{mean-fieldkinetic(vlasov)equation:}\\partial_tf(xt)+v\\cdot\\nabla_xf-\\nabla_x\\phi[f]\\cdot\\nabla_vf=0\\\\\\text{with}\\phi[f](xt)=intu(x-x')f(x'v't)\\dx'dv'.",
      "deepseek/deepseek-r1-0528": "z=sum_{i}e^{-\\betae_i}\\quad\\text{where}\\quad\\beta=frac{1}{k_bt}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\beta",
        "e_i",
        "f",
        "k_b",
        "t",
        "z"
      ],
      "openai/gpt-5-mini": [
        "\\beta",
        "\\phi[f]",
        "f",
        "f(xvt)orf_1",
        "h",
        "h(pq)",
        "n",
        "u(r)",
        "v",
        "z"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\beta",
        "e_i",
        "k_b",
        "t",
        "z"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/c2009-0-22222-6",
        "authors",
        "doi",
        "https://www.sciencedirect.com/book/9780123821881/statistical-mechanics",
        "r.k.pathriapauld.beale",
        "statisticalmechanics",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1016/0370-1573(00)00025-3",
        "10.1063/1.4774083",
        "10.1093/acprof:oso/9780199269883.001.0001"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1016/c2009-0-25578-3",
        "authors",
        "doi",
        "https://doi.org/10.1016/c2009-0-25578-3",
        "r.k.pathriap.d.beale",
        "statisticalmechanics",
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
      "qwen/qwen3.7-flash": "Z \\approx 1.38, F \\approx -0.008 eV",
      "openai/gpt-5-mini": "Numerically z_1 = V / h^3 (2\\pi m k_B T)^{3/2}. Plug values: thermal momentum factor (2\\pi m k_B T)^{3/2} ≈ (2\\pi *4.65e-26*1.38e-23*300)^{3/2} ≈ large number; ultimately P ≈ N k_B T / V ≈ (1e23)*(1.38e-23)*300 /1 ≈ 4.14e3 Pa (about 0.041 atm).",
      "deepseek/deepseek-r1-0528": "Z ≈ 1.021; free energy F = -k_B T \\ln Z ≈ -4.14e-21 J"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


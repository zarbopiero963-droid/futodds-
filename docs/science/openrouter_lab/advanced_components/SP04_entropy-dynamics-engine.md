# SP04 — Stochastic Thermodynamics Entropy Production Rate

- Family: `SCIENTIFIC_COMPONENT`
- Category: Statistical Physics
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\dot{S}_{\text{total}} = k_B \sum_{i,j} p_i W_{ij} \ln \frac{p_i W_{ij}}{p_j W_{ji}}
$$

## Derivation

Starting from the master equation \dot{p}_i = \sum_j (W_{ji} p_j - W_{ij} p_i), the system entropy is S = -k_B \sum_i p_i \ln p_i. Differentiating and substituting yields: \dot{S} = -k_B \sum_i \dot{p}_i \ln p_i. Splitting into system and environment contributions gives the total entropy production rate. The expression is derived by noting that \dot{S}_{\text{total}} = \dot{S}_{\text{sys}} + \dot{S}_{\text{env}}, with \dot{S}_{\text{env}} = -k_B \sum_{i,j} p_i W_{ij} \ln \frac{W_{ij}}{W_{ji}}. Combining terms and simplifying produces the final form, which is always non-negative.

## Variables

```json
[
  {
    "name": "p_i",
    "meaning": "Probability of the system being in state i",
    "unit": "dimensionless"
  },
  {
    "name": "W_{ij}",
    "meaning": "Transition rate from state i to state j",
    "unit": "s^{-1}"
  },
  {
    "name": "k_B",
    "meaning": "Boltzmann constant",
    "unit": "J·K^{-1}"
  },
  {
    "name": "\\dot{S}_{\\text{total}}",
    "meaning": "Total entropy production rate",
    "unit": "J·K^{-1}·s^{-1}"
  }
]
```

## Theoretical algorithm

- 1. Define the state space and all transition rates W_{ij} between states.
- 2. Solve the master equation \dot{p}_i = \sum_j (W_{ji} p_j - W_{ij} p_i) to obtain probabilities p_i (e.g., via steady-state solution or time integration).
- 3. For each ordered pair (i,j), compute the term p_i W_{ij} \ln \frac{p_i W_{ij}}{p_j W_{ji}}.
- 4. Sum over all i,j and multiply by k_B to get \dot{S}_{\text{total}}.

## Numeric examples

```json
[
  {
    "setup": "Three-state system (A,B,C) with cyclic transitions: W_{AB}=1 s^{-1}, W_{BA}=0.5 s^{-1}, W_{BC}=1 s^{-1}, W_{CB}=0.5 s^{-1}, W_{CA}=1 s^{-1}, W_{AC}=0.5 s^{-1}. Steady-state probabilities: p_A=p_B=p_C=1/3.",
    "steps": "Compute terms for (A,B): (1/3)(1) \\ln \\frac{(1/3)(1)}{(1/3)(0.5)} = (1/3) \\ln 2 ≈ 0.231. Similarly for (B,C) and (C,A). For reverse pairs (e.g., (B,A)): (1/3)(0.5) \\ln \\frac{(1/3)(0.5)}{(1/3)(1)} = (1/6) \\ln 0.5 ≈ -0.115. Sum all six terms: 3×(0.231) + 3×(-0.115) = 0.348. Multiply by k_B: \\dot{S}_{\\text{total}} ≈ 0.348 k_B.",
    "expected": "0.348 k_B (with k_B ≈ 1.38e-23 J/K; entropy rate ≈ 4.80e-24 J·K^{-1}·s^{-1})"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Elements of Information Theory", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Thomas M. Cover, Joy A. Thomas", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/047174882X", "doi": "10.1002/047174882X", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.wiley.com/en-us/Elements+of+Information+Theory-p-9780471241959", "doi": "", "status": "pending_verification"}
- {"title": "Stochastic Processes in Physics and Chemistry", "authors": "N. G. van Kampen", "year": 2007, "doi": "10.1016/S0370-1573(00)00025-3", "url": "https://doi.org/10.1016/S0370-1573(00)00025-3", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Entropy production in nonequilibrium steady states", "authors": "T. Tomé, M. J. de Oliveira", "year": 2010, "doi": "10.1103/PhysRevE.82.021120", "url": "https://doi.org/10.1103/PhysRevE.82.021120", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Stochastic Thermodynamics: Principles and Perspectives", "authors": "U. Seifert", "year": 2012, "doi": "10.1088/0034-4885/75/12/126001", "url": "https://doi.org/10.1088/0034-4885/75/12/126001", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Network theory of microscopic and macroscopic entropy production", "authors": "J. Schnakenberg", "year": 1976, "doi": "10.1007/BF01320325", "url": "https://doi.org/10.1007/BF01320325", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Stochastic thermodynamics, fluctuation theorems and molecular machines", "doi": "", "status": "pending_verification"}
- {"title": "U. Seifert", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle \\partial_t p(x,t) = -\\nabla_x\\cdot\\big(\\mathbf{v}(x,t)\\,p(x,t)\\big) + \\nabla_x\\cdot\\big( D(x,t) \\,\\nabla_x p(x,t) \\big) \\\\\n\\text{with entropy } S[t] = -k_B \\int p(x,t) \\ln p(x,t)\\,dx \\\\\n\\text{and entropy production rate } \\sigma(t) = -k_B \\int \\partial_t p(x,t) \\,\\ln p(x,t)\\,dx. ",
    "formula_name": "Entropy Dynamics Engine — Non-equilibrium Entropy Production PDE (Fokker–Planck / Master Equation form)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\dot{S}_{\\text{total}} = k_B \\sum_{i,j} p_i W_{ij} \\ln \\frac{p_i W_{ij}}{p_j W_{ji}}",
    "formula_name": "Stochastic Thermodynamics Entropy Production Rate"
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
      "qwen/qwen3.7-flash": "s(t)=-k_bsum_{i}p_i(t)\\lnp_i(t)\\quad\\dot{s}(t)=frac{ds}{dt}",
      "openai/gpt-5-mini": "\\displaystyle\\partial_tp(xt)=-\\nabla_x\\cdot\\big(\\mathbf{v}(xt)\\p(xt)\\big)+\\nabla_x\\cdot\\big(d(xt)\\\\nabla_xp(xt)\\big)\\\\\\text{withentropy}s[t]=-k_bintp(xt)\\lnp(xt)\\dx\\\\\\text{andentropyproductionrate}sigma(t)=-k_bint\\partial_tp(xt)\\\\lnp(xt)\\dx.",
      "deepseek/deepseek-r1-0528": "\\dot{s}_{\\text{total}}=k_bsum_{ij}p_iw_{ij}\\lnfrac{p_iw_{ij}}{p_jw_{ji}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\dot{s}(t)$",
        "$k_b$",
        "$p_i(t)$",
        "$s(t)$"
      ],
      "openai/gpt-5-mini": [
        "\\mathbf{a}(xt)or\\mathbf{v}(xt)",
        "b(xt)",
        "d(xt)",
        "k_b",
        "p(xt)",
        "s[t]",
        "sigma(t)",
        "t",
        "x"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\dot{s}_{\\text{total}}",
        "k_b",
        "p_i",
        "w_{ij}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/047174882x",
        "authors",
        "doi",
        "elementsofinformationtheory",
        "https://www.wiley.com/en-us/elements+of+information+theory-p-9780471241959",
        "thomasm.coverjoya.thomas",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/bf01320325",
        "10.1016/s0370-1573(00)00025-3",
        "10.1088/0034-4885/75/12/126001",
        "10.1103/physreve.82.021120"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1088/0034-4885/75/12/126001",
        "authors",
        "doi",
        "https://doi.org/10.1088/0034-4885/75/12/126001",
        "stochasticthermodynamicsfluctuationtheoremsandmolecularmachines",
        "title",
        "u.seifert",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Negative entropy rate indicates increasing predictability/ordering.",
      "openai/gpt-5-mini": "At t=0, \\nu(0)=0 → S(0)→ -\\infty (delta). For t=1 s, \\nu(1)=0.5(1-e^{-2})\\approx0.4323, S(1)=0.5 k_B \\ln(2\\pi e \\cdot0.4323) ≈ 0.5 k_B \\cdot 0.837 ≈0.4185 k_B. Entropy increases from -\\infty to finite positive value as diffusion spreads the delta.",
      "deepseek/deepseek-r1-0528": "0.348 k_B (with k_B ≈ 1.38e-23 J/K; entropy rate ≈ 4.80e-24 J·K^{-1}·s^{-1})"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


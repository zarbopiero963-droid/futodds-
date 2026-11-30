# SP03 — Binder Cumulant for Phase Transition Detection

- Family: `SCIENTIFIC_COMPONENT`
- Category: Statistical Physics
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
U_L = 1 - \frac{\langle M^4 \rangle_L}{3 \langle M^2 \rangle_L^2}
$$

## Derivation

1. Define order parameter $M$ with distribution $P_L(M)$ at system size $L$\newline2. Fourth cumulant $\kappa_4 = \langle M^4 \rangle_L - 3\langle M^2 \rangle_L^2$\newline3. Normalize by variance: $U_L = \frac{\kappa_4}{3\langle M^2 \rangle_L^2} + 1$\newline4. Simplify to $U_L = 1 - \frac{\langle M^4 \rangle_L}{3\langle M^2 \rangle_L^2}$

## Variables

```json
[
  {
    "name": "M",
    "meaning": "Order parameter (e.g., magnetization)",
    "unit": "Dimensionless or system-specific"
  },
  {
    "name": "L",
    "meaning": "Linear system size",
    "unit": "Lattice units"
  },
  {
    "name": "\\langle \\cdot \\rangle_L",
    "meaning": "Ensemble average at size L",
    "unit": "Same as M"
  }
]
```

## Theoretical algorithm

- 1. Simulate system at multiple temperatures T near expected T_c for different system sizes L_i
- 2. For each (T, L_i): Compute time averages $\langle M^2 \rangle_L$ and $\langle M^4 \rangle_L$
- 3. Calculate U_L(T) = 1 - $\langle M^4 \rangle_L$ / [3$\langle M^2 \rangle_L^2$]
- 4. Plot U_L vs T for different L_i
- 5. Identify crossing point T*(L_i, L_j) where curves for different L_i intersect
- 6. Extrapolate T_c = $\lim_{L \to \infty} T^*(L_i, L_j)$

## Numeric examples

```json
[
  {
    "setup": "2D Ising model, T_c≈2.269, L=8 and L=16",
    "steps": "At T=2.25: $\\langle M^2 \\rangle_8 = 0.45$, $\\langle M^4 \\rangle_8 = 0.25$ → U_8=1-0.25/(3×0.45²)=0.588\\newlineAt same T: $\\langle M^2 \\rangle_{16} = 0.42$, $\\langle M^4 \\rangle_{16} = 0.22$ → U_{16}=1-0.22/(3×0.42²)=0.584\\newlineAt T=2.30: U_8=0.592, U_{16}=0.609",
    "expected": "Crossing at T≈2.27 with U≈0.61 for Ising universality"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Mechanics: Entropy, Order Parameters, and Complexity", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "James P. Sethna", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/acprof:oso/9780198526420.001.0001", "doi": "10.1093/acprof:oso/9780198526420.001.0001", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://global.oup.com/academic/product/statistical-mechanics-9780198526420", "doi": "", "status": "pending_verification"}
- {"title": "Finite Size Scaling and Numerical Simulation of Statistical Systems", "authors": "V. Privman (ed.)", "year": 1990, "doi": "10.1142/1098", "url": "https://www.worldscientific.com/worldscibooks/10.1142/1098", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Universal critical-point amplitudes in finite-size scaling", "authors": "K. Binder", "year": 1981, "doi": "10.1007/BF01316705", "url": "https://doi.org/10.1007/BF01316705", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Finite-size scaling and the renormalization group", "authors": "M. N. Barber", "year": 1983, "doi": "10.1007/978-94-009-1929-2_2", "url": "https://doi.org/10.1007/978-94-009-1929-2_2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Scaling and renormalization in statistical physics", "authors": "J. Cardy", "year": 1996, "doi": "10.1017/CBO9780511622682", "url": "https://doi.org/10.1017/CBO9780511622682", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Critical phenomena and finite-size scaling: numerical demonstration on the 2D Ising model", "authors": "M. E. J. Newman, G. T. Barkema", "year": 1999, "doi": "10.1093/acprof:oso/9780198516459.001.0001", "url": "https://doi.org/10.1093/acprof:oso/9780198516459.001.0001", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Finite Size Scaling Analysis of Ising Model Block Distribution Functions", "doi": "", "status": "pending_verification"}
- {"title": "K. Binder", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF01293604", "doi": "10.1007/BF01293604", "status": "pending_verification"}
- {"title": "Monte Carlo Simulation in Statistical Physics", "doi": "", "status": "pending_verification"}
- {"title": "K. Binder, D.W. Heermann", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-030-10758-1", "doi": "10.1007/978-3-030-10758-1", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Binder\\ cumulant: } U_L = 1 - \\frac{\\langle M^4 \\rangle_L}{3\\langle M^2 \\rangle_L^2}\\\\\n\\text{Finite-size scaling of }U_L:\\quad U_L(t) = \\tilde{U}( t L^{1/\\nu} )\\\\\n\\text{Susceptibility: } \\chi_L = L^d \\left( \\langle m^2\\rangle_L - \\langle |m| \\rangle_L^2 \\right)\\\\\n\\text{Scaling of susceptibility peak: } \\chi_L^{\\max} \\propto L^{\\gamma/\\nu}\\\\\n\\text{Pseudocritical shift: } t_c(L) = T_c(L)-T_c(\\infty) \\sim L^{-1/\\nu}\\\\\n\\text{Combined estimator for }T_c:\\quad T_c = \\lim_{L\\to\\infty} T^*(L),\\quad T^*(L)\\text{ from crossing } U_{L_1}(T)=U_{L_2}(T)\\\\\n\\text{Error estimate (finite-size fit): } T_c(L)=T_c + a L^{-1/\\nu}+b L^{-\\omega-1/\\nu} + \\ldots",
    "formula_name": "Finite-Size Scaling Phase Transition Detector via Binder Cumulant Crossing and Susceptibility Peak Scaling"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "U_L = 1 - \\frac{\\langle M^4 \\rangle_L}{3 \\langle M^2 \\rangle_L^2}",
    "formula_name": "Binder Cumulant for Phase Transition Detection"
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
      "qwen/qwen3.7-flash": "\\chi(t)=frac{\\partial\\langlem\\rangle}{\\partialt}=frac{1}{k_bt^2}(\\langlee^2\\rangle-\\langlee\\rangle^2)",
      "openai/gpt-5-mini": "\\text{binder\\cumulant:}u_l=1-frac{\\langlem^4\\rangle_l}{3\\langlem^2\\rangle_l^2}\\\\\\text{finite-sizescalingof}u_l:\\quadu_l(t)=\\tilde{u}(tl^{1/\\nu})\\\\\\text{susceptibility:}\\chi_l=l^d(\\langlem^2\\rangle_l-\\langle|m|\\rangle_l^2)\\\\\\text{scalingofsusceptibilitypeak:}\\chi_l^{\\max}\\proptol^{\\gamma/\\nu}\\\\\\text{pseudocriticalshift:}t_c(l)=t_c(l)-t_c(\\infty)\\siml^{-1/\\nu}\\\\\\text{combinedestimatorfor}t_c:\\quadt_c=\\lim_{l\\to\\infty}t^*(l)\\quadt^*(l)\\text{fromcrossing}u_{l_1}(t)=u_{l_2}(t)\\\\\\text{errorestimate(finite-sizefit):}t_c(l)=t_c+al^{-1/\\nu}+bl^{-\\omega-1/\\nu}+\\ldots",
      "deepseek/deepseek-r1-0528": "u_l=1-frac{\\langlem^4\\rangle_l}{3\\langlem^2\\rangle_l^2}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\chi$",
        "$\\langle\\cdot\\rangle$",
        "$e$",
        "$k_b$",
        "$t$"
      ],
      "openai/gpt-5-mini": [
        "\\chi_l",
        "\\nu\\gamma\\beta\\omega",
        "d",
        "l",
        "m",
        "n",
        "t",
        "t_c",
        "u_l"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\langle\\cdot\\rangle_l",
        "l",
        "m"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1093/acprof:oso/9780198526420.001.0001",
        "authors",
        "doi",
        "https://global.oup.com/academic/product/statistical-mechanics-9780198526420",
        "jamesp.sethna",
        "statisticalmechanics:entropyorderparametersandcomplexity",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-94-009-1929-2_2",
        "10.1007/bf01316705",
        "10.1017/cbo9780511622682",
        "10.1093/acprof:oso/9780198516459.001.0001",
        "10.1142/1098"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/978-3-030-10758-1",
        "10.1007/bf01293604",
        "authors",
        "doi",
        "finitesizescalinganalysisofisingmodelblockdistributionfunctions",
        "https://doi.org/10.1007/978-3-030-10758-1",
        "https://doi.org/10.1007/bf01293604",
        "k.binder",
        "k.binderd.w.heermann",
        "montecarlosimulationinstatisticalphysics",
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
      "qwen/qwen3.7-flash": "Max susceptibility identified at $T \\approx 2.27 \\pm 0.01$.",
      "openai/gpt-5-mini": "Extrapolated T_c within 0.001–0.01 of true value depending on data quality; fitted \\gamma/\\nu consistent within 5–10% if corrections small; declared detection of continuous transition.",
      "deepseek/deepseek-r1-0528": "Crossing at T≈2.27 with U≈0.61 for Ising universality"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


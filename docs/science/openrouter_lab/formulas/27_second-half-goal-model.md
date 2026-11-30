# 27 — Second-Half Goal Model

- Family: `MATH_CALCULATION`
- Category: Primo tempo, secondo tempo e timing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
$G_{\mathrm{2H}} \sim \mathrm{Poisson}(\lambda_{\mathrm{2H}}), \quad \lambda_{\mathrm{2H}} = (1-\rho)\lambda_{\mathrm{FT}} + \Delta_{\mathrm{state}}$
$$

## Derivation

Starting from the full-time decomposition:\n$$\lambda_{\mathrm{FT}} = \lambda_{\mathrm{HT}} + \lambda_{\mathrm{2H}}$$\nUnder homogeneity, $\lambda_{\mathrm{2H}} = (1-\rho)\lambda_{\mathrm{FT}}$. However, empirical evidence shows second-half intensity is modulated by game state, substitutions, and fatigue. Introduce a state-dependent correction:\n$$\Delta_{\mathrm{state}} = \theta_{\mathrm{trail}} \cdot \mathbb{I}(\Delta_{\mathrm{score}} < 0) + \theta_{\mathrm{lead}} \cdot \mathbb{I}(\Delta_{\mathrm{score}} > 0)$$\nwhere $\Delta_{\mathrm{score}}$ is the first-half goal differential. The total second-half intensity becomes:\n$$\lambda_{\mathrm{2H}} = (1-\rho)\lambda_{\mathrm{FT}} + \Delta_{\mathrm{state}}$$\nThis preserves the Poisson thinning property while allowing conditional intensity modulation consistent with observed tactical responses.

## Variables

```json
[
  {
    "name": "G_2H",
    "meaning": "Goals scored in the second half",
    "unit": "dimensionless count"
  },
  {
    "name": "\\lambda_2H",
    "meaning": "Expected goals in the second half",
    "unit": "goals per match"
  },
  {
    "name": "\\Delta_state",
    "meaning": "Game-state intensity adjustment",
    "unit": "goals per match"
  },
  {
    "name": "\\theta_trail, \\theta_lead",
    "meaning": "State-sensitivity coefficients",
    "unit": "dimensionless multipliers"
  }
]
```

## Theoretical algorithm

- 1. Compute baseline \lambda_2H = (1-\rho)\lambda_FT.
- 2. Observe first-half scoreline to determine \Delta_score.
- 3. Apply state modifiers: \Delta_state = \theta_{trail}\cdot\mathbb{I}_{trail} + \theta_{lead}\cdot\mathbb{I}_{lead}.
- 4. Calculate adjusted intensity \lambda*_2H = \lambda_2H + \Delta_state.
- 5. Evaluate Poisson PMF or simulate draws conditional on elapsed time.

## Numeric examples

```json
[
  {
    "setup": "\\lambda_FT=2.0, \\rho=0.45, team trailing by 1 goal",
    "steps": "\\lambda_2H = 0.55 \\times 2.0 = 1.10. Apply \\theta_trail=0.25 \\Rightarrow \\lambda*_2H = 1.35. P(G_2H=0) = e^{-1.35} \\approx 0.259.",
    "expected": "P(G_2H=0) \\approx 0.259, mean shifted upward by 0.25"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "The value of winning and losing in association football", "authors": "Pollard, R.", "year": 2002, "doi": "10.1080/0264", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


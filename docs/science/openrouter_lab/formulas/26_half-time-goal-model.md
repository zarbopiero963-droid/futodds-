# 26 — Half-Time Goal Model

- Family: `MATH_CALCULATION`
- Category: Primo tempo, secondo tempo e timing
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
$G_{\mathrm{HT}} \sim \mathrm{Poisson}(\lambda_{\mathrm{HT}}), \quad \lambda_{\mathrm{HT}} = \rho \cdot \lambda_{\mathrm{FT}}$
$$

## Derivation

Begin with a homogeneous Poisson process for match events over 90 minutes:\n$$G_{\mathrm{FT}} \sim \mathrm{Poisson}(\lambda_{\mathrm{FT}})$$\nDecompose the match timeline into two equal intervals $[0,45]$ and $[45,90]$. Under stationarity, the expected number of goals in the first half scales linearly with duration:\n$$\lambda_{\mathrm{HT}} = \int_{0}^{45} \lambda(t) \, dt = \rho \cdot \lambda_{\mathrm{FT}}$$\nwhere $\rho = 45/90 = 0.5$ under pure homogeneity. Empirical calibration introduces a temporal decay factor reflecting higher early-match intensity:\n$$\rho \in [0.42, 0.48]$$\nThe marginal distribution follows directly from the thinning property of Poisson processes: splitting a Poisson process at a fixed time yields independent Poisson counts proportional to interval lengths.

## Variables

```json
[
  {
    "name": "G_HT",
    "meaning": "Number of goals scored in the first half",
    "unit": "dimensionless count"
  },
  {
    "name": "\\lambda_HT",
    "meaning": "Expected goals in the first half",
    "unit": "goals per match"
  },
  {
    "name": "\\lambda_FT",
    "meaning": "Expected goals over full 90 minutes",
    "unit": "goals per match"
  },
  {
    "name": "\\rho",
    "meaning": "Temporal allocation proportion for first half",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Estimate \lambda_FT using a log-linear GLM or hierarchical Bayesian model on historical full-time data.
- 2. Apply empirical temporal proportion \rho calibrated to league-specific first-half scoring distributions.
- 3. Compute \lambda_HT = \rho \cdot \lambda_FT.
- 4. Evaluate the Poisson probability mass function: P(G_HT = k) = e^{-\lambda_HT} \lambda_HT^k / k! for k \in \mathbb{N}_0.

## Numeric examples

```json
[
  {
    "setup": "Match with \\lambda_FT = 2.40, \\rho = 0.45",
    "steps": "\\lambda_HT = 0.45 \\times 2.40 = 1.08. Compute P(G_HT=1) = e^{-1.08} \\times 1.08^1 / 1! \\approx 0.358.",
    "expected": "P(G_HT=1) \\approx 0.358, P(G_HT=0) \\approx 0.339"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A two-parameter version of the Geometric distribution", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664769722137", "doi": "10.1080/02664769722137", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football matches using random-effect Poisson regressions", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11009-008-9108-5", "doi": "10.1007/s11009-008-9108-5", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


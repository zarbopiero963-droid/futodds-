# 17 — Home Advantage Model

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\gamma = \log\left(\frac{\bar{g}_{\text{home}}}{\bar{g}_{\text{away}}}\right) \quad \text{or in GLM:} \quad \log(\lambda_{H}^{(i)}) = \mu + \alpha_{\text{attack}}^{(i)} + \beta_{\text{defence}}^{(j)} + \gamma
$$

## Derivation

1. Empirical studies consistently show home teams score approximately 30% more goals than away teams under identical conditions.\n2. Model this as an additive shift in log-space: $\log(\lambda_H) = \eta + \gamma$, where $\gamma > 0$.\n3. Derive $\gamma$ from observed marginal means: $\bar{g}_{\text{home}} = \frac{1}{N}\sum G_{H,m}$, $\bar{g}_{\text{away}} = \frac{1}{N}\sum G_{A,m}$.\n4. Under Poisson assumptions, $\gamma = \log(E[G_H]/E[G_A])$.\n5. In hierarchical settings, $\gamma$ is treated as a random effect with prior $\gamma \sim \mathcal{N}(\mu_\gamma, \sigma_\gamma^2)$ to allow competition-specific variation.

## Variables

```json
[
  {
    "name": "\\gamma",
    "meaning": "Home advantage coefficient (log-scale)",
    "unit": "dimensionless"
  },
  {
    "name": "\\bar{g}_home",
    "meaning": "Average goals scored by home teams",
    "unit": "goals/match"
  },
  {
    "name": "\\bar{g}_away",
    "meaning": "Average goals scored by away teams",
    "unit": "goals/match"
  },
  {
    "name": "\\mu_\\gamma",
    "role": "Prior mean for HA",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Partition historical matches into home/away outcome sets.
- 2. Compute marginal mean goals for home and away sides.
- 3. Calculate raw $\hat{\gamma} = \log(\bar{g}_{\text{home}} / \bar{g}_{\text{away}})$.
- 4. Apply shrinkage toward domain prior if sample size is limited.
- 5. Validate via residual analysis: check if $\hat{\gamma}$ removes systematic home/away bias in Poisson deviance residuals.
- 6. Fix $\hat{\gamma}$ as input to joint distribution models.

## Numeric examples

```json
[
  {
    "setup": "League averages: Home teams score 1.52 goals/match, Away teams 1.08 goals/match.",
    "steps": "\\hat{\\gamma} = \\log(1.52 / 1.08) = \\log(1.407) \\approx 0.341. Shrinkage toward prior 0.30 yields \\tilde{\\gamma} \\approx 0.32.",
    "expected": "Home Advantage Coefficient \\gamma \\approx 0.32 (log-multiplier) \\Rightarrow exp(0.32) \\approx 1.38x home boost"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The home advantage in sport competitions: Its psychophysiological and psychological bases", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461390701223086", "doi": "10.1080/17461390701223086", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical models for the analysis of association football", "doi": "", "status": "pending_verification"}
- {"title": "Lee, C.J.", "doi": "", "status": "pending_verification"}
- {"title": "10.18637/jss.v070.i01", "doi": "10.18637/jss.v070.i01", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


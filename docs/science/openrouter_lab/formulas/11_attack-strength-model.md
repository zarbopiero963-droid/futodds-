# 11 — Attack Strength Model

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\lambda_{i,j}^{\text{goals}} = \exp\left(\mu + \alpha_i + \delta_j + \gamma \cdot \mathbb{I}(i=\text{home})\right)
$$

## Derivation

Starting from the assumption that goal occurrences in association football approximate a homogeneous Poisson process over the 90-minute window, the probability of team $i$ scoring $k$ goals against team $j$ is $P(K_{i,j}=k) = \frac{\lambda_{i,j}^k e^{-\lambda_{i,j}}}{k!}$. The log-likelihood for $N$ observed matches is $\ell(\theta) = \sum_{m=1}^N \left[ k_m \log \lambda_{i_m,j_m} - \lambda_{i_m,j_m} - \log(k_m!) \right]$. Substituting the log-linear link yields $\ell(\theta) = \sum_{m=1}^N \left[ k_m (\mu + \alpha_{i_m} + \delta_{j_m} + \gamma \cdot h_m) - \exp(\mu + \alpha_{i_m} + \delta_{j_m} + \gamma \cdot h_m) \right] + C$. Taking partial derivatives with respect to $\alpha_i$ and setting to zero gives the score equations: $\sum_{m: i_m=i} k_m = \sum_{m: i_m=i} \exp(\mu + \alpha_i + \delta_{j_m} + \gamma h_m)$. Identifiability requires constraints $\sum_i \alpha_i = 0$ and $\sum_j \delta_j = 0$, typically enforced via Lagrange multipliers or reference-level coding. The solution maximizes the penalized likelihood, isolating $\alpha_i$ as the multiplicative offensive scaling factor relative to the league baseline.

## Variables

```json
[
  {
    "name": "\\lambda_{i,j}",
    "meaning": "Expected goals scored by team i against team j",
    "unit": "goals/match"
  },
  {
    "name": "\\mu",
    "meaning": "Overall league mean log-intensity",
    "unit": "dimensionless (log scale)"
  },
  {
    "name": "\\alpha_i",
    "meaning": "Intrinsic attack strength parameter for team i",
    "unit": "dimensionless (log scale)"
  },
  {
    "name": "\\delta_j",
    "meaning": "Intrinsic defence strength parameter for team j",
    "unit": "dimensionless (log scale)"
  },
  {
    "name": "\\gamma",
    "meaning": "Home advantage coefficient",
    "unit": "dimensionless (log scale)"
  },
  {
    "name": "h_m",
    "meaning": "Home indicator variable (1 if i is home, 0 otherwise)",
    "unit": "binary"
  }
]
```

## Theoretical algorithm

- 1. Compile historical match dataset: teams, venues, final scores, and temporal ordering.
- 2. Construct design matrix X mapping each match to intercept, attack indicators, defence indicators, and home indicator.
- 3. Initialize parameters $\theta^{(0)} = [\mu^{(0)}, \alpha^{(0)}, \delta^{(0)}, \gamma^{(0)}]$ using method-of-moments or uniform priors.
- 4. Define penalized log-likelihood $\tilde{\ell}(\theta) = \ell(\theta) - \frac{\lambda_{ridge}}{2} \|\theta\|^2$.
- 5. Apply Newton-Raphson or Fisher Scoring iteration: $\theta^{(t+1)} = \theta^{(t)} - H^{-1}(\theta^{(t)}) \nabla \tilde{\ell}(\theta^{(t)})$ until $\|\theta^{(t+1)} - \theta^{(t)}\| < \epsilon$.
- 6. Enforce identifiability constraints via projection onto null space of constraint matrix.
- 7. Extract converged $\hat{\alpha}_i$ as the calibrated attack strength metric.

## Numeric examples

```json
[
  {
    "setup": "League average goals/match = 1.30. Team A plays 20 matches, scores 30 goals. League total goals = 520 across 400 matches.",
    "steps": "Baseline rate $\\mu = \\ln(1.30) \\approx 0.262$. Observed rate for A: $30/20 = 1.50$. Solve $\\ln(1.50) = \\mu + \\alpha_A \\Rightarrow \\alpha_A = \\ln(1.50) - 0.262 = 0.405 - 0.262 = 0.143$. Exponentiate: $\\exp(0.143) \\approx 1.154$.",
    "expected": "Attack strength multiplier $\\approx 1.15$, indicating 15% above-league-average offensive potency."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football scores and in-play markets", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9884.t01-1-00069", "doi": "10.1111/1467-9884.t01-1-00069", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Analysis of sports data by using bivariate Poisson models", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9884.00358", "doi": "10.1111/1467-9884.00358", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 35 — Goal Timing Model (Non-Homogeneous Poisson Process)

- Family: `MATH_CALCULATION`
- Category: Primo tempo, secondo tempo e timing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\lambda(t) = \exp\left( \alpha_0 + \sum_{k=1}^{K} \beta_k X_k(t) \right)
$$

## Derivation

The occurrence of goals in football is modeled as a point process. Under the assumption that goal events are independent and occur at a time-varying rate, we employ a Non-Homogeneous Poisson Process (NHPP). The intensity function $\lambda(t)$ represents the instantaneous probability density of a goal occurring at time $t$, conditional on no goal having occurred prior to $t$. To ensure positivity of the rate, we model the log-intensity as a linear combination of covariates: $\log(\lambda(t)) = \eta(t)$. Thus, $\lambda(t) = e^{\eta(t)}$. The cumulative hazard function is $H(T) = \int_0^T \lambda(u) du$. The survival function (probability of no goal by time $T$) is $S(T) = \exp(-H(T))$. The probability density function for the first goal occurring exactly at time $t$ is $f(t) = \lambda(t) \exp\left(-\int_0^t \lambda(u) du\right)$. This formulation allows $\lambda(t)$ to vary based on match state variables $X_k(t)$ such as current score difference, possession momentum, or fatigue indices.

## Variables

```json
[
  {
    "name": "$\\lambda(t)$",
    "meaning": "Instantaneous goal scoring intensity (rate per minute)",
    "unit": "min$^{-1}$"
  },
  {
    "name": "$t$",
    "meaning": "Elapsed match time",
    "unit": "min"
  },
  {
    "name": "$X_k(t)$",
    "meaning": "Time-dependent covariate vector (e.g., score differential, xG accumulation rate)",
    "unit": "dimensionless or derived units"
  },
  {
    "name": "$\\alpha_0$",
    "meaning": "Baseline intercept (log-rate at $t=0$ with neutral covariates)",
    "unit": "dimensionless"
  },
  {
    "name": "$\\beta_k$",
    "meaning": "Regression coefficients for covariates",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define the time horizon $T \in [0, 90]$ (or 105 for extra time).
- 2. Specify the covariate vector $X(t)$ relevant to the match context (e.g., $X_1 = \text{score\_diff}$, $X_2 = \text{possession\_share}$).
- 3. Estimate parameters $\theta = \{\alpha_0, \beta_1, ..., \beta_K\}$ using Maximum Likelihood Estimation (MLE) on historical match data. The likelihood function for a single match with goals at times $t_1, ..., t_n$ is $L(\theta) = \prod_{i=1}^n \lambda(t_i; \theta) \exp\left(-\int_0^{90} \lambda(u; \theta) du\right)$.
- 4. For PRE-MATCH: Set $X(t)$ to expected values derived from team strength metrics (e.g., Poisson means $\mu_A, \mu_B$).
- 5. For LIVE: Update $X(t)$ with real-time statistics (current score, shots on target, etc.).
- 6. Compute the cumulative hazard $H(T) = \int_0^T \lambda(u) du$ numerically (e.g., using Simpson's rule or Riemann sums with small $\Delta t$).
- 7. Calculate the Probability Density Function (PDF) for the next goal time: $f(t) = \lambda(t) e^{-H(t)}$.
- 8. Integrate $f(t)$ over desired intervals (e.g., 0-45 min, 45-90 min) to obtain segment probabilities.

## Numeric examples

```json
[
  {
    "setup": "Simple homogeneous case: Two teams with equal strength. Baseline rate $\\lambda = 0.03$ goals/min (approx 2.7 goals/game total). Calculate prob of at least one goal in first 45 mins.",
    "steps": "1. $\\lambda(t) = 0.03$. 2. Cumulative Hazard $H(45) = \\int_0^{45} 0.03 dt = 0.03 \\times 45 = 1.35$. 3. Prob(no goal) $S(45) = e^{-1.35} \\approx 0.259$. 4. Prob(at least one goal) $= 1 - 0.259 = 0.741$.",
    "expected": "Probability of at least one goal in first half is ~74.1%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Football Goals Using Time-to-Event Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17408700701856683", "doi": "10.1080/17408700701856683", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Bayesian Approach to Modelling Goal Scoring in Soccer", "doi": "", "status": "pending_verification"}
- {"title": "Carlin, D.B., and Louli, A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11749-018-0605-8", "doi": "10.1007/s11749-018-0605-8", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


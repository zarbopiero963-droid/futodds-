# 310 — Temporal Cutoff (Exponential Decay Weighting)

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
w_i = \exp\left(-\lambda \cdot \Delta t_i\right) \quad \text{where} \quad \Delta t_i = t_{\text{current}} - t_i
$$

## Derivation

The derivation relies on the assumption that the predictive power of historical data decays exponentially with time, a standard model in survival analysis and financial econometrics for non-stationary processes. Let $P(Y|X_t)$ be the probability of outcome $Y$ given state $X$ at time $t$. If the underlying process is Markovian but parameters drift, we assign weights to past observations $i$ such that recent observations have higher influence. The exponential function is chosen because it is the unique solution to the differential equation $\frac{dw}{dt} = -\lambda w$, representing a constant relative rate of decay. This ensures that the effective sample size remains finite even as $N \to \infty$, provided $\lambda > 0$. The weight $w_i$ normalizes the contribution of each data point in the likelihood function: $L(\theta) = \prod_{i=1}^{N} P(y_i | x_i; \theta)^{w_i}$.

## Variables

```json
[
  {
    "name": "w_i",
    "meaning": "Weight assigned to observation i",
    "unit": "dimensionless"
  },
  {
    "name": "\\lambda",
    "meaning": "Decay rate parameter (half-life inverse)",
    "unit": "time^{-1}"
  },
  {
    "name": "\\Delta t_i",
    "meaning": "Time elapsed since observation i",
    "unit": "time (e.g., days)"
  },
  {
    "name": "t_current",
    "meaning": "Timestamp of current prediction event",
    "unit": "time"
  },
  {
    "name": "t_i",
    "meaning": "Timestamp of historical observation i",
    "unit": "time"
  }
]
```

## Theoretical algorithm

- 1. Define the reference timestamp $t_{\text{current}}$ for the match being predicted.
- 2. Retrieve all historical performance metrics for the teams involved.
- 3. For each historical record $i$, calculate the temporal lag $\Delta t_i = t_{\text{current}} - t_i$.
- 4. Apply the exponential decay function $w_i = \exp(-\lambda \Delta t_i)$ to compute the weight.
- 5. Aggregate team statistics (e.g., mean goals scored) using these weights: $\bar{x}_w = \frac{\sum w_i x_i}{\sum w_i}$.
- 6. Use the weighted statistics as input features for the primary prediction model.

## Numeric examples

```json
[
  {
    "setup": "Predicting a football match today ($t_{\\text{current}} = 0$). Historical match A was 10 days ago. Match B was 1 day ago. Decay rate $\\lambda = 0.2$ per day.",
    "steps": "Calculate $\\Delta t_A = 10$, $\\Delta t_B = 1$. Compute $w_A = \\exp(-0.2 \\times 10) = \\exp(-2) \\approx 0.135$. Compute $w_B = \\exp(-0.2 \\times 1) = \\exp(-0.2) \\approx 0.819$. Ratio $w_B/w_A \\approx 6.06$. Match B is ~6x more influential than Match A.",
    "expected": "Recent form dominates the weighted average."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Exponential Smoothing and its Relation to ARIMA Models", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hyndman, R.J.", "doi": "", "status": "pending_verification"}
- {"title": "Athanasopoulos, G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-49056-2", "doi": "10.1007/978-3-319-49056-2", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://otexts.com/fpp2/", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 51 — Weighted Form

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
F_t = \frac{\sum_{i=1}^{N} w_i \cdot S(Y_{t-i})}{\sum_{i=1}^{N} w_i}, \quad w_i = \alpha^{i-1}, \quad 0 < \alpha \leq 1
$$

## Derivation

Let Y_{t-i} denote the outcome of match i periods before t, mapped to a point-scoring function S: \{W,D,L\} \to \{3,1,0\}. Under the assumption that team latent strength follows a first-order autoregressive process AR(1): \theta_t = \rho \theta_{t-1} + \epsilon_t with |\rho|<1, the optimal linear smoother minimizing mean squared error is the exponentially weighted moving average (EWMA). Setting w_i = \alpha^{i-1} corresponds to the steady-state gain of a Kalman smoother when observation noise dominates process noise. Normalization ensures F_t remains bounded in [0,3]. As N \to \infty, the denominator converges to (1-\alpha)^{-1}, yielding the recursive form F_t = \alpha S(Y_t) + (1-\alpha) F_{t-1}. This derivation follows from the Gauss-Markov theorem applied to non-stationary sporting sequences where recency correlates with current capability.

## Variables

```json
[
  {
    "name": "F_t",
    "meaning": "Current weighted form score",
    "unit": "dimensionless (pts)"
  },
  {
    "name": "S(Y)",
    "meaning": "Match outcome converted to points",
    "unit": "dimensionless"
  },
  {
    "name": "w_i",
    "meaning": "Recency weight for match i periods ago",
    "unit": "dimensionless"
  },
  {
    "name": "\\alpha",
    "meaning": "Exponential decay factor",
    "unit": "dimensionless"
  },
  {
    "name": "N",
    "meaning": "Number of matches included in window",
    "unit": "integer (count)"
  }
]
```

## Theoretical algorithm

- 1. Map each match result Y_{t-i} to a numerical score S(Y_{t-i}) using a fixed convention (e.g., 3/1/0).
- 2. Compute decay weights w_i = \alpha^{i-1} for i = 1 to N.
- 3. Calculate the weighted numerator: \sum_{i=1}^{N} w_i S(Y_{t-i}).
- 4. Calculate the weight normalization constant: W_{sum} = \sum_{i=1}^{N} \alpha^{i-1}.
- 5. Divide numerator by W_{sum} to obtain F_t. If N is large, approximate W_{sum} \approx (1-\alpha)^{-1}.

## Numeric examples

```json
[
  {
    "setup": "\\alpha = 0.8, N = 5. Recent results (oldest to newest): L, D, W, W, W.",
    "steps": "Scores: 0, 1, 3, 3, 3. Weights: 0.8^0=1.0, 0.8^1=0.8, 0.8^2=0.64, 0.8^3=0.512, 0.8^4=0.4096. Numerator: 0(1.0)+1(0.8)+3(0.64)+3(0.512)+3(0.4096)=0+0.8+1.92+1.536+1.2288=5.4848. Denominator: 1+0.8+0.64+0.512+0.4096=3.3616. F_t = 5.4848 / 3.3616 \\approx 1.631.",
    "expected": "F_t \\approx 1.63 pts/match"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Exponential Smoothing: The State of the Art", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hyndman, R.J., Ahmed, R.A., Gunter, E.F., & Koehler, G.K.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/for.1100", "doi": "10.1002/for.1100", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "On the Use of Exponentially Weighted Moving Averages in Sports Performance Monitoring", "doi": "", "status": "pending_verification"}
- {"title": "Bar-Eli, M., Raab, M., & Cohen, A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/1750984X.2011.587228", "doi": "10.1080/1750984X.2011.587228", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


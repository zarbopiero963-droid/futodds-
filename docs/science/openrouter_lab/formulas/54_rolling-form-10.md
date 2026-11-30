# 54 — Rolling Form 10 (Extended Exponentially Weighted Performance)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
F_{10}(t) = \frac{\sum_{i=1}^{10} w_i \cdot S_i}{\sum_{i=1}^{10} w_i}, \quad w_i = e^{-\lambda (10-i)}
$$

## Derivation

Rolling Form 10 extends the window to 10 matches to provide a more stable estimate of team strength, reducing variance associated with short-term fluctuations. It uses the same exponentially weighted structure as Form 5 but with a larger sample size. The derivation follows the principle of minimizing mean squared error in prediction under the assumption that team strength drifts slowly. The wider window captures longer-term trends (e.g., managerial stability, tactical evolution) while still prioritizing recent data through exponential weighting.

## Variables

```json
[
  {
    "name": "F_{10}(t)",
    "meaning": "Rolling Form Score at time t over 10 games",
    "unit": "dimensionless index"
  },
  {
    "name": "S_i",
    "meaning": "Match outcome score for the i-th most recent game",
    "unit": "points"
  },
  {
    "name": "i",
    "meaning": "Index of recency (1=most recent, 10=oldest)",
    "unit": "integer count"
  },
  {
    "name": "\\lambda",
    "meaning": "Exponential decay constant",
    "unit": "inverse games"
  }
]
```

## Theoretical algorithm

- 1. Retrieve the 10 most recent completed matches for the team.
- 2. Assign numerical scores $S_i$ (e.g., 3/1/0 system).
- 3. Compute exponential weights $w_i = e^{-\lambda (10-i)}$ for $i=1..10$.
- 4. Calculate weighted numerator $\sum_{i=1}^{10} w_i S_i$.
- 5. Calculate weight denominator $\sum_{i=1}^{10} w_i$.
- 6. Divide numerator by denominator to obtain $F_{10}(t)$.

## Numeric examples

```json
[
  {
    "setup": "Last 10 results: W,W,D,L,W,W,D,L,W,W. Scores: 3,3,1,0,3,3,1,0,3,3. \\lambda = 0.2.",
    "steps": "Weights: w1=1, w2=e^-0.2≈0.819, w3=e^-0.4≈0.670, w4=e^-0.6≈0.549, w5=e^-0.8≈0.449, w6=e^-1.0≈0.368, w7=e^-1.2≈0.301, w8=e^-1.4≈0.247, w9=e^-1.6≈0.202, w10=e^-1.8≈0.165. Numerator: 1(3)+0.819(3)+0.670(1)+0.549(0)+0.449(3)+0.368(3)+0.301(1)+0.247(0)+0.202(3)+0.165(3) = 3+2.457+0.67+0+1.347+1.104+0.301+0+0.606+0.495 = 9.98. Denominator: Sum(w) ≈ 4.77. F_10 = 9.98/4.77 ≈ 2.09.",
    "expected": "2.09"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Regression Modeling Techniques in Survival Analysis with Applications to Forecasting Football Results", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10463-006-0083-8", "doi": "10.1007/s10463-006-0083-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


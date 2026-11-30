# 267 — Reliability Calibration (Isotonic Regression / Platt Scaling)

- Family: `MATH_CALCULATION`
- Category: Calibrazione delle probabilità
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\hat{p}_i = \arg\min_{q_1, \dots, q_n} \sum_{j=1}^n \ell(y_j, q(x_j)) \quad \text{s.t. } q(x_1) \leq q(x_2) \leq \dots \leq q(x_n)
$$

## Derivation

Reliability calibration aims to map raw model scores $s_i$ to calibrated probabilities $\hat{p}_i$ such that the expected value of the true label given the predicted probability equals the prediction itself: $E[Y | \hat{P}=p] = p$. This is formalized as minimizing the Expected Calibration Error (ECE) or Brier Score subject to monotonicity constraints. For isotonic regression, we solve a convex optimization problem. Let $y_i \in \{0,1\}$ be the ground truth and $s_i$ be the uncalibrated score. We seek weights $w_i$ such that $\hat{p}_i = \sum w_j y_j$ where $w$ forms an isotonic sequence relative to sorted $s_i$. The Pool Adjacent Violators Algorithm (PAVA) solves this by merging adjacent violators of the monotonic constraint until the order is preserved, minimizing the squared error loss $\sum (y_i - \hat{p}_i)^2$. Alternatively, Platt scaling assumes a logistic function $\hat{p} = \frac{1}{1 + e^{A s + B}}$, derived by maximizing the conditional likelihood $L(A,B) = \prod_{i=1}^n P(y_i|s_i; A,B)$ using Newton-Raphson iteration.

## Variables

```json
[
  {
    "name": "s_i",
    "meaning": "Raw model output score (logit or probability)",
    "unit": "dimensionless"
  },
  {
    "name": "y_i",
    "meaning": "Binary outcome indicator (1 for event, 0 otherwise)",
    "unit": "dimensionless"
  },
  {
    "name": "\\hat{p}_i",
    "meaning": "Calibrated probability estimate",
    "unit": "dimensionless"
  },
  {
    "name": "A, B",
    "meaning": "Platt scaling parameters (slope and intercept)",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Collect a held-out validation dataset $D_{val} = \{(s_i, y_i)\}_{i=1}^N$ not used during model training.
- 2. Sort the validation samples by their raw scores $s_i$ in ascending order.
- 3. Apply Pool Adjacent Violators Algorithm (PAVA): Initialize $\hat{p}_i = y_i$. Iterate through sorted pairs; if $\hat{p}_i > \hat{p}_{i+1}$, replace both with their weighted average $\frac{y_i + y_{i+1}}{2}$ and merge indices. Repeat until monotonicity holds.
- 4. Output the piecewise constant function mapping $s_i \to \hat{p}_i$.
- 5. For inference on new data, interpolate or use nearest-neighbor mapping from the sorted calibration set.

## Numeric examples

```json
[
  {
    "setup": "Validation set of 4 samples: Scores $S=[0.1, 0.4, 0.7, 0.9]$, Labels $Y=[0, 1, 1, 0]$.",
    "steps": "Sort by S (already sorted). Initial predictions $\\hat{P}=[0, 1, 1, 0]$. Check monotonicity: $1 > 0$ at index 3-4 violates constraint. Merge indices 3 and 4: New value $(1+0)/2 = 0.5$. Sequence becomes $[0, 1, 0.5, 0.5]$. Check again: $1 > 0.5$ at index 2-3 violates. Merge indices 2,3,4: Average of $Y[2..4]$ is $(1+1+0)/3 = 0.66$. Sequence $[0, 0.66, 0.66, 0.66]$. Check: $0 < 0.66$ OK. Final mapping: $s<0.4 \\to 0$, $s \\ge 0.4 \\to 0.66$.",
    "expected": "Calibrated probabilities: $[0.0, 0.66, 0.66, 0.66]$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Probabilistic Outputs for Classifier Trees", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "John Platt", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/3091568.3091637", "doi": "10.5555/3091568.3091637", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.csie.ntu.edu.tw/~b91021/papers/platt1999.pdf", "doi": "", "status": "pending_verification"}
- {"title": "Fitting Conditional Probability Distributions Using Decision Trees", "doi": "", "status": "pending_verification"}
- {"title": "Peter Zadrozny and Charles Elkan", "doi": "", "status": "pending_verification"}
- {"title": "10.1145/502547.502566", "doi": "10.1145/502547.502566", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


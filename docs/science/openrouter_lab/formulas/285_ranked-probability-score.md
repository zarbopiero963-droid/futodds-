# 285 — Ranked Probability Score (RPS)

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\text{RPS} = \frac{1}{N} \sum_{i=1}^{N} \sum_{k=1}^{K} \left( F_{i,k} - O_{i,k} \right)^2
$$

## Derivation

RPS is a proper scoring rule designed for ordinal outcomes. It measures the Euclidean distance between the cumulative distribution functions (CDFs) of the forecast and the observation. Let $F_{i,k} = \sum_{j=1}^{k} \hat{y}_{i,j}$ be the cumulative predicted probability up to category $k$, and $O_{i,k}$ be the cumulative observed frequency (0 or 1) up to category $k$. The score sums the squared differences across all cut-points $k=1 \dots K-1$. Minimizing RPS encourages forecasts that are close to the true outcome in terms of rank order, unlike Log Loss which treats all misclassifications equally regardless of distance.

## Variables

```json
[
  {
    "name": "N",
    "meaning": "Number of independent events/samples",
    "unit": "count"
  },
  {
    "name": "K",
    "meaning": "Total number of ordered categories (e.g., Goal Difference bins)",
    "unit": "count"
  },
  {
    "name": "\\hat{y}_{i,j}",
    "meaning": "Predicted probability for sample i falling into category j",
    "unit": "probability [0,1]"
  },
  {
    "name": "y_{i,j}",
    "meaning": "Indicator variable: 1 if sample i falls in category j, 0 otherwise",
    "unit": "dimensionless"
  },
  {
    "name": "F_{i,k}",
    "meaning": "Cumulative predicted probability: $\\sum_{j=1}^{k} \\hat{y}_{i,j}$",
    "unit": "probability [0,1]"
  },
  {
    "name": "O_{i,k}",
    "meaning": "Cumulative observed indicator: $\\sum_{j=1}^{k} y_{i,j}$",
    "unit": "dimensionless [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Define $K$ ordered categories (e.g., Home Win by >2, Home Win by 1, Draw, Away Win by 1, Away Win by >2).
- 2. For each sample $i$, construct the cumulative forecast vector $F_i$ of length $K-1$ (or $K$ depending on convention).
- 3. Construct the cumulative observation vector $O_i$ based on the actual result.
- 4. Compute the squared Euclidean distance between $F_i$ and $O_i$.
- 5. Average these distances over all $N$ samples.

## Numeric examples

```json
[
  {
    "setup": "3 Ordered Categories: Low (L), Medium (M), High (H). True: M. Pred: P(L)=0.2, P(M)=0.5, P(H)=0.3.",
    "steps": "Cumulatives: $F = [0.2, 0.7]$. Observed True=M implies $O_L=0, O_M=1$. So $O = [0, 1]$. Squared diffs: $(0.2-0)^2 + (0.7-1)^2 = 0.04 + 0.09 = 0.13$. RPS = 0.13.",
    "expected": "0.13"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Probability Scores for Multicategory Forecasting", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Gneiting, T.", "doi": "", "status": "pending_verification"}
- {"title": "Raftery, A.E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/016214506000001437", "doi": "10.1198/016214506000001437", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


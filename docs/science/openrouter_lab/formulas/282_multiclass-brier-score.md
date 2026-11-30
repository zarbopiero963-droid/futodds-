# 282 — Multiclass Brier Score

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
MBS = \frac{1}{N} \sum_{i=1}^{N} \sum_{k=1}^{K} (f_{ik} - o_{ik})^2
$$

## Derivation

The Multiclass Brier Score extends the quadratic scoring rule to a K-dimensional probability simplex. For mutually exclusive outcomes, define the one-hot encoded observation vector $\mathbf{o}_i \in \{0,1\}^K$ and predicted probability vector $\mathbf{f}_i \in \Delta^{K-1}$. The score is the squared Euclidean distance $\|\mathbf{f}_i - \mathbf{o}_i\|^2$ averaged over trials. It is strictly proper because the expected loss $\mathbb{E}[\|\mathbf{f} - \mathbf{O}\|^2] = \sum_k (f_k - p_k)^2 + \sum_k p_k(1-p_k)$ is minimized uniquely at $\mathbf{f} = \mathbf{p}$. Unlike the Brier score, MBS treats all misclassifications equally regardless of semantic distance between classes, making it suitable for nominal categorization but suboptimal for ordinal structures.

## Variables

```json
[
  {
    "name": "f_{ik}",
    "meaning": "Predicted probability for class k in trial i",
    "unit": "dimensionless [0,1]"
  },
  {
    "name": "o_{ik}",
    "meaning": "One-hot indicator for true class k in trial i",
    "unit": "dimensionless {0,1}"
  },
  {
    "name": "K",
    "meaning": "Number of mutually exclusive outcome categories",
    "unit": "count"
  },
  {
    "name": "N",
    "meaning": "Total number of forecast-outcome pairs",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Encode observed outcomes as one-hot vectors $\mathbf{o}_i$.
- 2. Validate that predicted vectors $\mathbf{f}_i$ sum to unity and lie in $[0,1]^K$.
- 3. Compute element-wise squared differences $d_{ik} = (f_{ik} - o_{ik})^2$.
- 4. Sum across classes: $D_i = \sum_{k=1}^K d_{ik}$.
- 5. Average across trials: $MBS = \frac{1}{N}\sum_{i=1}^N D_i$.
- 6. Apply Laplace/Dirichlet smoothing if sparse categories exist.

## Numeric examples

```json
[
  {
    "setup": "K=3, N=2. Trial 1: f=[0.5,0.3,0.2], o=[1,0,0]. Trial 2: f=[0.2,0.6,0.2], o=[0,1,0]",
    "steps": "Trial 1: (0.5-1)^2+(0.3-0)^2+(0.2-0)^2 = 0.25+0.09+0.04=0.38. Trial 2: (0.2-0)^2+(0.6-1)^2+(0.2-0)^2 = 0.04+0.16+0.04=0.24. MBS=(0.38+0.24)/2=0.31.",
    "expected": "MBS = 0.31"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Scoring Rules for General Probability Estimates", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Matheson, J.E., Winkler, R.L.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1287/mnsc.22.6.684", "doi": "10.1287/mnsc.22.6.684", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Probabilistic Forecasts, Calibration and Sharpness", "doi": "", "status": "pending_verification"}
- {"title": "Gneiting, T., Balabdaoui, F., Raftery, A.E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/016214506000001437", "doi": "10.1198/016214506000001437", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


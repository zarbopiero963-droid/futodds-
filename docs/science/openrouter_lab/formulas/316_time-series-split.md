# 316 — Time-Series Split

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\mathcal{T}_{\text{train}}^{(k)} = \{(y_t, \mathbf{x}_t) : t \in \{1, \dots, \tau_k\}\}, \quad \mathcal{T}_{\text{test}}^{(k)} = \{(y_t, \mathbf{x}_t) : t \in \{\tau_k+1, \dots, N\}\}, \quad \text{s.t. } \tau_1 < \tau_2 < \dots < \tau_K
$$

## Derivation

Standard k-fold cross-validation assumes exchangeability (i.i.d. sampling), which violates the causal ordering inherent in temporal data. To preserve temporal coherence, the sample space $\mathcal{D} = \{(y_t, \mathbf{x}_t)\}_{t=1}^N$ must be partitioned such that no future observation leaks into past training. Formally, let $\tau_k$ denote the $k$-th split index. The validity condition requires $\forall t \in \mathcal{T}_{\text{train}}, \forall t' \in \mathcal{T}_{\text{test}}, t < t'$. This enforces a directed acyclic graph on information flow, preventing look-ahead bias. For rolling/expanding windows, we define $\tau_k = \lfloor \frac{k}{K} N \rfloor$ or $\tau_k = \tau_{k-1} + \Delta$, where $\Delta$ is the step size. The resulting estimator $\hat{\theta} = \arg\min_\theta \sum_{k=1}^K \ell(\theta; \mathcal{T}_{\text{train}}^{(k)})$ remains consistent under weak stationarity and mixing conditions, as shown in time-series literature.

## Variables

```json
[
  {
    "name": "N",
    "meaning": "Total number of temporal observations",
    "unit": "count"
  },
  {
    "name": "t",
    "meaning": "Discrete time index",
    "unit": "step"
  },
  {
    "name": "\\tau_k",
    "meaning": "Split boundary for fold k",
    "unit": "step"
  },
  {
    "name": "\\Delta",
    "meaning": "Step size between consecutive splits",
    "unit": "step"
  },
  {
    "name": "K",
    "meaning": "Number of temporal folds",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Sort all available observations chronologically by timestamp $t$.
- 2. Define total sample size $N$ and select number of folds $K$.
- 3. Compute split indices $\tau_k$ using either equal-length partitioning ($\tau_k = \lfloor kN/K \rfloor$) or fixed-step expansion ($\tau_k = \tau_{k-1} + \Delta$).
- 4. For each $k \in \{1, \dots, K\}$, assign $\mathcal{T}_{\text{train}}^{(k)} = \{1, \dots, \tau_k\}$ and $\mathcal{T}_{\text{test}}^{(k)} = \{\tau_k+1, \dots, \tau_{k+1}-1\}$ (with $\tau_{K+1}=N+1$).
- 5. Fit model on $\mathcal{T}_{\text{train}}^{(k)}$, evaluate loss/metric on $\mathcal{T}_{\text{test}}^{(k)}$.
- 6. Aggregate performance across folds using arithmetic or geometric mean, preserving temporal weighting if non-stationarity is suspected.

## Numeric examples

```json
[
  {
    "setup": "N=12 monthly returns. K=3 folds. Equal-length partitioning.",
    "steps": "Compute $\\tau_1 = \\lfloor 12/3 \\rfloor = 4$, $\\tau_2 = 8$. Train on t=1..4, test on t=5..8. Train on t=1..8, test on t=9..12.",
    "expected": "Two temporal folds. First fold evaluates 4-step ahead forecast; second evaluates 4-step ahead on expanded history. Aggregated MAPE reflects temporal generalization."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Forecasting: principles and practice", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hyndman, R.J., Athanasopoulos, G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "https://otexts.com/fpp3/", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Cross-validation for time series", "doi": "", "status": "pending_verification"}
- {"title": "Minka, T.P.", "doi": "", "status": "pending_verification"}
- {"title": "http://www.cs.cmu.edu/~tom/files/tr-00-01.pdf", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


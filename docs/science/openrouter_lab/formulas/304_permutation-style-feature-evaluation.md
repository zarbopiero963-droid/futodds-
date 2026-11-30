# 304 — Permutation Feature Importance

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\Delta_j = \frac{1}{K} \sum_{k=1}^{K} \left[ \mathcal{L}\big(y, f(x)\big) - \mathcal{L}\big(y, f(x_{\pi_j^{(k)}})\big) \right]
$$

## Derivation

Permutation importance relies on the principle of exchangeability under the null hypothesis $H_0: X_j \perp Y \mid X_{\setminus j}$. If feature $j$ carries no predictive signal, shuffling its values preserves the joint distribution of $(Y, X_{\setminus j})$, leaving the expected risk unchanged. Formally, let $\mathcal{L}$ be a proper scoring rule or loss function. Under $H_0$, $\mathbb{E}[\mathcal{L}(y, f(x))] = \mathbb{E}[\mathcal{L}(y, f(x_{\pi_j}))]$. The estimator $\Delta_j$ measures the empirical degradation in performance when the association between $X_j$ and $Y$ is broken. By the law of large numbers, $\Delta_j \xrightarrow{p} \mathbb{E}[\mathcal{L}(y, f(x))] - \mathbb{E}[\mathcal{L}(y, f(x_{\pi_j}))]$, which quantifies the feature's marginal contribution to predictive accuracy. Variance of the estimator decreases as $O(1/K)$, where $K$ is the number of independent permutations.

## Variables

```json
[
  {
    "name": "$\\Delta_j$",
    "meaning": "Importance score for feature $j$",
    "unit": "loss units"
  },
  {
    "name": "$\\mathcal{L}$",
    "meaning": "Loss/scoring function",
    "unit": "depends on metric"
  },
  {
    "name": "$x_{\\pi_j^{(k)}}$",
    "meaning": "Dataset with column $j$ permuted in iteration $k$",
    "unit": "data units"
  },
  {
    "name": "$K$",
    "meaning": "Number of permutation replicates",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Train model $f$ on training partition; hold out validation/test set $(X, Y)$.
- 2. Compute baseline risk $R_0 = \mathcal{L}(Y, f(X))$.
- 3. For $k=1$ to $K$: randomly shuffle column $j$ to form $X_{\pi_j^{(k)}}$.
- 4. Evaluate perturbed risk $R_k = \mathcal{L}(Y, f(X_{\pi_j^{(k)}}))$.
- 5. Average differences: $\Delta_j = R_0 - \frac{1}{K}\sum_k R_k$.
- 6. Rank features by descending $\Delta_j$; report confidence intervals via bootstrap over permutations.

## Numeric examples

```json
[
  {
    "setup": "Binary classification, accuracy metric. Test set $N=100$. Baseline accuracy $A_0=0.82$. Permute feature $X_3$ ten times; averaged accuracy after permutation $\\bar{A}_{\\pi}=0.74$.",
    "steps": "$\\Delta_3 = A_0 - \\bar{A}_{\\pi} = 0.82 - 0.74 = 0.08$. Standard error estimated via variance of 10 permuted accuracies: $\\sigma^2 \\approx 0.0012$, $SE \\approx 0.035$. 95% CI: $[0.01, 0.15]$.",
    "expected": "Positive importance $0.08 \\pm 0.035$, statistically distinguishable from zero"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Random Forests", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Breiman, L.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1023/A:1010933404324", "doi": "10.1023/A:1010933404324", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Permutation Importance: A Corrected Feature Importance Measure and Interpretation", "doi": "", "status": "pending_verification"}
- {"title": "Altmann, A., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1186/1471-2105-11-597", "doi": "10.1186/1471-2105-11-597", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


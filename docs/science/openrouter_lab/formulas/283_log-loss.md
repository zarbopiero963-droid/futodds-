# 283 — Log Loss

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
LL = -\frac{1}{N} \sum_{i=1}^{N} \left[ o_i \log(f_i) + (1-o_i) \log(1-f_i) \right]
$$

## Derivation

Log Loss (binary cross-entropy) derives from the negative log-likelihood of a Bernoulli distribution. Given $X \sim \text{Bernoulli}(p)$, the likelihood is $L(p) = p^x (1-p)^{1-x}$. Maximizing $\log L(p)$ is equivalent to minimizing $-\log L(p) = -[x \log p + (1-x) \log(1-p)]$. By Shannon's entropy theorem, this is the unique strictly proper scoring rule consistent with additive information gain. The score penalizes confident incorrect predictions exponentially due to the logarithmic singularity at $f=0$ or $1$. It relates to the Kullback-Leibler divergence: $LL = H(p) + D_{KL}(p \| f)$, where $H(p)$ is constant entropy and $D_{KL}$ measures divergence between true and predicted distributions.

## Variables

```json
[
  {
    "name": "f_i",
    "meaning": "Predicted probability of positive class for trial i",
    "unit": "dimensionless [0,1]"
  },
  {
    "name": "o_i",
    "meaning": "Observed binary outcome for trial i",
    "unit": "dimensionless {0,1}"
  },
  {
    "name": "N",
    "meaning": "Total number of independent forecast-outcome pairs",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Apply clipping: $f_i \leftarrow \text{clip}(f_i, \epsilon, 1-\epsilon)$.
- 2. Compute log-probabilities: $\ell_i = o_i \ln(f_i) + (1-o_i) \ln(1-f_i)$.
- 3. Negate and average: $LL = -\frac{1}{N}\sum \ell_i$.
- 4. Optional

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


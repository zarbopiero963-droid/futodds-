# 292 — Accuracy

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
$$Acc = \frac{1}{N}\sum_{i=1}^{N} \mathbb{I}(\hat{y}_i = y_i) = \frac{TP + TN}{TP + TN + FP + FN}$$
$$

## Derivation

$$\begin{aligned}
&\text{Accuracy is the empirical risk under 0-1 loss: } L(y, \hat{y}) = \mathbb{I}(y \neq \hat{y}).\\
&\text{Expected risk: } R(\hat{y}) = E[L(Y, \hat{Y})] = P(Y \neq \hat{Y}).\\
&\text{Thus, accuracy corresponds to the complementary risk: } Acc = 1 - R(\hat{y}) = P(Y = \hat{Y}).\\
&\text{For probabilistic forecasts mapped via threshold } \tau: \hat{y}_i = \mathbb{I}(p_i \geq \tau).\\
&\text{Under multinomial sampling, } Acc \sim \frac{1}{N}\sum \text{Bernoulli}(\pi_i), \text{ where } \pi_i = P(\hat{y}_i = y_i).\\
&\text{Variance: } \operatorname{Var}(Acc) = \frac{1}{N^2}\sum_{i=1}^N \pi_i(1-\pi_i) \leq \frac{1}{4N}.
\end{aligned}$$

## Variables

```json
[
  {
    "name": "y_i",
    "meaning": "Ground truth label for observation i",
    "unit": "category/index"
  },
  {
    "name": "\\hat{y}_i",
    "meaning": "Predicted label for observation i",
    "unit": "category/index"
  },
  {
    "name": "TP",
    "meaning": "True positives count",
    "unit": "count"
  },
  {
    "name": "TN",
    "meaning": "True negatives count",
    "unit": "count"
  },
  {
    "name": "FP",
    "meaning": "False positives count",
    "unit": "count"
  },
  {
    "name": "FN",
    "meaning": "False negatives count",
    "unit": "count"
  },
  {
    "name": "Acc",
    "meaning": "Classification accuracy rate",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Obtain predicted probabilities $p_i$ and apply threshold $\tau$ to yield $\hat{y}_i$.
- 2. Construct the confusion matrix by cross-tabulating $y_i$ vs $\hat{y}_i$.
- 3. Extract diagonal counts: $TP$ and $TN$.
- 4. Compute $Acc = (TP + TN) / N$.
- 5. If class weights are specified, compute $Acc_w = \sum_k w_k \frac{TP_k + TN_k}{N_k}$.

## Numeric examples

```json
[
  {
    "setup": "N=100, TP=42, TN=40, FP=12, FN=6",
    "steps": "Sum diagonal: 42 + 40 = 82. Divide by N: 82/100 = 0.82.",
    "expected": "Acc = 0.82"
  }
]
```

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


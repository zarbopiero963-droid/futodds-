# 284 — Multiclass Log Loss (Cross-Entropy)

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\mathcal{L}_{\text{CE}} = - \sum_{i=1}^{N} \sum_{c=1}^{C} y_{i,c} \log(\hat{y}_{i,c})
$$

## Derivation

The derivation stems from Maximum Likelihood Estimation (MLE) for a Multinomial distribution. Let $y_i$ be the true label vector for instance $i$, where $y_{i,c}=1$ if class $c$ is correct and 0 otherwise. Let $\hat{y}_{i,c}$ be the predicted probability for class $c$. The likelihood of observing the true labels given the model parameters is $P(Y|X) = \prod_{i=1}^N \prod_{c=1}^C \hat{y}_{i,c}^{y_{i,c}}$. To simplify optimization, we take the negative logarithm of the likelihood: $\mathcal{L} = -\log(P(Y|X)) = -\sum_{i=1}^N \sum_{c=1}^C y_{i,c} \log(\hat{y}_{i,c})$. This convex function penalizes confident wrong predictions exponentially.

## Variables

```json
[
  {
    "name": "N",
    "meaning": "Number of samples in the batch or dataset",
    "unit": "count"
  },
  {
    "name": "C",
    "meaning": "Number of mutually exclusive classes",
    "unit": "count"
  },
  {
    "name": "y_{i,c}",
    "meaning": "Ground truth indicator: 1 if sample i belongs to class c, else 0",
    "unit": "dimensionless"
  },
  {
    "name": "\\hat{y}_{i,c}",
    "meaning": "Predicted probability for sample i belonging to class c",
    "unit": "probability [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Obtain raw logits $z_{i,c}$ from the neural network or model.
- 2. Apply Softmax function: $\hat{y}_{i,c} = \frac{e^{z_{i,c}}}{\sum_{k=1}^{C} e^{z_{i,k}}}$.
- 3. For each sample $i$, identify the true class index $c^*$ such that $y_{i,c^*}=1$.
- 4. Compute the loss contribution for sample $i$: $l_i = -\log(\hat{y}_{i,c^*})$.
- 5. Average over all $N$ samples: $\mathcal{L}_{\text{CE}} = \frac{1}{N} \sum_{i=1}^{N} l_i$.

## Numeric examples

```json
[
  {
    "setup": "Binary case (C=2). True label: Class 1 ($y=[0,1]$). Predicted probs: $\\hat{y}=[0.2, 0.8]$.",
    "steps": "Identify true class index 1. Calculate $-\\log(0.8)$. Using natural log: $\\ln(0.8) \\approx -0.2231$. Loss $= -(-0.2231) = 0.2231$.",
    "expected": "0.2231"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Deep Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Goodfellow, I.", "doi": "", "status": "pending_verification"}
- {"title": "Bengio, Y.", "doi": "", "status": "pending_verification"}
- {"title": "Courville, A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "978-0-262-03561-3", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.deeplearningbook.org/", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


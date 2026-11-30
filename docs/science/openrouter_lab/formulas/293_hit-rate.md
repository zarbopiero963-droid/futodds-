# 293 — Hit Rate (Accuracy)

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\text{HR} = \frac{TP + TN}{TP + FP + FN + TN}
$$

## Derivation

The Hit Rate, also known as Accuracy in binary classification contexts, is derived from the fundamental principle of empirical probability. Let $N$ be the total number of predictions made. The set of all predictions $\Omega$ is partitioned into four disjoint sets based on the truth value of the event and the classifier's decision: True Positives ($TP$), False Positives ($FP$), False Negatives ($FN$), and True Negatives ($TN$). By definition, $N = TP + FP + FN + TN$. A 'hit' occurs when the prediction matches the ground truth, which corresponds to the union of $TP$ and $TN$. Therefore, the proportion of hits is the cardinality of the correct predictions divided by the total cardinality of the sample space.

## Variables

```json
[
  {
    "name": "TP",
    "meaning": "True Positives: Correctly predicted positive outcomes",
    "unit": "count"
  },
  {
    "name": "TN",
    "meaning": "True Negatives: Correctly predicted negative outcomes",
    "unit": "count"
  },
  {
    "name": "FP",
    "meaning": "False Positives: Incorrectly predicted positive outcomes",
    "unit": "count"
  },
  {
    "name": "FN",
    "meaning": "False Negatives: Incorrectly predicted negative outcomes",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Define the binary outcome variable $Y \in \{0, 1\}$ and the predicted class $\hat{Y} \in \{0, 1\}$.
- 2. Iterate through the dataset of size $N$.
- 3. For each instance $i$, compare $Y_i$ with $\hat{Y}_i$.
- 4. Increment $TP$ if $Y_i=1$ and $\hat{Y}_i=1$.
- 5. Increment $TN$ if $Y_i=0$ and $\hat{Y}_i=0$.
- 6. Increment $FP$ if $Y_i=0$ and $\hat{Y}_i=1$.
- 7. Increment $FN$ if $Y_i=1$ and $\hat{Y}_i=0$.
- 8. Compute HR using the formula.

## Numeric examples

```json
[
  {
    "setup": "A model predicts outcomes for 100 matches. There are 60 wins (positive) and 40 losses (negative). The model correctly identifies 50 wins and 30 losses.",
    "steps": "TP=50, TN=30, FP=10 (predicted win but lost), FN=10 (predicted loss but won). Total N=100. HR = (50+30)/100 = 0.80.",
    "expected": "0.80"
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


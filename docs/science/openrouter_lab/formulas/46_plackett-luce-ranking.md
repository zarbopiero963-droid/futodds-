# 46 — Plackett-Luce Ranking

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
P(\pi | \boldsymbol{\theta}) = \prod_{i=1}^{n} \frac{\theta_{\pi_i}}{\sum_{j=i}^{n} \theta_{\pi_j}}, \quad \theta_k > 0
$$

## Derivation

1. Consider a set of n items with positive strength parameters \theta_1, ..., \theta_n.\n2. A ranking \pi is generated sequentially without replacement. At step i, the probability of selecting item \pi_i from the remaining set R_i is proportional to its weight: P(\pi_i | R_i) = \theta_{\pi_i} / \sum_{j \in R_i} \theta_j.\n3. Since choices are conditionally independent given the remaining pool, the joint probability of the full permutation is the product of conditional probabilities along the chain.\n4. Substituting R_i = {\pi_i, \pi_{i+1}, ..., \pi_n} yields the closed-form expression. The model satisfies the Independence of Irrelevant Alternatives (IIA) property.

## Variables

```json
[
  {
    "name": "\\pi",
    "meaning": "Observed or predicted rank order (permutation)",
    "unit": "dimensionless"
  },
  {
    "name": "\\theta_k",
    "meaning": "Latent strength parameter for item k",
    "unit": "dimensionless (rating points)"
  },
  {
    "name": "n",
    "meaning": "Number of competing entities",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Initialize strength vector \boldsymbol{\theta}^{(0)} uniformly or via baseline Elo.
- 2. For each observed ranking \pi^{(m)}, compute log-likelihood: \ell(\boldsymbol{\theta}) = \sum_m \sum_{i=1}^n \log \theta_{\pi_i^{(m)}} - \sum_m \sum_{i=1}^n \log \left(\sum_{j=i}^n \theta_{\pi_j^{(m)}}\right).
- 3. Add regularization term: -\lambda \sum_k (\log \theta_k)^2.
- 4. Maximize objective via Newton-Raphson or coordinate ascent until gradient norm < \epsilon.
- 5. Output sorted \boldsymbol{\theta} as predicted ranking.

## Numeric examples

```json
[
  {
    "setup": "Three teams A, B, C with strengths \\theta_A=10, \\theta_B=5, \\theta_C=2. Predict probability of ranking A>B>C.",
    "steps": "Step 1: P(A first) = 10/(10+5+2) = 10/17 \\approx 0.5882. Step 2: Remaining {B,C}. P(B second) = 5/(5+2) = 5/7 \\approx 0.7143. Step 3: P(C third) = 2/2 = 1. Joint = 0.5882 \\times 0.7143 \\times 1.",
    "expected": "0.4200"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The analysis of permutations", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Plackett, R.L.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.2517-6161.1975.tb01048.x", "doi": "10.1111/j.2517-6161.1975.tb01048.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


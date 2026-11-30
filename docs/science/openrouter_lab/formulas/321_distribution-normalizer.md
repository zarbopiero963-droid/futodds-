# 321 — Distribution Normalizer

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `INTERPRETATION_ONLY`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
p_i = \frac{\exp(z_i / \tau)}{\sum_{j=1}^{K} \exp(z_j / \tau)}, \quad i=1,\dots,K
$$

## Derivation

1. Consider a categorical outcome space with K mutually exclusive classes.\n2. Assign unnormalized scores (logits) z_i representing relative evidence for class i.\n3. Impose maximum entropy principle: maximize H(p) = -\sum p_i \ln p_i subject to fixed expected energy E[\sum p_i z_i] = \bar{E}.\n4. Form Lagrangian \mathcal{L} = -\sum p_i \ln p_i - \beta(\sum p_i z_i - \bar{E}) - \alpha(\sum p_i - 1).\n5. Set \partial \mathcal{L}/\partial p_i = 0 \Rightarrow \ln p_i = -1 - \beta z_i - \alpha.\n6. Solve for p_i yielding Boltzmann/Gibbs distribution. Identify \tau = 1/\beta as temperature scaling parameter.\n7. Normalize denominator ensures \sum p_i = 1.

## Variables

```json
[
  {
    "name": "z_i",
    "meaning": "Raw logit score for category i",
    "unit": "dimensionless"
  },
  {
    "name": "p_i",
    "meaning": "Normalized probability for category i",
    "unit": "dimensionless"
  },
  {
    "name": "\\tau",
    "meaning": "Temperature scaling factor",
    "unit": "dimensionless"
  },
  {
    "name": "K",
    "meaning": "Number of mutually exclusive outcomes",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Compute raw logits z_i from model outputs or feature mappings.
- 2. Subtract max(z) to prevent exponential overflow: z'_i = z_i - \max_j z_j.
- 3. Apply temperature scaling: u_i = z'_i / \tau.
- 4. Exponentiate: v_i = \exp(u_i + \epsilon).
- 5. Normalize: p_i = v_i / \sum_j v_j.
- 6. Verify \sum p_i = 1.0 within floating-point tolerance.
- 7. Return normalized distribution vector.

## Numeric examples

```json
[
  {
    "setup": "Logits z = [2.0, 1.0, 0.0], \\tau = 1.0, K=3.",
    "steps": "Shift: z' = [1.0, 0.0, -1.0]. Exponentiate: v = [2.718, 1.0, 0.368]. Sum: 4.086. Normalize: p = [0.665, 0.245, 0.090].",
    "expected": "Normalized probabilities p = [0.665, 0.245, 0.090]. Distribution sums to 1.0. Entropy H \\approx 0.92 nats."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Elements of Information Theory", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Cover, T. M., Thomas, J. A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/047174882X", "doi": "10.1002/047174882X", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Probabilistic Theory of Pattern Recognition", "doi": "", "status": "pending_verification"}
- {"title": "McAllester, D.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-59759-1_12", "doi": "10.1007/978-3-642-59759-1_12", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


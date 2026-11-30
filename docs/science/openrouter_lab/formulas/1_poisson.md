# 1 — Poisson Distribution

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
P(X = k) = \frac{\lambda^k e^{-\lambda}}{k!}, \quad k \in \{0, 1, 2, \dots\}
$$

## Derivation

The Poisson distribution arises as the limit of a Binomial distribution $B(n, p)$ when $n \to \infty$ and $np \to \lambda$, where $\lambda$ represents the expected number of events in a fixed interval. Alternatively, it can be derived from a homogeneous Poisson process assuming: (1) events occur independently, (2) the average rate $\lambda$ is constant, and (3) two events cannot occur simultaneously. Under these conditions, the probability of observing exactly $k$ events follows the mass function above.

## Variables

```json
[
  {
    "name": "k",
    "meaning": "Observed number of goals",
    "unit": "dimensionless count"
  },
  {
    "name": "\\lambda",
    "meaning": "Expected number of goals (intensity parameter)",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define the observation window (e.g., full match duration T).
- 2. Estimate \lambda via maximum likelihood: \hat{\lambda} = \frac{1}{N}\sum_{i=1}^N k_i, or via regression linking covariates to log(\lambda).
- 3. Compute P(X=k) for k = 0, 1, ..., K_max using the PMF.
- 4. Aggregate probabilities for match outcomes (W/D/L) by summing over relevant k regions.

## Numeric examples

```json
[
  {
    "setup": "Estimate \\lambda = 1.5 goals per team",
    "steps": "Compute P(X=2) = (1.5^2 * e^{-1.5}) / 2! = (2.25 * 0.2231) / 2 ≈ 0.251",
    "expected": "P(X=2) ≈ 0.251"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Soccer Match Results", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Raftery, A.E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.1985.10478148", "doi": "10.1080/01621459.1985.10478148", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


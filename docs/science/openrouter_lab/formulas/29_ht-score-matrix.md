# 29 — HT Score Matrix (Conditional Bivariate Distribution)

- Family: `MATH_CALCULATION`
- Category: Primo tempo, secondo tempo e timing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
P(H_1=i, H_2=j | \lambda_1, \lambda_2) = \left( \frac{e^{-\lambda_1^{HT}} (\lambda_1^{HT})^i}{i!} \right) \times \left( \frac{e^{-\lambda_2^{HT}} (\lambda_2^{HT})^j}{j!} \right)
$$

## Derivation

We decompose the full-time intensity $\lambda$ into first-half ($HT$) and second-half ($ST$) components. Assuming a uniform distribution of scoring effort over time, $\lambda^{HT} = \frac{1}{2}\lambda_{FT}$. Since Team 1 and Team 2 are modeled as independent Poisson processes, the joint probability of specific half-time scores $(H_1, H_2)$ is the product of their marginal Poisson probabilities. This forms the basis of the HT Score Matrix, where rows represent Home scores and columns represent Away scores.

## Variables

```json
[
  {
    "name": "$H_1$",
    "meaning": "Home Team goals at Half-Time",
    "unit": "count"
  },
  {
    "name": "$H_2$",
    "meaning": "Away Team goals at Half-Time",
    "unit": "count"
  },
  {
    "name": "$\\lambda_1^{HT}$",
    "meaning": "Expected Home goals in first half",
    "unit": "goals/half"
  },
  {
    "name": "$\\lambda_2^{HT}$",
    "meaning": "Expected Away goals in first half",
    "unit": "goals/half"
  }
]
```

## Theoretical algorithm

- 1. Determine full-time expected goals $\lambda_1$ and $\lambda_2$.
- 2. Apply time-split factor $\alpha$ (typically 0.5) to get $\lambda^{HT} = \alpha \lambda$.
- 3. Construct a matrix $M$ where $M_{ij} = P(H_1=i) \times P(H_2=j)$.
- 4. Normalize or truncate matrix for practical computation (e.g., max 5 goals).
- 5. Use matrix for correct score betting markets or live in-play adjustments.

## Numeric examples

```json
[
  {
    "setup": "$\\lambda_1=1.8, \\lambda_2=1.2$. Assume $\\alpha=0.5$. Prob of HT 1-0?",
    "steps": "$\\lambda_1^{HT}=0.9, \\lambda_2^{HT}=0.6$. $P(H_1=1) = e^{-0.9}0.9^1/1! = 0.3679$. $P(H_2=0) = e^{-0.6}0.6^0/0! = 0.5488$. Joint $= 0.3679 \\times 0.5488 = 0.2019$.",
    "expected": "0.2019"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Markov Model for Predicting Men's Competitive Soccer Matches", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H., & Held, L.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/106186005X52750", "doi": "10.1198/106186005X52750", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


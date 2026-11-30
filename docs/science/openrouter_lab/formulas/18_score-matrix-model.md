# 18 — Score Matrix Model

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`

## Equation

$$
P(X=i, Y=j) = \frac{e^{-\lambda_H}\lambda_H^i}{i!} \cdot \frac{e^{-\lambda_A}\lambda_A^j}{j!}, \quad i,j \in \{0,1,\dots,N\}
$$

## Derivation

1. Assume home and away goal processes are conditionally independent given expected rates $\lambda_H, \lambda_A$.\n2. Each marginal follows a discrete Poisson distribution: $P(X=i) = \text{Pois}(i; \lambda_H)$, $P(Y=j) = \text{Pois}(j; \lambda_A)$.\n3. By independence, joint PMF factorises: $P(X=i, Y=j) = P(X=i)P(Y=j)$.\n4. Truncate support at $N$ (typically 6–8) to bound computation and reflect empirical tail decay.\n5. Normalise: $\tilde{P}(i,j) = \frac{P(i,j

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Markov Model for the Scoring Process in Association Football", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.", "doi": "", "status": "pending_verification"}
- {"title": "Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9884.00090", "doi": "10.1111/1467-9884.00090", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Aspects of the Football World Cup", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D.", "doi": "", "status": "pending_verification"}
- {"title": "Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10463-004-0003-1", "doi": "10.1007/s10463-004-0003-1", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\mathcal{M}_{i,j} = P(X=i, Y=j) = \\frac{e^{-\\lambda_H} \\lambda_H^i}{i!} \\cdot \\frac{e^{-\\lambda_A} \\lambda_A^j}{j!}",
    "formula_name": "Score Matrix Model (Independent Poisson Score Probabilities)"
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


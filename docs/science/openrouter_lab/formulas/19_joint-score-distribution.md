# 19 — Joint Score Distribution (Marginal Aggregation from Score Matrix)

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
P(Outcome) = \sum_{(i,j) \in \Omega} \mathcal{M}_{i,j} = \sum_{(i,j) \in \Omega} \left( \frac{e^{-\lambda_H} \lambda_H^i}{i!} \frac{e^{-\lambda_A} \lambda_A^j}{j!} \right)
$$

## Derivation

The Joint Score Distribution refers to the aggregation of the elementary probabilities defined in the Score Matrix Model ($\mathcal{M}_{i,j}$) into macroscopic outcomes. An outcome $O$ (e.g., Home Win, Draw, Over 2.5 Goals) is defined by a set of scorelines $\Omega_O \subset \mathbb{N}_0 \times \mathbb{N}_0$. The probability of the outcome is the sum of the probabilities of all mutually exclusive scorelines belonging to that set. For example, $P(\text{Home Win}) = \sum_{i=0}^{\infty} \sum_{j=0}^{i-1} \mathcal{M}_{i,j}$. This step transforms the granular score matrix into betting-relevant market probabilities.

## Variables

```json
[
  {
    "name": "$P(Outcome)$",
    "meaning": "Total probability of a specific match result category",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$\\Omega$",
    "meaning": "Set of score indices $(i,j)$ satisfying the outcome condition",
    "unit": "set of integers"
  },
  {
    "name": "$\\mathcal{M}_{i,j}$",
    "meaning": "Element-wise probability from the score matrix",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define the target outcome $O$ and its corresponding index set $\Omega_O$ (e.g., for 'Over 2.5', $\Omega = \{(i,j) | i+j > 2\}$).
- 2. Initialize accumulator $S = 0$.
- 3. Iterate through valid score indices $(i,j)$ up to a convergence threshold $K$.
- 4. If $(i,j) \in \Omega_O$, add $\mathcal{M}_{i,j}$ to $S$.
- 5. Return $P(O) = S$.
- 6. Repeat for all disjoint outcomes to ensure consistency check ($\sum P(O_k) = 1$).

## Numeric examples

```json
[
  {
    "setup": "Calculate P(Draw) given $\\lambda_H=1.5, \\lambda_A=1.0$. Use $K=4$.",
    "steps": "Draw occurs when $i=j$. Sum $\\mathcal{M}_{0,0} + \\mathcal{M}_{1,1} + \\mathcal{M}_{2,2} + \\mathcal{M}_{3,3} + \\mathcal{M}_{4,4}$. From Slot 18: $\\mathcal{M}_{0,0}=0.1738, \\mathcal{M}_{1,1}=0.0821, \\mathcal{M}_{2,2}=0.0308, \\mathcal{M}_{3,3}=0.0077, \\mathcal{M}_{4,4}=0.0014$. Sum $\\approx 0.2958$.",
    "expected": "0.2958 (29.58%)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0169-2070(01)00053-8", "doi": "10.1016/S0169-2070(01)00053-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "On the Prediction of Association Football Results Using Markov Chains", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H.", "doi": "", "status": "pending_verification"}
- {"title": "Salvesen, O.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00401706.2000.10485591", "doi": "10.1080/00401706.2000.10485591", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


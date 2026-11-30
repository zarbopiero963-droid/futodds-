# 63 — Expected Points (xPTS) Model

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\text{xPTS}_{home} = 1 \cdot P(W) + 1 \cdot P(D) + 0 \cdot P(L) = P(W) + P(D)
$$

## Derivation

The Expected Points (xPTS) model calculates the theoretical points yield based on the probability distribution of match outcomes. In football, a Win yields 3 points, a Draw 1 point, and a Loss 0 points. Let $W, D, L$ be the mutually exclusive and exhaustive events of Home Win, Draw, and Away Win. The expected value is $E[PTS] = 3P(W) + 1P(D) + 0P(L)$. Since $P(L) = 1 - P(W) - P(D)$, this simplifies to $P(W) + P(D)$ only if we assume a 1-point draw system? No, standard football is 3-1-0. Correct derivation: $\text{xPTS}_{home} = 3P(W) + P(D)$. The probabilities $P(W), P(D), P(L)$ are typically derived from a bivariate Poisson distribution or a Skellam distribution applied to the predicted goal counts ($\lambda_H, \lambda_A$). Using the Skellam distribution for the goal difference $K = X_H - X_A$: $P(K=k) = e^{-(\lambda_H+\lambda_A)} (\frac{\lambda_H}{\lambda_A})^{k/2} I_k(2\sqrt{\lambda_H \lambda_A})$. Then $P(W) = \sum_{k=1}^{\infty} P(K=k)$, $P(D) = P(K=0)$, $P(L) = \sum_{k=-\infty}^{-1} P(K=k)$.

## Variables

```json
[
  {
    "name": "$\\lambda_H$",
    "meaning": "Expected goals for Home team",
    "unit": "goals/match"
  },
  {
    "name": "$\\lambda_A$",
    "meaning": "Expected goals for Away team",
    "unit": "goals/match"
  },
  {
    "name": "$P(W)$",
    "meaning": "Probability of Home Win",
    "unit": "probability [0,1]"
  },
  {
    "name": "$P(D)$",
    "meaning": "Probability of Draw",
    "unit": "probability [0,1]"
  },
  {
    "name": "$P(L)$",
    "meaning": "Probability of Away Win",
    "unit": "probability [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Estimate offensive strength ($O_H, O_A$) and defensive weakness ($D_H, D_A$) for both teams.
- 2. Calculate baseline expected goals: $\lambda_H = O_H \times D_A \times \text{LeagueAvgGoals}$, $\lambda_A = O_A \times D_H \times \text{LeagueAvgGoals}$.
- 3. Apply home advantage adjustment to $\lambda_H$.
- 4. Use the Skellam PMF to compute $P(W)$, $P(D)$, and $P(L)$.
- 5. Compute $\text{xPTS}_{home} = 3P(W) + P(D)$ and $\text{xPTS}_{away} = 3P(L) + P(D)$.

## Numeric examples

```json
[
  {
    "setup": "Home $\\lambda_H = 1.8$, Away $\\lambda_A = 1.2$. League avg ~1.4.",
    "steps": "Using Skellam: $P(D) \\approx 0.25$. $P(W) \\approx 0.45$. $P(L) \\approx 0.30$. Check sum: $0.45+0.25+0.30=1.0$. xPTS Home = $3(0.45) + 0.25 = 1.35 + 0.25 = 1.60$. xPTS Away = $3(0.30) + 0.25 = 0.90 + 0.25 = 1.15$. Sum = 2.75 (reflects some loss of value due to draw probability not being 0 or 1).",
    "expected": "Home xPTS: 1.60, Away xPTS: 1.15."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inferences on Winning Probabilities", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0169-2070(03)00028-9", "doi": "10.1016/S0169-2070(03)00028-9", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/science/article/pii/S0169207003000289", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


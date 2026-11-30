# 30 — Second Half Score Matrix (Conditional Poisson Transition)

- Family: `MATH_CALCULATION`
- Category: Primo tempo, secondo tempo e timing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\mathbf{P}_{2H} = \begin{pmatrix} P(X_2=0|X_1) & P(X_2=1|X_1) & \cdots \\ P(X_2=1|X_1) & P(X_2=2|X_1) & \cdots \\ \vdots & \vdots & \ddots \end{pmatrix} \quad \text{where } X_2 \sim \text{Poisson}(\lambda_{2H})
$$

## Derivation

The second half score $X_2$ is modeled as a random variable dependent on the first half outcome $X_1$. In standard football analytics, goals are often modeled as independent Poisson processes. However, conditional models recognize that $X_1$ provides information about team strength and game state. Let $\lambda_{total}$ be the expected total goals for a match. We decompose this into $\lambda_{1H}$ and $\lambda_{2H}$. Assuming stationarity or slight decay in intensity, $\lambda_{2H} = \alpha \cdot \lambda_{total} + \beta \cdot f(X_1)$, where $f(X_1)$ adjusts for momentum (e.g., trailing teams increase effort). The probability mass function for the second half score $k$ given first half score $j$ is: $$ P(X_2=k | X_1=j) = \frac{e^{-\lambda_{2H}(j)} \lambda_{2H}(j)^k}{k!} $$ The matrix $\mathbf{P}_{2H}$ is constructed by evaluating this PMF for $k \in \{0, 1, ..., N\}$ and $j \in \{0, 1, ..., M\}$.

## Variables

```json
[
  {
    "name": "X_1",
    "meaning": "Number of goals scored in the first half",
    "unit": "count"
  },
  {
    "name": "X_2",
    "meaning": "Number of goals scored in the second half",
    "unit": "count"
  },
  {
    "name": "\\lambda_{2H}",
    "meaning": "Expected number of goals in the second half",
    "unit": "goals/match"
  },
  {
    "name": "\\alpha",
    "meaning": "Base intensity scaling factor for second half",
    "unit": "dimensionless"
  },
  {
    "name": "\\beta",
    "meaning": "Momentum adjustment coefficient",
    "unit": "goals/count"
  }
]
```

## Theoretical algorithm

- 1. Estimate base total goal expectancy $\lambda_{total}$ using pre-match team ratings.
- 2. Define the conditional intensity function $\lambda_{2H}(X_1)$ incorporating momentum effects.
- 3. For each possible first-half score $j$, calculate the parameter $\lambda_{2H}(j)$.
- 4. Compute the Poisson PMF for all possible second-half scores $k$ up to a truncation limit.
- 5. Populate the matrix $\mathbf{P}_{2H}$ with these probabilities.
- 6. Normalize rows if necessary to ensure sum-to-one property within numerical precision.

## Numeric examples

```json
[
  {
    "setup": "Match A vs B. Base $\\lambda_{total}=2.5$. Momentum $\\beta=0.1$. First half ends 1-0.",
    "steps": "1. Base $\\lambda_{2H} = 0.5 \\times 2.5 = 1.25$. 2. Adjust for 1 goal ahead: $\\lambda_{2H}(1) = 1.25 - 0.1(1) = 1.15$. 3. Calculate $P(X_2=0) = e^{-1.15} \\approx 0.3166$. 4. Calculate $P(X_2=1) = 1.15 \\times e^{-1.15} \\approx 0.3641$.",
    "expected": "Row for HT=1 starts [0.317, 0.364, ...]"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Association Football Matches Using Random-Lagged Bivariate Poisson Distributed Variables", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D.", "doi": "", "status": "pending_verification"}
- {"title": "Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/jcgs.2009.07034", "doi": "10.1198/jcgs.2009.07034", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


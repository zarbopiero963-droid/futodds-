# 20 — Independent Poisson Goal Distribution Model

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\begin{aligned}
& \text{Let } \lambda_H \text{ and } \lambda_A \text{ be the expected goal counts for Home and Away teams.} \\
& P(X_H = i, X_A = j) = \frac{e^{-\lambda_H} \lambda_H^i}{i!} \cdot \frac{e^{-\lambda_A} \lambda_A^j}{j!}, \quad i,j \in \{0,1,2,...\} \\
& \text{Marginal: } P(X_H = k) = \frac{e^{-\lambda_H} \lambda_H^k}{k!}
\end{aligned}
$$

## Derivation

\begin{aligned}
& \textbf{Step 1: Assumption of Scoring Process.} \\
& \text{Assume goals are rare events occurring independently over time with a constant average rate } \lambda. \\
& \text{This satisfies the conditions for a Poisson process: independence of increments and stationary increments.} \\
& \textbf{Step 2: Probability Mass Function (PMF).} \\
& \text{For a Poisson random variable } X \sim \text{Poisson}(\lambda), \text{ the probability of observing exactly } k \text{ events is:} \\
& P(X=k) = \lim_{n \to \infty} \binom{n}{k} p^n (1-p)^{n-k} \text{ where } p = \lambda/n. \\
& \text{This simplifies to the standard PMF: } P(X=k) = \frac{e^{-\lambda}\lambda^k}{k!}. \\
& \textbf{Step 3: Joint Distribution.} \\
& \text{Assuming home and away scoring processes are statistically independent (a key limitation noted below):} \\
& P(X_H=i, X_A=j) = P(X_H=i) \cdot P(X_A=j). \\
& \text{Substituting the PMFs yields the joint probability mass function used to calculate match outcomes.}
\end{aligned}

## Variables

```json
[
  {
    "name": "X_H",
    "meaning": "Random variable representing total goals scored by the Home team",
    "unit": "count"
  },
  {
    "name": "X_A",
    "meaning": "Random variable representing total goals scored by the Away team",
    "unit": "count"
  },
  {
    "name": "\\lambda_H",
    "meaning": "Expected value (mean) of goals for the Home team in the specific match context",
    "unit": "goals/match"
  },
  {
    "name": "\\lambda_A",
    "meaning": "Expected value (mean) of goals for the Away team in the specific match context",
    "unit": "goals/match"
  },
  {
    "name": "i, j",
    "meaning": "Specific integer outcomes for Home and Away scores respectively",
    "unit": "integer"
  }
]
```

## Theoretical algorithm

- 1. Estimate baseline league average goals per game for Home ($\mu_H$) and Away ($\mu_A$) teams.
- 2. Retrieve or compute Team Attack Strength ($A_i$) and Defense Strength ($D_j$) for both teams relative to league averages.
- 3. Calculate expected goals for Home team: $\lambda_H = A_{home} \times D_{away} \times \mu_H$.
- 4. Calculate expected goals for Away team: $\lambda_A = A_{away} \times D_{home} \times \mu_A$.
- 5. Construct the infinite matrix of probabilities $P(i,j)$ using the product of Poisson PMFs.
- 6. Sum probabilities for specific outcomes (e.g., Win, Draw, Loss, Over 2.5 Goals).

## Numeric examples

```json
[
  {
    "setup": "Home Team Expected Goals ($\\lambda_H$) = 1.8; Away Team Expected Goals ($\\lambda_A$) = 1.2.",
    "steps": "Calculate probability of a 1-1 draw. \n$P(X_H=1) = e^{-1.8} \\cdot 1.8^1 / 1! = 0.1653 \\cdot 1.8 = 0.2975$. \n$P(X_A=1) = e^{-1.2} \\cdot 1.2^1 / 1! = 0.3012 \\cdot 1.2 = 0.3614$. \nJoint Prob = $0.2975 \\cdot 0.3614 = 0.1075$.",
    "expected": "Probability of 1-1 scoreline is approximately 10.75%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical assessment of home advantage in the European major soccer leagues", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.jsportmed.2008.05.001", "doi": "10.1016/j.jsportmed.2008.05.001", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football matches using bivariate autoregressive processes", "doi": "", "status": "pending_verification"}
- {"title": "Karlis D., Ntzafaras I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/0266476032000083036", "doi": "10.1080/0266476032000083036", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


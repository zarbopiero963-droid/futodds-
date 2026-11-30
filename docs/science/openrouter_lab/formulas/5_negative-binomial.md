# 5 — Negative Binomial Distribution (NBD)

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
P(X=k) = \binom{k+r-1}{k} \left(\frac{r}{r+p}\right)^r \left(1 - \frac{r}{r+p}\right)^k, \quad k=0,1,2,...
$$

## Derivation

The Negative Binomial distribution arises as a Gamma-Poisson mixture. Let the rate parameter $\lambda$ of a Poisson distribution follow a Gamma distribution with shape $r$ and scale $\theta = p/r$. The marginal distribution of $X$ is obtained by integrating out $\lambda$: $P(X=k) = \int_0^\infty \frac{e^{-\lambda}\lambda^k}{k!} \frac{\lambda^{r-1}e^{-\lambda/\theta}}{\theta^r \Gamma(r)} d\lambda$. This integration yields the closed-form probability mass function shown above, where $r$ represents the dispersion parameter and $p$ relates to the mean-variance relationship.

## Variables

```json
[
  {
    "name": "k",
    "meaning": "Number of goals scored",
    "unit": "dimensionless count"
  },
  {
    "name": "r",
    "meaning": "Dispersion parameter (shape)",
    "unit": "dimensionless"
  },
  {
    "name": "p",
    "meaning": "Probability parameter related to mean",
    "unit": "dimensionless"
  },
  {
    "name": "\\mu",
    "meaning": "Expected number of goals",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. Estimate team-specific attack strength ($A_i$) and defense weakness ($D_j$) from historical data.
- 2. Calculate expected goals $\mu_{ij} = \exp(A_i + D_j + \text{intercept})$ for team $i$ vs team $j$.
- 3. Determine the dispersion parameter $r$ via maximum likelihood estimation on aggregate league data or fixed value based on literature.
- 4. Compute probability mass $P(X=k)$ for $k=0,1,...,K_{max}$ using the NBD PMF formula.
- 5. Aggregate probabilities for joint outcomes (e.g., Home Goals $H$, Away Goals $A$) assuming conditional independence given strengths.

## Numeric examples

```json
[
  {
    "setup": "Home Team Expected Goals $\\mu_h = 1.5$, Away Team Expected Goals $\\mu_a = 1.2$. Dispersion $r = 1.0$.",
    "steps": "Calculate P(Home scores 2): $P(X=2) = \\binom{2+1-1}{2} (\\frac{1}{1+1.5})^1 (1-\\frac{1}{1+1.5})^2 = 1 \\cdot (0.4)^1 \\cdot (0.6)^2 = 0.4 \\cdot 0.36 = 0.144$.",
    "expected": "Probability of exactly 2 goals is 0.144."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football matches from regular home-and-away league seasons", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis Ntzoufras", "doi": "", "status": "pending_verification"}
- {"title": "Efthymios Tsionas", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664763.2015.1091378", "doi": "10.1080/02664763.2015.1091378", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


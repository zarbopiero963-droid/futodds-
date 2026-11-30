# 275 — Bayesian Credible Interval (BCI)

- Family: `MATH_CALCULATION`
- Category: Incertezza matematica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\text{For a posterior density } p(\theta | D) \text{ and confidence level } 1-\alpha, \text{ the equal-tailed credible interval } [L, U] \text{ satisfies:} \\ \int_{-\infty}^{L} p(\theta | D) \, d\theta = \frac{\alpha}{2}, \quad \int_{U}^{\infty} p(\theta | D) \, d\theta = \frac{\alpha}{2}. \\ \text{Alternatively, the Highest Posterior Density (HPD) interval is the smallest set } C \text{ such that:} \\ P(\theta \in C | D) \geq 1-\alpha \text{ and } \forall \theta_1 \in C, \forall \theta_2 \notin C, \, p(\theta_1 | D) \geq p(\theta_2 | D).
$$

## Derivation

\textbf{Derivation of Equal-Tailed BCI:} \\ 1. \text{ Start with Bayes' Theorem: } p(\theta | D) = \frac{p(D | \theta)p(\theta)}{p(D)}. \\ 2. \text{ Assume the posterior distribution is unimodal and continuous.} \\ 3. \text{ Define the cumulative distribution function (CDF): } F(\theta) = \int_{-\infty}^{\theta} p(t | D) \, dt. \\ 4. \text{ For a central interval covering probability } 1-\alpha, \text{ we require the tails to each contain } \alpha/2. \\ 5. \text{ Solve for the lower bound } L: F(L) = \alpha/2. \\ 6. \text{ Solve for the upper bound } U: F(U) = 1 - \alpha/2. \\ 7. \text{ Thus, } L = F^{-1}(\alpha/2) \text{ and } U = F^{-1}(1 - \alpha/2). \\ \\ \textbf{Derivation of HPD Interval:} \\ 1. \text{ Identify the threshold density value } k \text{ such that the region where } p(\theta | D) > k \text{ has total probability } 1-\alpha. \\ 2. \text{ This requires solving: } \int_{\{\theta : p(\theta | D) > k\}} p(\theta | D) \, d\theta = 1-\alpha. \\ 3. \text{ The interval boundaries are the roots of } p(\theta | D) = k.

## Variables

```json
[
  {
    "name": "\\theta",
    "meaning": "Parameter of interest (e.g., win probability, goal difference mean)",
    "unit": "dimensionless or model-specific"
  },
  {
    "name": "D",
    "meaning": "Observed data (match results, historical stats)",
    "unit": "discrete events"
  },
  {
    "name": "\\alpha",
    "meaning": "Significance level (complement of confidence level)",
    "unit": "dimensionless (0 < \\alpha < 1)"
  },
  {
    "name": "p(\\theta | D)",
    "meaning": "Posterior probability density function",
    "unit": "probability per unit \\theta"
  }
]
```

## Theoretical algorithm

- 1. Specify the likelihood function L(\theta | D) based on the generative model of the sport outcomes.
- 2. Select an appropriate prior distribution p(\theta).
- 3. Compute the posterior distribution p(\theta | D) \propto L(\theta | D)p(\theta). In complex cases, use MCMC (Markov Chain Monte Carlo) to obtain samples \{\theta^{(i)}\}_{i=1}^N.
- 4. If analytical posterior: Calculate the CDF F(\theta).
- 5. Determine the quantiles corresponding to \alpha/2 and 1-\alpha/2.
- 6. Set L = F^{-1}(\alpha/2) and U = F^{-1}(1-\alpha/2).
- 7. If using HPD: Sort posterior samples by density, remove lowest density samples until remaining mass >= 1-\alpha.
- 8. Report [L, U] as the credible interval.

## Numeric examples

```json
[
  {
    "setup": "Estimate Team A's win probability p. Prior: Beta(1,1) (Uniform). Data: 3 wins, 2 losses in last 5 matches.",
    "steps": "1. Likelihood is Binomial(5, p). 2. Posterior is Beta(\\alpha_{post}, \\beta_{post}) where \\alpha_{post} = 1+3=4, \\beta_{post}=1+2=3. 3. We want 95% BCI (\\alpha=0.05). 4. Lower bound L = BetaInv(0.025; 4, 3). Upper bound U = BetaInv(0.975; 4, 3). Using standard tables or software: L \\approx 0.217, U \\approx 0.821.",
    "expected": "The 95% Credible Interval for the win probability is [0.217, 0.821]."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b12173", "doi": "10.1201/b12173", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.stat.columbia.edu/~gelman/book/", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Rethinking: A Bayesian Course with Examples in R and Stan", "doi": "", "status": "pending_verification"}
- {"title": "McElreath, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9781315373570", "doi": "10.1201/9781315373570", "status": "pending_verification"}
- {"title": "https://xcelab.net/rm/statistical-rethinking/", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


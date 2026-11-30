# 33 — HT→FT Transition Model (Markov-Chain Conditional Poisson)

- Family: `MATH_CALCULATION`
- Category: Primo tempo, secondo tempo e timing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\begin{aligned}
& \text{Let } N_{HT} \sim \text{Poisson}(\lambda_{HT}) \text{ and } N_{FT} = N_{HT} + N_{2nd}. \\
& \text{Conditional distribution of second-half goals: } N_{2nd} | N_{HT}, \mathbf{x} \sim \text{Poisson}(\mu_{2nd}). \\
& \mu_{2nd} = \alpha \cdot \lambda_{base} + \beta \cdot f(N_{HT}, \mathbf{x}) \\
& \text{where } f(N_{HT}, \mathbf{x}) = \gamma_1 N_{HT} + \gamma_2 \mathbb{I}(N_{HT}=0) + \gamma_3 \mathbb{I}(N_{HT} > 2) \\
& \text{Full FT probability mass function (PMF):} \\
& P(N_{FT} = k | N_{HT} = h, \mathbf{x}) = \begin{cases} 
\delta_{k,h} & \text{if } k < h \\
\frac{e^{-\mu_{2nd}} \mu_{2nd}^{k-h}}{(k-h)!} & \text{if } k \ge h
\end{cases}
\end{aligned}
$$

## Derivation

1. **Decomposition**: The total goal count $N_{FT}$ is decomposed into first-half ($N_{HT}$) and second-half ($N_{2nd}$) counts. Assuming independence between halves conditional on latent team strengths is a baseline, but empirical data shows serial correlation.
2. **Conditional Expectation**: We model the expected number of second-half goals $\mu_{2nd}$ as a function of the observed first-half scoreline $h$ and pre-match covariates $\mathbf{x}$ (team strength, rest days, etc.).
3. **Scoreline Dependence**: Empirical studies (e.g., Carling & Williams, 2005) suggest that a large lead or deficit alters tactical behavior (parking the bus vs. pushing forward). This is captured by indicator functions in $f(\cdot)$.
4. **Convolution**: Since $N_{FT} = N_{HT} + N_{2nd}$, and $N_{2nd}$ is Poisson-distributed with mean $\mu_{2nd}$, the distribution of $N_{FT}$ given $N_{HT}=h$ is simply a shifted Poisson distribution starting at $h$. The PMF is derived from the standard Poisson PMF shifted by $h$.

## Variables

```json
[
  {
    "name": "N_HT",
    "meaning": "Number of goals scored in the first half",
    "unit": "count"
  },
  {
    "name": "N_FT",
    "meaning": "Total number of goals in the match",
    "unit": "count"
  },
  {
    "name": "N_2nd",
    "meaning": "Number of goals scored in the second half",
    "unit": "count"
  },
  {
    "name": "lambda_HT",
    "meaning": "Expected goals in the first half",
    "unit": "goals"
  },
  {
    "name": "mu_2nd",
    "meaning": "Expected goals in the second half conditional on HT state",
    "unit": "goals"
  },
  {
    "name": "x",
    "meaning": "Vector of pre-match covariates (strength, form)",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Estimate pre-match base rates $\lambda_{HT}$ and $\lambda_{2nd}$ using historical data and team strength models.
- 2. Observe actual $N_{HT}$ at halftime.
- 3. Compute adjusted second-half mean $\mu_{2nd}$ using the formula $\alpha \lambda_{2nd} + \beta f(N_{HT}, \mathbf{x})$.
- 4. Calculate the probability of any specific final score $k \ge N_{HT}$ using the shifted Poisson PMF.
- 5. Sum probabilities for ranges (e.g., Over 2.5) if required.

## Numeric examples

```json
[
  {
    "setup": "Match A vs B. Base $\\lambda_{HT}=1.0$, $\\lambda_{2nd}=1.0$. HT Score is 1-0. Parameters: $\\alpha=1.0, \\gamma_1=0.05, \\gamma_2=0.1$.",
    "steps": "1. Identify $N_{HT}=1$. 2. Calculate adjustment: $f(1) = 0.05(1) + 0.1(0) = 0.05$. 3. $\\mu_{2nd} = 1.0(1.0) + 1.0(0.05) = 1.05$. 4. Prob(FT=2) = Prob($N_{2nd}=1$) = $e^{-1.05} \\cdot 1.05^1 / 1! \\approx 0.379$.",
    "expected": "Probability of Final Score 2-0 is approx 37.9%. Probability of Over 2.5 goals requires summing $P(N_{2nd} \\ge 2)$."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football matches using random-lagged variables", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karolides, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664763.2015.1088536", "doi": "10.1080/02664763.2015.1088536", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Markov chain model for the prediction of football match results", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10479-007-0265-9", "doi": "10.1007/s10479-007-0265-9", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


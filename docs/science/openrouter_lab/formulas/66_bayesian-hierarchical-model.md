# 66 — Bayesian Hierarchical Model

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
$P(\theta, \phi | D) = \frac{P(D | \theta, \phi) P(\theta | \phi) P(\phi)}{P(D)}$
$$

## Derivation

A Bayesian Hierarchical Model extends the basic Bayesian model by introducing multiple levels of parameters, where parameters at one level are themselves drawn from distributions whose parameters (hyperparameters) are at a higher level. This structure allows for 'borrowing strength' across related groups or observations.

Let's consider a two-level hierarchy:

1.  **Data Level:** The observed data $D$ are generated conditional on local parameters $\theta_j$ for each group $j$. So, $P(D | \theta_j)$.
2.  **Parameter Level:** The local parameters $\theta_j$ for each group are themselves drawn from a common population distribution, parameterized by global hyperparameters $\phi$. So, $P(\theta_j | \phi)$.
3.  **Hyperparameter Level:** The global hyperparameters $\phi$ are given a prior distribution $P(\phi)$.

Applying the chain rule of probability, the joint probability of the data $D$, local parameters $\theta = \{\theta_j\}_{j=1}^J$, and global hyperparameters $\phi$ can be written as:
$P(D, \theta, \phi) = P(D | \theta, \phi) P(\theta, \phi) = P(D | \theta, \phi) P(\theta | \phi) P(\phi)$

Assuming that the data $D$ is conditionally independent given $\theta$ (i.e., $\phi$ does not directly influence $D$ once $\theta$ is known), we can simplify $P(D | \theta, \phi)$ to $P(D | \theta)$. Furthermore, if the local parameters $\theta_j$ are conditionally independent given $\phi$, then $P(\theta | \phi) = \prod_{j=1}^J P(\theta_j | \phi)$.

So, the joint probability becomes:
$P(D, \theta, \phi) = \left( \prod_{j=1}^J P(D_j | \theta_j) \right) \left( \prod_{j=1}^J P(\theta_j | \phi) \right) P(\phi)$

To find the posterior distribution of all unknown parameters (local parameters $\theta$ and global hyperparameters $\phi$) given the observed data $D$, we apply Bayes' Theorem:
$P(\theta, \phi | D) = \frac{P(D, \theta, \phi)}{P(D)}$

Substituting the expanded joint probability:
$P(\theta, \phi | D) = \frac{\left( \prod_{j=1}^J P(D_j | \theta_j) \right) \left( \prod_{j=1}^J P(\theta_j | \phi) \right) P(\phi)}{P(D)}$

Where $P(D)$ is the marginal likelihood, obtained by integrating over all parameters:
$P(D) = \int \int \left( \prod_{j=1}^J P(D_j | \theta_j) \right) \left( \prod_{j=1}^J P(\theta_j | \phi) \right) P(\phi) d\theta d\phi$

This structure allows information to flow between groups. For example, if one group has very little data, its parameter estimate $\theta_j$ will be heavily influenced by the population distribution $P(\theta_j | \phi)$, effectively 'borrowing strength' from other groups with more data. Conversely, groups with abundant data will have their $\theta_j$ estimates primarily driven by their own data $D_j$.

## Variables

```json
[
  {
    "name": "$P(\\theta, \\phi | D)$",
    "meaning": "Posterior joint probability of the local parameters $\\theta = \\{\\theta_j\\}_{j=1}^J$ and global hyperparameters $\\phi$ given the observed data $D = \\{\\text{data}_j\\}_{j=1}^J$.",
    "unit": "dimensionless"
  },
  {
    "name": "$P(D | \\theta, \\phi)$",
    "meaning": "Likelihood of observing the data $D$ given the local parameters $\\theta$ and global hyperparameters $\\phi$. Often simplified to $P(D | \\theta)$ assuming conditional independence.",
    "unit": "dimensionless (probability density)"
  },
  {
    "name": "$P(\\theta | \\phi)$",
    "meaning": "Prior distribution for the local parameters $\\theta_j$ given the global hyperparameters $\\phi$. This is the 'population' distribution from which individual group parameters are drawn.",
    "unit": "dimensionless (probability density)"
  },
  {
    "name": "$P(\\phi)$",
    "meaning": "Prior distribution for the global hyperparameters $\\phi$. This is the highest-level prior in the hierarchy.",
    "unit": "dimensionless (probability density)"
  },
  {
    "name": "$P(D)$",
    "meaning": "Marginal likelihood or evidence of the data $D$. Normalizing constant.",
    "unit": "dimensionless (probability density)"
  },
  {
    "name": "$\\theta_j$",
    "meaning": "Local parameters for group $j$ (e.g., win probability for team $j$).",
    "unit": "various, dependent on parameter"
  },
  {
    "name": "$\\phi$",
    "meaning": "Global hyperparameters (e.g., mean and variance of the population distribution of win probabilities across all teams).",
    "unit": "various, dependent on hyperparameter"
  },
  {
    "name": "$D_j$",
    "meaning": "Observed data for group $j$.",
    "unit": "various, dependent on data type"
  },
  {
    "name": "$J$",
    "meaning": "Total number of groups.",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1.  **Identify Groups and Parameters:** Define the distinct groups (e.g., teams, players, leagues) and the specific local parameters $\theta_j$ to be estimated for each group.
- 2.  **Specify Data-Level Likelihood:** Choose a likelihood function $P(D_j | \theta_j)$ that describes how the observed data $D_j$ for group $j$ are generated given its local parameter $\theta_j$.
- 3.  **Specify Parameter-Level Distribution:** Choose a population distribution $P(\theta_j | \phi)$ that describes how the local parameters $\theta_j$ are distributed across all groups, parameterized by global hyperparameters $\phi$.
- 4.  **Specify Hyperparameter-Level Prior:** Choose a prior distribution $P(\phi)$ for the global hyperparameters $\phi$.
- 5.  **Collect Data:** Gather observed data $D_j$ for all groups $j=1, \dots, J$.
- 6.  **Formulate the Joint Posterior:** Write down the full joint posterior distribution $P(\theta, \phi | D) \propto \left( \prod_{j=1}^J P(D_j | \theta_j) \right) \left( \prod_{j=1}^J P(\theta_j | \phi) \right) P(\phi)$.
- 7.  **Perform Inference (typically MCMC):** Since the joint posterior is almost always analytically intractable, use computational methods like Markov Chain Monte Carlo (MCMC) (e.g., Gibbs sampling, Hamiltonian Monte Carlo) to draw samples from the posterior distribution. This involves iteratively sampling from the conditional distributions of each parameter given all others.
- 8.  **Analyze Posterior Samples:** Use the collected samples to estimate posterior means, medians, credible intervals for both local parameters $\theta_j$ and global hyperparameters $\phi$, and to make predictions.

## Numeric examples

```json
[
  {
    "setup": "Consider estimating the true scoring rate (goals per game) for 5 different football teams. Each team has played a different number of games, and we observe their total goals scored. We want to estimate each team's scoring rate while acknowledging that all teams come from a common 'league' with an average scoring rate and variability. We assume goals follow a Poisson distribution, and scoring rates follow a Gamma distribution (conjugate prior for Poisson rate).",
    "steps": "1.  **Data:**\n    Team 1: 10 games, 12 goals ($D_1 = 12, n_1 = 10$)\n    Team 2: 5 games, 3 goals ($D_2 = 3, n_2 = 5$)\n    Team 3: 15 games, 20 goals ($D_3 = 20, n_3 = 15$)\n    Team 4: 8 games, 6 goals ($D_4 = 6, n_4 = 8$)\n    Team 5: 12 games, 15 goals ($D_5 = 15, n_5 = 12$)\n\n2.  **Local Parameters:** $\\theta_j = \\lambda_j$, the true scoring rate for team $j$ (goals/game).\n\n3.  **Data-Level Likelihood:** For each team $j$, the number of goals $D_j$ in $n_j$ games follows a Poisson distribution with rate $n_j \\lambda_j$: $P(D_j | \\lambda_j) = \\frac{(n_j \\lambda_j)^{D_j} e^{-n_j \\lambda_j}}{D_j!}$.\n\n4.  **Parameter-Level Distribution:** We assume $\\lambda_j$ for each team comes from a common Gamma distribution with hyperparameters $\\alpha$ and $\\beta$: $P(\\lambda_j | \\alpha, \\beta) \\sim \\text{Gamma}(\\alpha, \\beta)$. The PDF is $f(\\lambda_j | \\alpha, \\beta) = \\frac{\\beta^{\\alpha}}{\\Gamma(\\alpha)} \\lambda_j^{\\alpha-1} e^{-\\beta \\lambda_j}$.\n\n5.  **Hyperparameter-Level Prior:** We need priors for $\\alpha$ and $\\beta$. For simplicity, let's assume weakly informative Gamma priors for $\\alpha$ and $\\beta$ themselves, e.g., $\\alpha \\sim \\text{Gamma}(0.1, 0.1)$ and $\\beta \\sim \\text{Gamma}(0.1, 0.1)$.\n\n6.  **Joint Posterior:** The joint posterior is proportional to:\n    $P(\\lambda_1, \\dots, \\lambda_5, \\alpha, \\beta | D) \\propto \\left( \\prod_{j=1}^5 \\frac{(n_j \\lambda_j)^{D_j} e^{-n_j \\lambda_j}}{D_j!} \\right) \\left( \\prod_{j=1}^5 \\frac{\\beta^{\\alpha}}{\\Gamma(\\alpha)} \\lambda_j^{\\alpha-1} e^{-\\beta \\lambda_j} \\right) P(\\alpha) P(\\beta)$\n\n7.  **Inference (Conceptual):** This model would typically be implemented in a probabilistic programming language (like Stan or JAGS) which uses MCMC to sample from this complex posterior. The MCMC algorithm would iteratively sample values for each $\\lambda_j$, $\\alpha$, and $\\beta$ based on their conditional distributions.\n\n    *   **Example MCMC Iteration (simplified):**\n        *   Sample $\\lambda_j$ given $D_j, \\alpha, \\beta$: The product of the Poisson likelihood and Gamma prior for $\\lambda_j$ is proportional to $\\lambda_j^{D_j + \\alpha - 1} e^{-(n_j + \\beta) \\lambda_j}$, which is the kernel of a Gamma distribution $\\text{Gamma}(D_j + \\alpha, n_j + \\beta)$. So, each $\\lambda_j$ would be sampled from this conditional Gamma distribution.\n        *   Sample $\\alpha, \\beta$ given all $\\lambda_j$: This is more complex as $\\alpha$ and $\\beta$ influence all $\\lambda_j$. The conditional posterior for $\\alpha, \\beta$ would be proportional to $\\left( \\prod_{j=1}^5 \\frac{\\beta^{\\alpha}}{\\Gamma(\\alpha)} \\lambda_j^{\\alpha-1} e^{-\\beta \\lambda_j} \\right) P(\\alpha) P(\\beta)$. This is not a standard distribution, so more general MCMC methods (e.g., Metropolis-Hastings, NUTS) would be used.\n\n8.  **Expected Results (Illustrative):**\n    *   **Team 1 (10 games, 12 goals):** Sample mean $\\lambda_1 \\approx 1.15$ goals/game. (Raw rate = 1.2)\n    *   **Team 2 (5 games, 3 goals):** Sample mean $\\lambda_2 \\approx 0.75$ goals/game. (Raw rate = 0.6). Note how this is pulled up from 0.6 towards the league average, 'borrowing strength' due to limited data.\n    *   **Team 3 (15 games, 20 goals):** Sample mean $\\lambda_3 \\approx 1.30$ goals/game. (Raw rate = 1.33)\n    *   **Team 4 (8 games, 6 goals):** Sample mean $\\lambda_4 \\approx 0.80$ goals/game. (Raw rate = 0.75). Pulled up slightly.\n    *   **Team 5 (12 games, 15 goals):** Sample mean $\\lambda_5 \\approx 1.20$ goals/game. (Raw rate = 1.25)\n    *   **Hyperparameters:** Sample mean $\\alpha \\approx 10$, $\\beta \\approx 10$. This implies a population mean scoring rate of $\\alpha/\\beta \\approx 1.0$ and variance $\\alpha/\\beta^2 \\approx 0.1$.\n\n    The estimates for teams with less data (like Team 2 and Team 4) are 'shrunk' towards the population mean (implied by $\\alpha, \\beta$), while teams with more data (like Team 1, 3, 5) have estimates closer to their raw observed rates.",
    "expected": "The posterior distributions for each team's scoring rate $\\lambda_j$ will be estimated, along with the population hyperparameters $\\alpha$ and $\\beta$. Teams with less data will show 'shrinkage' of their individual rate estimates towards the overall population mean scoring rate, reflecting the borrowing of statistical strength across teams. For instance, Team 2's estimated rate will be higher than its raw observed rate of 0.6, pulled towards the league average."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Rethinking: A Bayesian Course with Examples in R and Stan", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "McElreath, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9780429029604", "doi": "10.1201/9780429029604", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Data Analysis Using Regression and Multilevel/Hierarchical Models", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, A., Hill, J.", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Hierarchical Models for Predicting Soccer Matches", "doi": "", "status": "pending_verification"}
- {"title": "Baio, G.", "doi": "", "status": "pending_verification"}
- {"title": "Blangiardo, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11749-010-0194-2", "doi": "10.1007/s11749-010-0194-2", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b16018", "doi": "10.1201/b16018", "status": "pending_verification"}
- {"title": "https://www.taylorfrancis.com/books/9781439840955", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9780429342312", "doi": "10.1201/9780429342312", "status": "pending_verification"}
- {"title": "https://www.taylorfrancis.com/books/9780429342312", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\begin{aligned} y_{i,j} &\\sim \\text{Poisson}(\\lambda_{i,j}) \\\\ \\log(\\lambda_{i,j}) &= \\alpha_i + \\beta_j + \\gamma_{home} \\\\ \\alpha_i &\\sim \\mathcal{N}(\\mu_\\alpha, \\sigma_\\alpha^2) \\\\ \\beta_j &\\sim \\mathcal{N}(\\mu_\\beta, \\sigma_\\beta^2) \\\\ \\mu_\\alpha, \\mu_\\beta &\\sim \\mathcal{N}(0, \\tau^2) \\\\ \\sigma_\\alpha, \\sigma_\\beta &\\sim \\text{Half-Cauchy}(0, 2.5) \\end{aligned}",
    "formula_name": "Bayesian Hierarchical Model (BHM) for Match Outcomes"
  },
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "$P(\\theta, \\phi | D) = \\frac{P(D | \\theta, \\phi) P(\\theta | \\phi) P(\\phi)}{P(D)}$",
    "formula_name": "Bayesian Hierarchical Model"
  }
]
```

## Divergences

```json
[
  {
    "field": "equation",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "\\begin{aligned}y_{ij}&\\sim\\text{poisson}(lambda_{ij})\\\\\\log(lambda_{ij})&=\\alpha_i+\\beta_j+\\gamma_{home}\\\\\\alpha_i&\\sim\\mathcal{n}(mu_\\alphasigma_\\alpha^2)\\\\\\beta_j&\\sim\\mathcal{n}(mu_\\betasigma_\\beta^2)\\\\mu_\\alphamu_\\beta&\\sim\\mathcal{n}(0\\tau^2)\\\\sigma_\\alphasigma_\\beta&\\sim\\text{half-cauchy}(02.5)\\end{aligned}",
      "google/gemini-2.5-flash": "$p(\\theta\\phi|d)=frac{p(d|\\theta\\phi)p(\\theta|\\phi)p(\\phi)}{p(d)}$"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha_i",
        "\\beta_j",
        "\\gamma_{home}",
        "lambda_{ij}",
        "sigma_\\alphasigma_\\beta",
        "y_{ij}"
      ],
      "google/gemini-2.5-flash": [
        "$\\phi$",
        "$\\theta_j$",
        "$d_j$",
        "$j$",
        "$p(\\phi)$",
        "$p(\\theta\\phi|d)$",
        "$p(\\theta|\\phi)$",
        "$p(d)$",
        "$p(d|\\theta\\phi)$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11749-010-0194-2",
        "authors",
        "baiog.",
        "bayesianhierarchicalmodelsforpredictingsoccermatches",
        "blangiardom.",
        "doi",
        "https://link.springer.com/article/10.1007/s11749-010-0194-2",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1201/9780429342312",
        "10.1201/b16018",
        "authors",
        "bayesiandataanalysis",
        "doi",
        "gelmana.carlinj.b.sternh.s.dunsond.b.vehtaria.&rubind.b.",
        "https://www.taylorfrancis.com/books/9780429342312",
        "https://www.taylorfrancis.com/books/9781439840955",
        "mcelreathr.",
        "statisticalrethinking:abayesiancoursewithexamplesinrandstan",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Lambda_A = 1.82 goals.",
      "google/gemini-2.5-flash": "The posterior distributions for each team's scoring rate $\\lambda_j$ will be estimated, along with the population hyperparameters $\\alpha$ and $\\beta$. Teams with less data will show 'shrinkage' of their individual rate estimates towards the overall population mean scoring rate, reflecting the borrowing of statistical strength across teams. For instance, Team 2's estimated rate will be higher than its raw observed rate of 0.6, pulled towards the league average."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


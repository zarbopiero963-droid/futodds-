# 65 — Bayesian Model

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
$P(\theta | D) = \frac{P(D | \theta) P(\theta)}{P(D)}$
$$

## Derivation

The Bayesian model is fundamentally derived from Bayes' Theorem, which describes the probability of an event, based on prior knowledge of conditions that might be related to the event. Let $\theta$ represent a hypothesis (or a set of parameters) and $D$ represent observed data. The theorem states:

1.  **Joint Probability:** The probability of both $D$ and $\theta$ occurring can be written in two ways:
    $P(D \cap \theta) = P(D | \theta) P(\theta)$ (probability of $D$ given $\theta$, times probability of $\theta$)
    $P(\theta \cap D) = P(\theta | D) P(D)$ (probability of $\theta$ given $D$, times probability of $D$)

2.  **Equating Joint Probabilities:** Since $P(D \cap \theta) = P(\theta \cap D)$, we can equate the two expressions:
    $P(D | \theta) P(\theta) = P(\theta | D) P(D)$

3.  **Rearranging for Posterior Probability:** To find the probability of the hypothesis given the data, $P(\theta | D)$, we rearrange the equation:
    $P(\theta | D) = \frac{P(D | \theta) P(\theta)}{P(D)}$

This equation forms the core of Bayesian inference. The term $P(D)$ in the denominator is the marginal likelihood or evidence, which can be expanded as an integral (for continuous $\theta$) or sum (for discrete $\theta$):
    $P(D) = \int P(D | \theta) P(\theta) d\theta$ (for continuous $\theta$)
    $P(D) = \sum_{\theta} P(D | \theta) P(\theta)$ (for discrete $\theta$)

This denominator acts as a normalizing constant, ensuring that the posterior probability integrates or sums to 1. In many practical applications, especially when comparing models, $P(D)$ is crucial. However, for parameter estimation within a single model, it is often treated as a constant, and the posterior is expressed as proportional to the likelihood times the prior: $P(\theta | D) \propto P(D | \theta) P(\theta)$.

## Variables

```json
[
  {
    "name": "$P(\\theta | D)$",
    "meaning": "Posterior probability of the hypothesis/parameters $\\theta$ given the observed data $D$. This is the updated belief after observing data.",
    "unit": "dimensionless"
  },
  {
    "name": "$P(D | \\theta)$",
    "meaning": "Likelihood of observing the data $D$ given the hypothesis/parameters $\\theta$. This quantifies how well the hypothesis explains the data.",
    "unit": "dimensionless (probability density)"
  },
  {
    "name": "$P(\\theta)$",
    "meaning": "Prior probability of the hypothesis/parameters $\\theta$. This represents the initial belief about $\\theta$ before observing any data.",
    "unit": "dimensionless (probability density)"
  },
  {
    "name": "$P(D)$",
    "meaning": "Marginal likelihood or evidence of the data $D$. This is the total probability of observing the data, averaged over all possible hypotheses/parameters $\\theta$. It acts as a normalizing constant.",
    "unit": "dimensionless (probability density)"
  }
]
```

## Theoretical algorithm

- 1.  **Define the Parameter Space:** Identify the parameters $\theta$ that need to be estimated or inferred.
- 2.  **Specify the Prior Distribution $P(\theta)$:** Choose a probability distribution that reflects prior knowledge or beliefs about $\theta$. This can be informative (based on previous studies or expert opinion) or non-informative (to let the data speak for itself).
- 3.  **Formulate the Likelihood Function $P(D | \theta)$:** Define a probability distribution that describes the probability of observing the data $D$ for any given value of $\theta$. This is often based on the assumed data-generating process (e.g., Bernoulli for binary outcomes, Poisson for counts, Normal for continuous measurements).
- 4.  **Collect Data $D$:** Gather the relevant observations.
- 5.  **Compute the Numerator:** Calculate the product of the likelihood and the prior: $P(D | \theta) P(\theta)$.
- 6.  **Compute the Marginal Likelihood $P(D)$ (Evidence):** Integrate (for continuous $\theta$) or sum (for discrete $\theta$) the numerator over all possible values of $\theta$: $P(D) = \int P(D | \theta) P(\theta) d\theta$. This step can be computationally intensive and is often approximated using methods like Markov Chain Monte Carlo (MCMC) or variational inference.
- 7.  **Calculate the Posterior Distribution $P(\theta | D)$:** Divide the numerator by the marginal likelihood: $P(\theta | D) = \frac{P(D | \theta) P(\theta)}{P(D)}$.
- 8.  **Perform Inference:** Use the posterior distribution to make inferences about $\theta$, such as calculating point estimates (e.g., posterior mean, median, mode), credible intervals, or making predictions.

## Numeric examples

```json
[
  {
    "setup": "Consider estimating the true probability of a home win, $p$, for a specific team. We observe 10 matches, and the team wins 7 of them. We want to update our belief about $p$. We choose a Beta(2,2) prior for $p$, which is a common weakly informative prior centered at 0.5.",
    "steps": "1.  **Parameter:** $\\theta = p$, the probability of a home win.\n2.  **Prior:** $P(p) \\sim \\text{Beta}(2,2)$. The PDF is $f(p) = \\frac{\\Gamma(2+2)}{\\Gamma(2)\\Gamma(2)} p^{2-1} (1-p)^{2-1} = 6 p (1-p)$ for $p \\in [0,1]$.\n3.  **Likelihood:** The data $D$ is 7 wins in 10 matches. This follows a Binomial distribution: $P(D | p) = P(X=7 | n=10, p) = \\binom{10}{7} p^7 (1-p)^{10-7} = 120 p^7 (1-p)^3$.\n4.  **Numerator (Likelihood \\times Prior):** $P(D | p) P(p) = 120 p^7 (1-p)^3 \\times 6 p (1-p) = 720 p^8 (1-p)^4$.\n5.  **Posterior (Proportional Form):** We recognize that $p^8 (1-p)^4$ is the kernel of a Beta distribution with parameters $\\alpha' = 8+1 = 9$ and $\\beta' = 4+1 = 5$. Therefore, the posterior distribution is $P(p | D) \\sim \\text{Beta}(9,5)$.\n6.  **Marginal Likelihood $P(D)$:** For a Beta-Binomial conjugate pair, the normalizing constant is $\\frac{\\Gamma(\\alpha' + \\beta')}{\\Gamma(\\alpha')\\Gamma(\\beta')} / \\frac{\\Gamma(\\alpha + \\beta)}{\\Gamma(\\alpha)\\Gamma(\\beta)} \\times \\binom{n}{k}$. More directly, it's $\\frac{\\Gamma(k+\\alpha)\\Gamma(n-k+\\beta)}{\\Gamma(\\alpha)\\Gamma(\\beta)} / \\frac{\\Gamma(n+\\alpha+\\beta)}{\\Gamma(\\alpha+\\beta)}$. In this case, $P(D) = \\frac{\\binom{10}{7} B(7+2, 10-7+2)}{B(2,2)} = \\frac{120 \\times B(9,5)}{B(2,2)} = \\frac{120 \\times \\frac{\\Gamma(9)\\Gamma(5)}{\\Gamma(14)}}{\\frac{\\Gamma(2)\\Gamma(2)}{\\Gamma(4)}} = \\frac{120 \\times \\frac{8!4!}{13!}}{\\frac{1!1!}{3!}} = \\frac{120 \\times \\frac{40320 \\times 24}{6227020800}}{1/6} \\approx 0.0000185 \\times 6 \\approx 0.000111$. This is the probability of observing 7 wins in 10 matches given the prior.\n7.  **Posterior Mean:** The expected value of $p$ under the posterior is $\\frac{\\alpha'}{\\alpha' + \\beta'} = \\frac{9}{9+5} = \\frac{9}{14}$.",
    "expected": "The posterior distribution for the probability of a home win $p$ is $\\text{Beta}(9,5)$. The posterior mean estimate for $p$ is approximately $0.643$. This updates the prior mean of $0.5$ (from Beta(2,2)) towards the observed sample proportion of $0.7$ (7 wins out of 10)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., Rubin, D. B.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/bia/1194160768", "doi": "10.1201/bia/1194160768", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b16018", "doi": "10.1201/b16018", "status": "pending_verification"}
- {"title": "https://www.taylorfrancis.com/books/9781439840955", "doi": "", "status": "pending_verification"}
- {"title": "Doing Bayesian Data Analysis: A Tutorial with R, JAGS, and Stan", "doi": "", "status": "pending_verification"}
- {"title": "Kruschke, J. K.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/C2011-0-06041-X", "doi": "10.1016/C2011-0-06041-X", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/book/9780124058880/doing-bayesian-data-analysis", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "$P(\\theta | D) = \\frac{P(D | \\theta) P(\\theta)}{P(D)}$",
    "formula_name": "Bayesian Model"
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
      "qwen/qwen3.7-flash": "p(\\theta\\midy)=frac{p(y\\mid\\theta)\\pi(\\theta)}{int_{\\theta}p(y\\mid\\theta')\\pi(\\theta')\\d\\theta'}",
      "google/gemini-2.5-flash": "$p(\\theta|d)=frac{p(d|\\theta)p(\\theta)}{p(d)}$"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\theta",
        "p(\\cdot)",
        "y"
      ],
      "google/gemini-2.5-flash": [
        "$p(\\theta)$",
        "$p(\\theta|d)$",
        "$p(d)$",
        "$p(d|\\theta)$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1201/bia/1194160768",
        "authors",
        "bayesiandataanalysis",
        "doi",
        "gelmana.carlinj.b.sternh.s.dunsond.b.vehtaria.rubind.b.",
        "https://doi.org/10.1201/bia/1194160768",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1016/c2011-0-06041-x",
        "10.1201/b16018",
        "authors",
        "bayesiandataanalysis",
        "doi",
        "doingbayesiandataanalysis:atutorialwithrjagsandstan",
        "gelmana.carlinj.b.sternh.s.dunsond.b.vehtaria.&rubind.b.",
        "https://www.sciencedirect.com/book/9780124058880/doing-bayesian-data-analysis",
        "https://www.taylorfrancis.com/books/9781439840955",
        "kruschkej.k.",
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
      "qwen/qwen3.7-flash": "Posterior mean = 8/(8+4) = 0.6667. 95% credible interval ≈ [0.412, 0.851].",
      "google/gemini-2.5-flash": "The posterior distribution for the probability of a home win $p$ is $\\text{Beta}(9,5)$. The posterior mean estimate for $p$ is approximately $0.643$. This updates the prior mean of $0.5$ (from Beta(2,2)) towards the observed sample proportion of $0.7$ (7 wins out of 10)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


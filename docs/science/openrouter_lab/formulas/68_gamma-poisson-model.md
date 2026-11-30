# 68 — Gamma-Poisson Model

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P(k | \alpha, \beta) &= \int_0^{\infty} P(k | \lambda) p(\lambda | \alpha, \beta) d\lambda \\ &= \int_0^{\infty} \left( \frac{\lambda^k e^{-\lambda}}{k!} \right) \left( \frac{\beta^{\alpha}}{\Gamma(\alpha)} \lambda^{\alpha-1} e^{-\beta\lambda} \right) d\lambda \\ &= \frac{\Gamma(k+\alpha)}{k! \Gamma(\alpha)} \left( \frac{\beta}{\beta+1} \right)^{\alpha} \left( \frac{1}{\beta+1} \right)^k \end{aligned}
$$

## Derivation

The Gamma-Poisson model, also known as the Negative Binomial distribution (NB) when parameterized in a specific way, arises from a hierarchical Bayesian construction. It models count data where the underlying rate parameter is itself uncertain and follows a Gamma distribution.

1.  **Poisson Likelihood:** We assume that the observed count $k$ (e.g., number of goals scored in a match) follows a Poisson distribution with rate parameter $\lambda$. The probability mass function (PMF) is:
    $$ P(k | \lambda) = \frac{\lambda^k e^{-\lambda}}{k!} \quad \text{for } k \in \{0, 1, 2, \dots\} $$ 
    Here, $\lambda$ represents the true underlying rate of events per unit time or per observation.

2.  **Gamma Prior for the Rate:** We assume that the rate parameter $\lambda$ is not fixed but is drawn from a Gamma distribution. The Gamma distribution is a conjugate prior for the Poisson likelihood, which simplifies the analytical derivation of the marginal likelihood and posterior. The probability density function (PDF) of the Gamma distribution is:
    $$ p(\lambda | \alpha, \beta) = \frac{\beta^{\alpha}}{\Gamma(\alpha)} \lambda^{\alpha-1} e^{-\beta\lambda} \quad \text{for } \lambda > 0 $$ 
    where $\alpha > 0$ is the shape parameter and $\beta > 0$ is the rate parameter (or inverse scale parameter).

3.  **Marginal Likelihood (Gamma-Poisson PMF):** To find the marginal probability of observing $k$ counts, we integrate the product of the Poisson likelihood and the Gamma prior over all possible values of $\lambda$:
    $$ P(k | \alpha, \beta) = \int_0^{\infty} P(k | \lambda) p(\lambda | \alpha, \beta) d\lambda $$ 
    Substitute the PMF and PDF:
    $$ P(k | \alpha, \beta) = \int_0^{\infty} \left( \frac{\lambda^k e^{-\lambda}}{k!} \right) \left( \frac{\beta^{\alpha}}{\Gamma(\alpha)} \lambda^{\alpha-1} e^{-\beta\lambda} \right) d\lambda $$ 
    Rearrange terms:
    $$ P(k | \alpha, \beta) = \frac{\beta^{\alpha}}{k! \Gamma(\alpha)} \int_0^{\infty} \lambda^{k+\alpha-1} e^{-(\beta+1)\lambda} d\lambda $$ 
    The integral is of the form $\int_0^{\infty} x^{a-1} e^{-bx} dx$, which is the definition of the Gamma function $\Gamma(a)/b^a$. Here, $a = k+\alpha$ and $b = \beta+1$. So, the integral evaluates to $\frac{\Gamma(k+\alpha)}{(\beta+1)^{k+\alpha}}$.

    Substitute this back:
    $$ P(k | \alpha, \beta) = \frac{\beta^{\alpha}}{k! \Gamma(\alpha)} \frac{\Gamma(k+\alpha)}{(\beta+1)^{k+\alpha}} $$ 
    This can be rewritten as:
    $$ P(k | \alpha, \beta) = \frac{\Gamma(k+\alpha)}{k! \Gamma(\alpha)} \left( \frac{\beta}{\beta+1} \right)^{\alpha} \left( \frac{1}{\beta+1} \right)^k $$ 
    This is the PMF of the Negative Binomial distribution, often parameterized as $NB(r, p)$ where $r=\alpha$ and $p = \frac{\beta}{\beta+1}$. The mean of this distribution is $E[k] = \frac{\alpha}{\beta}$ and the variance is $Var[k] = \frac{\alpha}{\beta^2}(\beta+1) = \frac{\alpha}{\beta} + \frac{\alpha}{\beta^2}$. This variance is greater than the mean, which is a key characteristic distinguishing it from the Poisson distribution (where mean equals variance), making it suitable for overdispersed count data.

## Variables

```json
[
  {
    "name": "$k$",
    "meaning": "Observed count of events (e.g., goals scored by a team)",
    "unit": "Dimensionless (integer)"
  },
  {
    "name": "$\\lambda$",
    "meaning": "True underlying rate parameter of the Poisson distribution",
    "unit": "Events per unit time/observation"
  },
  {
    "name": "$P(k | \\lambda)$",
    "meaning": "Probability mass function of the Poisson distribution",
    "unit": "Dimensionless"
  },
  {
    "name": "$p(\\lambda | \\alpha, \\beta)$",
    "meaning": "Probability density function of the Gamma distribution (prior for $\\lambda$)",
    "unit": "Dimensionless"
  },
  {
    "name": "$P(k | \\alpha, \\beta)$",
    "meaning": "Marginal probability mass function of the Gamma-Poisson (Negative Binomial) distribution",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1.  **Define the Likelihood:** Assume observed counts $k$ follow a Poisson distribution: $P(k | \lambda) = \frac{\lambda^k e^{-\lambda}}{k!}$.
- 2.  **Define the Prior:** Assume the Poisson rate parameter $\lambda$ follows a Gamma distribution: $p(\lambda | \alpha, \beta) = \frac{\beta^{\alpha}}{\Gamma(\alpha)} \lambda^{\alpha-1} e^{-\beta\lambda}$.
- 3.  **Specify Hyperparameters:** Choose values for $\alpha$ and $\beta$. These can be fixed based on prior knowledge, or estimated from historical data using methods like maximum likelihood estimation (MLE) or empirical Bayes.
- 4.  **Compute Marginal Probability:** Use the derived Gamma-Poisson (Negative Binomial) PMF to calculate the probability of observing $k$ counts given the hyperparameters $\alpha$ and $\beta$: $P(k | \alpha, \beta) = \frac{\Gamma(k+\alpha)}{k! \Gamma(\alpha)} \left( \frac{\beta}{\beta+1} \right)^{\alpha} \left( \frac{1}{\beta+1} \right)^k$.
- 5.  **Inference (Optional - Posterior):** If new data $k_{obs}$ is observed, the posterior distribution of $\lambda$ can be updated. Due to conjugacy, the posterior $p(\lambda | k_{obs}, \alpha, \beta)$ will also be a Gamma distribution with updated parameters $\alpha' = \alpha + k_{obs}$ and $\beta' = \beta + 1$. This allows for sequential updating of beliefs about $\lambda$ as new counts are observed.

## Numeric examples

```json
[
  {
    "setup": "Consider modeling the number of goals scored by a football team in a match. We use a Gamma-Poisson model with hyperparameters $\\alpha=1.5$ and $\\beta=2.0$. We want to calculate the probability of the team scoring exactly $k=0, 1, 2$ goals.",
    "steps": "The Gamma-Poisson PMF is $P(k | \\alpha, \\beta) = \\frac{\\Gamma(k+\\alpha)}{k! \\Gamma(\\alpha)} \\left( \\frac{\\beta}{\\beta+1} \\right)^{\\alpha} \\left( \\frac{1}{\\beta+1} \\right)^k$.\nGiven $\\alpha=1.5$, $\\beta=2.0$.\n\nFor $k=0$:\n$P(0 | 1.5, 2.0) = \\frac{\\Gamma(0+1.5)}{0! \\Gamma(1.5)} \\left( \\frac{2.0}{2.0+1} \\right)^{1.5} \\left( \\frac{1}{2.0+1} \\right)^0$\n$= \\frac{\\Gamma(1.5)}{1 \\cdot \\Gamma(1.5)} \\left( \\frac{2}{3} \\right)^{1.5} \\cdot 1$\n$= (2/3)^{1.5} \\approx 0.5443$\n\nFor $k=1$:\n$P(1 | 1.5, 2.0) = \\frac{\\Gamma(1+1.5)}{1! \\Gamma(1.5)} \\left( \\frac{2.0}{2.0+1} \\right)^{1.5} \\left( \\frac{1}{2.0+1} \\right)^1$\n$= \\frac{\\Gamma(2.5)}{1 \\cdot \\Gamma(1.5)} \\left( \\frac{2}{3} \\right)^{1.5} \\left( \\frac{1}{3} \\right)^1$\nUsing $\\Gamma(z+1) = z\\Gamma(z)$, we have $\\Gamma(2.5) = 1.5 \\Gamma(1.5)$.\n$= \\frac{1.5 \\Gamma(1.5)}{\\Gamma(1.5)} \\left( \\frac{2}{3} \\right)^{1.5} \\left( \\frac{1}{3} \\right)$\n$= 1.5 \\times 0.5443 \\times (1/3) \\approx 0.2721$\n\nFor $k=2$:\n$P(2 | 1.5, 2.0) = \\frac{\\Gamma(2+1.5)}{2! \\Gamma(1.5)} \\left( \\frac{2.0}{2.0+1} \\right)^{1.5} \\left( \\frac{1}{2.0+1} \\right)^2$\n$= \\frac{\\Gamma(3.5)}{2 \\cdot \\Gamma(1.5)} \\left( \\frac{2}{3} \\right)^{1.5} \\left( \\frac{1}{3} \\right)^2$\nUsing $\\Gamma(3.5) = 2.5 \\Gamma(2.5) = 2.5 \\times 1.5 \\Gamma(1.5) = 3.75 \\Gamma(1.5)$.\n$= \\frac{3.75 \\Gamma(1.5)}{2 \\cdot \\Gamma(1.5)} \\left( \\frac{2}{3} \\right)^{1.5} \\left( \\frac{1}{9} \\right)$\n$= 1.875 \\times 0.5443 \\times (1/9) \\approx 0.1134$",
    "expected": "The probabilities are approximately $P(k=0) \\approx 0.5443$, $P(k=1) \\approx 0.2721$, and $P(k=2) \\approx 0.1134$. The expected number of goals for this team is $E[k] = \\alpha/\\beta = 1.5/2.0 = 0.75$ goals per match."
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
- {"title": "10.1201/bid11425", "doi": "10.1201/bid11425", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.stat.columbia.edu/~gelman/book/", "doi": "", "status": "pending_verification"}
- {"title": "Andrew Gelman, John B. Carlin, Hal S. Stern, David B. Dunson, Aki Vehtari, Donald B. Rubin", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b16018", "doi": "10.1201/b16018", "status": "pending_verification"}
- {"title": "https://www.crcpress.com/Bayesian-Data-Analysis-Third-Edition/Gelman-Carlin-Stern-Dunson-Vehtari-Rubin/p/book/9781439840955", "doi": "", "status": "pending_verification"}
- {"title": "The Negative Binomial Distribution", "doi": "", "status": "pending_verification"}
- {"title": "J. B. Douglas", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4612-6047-1_1", "doi": "10.1007/978-1-4612-6047-1_1", "status": "pending_verification"}
- {"title": "Modeling Football Outcomes Using the Poisson Distribution", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347354", "doi": "10.2307/2347354", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2347354", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P(k | \\alpha, \\beta) &= \\int_0^{\\infty} P(k | \\lambda) p(\\lambda | \\alpha, \\beta) d\\lambda \\\\ &= \\int_0^{\\infty} \\left( \\frac{\\lambda^k e^{-\\lambda}}{k!} \\right) \\left( \\frac{\\beta^{\\alpha}}{\\Gamma(\\alpha)} \\lambda^{\\alpha-1} e^{-\\beta\\lambda} \\right) d\\lambda \\\\ &= \\frac{\\Gamma(k+\\alpha)}{k! \\Gamma(\\alpha)} \\left( \\frac{\\beta}{\\beta+1} \\right)^{\\alpha} \\left( \\frac{1}{\\beta+1} \\right)^k \\end{aligned}",
    "formula_name": "Gamma-Poisson Model"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}\\text{likelihood:}&p(x|lambda)=frac{lambda^xe^{-lambda}}{x!}\\quadx\\in\\{012\\dots\\}\\\\\\text{prior:}&lambda\\sim\\text{gamma}(\\alpha\\beta)\\quadp(lambda)=frac{\\beta^\\alpha}{\\gamma(\\alpha)}lambda^{\\alpha-1}e^{-\\betalambda}\\\\\\text{posterior:}&lambda|x\\sim\\text{gamma}(\\alpha+x\\beta+1)\\\\\\text{predictivedistribution:}&p(x_{new})=int_0^\\inftyp(x_{new}|lambda)p(lambda|x)dlambda=frac{\\gamma(\\alpha+x+k)}{k!\\gamma(\\alpha+x)}(frac{\\beta+1}{\\beta+2})^{\\alpha+x}(frac{1}{\\beta+2})^k\\end{aligned}",
      "google/gemini-2.5-flash": "\\begin{aligned}p(k|\\alpha\\beta)&=int_0^{\\infty}p(k|lambda)p(lambda|\\alpha\\beta)dlambda\\\\&=int_0^{\\infty}(frac{lambda^ke^{-lambda}}{k!})(frac{\\beta^{\\alpha}}{\\gamma(\\alpha)}lambda^{\\alpha-1}e^{-\\betalambda})dlambda\\\\&=frac{\\gamma(k+\\alpha)}{k!\\gamma(\\alpha)}(frac{\\beta}{\\beta+1})^{\\alpha}(frac{1}{\\beta+1})^k\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda",
        "x",
        "α",
        "β"
      ],
      "google/gemini-2.5-flash": [
        "$k$",
        "$lambda$",
        "$p(k|\\alpha\\beta)$",
        "$p(k|lambda)$",
        "$p(lambda|\\alpha\\beta)$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1201/bid11425",
        "authors",
        "bayesiandataanalysis",
        "doi",
        "gelmana.carlinj.b.sternh.s.dunsond.b.vehtaria.&rubind.b.",
        "https://www.stat.columbia.edu/~gelman/book/",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-1-4612-6047-1_1",
        "10.1201/b16018",
        "10.2307/2347354",
        "andrewgelmanjohnb.carlinhals.sterndavidb.dunsonakivehtaridonaldb.rubin",
        "authors",
        "bayesiandataanalysis",
        "doi",
        "https://link.springer.com/chapter/10.1007/978-1-4612-6047-1_1",
        "https://www.crcpress.com/bayesian-data-analysis-third-edition/gelman-carlin-stern-dunson-vehtari-rubin/p/book/9781439840955",
        "https://www.jstor.org/stable/2347354",
        "j.b.douglas",
        "maherm.j.",
        "modelingfootballoutcomesusingthepoissondistribution",
        "thenegativebinomialdistribution",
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
      "qwen/qwen3.7-flash": "Posterior mean shifts from 1.5 to 1.67. Variance decreases from $3/4=0.75$ to $5/9 \\approx 0.56$, indicating increased confidence.",
      "google/gemini-2.5-flash": "The probabilities are approximately $P(k=0) \\approx 0.5443$, $P(k=1) \\approx 0.2721$, and $P(k=2) \\approx 0.1134$. The expected number of goals for this team is $E[k] = \\alpha/\\beta = 1.5/2.0 = 0.75$ goals per match."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


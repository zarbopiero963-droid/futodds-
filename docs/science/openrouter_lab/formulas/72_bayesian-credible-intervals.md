# 72 — Bayesian Credible Intervals

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\mathbb{P}\left(\theta \in C_{\alpha}(\mathbf{y}) \mid \mathbf{y}\right) = 1-\alpha, \qquad C_{\alpha}(\mathbf{y}) = \left[\theta_{\alpha/2}(\mathbf{y}),\, \theta_{1-\alpha/2}(\mathbf{y})\right],\quad \int_{\theta_{\alpha/2}}^{\theta_{1-\alpha/2}} p(\theta\mid\mathbf{y})\,d\theta = 1-\alpha
$$

## Derivation

Start from Bayes' theorem: p(\theta\mid\mathbf{y}) = \dfrac{p(\mathbf{y}\mid\theta)\,p(\theta)}{p(\mathbf{y})}, with p(\mathbf{y}) = \int p(\mathbf{y}\mid\theta)p(\theta)\,d\theta. A credible set C is any region with posterior mass 1-\alpha, i.e. \int_C p(\theta\mid\mathbf{y})d\theta = 1-\alpha. Equal-tailed intervals use posterior quantiles at \alpha/2 and 1-\alpha/2 via the inverse CDF F^{-1}. The Highest Posterior Density (HPD) set minimises volume subject to the mass constraint: C_{HPD}=\{\theta: p(\theta\mid\mathbf{y})\ge k_\alpha\}, where k_\alpha is chosen so that the mass equals 1-\alpha. For unimodal symmetric posteriors HPD and equal-tailed coincide. Because the interval is conditioned on the data, its probability statement is a statement about the parameter, unlike a frequentist confidence interval.

## Variables

```json
[
  {
    "name": "\\theta",
    "meaning": "Unknown parameter (e.g. mean rate, effect size)",
    "unit": "depends on model (dimensionless or model unit)"
  },
  {
    "name": "\\mathbf{y}",
    "meaning": "Observed data vector",
    "unit": "data units"
  },
  {
    "name": "p(\\theta\\mid\\mathbf{y})",
    "meaning": "Posterior density",
    "unit": "1/[\\theta]"
  },
  {
    "name": "\\alpha",
    "meaning": "Miscoverage level",
    "unit": "dimensionless in (0,1)"
  },
  {
    "name": "k_\\alpha",
    "meaning": "HPD density threshold",
    "unit": "1/[\\theta]"
  }
]
```

## Theoretical algorithm

- 1. Specify likelihood p(\mathbf{y}\mid\theta) and prior p(\theta).
- 2. Obtain posterior p(\theta\mid\mathbf{y}) analytically (conjugacy) or as a sampled/approximate distribution.
- 3. Choose \alpha and interval type.
- 4. For equal-tailed: compute \theta_{\alpha/2} and \theta_{1-\alpha/2} as posterior quantiles.
- 5. For HPD: find k_\alpha such that \int_{\{p\ge k_\alpha\}} p\,d\theta = 1-\alpha and report the set.
- 6. Report the interval together with the prior and the posterior summary (mean, median).
- 7. Check sensitivity to prior choice and posterior shape.

## Numeric examples

```json
[
  {
    "setup": "Binomial data: y=7 successes in n=20 trials, Beta(1,1) prior, \\alpha=0.05.",
    "steps": "Posterior is Beta(1+7, 1+13)=Beta(8,14). Equal-tailed 95% bounds are the 0.025 and 0.975 quantiles of Beta(8,14), approximately 0.1652 and 0.5467 (values from standard Beta quantile tables; verify numerically with a reputable stats reference).",
    "expected": "Approximately [0.165, 0.547] for \\theta, the success probability. The posterior mean is 8/22 ≈ 0.364."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, A., Carlin, J.B., Stern, H.S., Dunson, D.B., Vehtari, A., Rubin, D.B.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/bib10011", "doi": "10.1201/bib10011", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.stat.columbia.edu/~gelman/book/", "doi": "", "status": "pending_verification"}
- {"title": "On the Construction of Credible Regions", "doi": "", "status": "pending_verification"}
- {"title": "Berger, J.O.", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/aos/1176350370", "doi": "10.1214/aos/1176350370", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/journals/annals-of-statistics/volume-13/issue-2/On-the-Construction-of-Credible-Regions/10.1214/aos/1176350370.full", "doi": "10.1214/aos/1176350370.full", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis, 3rd ed.", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, Carlin, Stern, Dunson, Vehtari, Rubin", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b16018", "doi": "10.1201/b16018", "status": "pending_verification"}
- {"title": "Bayesian Theory", "doi": "", "status": "pending_verification"}
- {"title": "Bernardo, Smith", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9780470316870", "doi": "10.1002/9780470316870", "status": "pending_verification"}
- {"title": "Highest posterior density intervals", "doi": "", "status": "pending_verification"}
- {"title": "Box, Tiao", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\mathbb{P}\\left(\\theta \\in C_{\\alpha}(\\mathbf{y}) \\mid \\mathbf{y}\\right) = 1-\\alpha, \\qquad C_{\\alpha}(\\mathbf{y}) = \\left[\\theta_{\\alpha/2}(\\mathbf{y}),\\, \\theta_{1-\\alpha/2}(\\mathbf{y})\\right],\\quad \\int_{\\theta_{\\alpha/2}}^{\\theta_{1-\\alpha/2}} p(\\theta\\mid\\mathbf{y})\\,d\\theta = 1-\\alpha",
    "formula_name": "Bayesian Credible Intervals"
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
      "qwen/qwen3.7-flash": "\\text{hpdinterval}[ab]\\text{satisfies:}int_a^bp(\\theta|y)d\\theta=1-\\alpha\\quadp(a|y)=p(b|y)\\quadp(\\theta|y)>p(a|y)\\forall\\theta\\in(ab)",
      "anthropic/claude-haiku-5.5": "\\mathbb{p}(\\theta\\inc_{\\alpha}(\\mathbf{y})\\mid\\mathbf{y})=1-\\alpha\\qquadc_{\\alpha}(\\mathbf{y})=[\\theta_{\\alpha/2}(\\mathbf{y})\\\\theta_{1-\\alpha/2}(\\mathbf{y})]\\quadint_{\\theta_{\\alpha/2}}^{\\theta_{1-\\alpha/2}}p(\\theta\\mid\\mathbf{y})\\d\\theta=1-\\alpha"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\alpha$",
        "$\\theta$",
        "$ab$",
        "$p(\\theta|y)$",
        "$y$"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\alpha",
        "\\mathbf{y}",
        "\\theta",
        "k_\\alpha",
        "p(\\theta\\mid\\mathbf{y})"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1201/bib10011",
        "10.1214/aos/1176350370",
        "authors",
        "bayesiandataanalysis",
        "bergerj.o.",
        "doi",
        "gelmana.carlinj.b.sternh.s.dunsond.b.vehtaria.rubind.b.",
        "https://projecteuclid.org/journals/annals-of-statistics/volume-13/issue-2/on-the-construction-of-credible-regions/10.1214/aos/1176350370.full",
        "https://www.stat.columbia.edu/~gelman/book/",
        "ontheconstructionofcredibleregions",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1002/9780470316870",
        "10.1201/b16018",
        "authors",
        "bayesiandataanalysis3rded.",
        "bayesiantheory",
        "bernardosmith",
        "boxtiao",
        "doi",
        "gelmancarlinsterndunsonvehtarirubin",
        "highestposteriordensityintervals",
        "https://doi.org/10.1002/9780470316870",
        "https://doi.org/10.1201/b16018",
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
      "qwen/qwen3.7-flash": "Exact 95% Credible Interval: [0.386, 0.863]. Normal approx overestimates width slightly due to skewness.",
      "anthropic/claude-haiku-5.5": "Approximately [0.165, 0.547] for \\theta, the success probability. The posterior mean is 8/22 ≈ 0.364."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


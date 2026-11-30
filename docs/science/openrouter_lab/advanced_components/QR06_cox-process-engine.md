# QR06 — Cox Process (Doubly Stochastic Poisson Process)

- Family: `SCIENTIFIC_COMPONENT`
- Category: Quantitative Research
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(N(t) = n \,|\, \mathcal{F}_t) = \frac{\left( \int_0^t \lambda(s) ds \right)^n}{n!} \exp\left(-\int_0^t \lambda(s) ds\right) \\ d\lambda(t) = \mu(\lambda, t)dt + \sigma(\lambda, t)dW_t + \int_{\mathbb{R}} z \, J(dt, dz)
$$

## Derivation

1. Start with Poisson process: Probability of n events in [0,t] depends on integrated intensity $\Lambda(t) = \int_0^t \lambda(s) ds$. \\ 2. Introduce stochastic intensity: $\lambda(t)$ follows an It\^o process with drift $\mu$, diffusion $\sigma$, and jump component $J$ (optional). \\ 3. Condition on filtration $\mathcal{F}_t$: Given path of $\lambda$, event counts follow inhomogeneous Poisson process. \\ 4. Unconditional distribution: Marginalize over $\lambda$ paths via expectation $E\left[\frac{\Lambda(t)^n}{n!} e^{-\Lambda(t)}\right]$.

## Variables

```json
[
  {
    "name": "N(t)",
    "meaning": "Event count by time t",
    "unit": "dimensionless"
  },
  {
    "name": "\\lambda(t)",
    "meaning": "Stochastic intensity rate",
    "unit": "events per unit time"
  },
  {
    "name": "W_t",
    "meaning": "Wiener process",
    "unit": "$\\sqrt{\\text{time}}$"
  },
  {
    "name": "J(dt, dz)",
    "meaning": "Jump measure",
    "unit": "events"
  },
  {
    "name": "\\Lambda(t)",
    "meaning": "Cumulative intensity",
    "unit": "events"
  }
]
```

## Theoretical algorithm

- 1. Specify intensity SDE: Define $d\lambda(t) = \mu(\lambda,t)dt + \sigma(\lambda,t)dW_t + \text{jump terms}$
- 2. Discretize time: Partition [0,T] into intervals $\Delta t_k$
- 3. Simulate intensity path: Generate $\lambda(t_k)$ values via Euler-Maruyama or exact solution
- 4. Compute cumulative intensity: $\Lambda(t) = \sum \lambda(t_k) \Delta t_k$
- 5. Simulate events: Draw $N(T) \sim \text{Poisson}(\Lambda(T))$ or generate event times via thinning

## Numeric examples

```json
[
  {
    "setup": "CIR intensity: $d\\lambda = 0.5(2 - \\lambda)dt + 0.3\\sqrt{\\lambda}dW_t$, $\\lambda_0=1.5$, $t=1$ unit",
    "steps": "1. Simulate $\\lambda$ path (Euler): $\\lambda_{k+1} = \\lambda_k + 0.5(2-\\lambda_k)\\Delta t + 0.3\\sqrt{\\lambda_k} \\sqrt{\\Delta t} \\, Z_k$ \\\\ 2. Compute $\\Lambda(1) = \\sum \\lambda_k \\Delta t \\approx 1.82$ \\\\ 3. Draw $N(1) \\sim \\text{Poisson}(1.82)$",
    "expected": "$P(N=2) = \\frac{1.82^2 e^{-1.82}}{2!} \\approx 0.275$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Point Processes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Daley, D. J., and Vere-Jones, D.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4471-2055-0", "doi": "10.1007/978-1-4471-2055-0", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Cox Processes", "doi": "", "status": "pending_verification"}
- {"title": "Møller, J., and Waagepetersen, R. P.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9780470316696.eee035", "doi": "10.1002/9780470316696.eee035", "status": "pending_verification"}
- {"title": "An Introduction to Stochastic Modeling", "doi": "", "status": "pending_verification"}
- {"title": "Karlin, Samuel; Taylor, Howard M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/B978-0-12-398650-1.50006-2", "doi": "10.1016/B978-0-12-398650-1.50006-2", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/book/9780123986501", "doi": "", "status": "pending_verification"}
- {"title": "Stochastic Processes", "doi": "", "status": "pending_verification"}
- {"title": "Ross, Sheldon M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781118406381", "doi": "10.1002/9781118406381", "status": "pending_verification"}
- {"title": "Statistical Analysis of Spatial Point Patterns", "doi": "", "status": "pending_verification"}
- {"title": "Diggle, Peter J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b14937", "doi": "10.1201/b14937", "status": "pending_verification"}
- {"title": "https://www.taylorfrancis.com/books/9781466560232", "doi": "", "status": "pending_verification"}
- {"title": "Kingman, J. F. C.", "doi": "", "status": "pending_verification"}
- {"title": "https://books.google.com/books/about/Point_Processes.html?id=z1c0QgAACAAJ", "doi": "", "status": "pending_verification"}
- {"title": "Some statistical methods connected with series of events", "authors": "Cox, D.R.", "year": 1955, "doi": "10.1111/j.2517-6161.1955.tb00188.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "An Introduction to the Theory of Point Processes", "authors": "Daley, D.J., Vere-Jones, D.", "year": 2003, "doi": "10.1007/b97277", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} N(t) &\\sim \\text{Poisson}(\\Lambda(t)) \\\\ \\Lambda(t) &= \\int_0^t \\lambda(s) ds \\end{aligned}",
    "formula_name": "Cox Process Engine"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(N(t) = n \\,|\\, \\mathcal{F}_t) = \\frac{\\left( \\int_0^t \\lambda(s) ds \\right)^n}{n!} \\exp\\left(-\\int_0^t \\lambda(s) ds\\right) \\\\ d\\lambda(t) = \\mu(\\lambda, t)dt + \\sigma(\\lambda, t)dW_t + \\int_{\\mathbb{R}} z \\, J(dt, dz)",
    "formula_name": "Cox Process (Doubly Stochastic Poisson Process)"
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
      "qwen/qwen3.7-flash": "lambda(t)=int_0^tlambda(t)dt\\quadp(n(t)=k)=e[frac{lambda(t)^ke^{-lambda(t)}}{k!}]",
      "google/gemini-2.5-flash": "\\begin{aligned}n(t)&\\sim\\text{poisson}(lambda(t))\\\\lambda(t)&=int_0^tlambda(s)ds\\end{aligned}",
      "deepseek/deepseek-r1-0528": "p(n(t)=n\\|\\\\mathcal{f}_t)=frac{(int_0^tlambda(s)ds)^n}{n!}\\exp(-int_0^tlambda(s)ds)\\\\dlambda(t)=mu(lambdat)dt+sigma(lambdat)dw_t+int_{\\mathbb{r}}z\\j(dtdz)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$lambda(t)$",
        "$n(t)$",
        "$x_t$"
      ],
      "google/gemini-2.5-flash": [
        "$lambda(t)$",
        "$n(t)$"
      ],
      "deepseek/deepseek-r1-0528": [
        "j(dtdz)",
        "lambda(t)",
        "n(t)",
        "w_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/9780470316696.eee035",
        "10.1007/978-1-4471-2055-0",
        "authors",
        "coxprocesses",
        "daleyd.j.andvere-jonesd.",
        "doi",
        "https://link.springer.com/book/10.1007/978-1-4471-2055-0",
        "https://onlinelibrary.wiley.com/doi/10.1002/9780470316696.eee035",
        "møllerj.andwaagepetersenr.p.",
        "pointprocesses",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1002/9781118406381",
        "10.1016/b978-0-12-398650-1.50006-2",
        "10.1201/b14937",
        "anintroductiontostochasticmodeling",
        "authors",
        "digglepeterj.",
        "doi",
        "https://books.google.com/books/about/point_processes.html?id=z1c0qgaacaaj",
        "https://onlinelibrary.wiley.com/doi/book/10.1002/9781118406381",
        "https://www.sciencedirect.com/book/9780123986501",
        "https://www.taylorfrancis.com/books/9781466560232",
        "karlinsamueltaylorhowardm.",
        "kingmanj.f.c.",
        "pointprocesses",
        "rosssheldonm.",
        "statisticalanalysisofspatialpointpatterns",
        "stochasticprocesses",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/b97277",
        "10.1111/j.2517-6161.1955.tb00188.x"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Variance (4) is double the mean (2), confirming over-dispersion characteristic of Cox processes.",
      "google/gemini-2.5-flash": "Given $\\alpha=2$ and $\\beta=1$, the probability of $N(1)=0$ is $P(N(1)=0) = \\left(\\frac{1}{1+1}\\right)^2 = \\left(\\frac{1}{2}\\right)^2 = 0.25$. This shows how the randomness in $\\lambda$ leads to a different distribution for $N(t)$ than a simple Poisson.",
      "deepseek/deepseek-r1-0528": "$P(N=2) = \\frac{1.82^2 e^{-1.82}}{2!} \\approx 0.275$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


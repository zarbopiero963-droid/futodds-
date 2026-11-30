# PB16 — Generalized Extreme Value Distribution (Block Maxima Approach)

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
G(z) = \exp\left\{-\left[1 + \xi\left(\frac{z - \mu}{\sigma}\right)\right]^{-1/\xi}\right\} \text{ for } 1 + \xi(z - \mu)/\sigma > 0
$$

## Derivation

Derived from the Fisher-Tippett-Gnedenko theorem: Under i.i.d. assumptions, normalized maxima of random samples converge in distribution to GEV. The cumulative distribution function (CDF) combines Fréchet ($\xi>0$), Gumbel ($\xi\to0$), and Weibull ($\xi<0$) families via the von Mises parameterization.

## Variables

```json
[
  {
    "name": "$z$",
    "meaning": "Extreme value (e.g., maximum goals in a block)",
    "unit": "Context-dependent (e.g., goals)"
  },
  {
    "name": "$\\mu$",
    "meaning": "Location parameter",
    "unit": "Same as $z$"
  },
  {
    "name": "$\\sigma$",
    "meaning": "Scale parameter ($\\sigma>0$)",
    "unit": "Same as $z$"
  },
  {
    "name": "$\\xi$",
    "meaning": "Shape parameter (tail index)",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Partition data into $m$ blocks (e.g., seasons), extract maximum $z_i$ per block
- 2. Estimate $\mu,\sigma,\xi$ via Maximum Likelihood: $\argmax\sum_{i=1}^m \log g(z_i;\mu,\sigma,\xi)$ where $g$ is GEV density
- 3. Compute return level $z_p$ for exceedance probability $p$: $z_p = \mu - \frac{\sigma}{\xi}\left[1 - (-\ln(1-p))^{-\xi}\right]$ ($\xi \neq 0$)
- 4. Validate with probability plots or likelihood ratio tests

## Numeric examples

```json
[
  {
    "setup": "40 seasons of max goals per match; $\\mu=4.5$, $\\sigma=1.2$, $\\xi=0.1$",
    "steps": "$P(Z > 10) = 1 - G(10) = 1 - \\exp\\left\\{-[1 + 0.1\\frac{10-4.5}{1.2}]^{-10}\\right\\}$; $t = 1 + 0.1\\times4.583 = 1.4583$; $G(10) = \\exp\\{-1.4583^{-10}\\} \\approx \\exp\\{-0.0117\\} = 0.9883$",
    "expected": "$P(\\text{exceedance}) = 0.0117$ (1.17%)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Extremes and Applications", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Embrechts, Paul", "doi": "", "status": "pending_verification"}
- {"title": "Kluppelberg, Claudia", "doi": "", "status": "pending_verification"}
- {"title": "Mikosch, Thomas", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-0348-9005-6", "doi": "10.1007/978-3-0348-9005-6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Extremal Events for Insurance and Finance", "doi": "", "status": "pending_verification"}
- {"title": "Kotz, Stan", "doi": "", "status": "pending_verification"}
- {"title": "Tulsky, Samuel N.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-18010-2", "doi": "10.1007/978-3-642-18010-2", "status": "pending_verification"}
- {"title": "Modelling extremal events for insurance and finance", "authors": "Paul Embrechts, Claudia Klüppelberg, Thomas Mikosch", "year": 1997, "doi": "10.1007/978-1-4757-3034-1", "url": "https://doi.org/10.1007/978-1-4757-3034-1", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Statistics of Extremes: Theory and Applications", "authors": "Laurens de Haan, Ana Ferreira", "year": 2006, "doi": "10.1007/0-8176-4573-9", "url": "https://doi.org/10.1007/0-8176-4573-9", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "An introduction to statistical modeling of extreme values", "authors": "Stuart Coles", "year": 2001, "doi": "10.1007/978-1-4471-3675-0", "url": "https://doi.org/10.1007/978-1-4471-3675-0", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Nonstationary modelling of extreme events: application to flood frequency analysis", "authors": "G. A. Young, H. R. Hamed", "year": 2006, "doi": "", "url": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "An Introduction to Statistical Modeling of Extreme Values", "doi": "", "status": "pending_verification"}
- {"title": "Coles, S.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Extremal Events for Insurance and Finance", "doi": "", "status": "pending_verification"}
- {"title": "Embrechts, P., Klüppelberg, C., Mikosch, T.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-33483-2", "doi": "10.1007/978-3-642-33483-2", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Given exceedances } y_t = X_t - u(t) > 0, \\; y_t \\sim \\mathrm{GPD}(\\xi(t),\\sigma(t)) \\\\ f(y_t;\\xi(t),\\sigma(t)) = \\frac{1}{\\sigma(t)}\\left(1+\\xi(t)\\frac{y_t}{\\sigma(t)}\\right)^{-1-1/\\xi(t)}, \\; \\text{for } 1+\\xi(t)\\frac{y_t}{\\sigma(t)}>0. \\\\ \\text{Time-dependent threshold } u(t)=u_0 + \\beta_u^{\\top} z_t. \\\\ \\xi(t)=\\xi_0 + \\beta_{\\xi}^{\\top} w_t, \\quad \\log\\sigma(t)=\\log\\sigma_0 + \\beta_{\\sigma}^{\\top} q_t. \\\\ \\Lambda(t_1,t_2) = \\int_{t_1}^{t_2} \\lambda(s)\\,ds, \\quad \\lambda(t)=\\lambda_0\\exp(\\beta_\\lambda^{\\top} r_t) \\quad\\text{(exceedance rate)}. \\\\ \\text{Return level } z_p(t) = u(t) + \\frac{\\sigma(t)}{\\xi(t)}\\left[(p^{-1/\\lambda(t)})^{\\xi(t)}-1\\right], \\; \\text{for } \\xi(t)\\neq 0, \\; p\\in(0,1).",
    "formula_name": "Extreme Value Peaks-Over-Threshold (POT) Probabilistic Engine with Time-Dependent Nonstationary GPD"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "G(z) = \\exp\\left\\{-\\left[1 + \\xi\\left(\\frac{z - \\mu}{\\sigma}\\right)\\right]^{-1/\\xi}\\right\\} \\text{ for } 1 + \\xi(z - \\mu)/\\sigma > 0",
    "formula_name": "Generalized Extreme Value Distribution (Block Maxima Approach)"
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
      "qwen/qwen3.7-flash": "f_x(x)\\approx\\exp(-[1+\\xi(frac{x-mu}{sigma})]^{-1/\\xi})\\quad\\text{for}1+\\xifrac{x-mu}{sigma}>0",
      "openai/gpt-5-mini": "\\text{givenexceedances}y_t=x_t-u(t)>0\\y_t\\sim\\mathrm{gpd}(\\xi(t)sigma(t))\\\\f(y_t\\xi(t)sigma(t))=frac{1}{sigma(t)}(1+\\xi(t)frac{y_t}{sigma(t)})^{-1-1/\\xi(t)}\\\\text{for}1+\\xi(t)frac{y_t}{sigma(t)}>0.\\\\\\text{time-dependentthreshold}u(t)=u_0+\\beta_u^{\\top}z_t.\\\\\\xi(t)=\\xi_0+\\beta_{\\xi}^{\\top}w_t\\quad\\logsigma(t)=\\logsigma_0+\\beta_{sigma}^{\\top}q_t.\\\\lambda(t_1t_2)=int_{t_1}^{t_2}lambda(s)\\ds\\quadlambda(t)=lambda_0\\exp(\\beta_lambda^{\\top}r_t)\\quad\\text{(exceedancerate)}.\\\\\\text{returnlevel}z_p(t)=u(t)+frac{sigma(t)}{\\xi(t)}[(p^{-1/lambda(t)})^{\\xi(t)}-1]\\\\text{for}\\xi(t)\\neq0\\p\\in(01).",
      "deepseek/deepseek-r1-0528": "g(z)=\\exp\\{-[1+\\xi(frac{z-mu}{sigma})]^{-1/\\xi}\\}\\text{for}1+\\xi(z-mu)/sigma>0"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\xi$",
        "$mu$",
        "$sigma$",
        "$x$"
      ],
      "openai/gpt-5-mini": [
        "\\xi(t)",
        "lambda(t)",
        "sigma(t)",
        "t",
        "u(t)",
        "x_t",
        "y_t",
        "z_p(t)"
      ],
      "deepseek/deepseek-r1-0528": [
        "$\\xi$",
        "$mu$",
        "$sigma$",
        "$z$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-0348-9005-6",
        "10.1007/978-3-642-18010-2",
        "authors",
        "doi",
        "embrechtspaul",
        "https://doi.org/10.1007/978-3-0348-9005-6",
        "https://doi.org/10.1007/978-3-642-18010-2",
        "kluppelbergclaudia",
        "kotzstan",
        "mikoschthomas",
        "modelingextremaleventsforinsuranceandfinance",
        "statisticalextremesandapplications",
        "title",
        "tulskysamueln.",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/0-8176-4573-9",
        "10.1007/978-1-4471-3675-0",
        "10.1007/978-1-4757-3034-1",
        "nonstationarymodellingofextremeevents:applicationtofloodfrequencyanalysis"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/978-1-4471-3675-0",
        "10.1007/978-3-642-33483-2",
        "anintroductiontostatisticalmodelingofextremevalues",
        "authors",
        "coless.",
        "doi",
        "embrechtsp.klüppelbergc.mikoscht.",
        "modellingextremaleventsforinsuranceandfinance",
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
      "qwen/qwen3.7-flash": "100-year return level ~24.62 meters",
      "openai/gpt-5-mini": "Approximately a 4.7% daily move as the 1-in-100-day return level given these parameter estimates; demonstrates composition of rate and GPD.",
      "deepseek/deepseek-r1-0528": "$P(\\text{exceedance}) = 0.0117$ (1.17%)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


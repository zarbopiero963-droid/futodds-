# QR13 — Generalized Extreme Value Distribution (GEV)

- Family: `SCIENTIFIC_COMPONENT`
- Category: Quantitative Research
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
G(z; \mu, \sigma, \xi) = \exp \left\{ -\left[1 + \xi\left(\frac{z - \mu}{\sigma}\right)\right]^{-1/\xi} \right\} \quad \text{for} \quad 1 + \xi\left(\frac{z - \mu}{\sigma}\right) > 0
$$

## Derivation

The GEV arises from the Fisher-Tippett-Gnedenko theorem: For i.i.d. random variables $X_1, X_2, \dots, X_n$, the normalized maximum $M_n = \frac{\max(X_1,\dots,X_n) - b_n}{a_n}$ converges in distribution to GEV as $n \to \infty$. The cumulative distribution function is derived by solving the stability equation $G^t(z) = G(a_t z + b_t)$ for extreme value distributions.

## Variables

```json
[
  {
    "name": "z",
    "meaning": "Extreme value of interest",
    "unit": "Dimensionless (normalized)"
  },
  {
    "name": "\\mu",
    "meaning": "Location parameter",
    "unit": "Same as data"
  },
  {
    "name": "\\sigma",
    "meaning": "Scale parameter",
    "unit": "Same as data (\\sigma > 0)"
  },
  {
    "name": "\\xi",
    "meaning": "Shape parameter (tail index)",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Collect block maxima (e.g., max goals per match segment)
- 2. Estimate parameters (\mu, \sigma, \xi) via maximum likelihood: $\mathcal{L}(\mu,\sigma,\xi) = \prod_{i=1}^n g(z_i;\mu,\sigma,\xi)$ where $g$ is GEV density
- 3. Compute return levels: $z_p = \mu - \frac{\sigma}{\xi}\left[1 - (-\ln(1-p))^{-\xi}\right]$ for return period $1/p$
- 4. Validate with probability plots (QQ-plots of GEV quantiles)

## Numeric examples

```json
[
  {
    "setup": "Estimate 99th percentile of max goals in 15-min segments: \\mu=0.5, \\sigma=0.2, \\xi=0.1, p=0.01",
    "steps": "$z_{0.01} = 0.5 - \\frac{0.2}{0.1}\\left[1 - (-\\ln(0.99))^{-0.1}\\right] = 0.5 - 2[1 - (0.01005)^{-0.1}] = 2.82$",
    "expected": "Return level = 2.82 goals/15-min (once per 100 segments)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Inference for the Generalized Pareto Distribution", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Reiss, R.-D., Thomas, M.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-540-71597-6", "doi": "10.1007/978-3-540-71597-6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Review of Extreme Value Theory with Financial Applications", "doi": "", "status": "pending_verification"}
- {"title": "McNeil, A. J., Frey, R., Embrechts, P.", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9781139524598", "doi": "10.1017/CBO9781139524598", "status": "pending_verification"}
- {"title": "https://www.cambridge.org/core/books/quantitative-financial-risk-management/9E8C0D0D0D0D0D0D0D0D0D0D0D0D0D0D", "doi": "", "status": "pending_verification"}
- {"title": "An Introduction to Statistical Modeling of Extreme Values", "authors": "Stuart Coles", "year": 2001, "doi": "10.1007/978-1-4471-3675-0", "url": "https://link.springer.com/book/10.1007/978-1-4471-3675-0", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling Extremal Events: For Insurance and Finance", "authors": "Paul Embrechts, Claudia Klüppelberg, Thomas Mikosch", "year": 1997, "doi": "10.1007/978-3-642-33483-2", "url": "https://link.springer.com/book/10.1007/978-3-642-33483-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Extreme Value Theory: An Introduction", "authors": "Laurens de Haan, Ana Ferreira", "year": 2006, "doi": "10.1007/0-387-34471-3", "url": "https://link.springer.com/book/10.1007/0-387-34471-3", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling Extremal Events for Insurance and Finance", "doi": "", "status": "pending_verification"}
- {"title": "Embrechts, P., Klüppelberg, C., Mikosch, T.", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} G(z) &= \\exp\\left(-\\left(1 + \\xi \\frac{z - \\mu}{\\sigma}\\right)^{-1/\\xi}\\right) \\quad \\text{for } 1 + \\xi \\frac{z - \\mu}{\\sigma} > 0 \\quad (\\text{Generalized Extreme Value (GEV) distribution}) \\\\ \\text{or} \\quad H(y) &= \\exp\\left(-\\left(1 + \\xi \\frac{y}{\\sigma}\\right)^{-1/\\xi}\\right) \\quad \\text{for } 1 + \\xi \\frac{y}{\\sigma} > 0 \\quad (\\text{Generalized Pareto Distribution (GPD) for excesses over a threshold } u) \\end{aligned}",
    "formula_name": "Extreme Value Theory Engine"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "G(z; \\mu, \\sigma, \\xi) = \\exp \\left\\{ -\\left[1 + \\xi\\left(\\frac{z - \\mu}{\\sigma}\\right)\\right]^{-1/\\xi} \\right\\} \\quad \\text{for} \\quad 1 + \\xi\\left(\\frac{z - \\mu}{\\sigma}\\right) > 0",
    "formula_name": "Generalized Extreme Value Distribution (GEV)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}f(xmusigma\\xi)&=1-(1+\\xifrac{x-mu}{sigma})^{-1/\\xi}&\\xi\\neq0\\\\f(xmusigma0)&=1-\\exp(-frac{x-mu}{sigma})&\\xi=0\\end{aligned}\\\\\\text{where}x>mu\\text{and}1+\\xifrac{x-mu}{sigma}>0",
      "google/gemini-2.5-flash": "\\begin{aligned}g(z)&=\\exp(-(1+\\xifrac{z-mu}{sigma})^{-1/\\xi})\\quad\\text{for}1+\\xifrac{z-mu}{sigma}>0\\quad(\\text{generalizedextremevalue(gev)distribution})\\\\\\text{or}\\quadh(y)&=\\exp(-(1+\\xifrac{y}{sigma})^{-1/\\xi})\\quad\\text{for}1+\\xifrac{y}{sigma}>0\\quad(\\text{generalizedparetodistribution(gpd)forexcessesoverathreshold}u)\\end{aligned}",
      "deepseek/deepseek-r1-0528": "g(zmusigma\\xi)=\\exp\\{-[1+\\xi(frac{z-mu}{sigma})]^{-1/\\xi}\\}\\quad\\text{for}\\quad1+\\xi(frac{z-mu}{sigma})>0"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\xi",
        "mu",
        "sigma",
        "x"
      ],
      "google/gemini-2.5-flash": [
        "$g(z)$",
        "$h(y)$",
        "$y$",
        "$z$"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\xi",
        "mu",
        "sigma",
        "z"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-540-71597-6",
        "10.1017/cbo9781139524598",
        "areviewofextremevaluetheorywithfinancialapplications",
        "authors",
        "doi",
        "https://link.springer.com/book/10.1007/978-3-540-71597-6",
        "https://www.cambridge.org/core/books/quantitative-financial-risk-management/9e8c0d0d0d0d0d0d0d0d0d0d0d0d0d0d",
        "mcneila.j.freyr.embrechtsp.",
        "reissr.-d.thomasm.",
        "statisticalinferenceforthegeneralizedparetodistribution",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/0-387-34471-3",
        "10.1007/978-1-4471-3675-0",
        "10.1007/978-3-642-33483-2"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/978-3-642-33483-2",
        "authors",
        "doi",
        "embrechtsp.klüppelbergc.mikoscht.",
        "https://doi.org/10.1007/978-3-642-33483-2",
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
      "qwen/qwen3.7-flash": "Return level indicates the value exceeded once every specified period. With $\\xi > 0$, extreme values can be significantly higher than linear extrapolations suggest.",
      "google/gemini-2.5-flash": "$P(X \\ge 7) \\approx 0.00262$. This means there is approximately a 0.262% chance of observing 7 or more goals on any given day, based on this model.",
      "deepseek/deepseek-r1-0528": "Return level = 2.82 goals/15-min (once per 100 segments)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# PB05 — Bivariate Poisson Process for Corner Kicks

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(X=x, Y=y) = e^{-(\lambda_h + \lambda_a + \lambda_c)} \sum_{k=0}^{\min(x,y)} \frac{\lambda_h^{x-k}}{(x-k)!} \frac{\lambda_a^{y-k}}{(y-k)!} \frac{\lambda_c^k}{k!}
$$

## Derivation

1. Model corners for home (X) and away (Y) teams as $X = Z_h + Z_c$, $Y = Z_a + Z_c$ \\ 2. $Z_h \sim \text{Pois}(\lambda_h)$, $Z_a \sim \text{Pois}(\lambda_a)$, $Z_c \sim \text{Pois}(\lambda_c)$ are independent. \\ 3. Joint distribution derived via convolution of independent Poisson variables.

## Variables

```json
[
  {
    "name": "X",
    "meaning": "Home team corners",
    "unit": "count"
  },
  {
    "name": "Y",
    "meaning": "Away team corners",
    "unit": "count"
  },
  {
    "name": "\\lambda_h",
    "meaning": "Home team offensive corner intensity",
    "unit": "corners/match"
  },
  {
    "name": "\\lambda_a",
    "meaning": "Away team offensive corner intensity",
    "unit": "corners/match"
  },
  {
    "name": "\\lambda_c",
    "meaning": "Intensity of corners from mutual pressure",
    "unit": "corners/match"
  }
]
```

## Theoretical algorithm

- 1. Estimate $\lambda_h, \lambda_a, \lambda_c$ via MLE from historical corner counts.
- 2. For given teams, adjust $\lambda_h^{\text{adj}} = \theta \cdot \lambda_h^{\text{avg}}$, $\lambda_a^{\text{adj}} = \lambda_a^{\text{avg}}$.
- 3. Compute joint probability $P(X=x, Y=y)$ using bivariate PMF.

## Numeric examples

```json
[
  {
    "setup": "$\\lambda_h=3.2, \\lambda_a=2.8, \\lambda_c=0.7$; compute P(X=4,Y=3)",
    "steps": "$P(4,3) = e^{-6.7} \\sum_{k=0}^{3} \\frac{3.2^{4-k}}{(4-k)!} \\frac{2.8^{3-k}}{(3-k)!} \\frac{0.7^k}{k!} = 0.0412$",
    "expected": "4.12% probability"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Negative Binomial Regression", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hilbe, J. M.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9781139017283", "doi": "10.1017/CBO9781139017283", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Count Data Models for Sports Analytics", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.2002.10474300", "doi": "10.1080/01621459.2002.10474300", "status": "pending_verification"}
- {"title": "The Beta-Binomial Model for Overdispersion", "authors": "Johnson, N.L., Kotz, S., Kemp, A.W.", "year": 1992, "doi": "10.1002/9780470316793", "url": "", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Generalized Linear Mixed Models: Modern Concepts, Methods and Applications", "authors": "Breslow, N.E., Clayton, D.G.", "year": 1993, "doi": "10.1080/01621459.1993.10476311", "url": "", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Tutorial on Overdispersion and the Beta-Binomial Model", "authors": "Hilbe, J.M.", "year": 2011, "doi": "10.1002/9781118264162.ch5", "url": "", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The bivariate Poisson distribution: a model for the analysis of sports data", "doi": "", "status": "pending_verification"}
- {"title": "D. Karlis, I. Ntzoufras", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/0266476022000018471", "doi": "10.1080/0266476022000018471", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Model per time slot (minute) }j:\\; C_j\\sim\\text{Binomial}(T_j, p_j),\\\\\n\\text{with }\\operatorname{logit}(p_j)=\\eta_j + u_{team(j)} + v_{match} + s_j,\\\\\n\\eta_j=\\logit\\left(\\tilde p(t_j)\\right),\\quad \\tilde p(t)=\\sigma\\left(\\sum_{k=1}^K w_k\\,\\phi_k(t;\\theta_k)\\right),\\\\\n\\text{and hierarchical prior }p_j\\sim\\text{Beta}(\\alpha_j,\\beta_j)\\text{ with }\\alpha_j=\\kappa p_j^0,\\;\\beta_j=\\kappa(1-p_j^0).\\\\\n\\text{Marginal predictive: }P(C_j=c)=\\binom{T_j}{c} \\frac{B(c+\\alpha_j,T_j-c+\\beta_j)}{B(\\alpha_j,\\beta_j)}.",
    "formula_name": "Corner Probability Engine (CPE): Binomial-Beta Hierarchical Model with Time-Varying Intensity and Spatial Overdispersion"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(X=x, Y=y) = e^{-(\\lambda_h + \\lambda_a + \\lambda_c)} \\sum_{k=0}^{\\min(x,y)} \\frac{\\lambda_h^{x-k}}{(x-k)!} \\frac{\\lambda_a^{y-k}}{(y-k)!} \\frac{\\lambda_c^k}{k!}",
    "formula_name": "Bivariate Poisson Process for Corner Kicks"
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
      "qwen/qwen3.7-flash": "p(y=y)=\\binom{y+\\kappa-1}{y}(frac{mu}{mu+\\kappa})^y(frac{\\kappa}{mu+\\kappa})^\\kappa",
      "openai/gpt-5-mini": "\\text{modelpertimeslot(minute)}j:\\c_j\\sim\\text{binomial}(t_jp_j)\\\\\\text{with}\\operatorname{logit}(p_j)=\\eta_j+u_{team(j)}+v_{match}+s_j\\\\\\eta_j=\\logit(\\tildep(t_j))\\quad\\tildep(t)=sigma(sum_{k=1}^kw_k\\\\phi_k(t\\theta_k))\\\\\\text{andhierarchicalprior}p_j\\sim\\text{beta}(\\alpha_j\\beta_j)\\text{with}\\alpha_j=\\kappap_j^0\\\\beta_j=\\kappa(1-p_j^0).\\\\\\text{marginalpredictive:}p(c_j=c)=\\binom{t_j}{c}frac{b(c+\\alpha_jt_j-c+\\beta_j)}{b(\\alpha_j\\beta_j)}.",
      "deepseek/deepseek-r1-0528": "p(x=xy=y)=e^{-(lambda_h+lambda_a+lambda_c)}sum_{k=0}^{\\min(xy)}frac{lambda_h^{x-k}}{(x-k)!}frac{lambda_a^{y-k}}{(y-k)!}frac{lambda_c^k}{k!}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha\\beta",
        "\\kappa",
        "mu",
        "y"
      ],
      "openai/gpt-5-mini": [
        "\\eta_j",
        "c_j",
        "j",
        "p_j",
        "s_j",
        "t_j",
        "u_{team(j)}",
        "v_{match}",
        "w_k\\phi_k(t\\theta_k)"
      ],
      "deepseek/deepseek-r1-0528": [
        "lambda_a",
        "lambda_c",
        "lambda_h",
        "x",
        "y"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1017/cbo9781139017283",
        "10.1080/01621459.2002.10474300",
        "authors",
        "countdatamodelsforsportsanalytics",
        "doi",
        "hilbej.m.",
        "https://doi.org/10.1017/cbo9781139017283",
        "https://doi.org/10.1080/01621459.2002.10474300",
        "negativebinomialregression",
        "pollardg.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/9780470316793",
        "10.1002/9781118264162.ch5",
        "10.1080/01621459.1993.10476311"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1080/0266476022000018471",
        "authors",
        "d.karlisi.ntzoufras",
        "doi",
        "https://doi.org/10.1080/0266476022000018471",
        "thebivariatepoissondistribution:amodelfortheanalysisofsportsdata",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "INTERPRETATION_ONLY",
      "openai/gpt-5-mini": "STANDARD_SCIENTIFIC",
      "deepseek/deepseek-r1-0528": "STANDARD_SCIENTIFIC"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "0.0786 (7.86%)",
      "openai/gpt-5-mini": "Posterior mean corner probability for slot 85 increases from prior 0.12 to posterior ~0.176 after observing 2/5; predictive marginal probability of observing 2 corners ~0.25 (approximate).",
      "deepseek/deepseek-r1-0528": "4.12% probability"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# PB15 — Copula-Based Joint Probability Model

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
F(\mathbf{x}) = C\left(F_1(x_1), F_2(x_2), \dots, F_n(x_n); \boldsymbol{\theta}_c\right)
$$

## Derivation

1. Apply Sklar's theorem: Any joint CDF $F$ with marginals $F_i$ has a copula representation $C$. \\ 2. For continuous marginals, $C$ is unique: $C(\mathbf{u}) = F(F_1^{-1}(u_1), \dots, F_n^{-1}(u_n))$ \\ 3. Density factorization: $f(\mathbf{x}) = c(\mathbf{u}; \boldsymbol{\theta}_c) \prod_{i=1}^n f_i(x_i)$ where $c = \frac{\partial^n C}{\partial u_1 \cdots \partial u_n}$

## Variables

```json
[
  {
    "name": "F",
    "meaning": "Joint cumulative distribution function",
    "unit": "dimensionless"
  },
  {
    "name": "F_i",
    "meaning": "Marginal CDF of variable i",
    "unit": "dimensionless"
  },
  {
    "name": "x_i",
    "meaning": "Outcome value for event i (e.g., goals scored)",
    "unit": "event-specific"
  },
  {
    "name": "C",
    "meaning": "Copula function",
    "unit": "dimensionless"
  },
  {
    "name": "\\boldsymbol{\\theta}_c",
    "meaning": "Copula dependence parameters",
    "unit": "copula-specific"
  }
]
```

## Theoretical algorithm

- 1. Estimate marginal distributions $\hat{F}_i$ for each event using historical data
- 2. Transform observations to uniform variates: $u_i = \hat{F}_i(x_i)$
- 3. Select copula family based on dependence diagnostics (e.g., tail dependence)
- 4. Estimate copula parameters $\boldsymbol{\hat{\theta}}_c$ via maximum likelihood
- 5. Compute joint probabilities: $P(\mathbf{X} \leq \mathbf{x}) = C(\hat{F}_1(x_1), \dots, \hat{F}_n(x_n); \boldsymbol{\hat{\theta}}_c)$
- 6. For conditional queries, apply copula partial derivatives

## Numeric examples

```json
[
  {
    "setup": "Two correlated matches: Team A vs B (X₁) and Team C vs D (X₂). Marginals: Poisson(λ₁=1.5), Poisson(λ₂=2.0). Gaussian copula ρ=0.6. Compute P(X₁≤1, X₂≤2)",
    "steps": "1. Compute marginals: F₁(1)=P(Pois(1.5)≤1)=0.558, F₂(2)=P(Pois(2)≤2)=0.677 \\ 2. Transform: u₁=0.558, u₂=0.677 \\ 3. Gaussian copula: C(u₁,u₂;ρ)=Φ₂(Φ⁻¹(0.558),Φ⁻¹(0.677);0.6) \\ 4. Φ⁻¹(0.558)≈0.15, Φ⁻¹(0.677)≈0.46 \\ 5. Bivariate normal CDF: Φ₂(0.15,0.46;0.6)≈0.402",
    "expected": "Joint probability ≈ 0.402 (vs independence case 0.558×0.677≈0.378)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Copulas: Concepts, Properties and Applications", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Aas, Kjersti", "doi": "", "status": "pending_verification"}
- {"title": "Gneiting, Tilmann", "doi": "", "status": "pending_verification"}
- {"title": "Engeland, Asbjørn", "doi": "", "status": "pending_verification"}
- {"title": "Teff-Johannesen, Mikko", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.csda.2008.08.014", "doi": "10.1016/j.csda.2008.08.014", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "An Introduction to Copulas", "doi": "", "status": "pending_verification"}
- {"title": "Nelsen, Roger B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/0-387-28678-0", "doi": "10.1007/0-387-28678-0", "status": "pending_verification"}
- {"title": "Finite Mixture Models", "authors": "G. McLachlan, D. Peel", "year": 2000, "doi": "10.1002/0471721188", "url": "https://onlinelibrary.wiley.com/doi/book/10.1002/0471721188", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bayesian Data Analysis (3rd ed.)", "authors": "A. Gelman, J. B. Carlin, H. S. Stern, D. B. Dunson, A. Vehtari, D. B. Rubin", "year": 2013, "doi": "10.1201/b16018", "url": "https://www.routledge.com/Bayesian-Data-Analysis-Third-Edition/Gelman-Carlin-Stern-Dunson-Vehtari-Rubin/p/book/9781439840955", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Dirichlet Process Mixture Model", "authors": "C. E. Antoniak", "year": 1974, "doi": "10.1214/aos/1176342360", "url": "https://projecteuclid.org/euclid.aos/1176342360", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Variational Inference: A Review for Statisticians", "authors": "D. M. Blei, A. Kucukelbir, J. D. McAuliffe", "year": 2017, "doi": "10.1080/01621459.2017.1285773", "url": "https://doi.org/10.1080/01621459.2017.1285773", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bayesian Nonparametric Models", "authors": "N. G. Polson, J. G. Scott (chapter in Handbook)", "year": 2011, "doi": "", "url": "https://www.crcpress.com/Handbook-of-Statistics-Volume-30/Polson-Scott/p/book/9780444539166 (see DP literature)", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Nelsen, R.B.", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Dependence with Copulas and Applications to Risk Management", "doi": "", "status": "pending_verification"}
- {"title": "Embrechts, P., Lindskog, F., McNeil, A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0167-6687(02)00268-3", "doi": "10.1016/S0167-6687(02)00268-3", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle P(\\mathbf{x},\\mathbf{z},\\boldsymbol{\\theta}) \\\\ = P(\\boldsymbol{\\theta}) \\, \\prod_{i=1}^N P(z_i\\mid\\boldsymbol{\\theta})\\,P(x_i\\mid z_i,\\boldsymbol{\\theta}) \\\\ = P(\\boldsymbol{\\theta}) \\, \\prod_{i=1}^N \\pi_{z_i}(\\boldsymbol{\\theta})\\,f(x_i\\mid z_i,\\boldsymbol{\\theta}),",
    "formula_name": "Joint Probability Engine (Factorized Bayesian Graphical Model with Mixture Components)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "F(\\mathbf{x}) = C\\left(F_1(x_1), F_2(x_2), \\dots, F_n(x_n); \\boldsymbol{\\theta}_c\\right)",
    "formula_name": "Copula-Based Joint Probability Model"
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
      "qwen/qwen3.7-flash": "\\mathcal{p}(\\mathbf{x})=frac{\\partial^k}{\\partialx_1\\dots\\partialx_k}c(f_1(x_1)\\dotsf_k(x_k))=c(f_1(x_1)\\dotsf_k(x_k))\\cdot\\prod_{i=1}^kf_i(x_i)",
      "openai/gpt-5-mini": "\\displaystylep(\\mathbf{x}\\mathbf{z}\\boldsymbol{\\theta})\\\\=p(\\boldsymbol{\\theta})\\\\prod_{i=1}^np(z_i\\mid\\boldsymbol{\\theta})\\p(x_i\\midz_i\\boldsymbol{\\theta})\\\\=p(\\boldsymbol{\\theta})\\\\prod_{i=1}^n\\pi_{z_i}(\\boldsymbol{\\theta})\\f(x_i\\midz_i\\boldsymbol{\\theta})",
      "deepseek/deepseek-r1-0528": "f(\\mathbf{x})=c(f_1(x_1)f_2(x_2)\\dotsf_n(x_n)\\boldsymbol{\\theta}_c)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$c(\\cdot)$",
        "$f_i(x_i)$",
        "$x_i$"
      ],
      "openai/gpt-5-mini": [
        "\\boldsymbol{\\theta}",
        "\\mathbf{x}",
        "\\pi_k(\\boldsymbol{\\theta})",
        "f(x_i\\midz_i=k\\boldsymbol{\\theta})",
        "k",
        "n",
        "z_i"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\boldsymbol{\\theta}_c",
        "c",
        "f",
        "f_i",
        "x_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/0-387-28678-0",
        "10.1016/j.csda.2008.08.014",
        "aaskjersti",
        "anintroductiontocopulas",
        "authors",
        "copulas:conceptspropertiesandapplications",
        "doi",
        "engelandasbjørn",
        "gneitingtilmann",
        "https://doi.org/10.1007/0-387-28678-0",
        "https://doi.org/10.1016/j.csda.2008.08.014",
        "nelsenrogerb.",
        "teff-johannesenmikko",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/0471721188",
        "10.1080/01621459.2017.1285773",
        "10.1201/b16018",
        "10.1214/aos/1176342360",
        "bayesiannonparametricmodels"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/0-387-28678-0",
        "10.1016/s0167-6687(02)00268-3",
        "anintroductiontocopulas",
        "authors",
        "doi",
        "embrechtsp.lindskogf.mcneila.",
        "https://link.springer.com/book/10.1007/0-387-28678-0",
        "modellingdependencewithcopulasandapplicationstoriskmanagement",
        "nelsenr.b.",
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
      "qwen/qwen3.7-flash": "Joint density value ~0.1836",
      "openai/gpt-5-mini": "After one EM-like/VB step, components center near 0.5 and ~1.95, mixture weights ~0.4/0.6. Full posterior sampling or VB will refine estimates; predictive density for new x computed as 0.4*N(x;0.499,0.25)+0.6*N(x;1.946,0.25).",
      "deepseek/deepseek-r1-0528": "Joint probability ≈ 0.402 (vs independence case 0.558×0.677≈0.378)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


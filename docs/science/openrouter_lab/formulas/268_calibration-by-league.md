# 268 — Calibration by League (Hierarchical Bayesian Isotonic-Adjusted Logistic Calibration)

- Family: `MATH_CALCULATION`
- Category: Calibrazione delle probabilità
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Let }p_{i,j}\text{ be raw model probabilities for match }j\text{ in league }i.\\
\text{Calibration model: }\;\text{logit}(q_{i,j}) = \alpha_i + \beta_i\,\text{logit}(p_{i,j}) + \epsilon_{i,j},\\
\;\epsilon_{i,j}\sim\mathcal{N}(0,\sigma^2),\\
\text{with hierarchical priors }\alpha_i\sim\mathcal{N}(\mu_\alpha,\tau_\alpha^2),\;\beta_i\sim\mathcal{N}(\mu_\beta,\tau_\beta^2).\\
\text{Post-processed monotone adjustment (optional): }\hat q_{i,j} = \mathrm{IsoPool}\left(\text{logit}^{-1}(\hat\alpha_i + \hat\beta_i\,\text{logit}(p_{i,j}))\right),
$$

## Derivation

1. Define the target calibrated probability q_{i,j} as the conditional probability of the event given raw model output p_{i,j} and league i: q_{i,j}=P(Y_{i,j}=1\mid p_{i,j}, i).\\
2. Use a logistic regression (Platt-style) at the league level but with hierarchical pooling:\\
\quad \text{logit}(q_{i,j})=\alpha_i + \beta_i\,\text{logit}(p_{i,j}) + \epsilon_{i,j}.\\
3. Place Gaussian priors on league-level parameters to share strength across leagues: \\
\quad \alpha_i\sim\mathcal{N}(\mu_\alpha,\tau_\alpha^2), \; \beta_i\sim\mathcal{N}(\mu_\beta,\tau_\beta^2).\\
4. Hyperpriors (weakly informative) on global means and scales: \\
\quad \mu_\alpha\sim\mathcal{N}(0,\,5^2),\; \mu_\beta\sim\mathcal{N}(1,\,0.5^2), \\
\quad \tau_\alpha\sim\mathrm{HalfCauchy}(0,2),\; \tau_\beta\sim\mathrm{HalfCauchy}(0,0.5),\; \sigma\sim\mathrm{HalfNormal}(0,1).\\
5. Posterior inference yields posterior distributions for each \alpha_i,\beta_i. Posterior mean or median gives point-calibrated logit values; optional isotonic regression (IsoPool) enforces monotonicity of calibrated probabilities in raw p if finite-sample non-monotonic artifacts appear.

## Variables

```json
[
  {
    "name": "p_{i,j}",
    "meaning": "raw predicted probability from upstream model for match j in league i",
    "unit": "dimensionless (0-1)"
  },
  {
    "name": "q_{i,j}",
    "meaning": "calibrated probability (true event probability) for match j in league i",
    "unit": "dimensionless (0-1)"
  },
  {
    "name": "i",
    "meaning": "league index (categorical)",
    "unit": "index"
  },
  {
    "name": "j",
    "meaning": "match index within league i",
    "unit": "index"
  },
  {
    "name": "\\alpha_i",
    "meaning": "league-specific intercept on logit scale (bias)",
    "unit": "log-odds"
  },
  {
    "name": "\\beta_i",
    "meaning": "league-specific slope on logit scale (sharpness adjustment)",
    "unit": "dimensionless"
  },
  {
    "name": "\\epsilon_{i,j}",
    "meaning": "observation noise on logit scale",
    "unit": "log-odds"
  },
  {
    "name": "\\mu_\\alpha,\\mu_\\beta",
    "meaning": "global means of league-level parameters",
    "unit": "log-odds and dimensionless respectively"
  },
  {
    "name": "\\tau_\\alpha,\\tau_\\beta",
    "meaning": "between-league standard deviations",
    "unit": "same as respective parameters"
  },
  {
    "name": "\\sigma",
    "meaning": "residual standard deviation on logit scale",
    "unit": "log-odds"
  }
]
```

## Theoretical algorithm

- 1. Collect dataset of matches with raw predicted probabilities p_{i,j} and observed binary outcomes Y_{i,j}, grouped by league i.
- 2. Transform p_{i,j} using logit: x_{i,j}=logit(p_{i,j}) with numerical stabilization (clamp p to [\epsilon,1-\epsilon], e.g. \epsilon=1e-6).
- 3. Specify hierarchical model: logit(q_{i,j})=\alpha_i+\beta_i x_{i,j}+\epsilon_{i,j}, with priors on \alpha_i,\beta_i and hyperpriors on \mu,\tau,\sigma.
- 4. Perform Bayesian posterior inference (e.g. MCMC, VI) to obtain posterior distributions of \alpha_i,\beta_i and hyperparameters.
- 5. Compute posterior predictive calibrated probabilities: \hat q_{i,j}=E[logit^{-1}(\alpha_i+\beta_i x_{i,j})\mid data].
- 6. Optionally apply isotonic regression across aggregated (p,\hat q) pairs per league or globally to ensure monotonicity.
- 7. Validate calibration via reliability diagrams, Brier score decomposition (reliability term), and posterior predictive checks.
- 8. If live updating is required, sequentially update posterior with new matches using Bayesian updating or approximate filters.

## Numeric examples

```json
[
  {
    "setup": "Two leagues (i=1,2). Each has 100 matches. Base model raw p values summarized: league1 mean p=0.6, league2 mean p=0.4. Observed empirical frequencies: league1 observed event rate 0.55, league2 0.45.",
    "steps": "1. Clamp p to [1e-6,1-1e-6]; compute x=logit(p). 2. Specify priors: \\mu_\\alpha~N(0,5),\\mu_\\beta~N(1,0.5),\\tau_\\alpha~HalfCauchy(0,2),\\tau_\\beta~HalfCauchy(0,0.5),\\sigma~HalfNormal(0,1). 3. Fit hierarchical model; posterior yields approx: \\hat\\alpha_1=-0.15,\\hat\\beta_1=0.95; \\hat\\alpha_2=0.10,\\hat\\beta_2=1.02. 4. For a new match in league1 with p=0.7: x=logit(0.7)=0.847; logit(q)= -0.15+0.95*0.847=0.657; q=logit^{-1}(0.657)=0.659.",
    "expected": "Calibrated probability q≈0.66 for league1; uncalibrated p=0.7 had systematic overconfidence corrected downwards."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Transforming Classifier Scores into Accurate Multiclass Probability Estimates", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Zadrozny, B., & Elkan, C.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1145/502512.502546", "doi": "10.1145/502512.502546", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "On calibration of modern neural networks", "authors": "Guo et al.", "year": 2017, "doi": "10.1109/ICMLA.2017.0", "url": "https://arxiv.org/abs/1706.04599", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Hierarchical models: A Bayesian approach", "authors": "Gelman et al.", "year": 2006, "doi": "10.1017/CBO9780511790942", "url": "https://www.cambridge.org/core/books/analysis-of-variance/", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Beta Calibration: Improved calibration of probabilistic classifiers", "authors": "Kull, Silva Filho, Flach", "year": 2017, "doi": "10.1145/3097983.3098068", "url": "https://doi.org/10.1145/3097983.3098068", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }p_{i,j}\\text{ be raw model probabilities for match }j\\text{ in league }i.\\\\\n\\text{Calibration model: }\\;\\text{logit}(q_{i,j}) = \\alpha_i + \\beta_i\\,\\text{logit}(p_{i,j}) + \\epsilon_{i,j},\\\\\n\\;\\epsilon_{i,j}\\sim\\mathcal{N}(0,\\sigma^2),\\\\\n\\text{with hierarchical priors }\\alpha_i\\sim\\mathcal{N}(\\mu_\\alpha,\\tau_\\alpha^2),\\;\\beta_i\\sim\\mathcal{N}(\\mu_\\beta,\\tau_\\beta^2).\\\\\n\\text{Post-processed monotone adjustment (optional): }\\hat q_{i,j} = \\mathrm{IsoPool}\\left(\\text{logit}^{-1}(\\hat\\alpha_i + \\hat\\beta_i\\,\\text{logit}(p_{i,j}))\\right),",
    "formula_name": "Calibration by League (Hierarchical Bayesian Isotonic-Adjusted Logistic Calibration)"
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
      "qwen/qwen3.7-flash": "\\hat{p}_i=f_{\\ell(i)}(\\hat{\\pi}_i)\\quadf_{\\ell}=\\arg\\min_{g\\in\\mathcal{m}}sum_{j\\in\\mathcal{d}_{\\ell}}(y_j-g(\\hat{\\pi}_j))^2",
      "openai/gpt-5-mini": "\\text{let}p_{ij}\\text{berawmodelprobabilitiesformatch}j\\text{inleague}i.\\\\\\text{calibrationmodel:}\\\\text{logit}(q_{ij})=\\alpha_i+\\beta_i\\\\text{logit}(p_{ij})+\\epsilon_{ij}\\\\\\\\epsilon_{ij}\\sim\\mathcal{n}(0sigma^2)\\\\\\text{withhierarchicalpriors}\\alpha_i\\sim\\mathcal{n}(mu_\\alpha\\tau_\\alpha^2)\\\\beta_i\\sim\\mathcal{n}(mu_\\beta\\tau_\\beta^2).\\\\\\text{post-processedmonotoneadjustment(optional):}\\hatq_{ij}=\\mathrm{isopool}(\\text{logit}^{-1}(\\hat\\alpha_i+\\hat\\beta_i\\\\text{logit}(p_{ij})))"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\ell(i)$",
        "$\\hat{\\pi}_i$",
        "$f_{\\ell}$",
        "$y_i$"
      ],
      "openai/gpt-5-mini": [
        "\\alpha_i",
        "\\beta_i",
        "\\epsilon_{ij}",
        "\\tau_\\alpha\\tau_\\beta",
        "i",
        "j",
        "mu_\\alphamu_\\beta",
        "p_{ij}",
        "q_{ij}",
        "sigma"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1145/502512.502546",
        "authors",
        "doi",
        "https://dl.acm.org/doi/10.1145/502512.502546",
        "title",
        "transformingclassifierscoresintoaccuratemulticlassprobabilityestimates",
        "url",
        "year",
        "zadroznyb.&elkanc."
      ],
      "openai/gpt-5-mini": [
        "10.1017/cbo9780511790942",
        "10.1109/icmla.2017.0",
        "10.1145/3097983.3098068"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Calibrated probabilities: $[0, 0, 0.33, 0.67, 1]$ replacing raw $[0.30, 0.45, 0.60, 0.75, 0.85]$",
      "openai/gpt-5-mini": "Calibrated probability q≈0.66 for league1; uncalibrated p=0.7 had systematic overconfidence corrected downwards."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


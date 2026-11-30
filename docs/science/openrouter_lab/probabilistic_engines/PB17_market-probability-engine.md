# PB17 — Implied Probability Normalization (Additive Method)

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\pi_i = \frac{p_i}{\sum_{j=1}^n p_j} = \frac{1 / o_i}{\sum_{j=1}^n 1 / o_j} \quad \text{where} \quad p_i = \text{raw implied probability}, \, o_i = \text{decimal odds}
$$

## Derivation

Bookmakers' overround $\phi = \left(\sum_{j=1}^n p_j\right) - 1$ ensures profit. Additive method assumes $\phi$ is uniformly distributed, yielding $\pi_i = p_i / (1 + \phi)$. This is equivalent to proportional shrinkage.

## Variables

```json
[
  {
    "name": "$o_i$",
    "meaning": "Decimal odds for outcome $i$",
    "unit": "Dimensionless (e.g., 2.0)"
  },
  {
    "name": "$p_i$",
    "meaning": "Raw implied probability $p_i = 1 / o_i$",
    "unit": "Dimensionless"
  },
  {
    "name": "$\\pi_i$",
    "meaning": "Normalized true probability estimate",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. For $n$ mutually exclusive outcomes, obtain decimal odds $\{o_1, \dots, o_n\}$
- 2. Compute raw implied probabilities $p_i = 1 / o_i$
- 3. Calculate total implied probability $S = \sum_{i=1}^n p_i$
- 4. Normalize: $\pi_i = p_i / S$ for each $i$

## Numeric examples

```json
[
  {
    "setup": "3-way market: Odds = [1.8, 3.5, 4.2]",
    "steps": "$p = [1/1.8, 1/3.5, 1/4.2] \\approx [0.5556, 0.2857, 0.2381]$; $S = 0.5556 + 0.2857 + 0.2381 = 1.0794$; $\\pi = [0.5556/1.0794, 0.2857/1.0794, 0.2381/1.0794] \\approx [0.5148, 0.2647, 0.2205]$",
    "expected": "Normalized probabilities: [51.48%, 26.47%, 22.05%] (sum=100%)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Combining Probability Distributions: A Review", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Clemen RT, Winkler RL", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-69271-3_1", "doi": "10.1007/978-0-387-69271-3_1", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Ensemble Methods in Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "Schapire RE", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/3-540-45014-9_1", "doi": "10.1007/3-540-45014-9_1", "status": "pending_verification"}
- {"title": "The method of weighted likelihood", "authors": "A. P. Dawid, M. Stone, J. V. Zidek", "year": 1973, "doi": "10.1080/01621459.1973.10482577", "url": "https://doi.org/10.1080/01621459.1973.10482577", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Generalized Bayesian inference", "authors": "J. Bissiri, C. Holmes, S. Walker", "year": 2016, "doi": "10.2333/biometrika.2019.0023", "url": "https://doi.org/10.2333/biometrika.2019.0023", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Prediction, learning, and games", "authors": "N. Cesa-Bianchi, G. Lugosi", "year": 2006, "doi": "10.1017/CBO9780511845307", "url": "https://doi.org/10.1017/CBO9780511845307", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Combining probability forecasts", "authors": "R. L. Winkler, W. E. Gr\"unwald", "year": 1995, "doi": "", "url": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "The favourite-longshot bias and market efficiency in UK football betting", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Pope, P.F.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-6419.2004.00341.x", "doi": "10.1111/j.1467-6419.2004.00341.x", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "Prices of State Contingent Claims with Insider Traders", "doi": "", "status": "pending_verification"}
- {"title": "Shin, H.S.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2294881", "doi": "10.2307/2294881", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Given market signals } S_t, \\text{ and prior odds } p_0(\\theta), \\; \\theta\\in\\Theta. \\\\ \\ell(S_t|\\theta) = \\exp\\{\\kappa\\,\\phi(S_t,\\theta)\\}, \\quad \\text{(exponential tilt likelihood)}. \\\\ p_t(\\theta) \\propto p_{t-1}(\\theta) \\, \\ell(S_t|\\theta)^{w_t}, \\quad w_t=\\frac{I(S_t)}{I(S_t)+\\tau} \\text{ (information weight).} \\\\ \\text{Normalization: } p_t(\\theta)=\\frac{p_{t-1}(\\theta)\\ell(S_t|\\theta)^{w_t}}{\\int p_{t-1}(\\theta')\\ell(S_t|\\theta')^{w_t}d\\theta'}. \\\\ \\text{Aggregated market probability for event A: } P_t(A)=\\int_{A} p_t(\\theta)\\,d\\theta. \\\\ \\text{If discrete outcomes } i=1..K, \\; p_t(i)\\propto p_{t-1}(i)\\,\\exp\\{w_t\\kappa\\,\\phi(S_t,i)\\}.",
    "formula_name": "Market Probability Engine — Bayesian Updating of Implied Market Odds via Exponential Tilted Likelihood and Information-Weighted Aggregation"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\pi_i = \\frac{p_i}{\\sum_{j=1}^n p_j} = \\frac{1 / o_i}{\\sum_{j=1}^n 1 / o_j} \\quad \\text{where} \\quad p_i = \\text{raw implied probability}, \\, o_i = \\text{decimal odds}",
    "formula_name": "Implied Probability Normalization (Additive Method)"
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
      "qwen/qwen3.7-flash": "\\mathcal{p}(h|\\mathcal{d})=frac{sum_{k=1}^{k}p(h|m_k\\mathcal{d})\\cdotp(m_k|\\mathcal{d})}{sum_{j=1}^{j}sum_{k=1}^{k}p(h_j|m_k\\mathcal{d})\\cdotp(m_k|\\mathcal{d})}",
      "openai/gpt-5-mini": "\\text{givenmarketsignals}s_t\\text{andpriorodds}p_0(\\theta)\\\\theta\\in\\theta.\\\\\\ell(s_t|\\theta)=\\exp\\{\\kappa\\\\phi(s_t\\theta)\\}\\quad\\text{(exponentialtiltlikelihood)}.\\\\p_t(\\theta)\\proptop_{t-1}(\\theta)\\\\ell(s_t|\\theta)^{w_t}\\quadw_t=frac{i(s_t)}{i(s_t)+\\tau}\\text{(informationweight).}\\\\\\text{normalization:}p_t(\\theta)=frac{p_{t-1}(\\theta)\\ell(s_t|\\theta)^{w_t}}{intp_{t-1}(\\theta')\\ell(s_t|\\theta')^{w_t}d\\theta'}.\\\\\\text{aggregatedmarketprobabilityforeventa:}p_t(a)=int_{a}p_t(\\theta)\\d\\theta.\\\\\\text{ifdiscreteoutcomes}i=1..k\\p_t(i)\\proptop_{t-1}(i)\\\\exp\\{w_t\\kappa\\\\phi(s_ti)\\}.",
      "deepseek/deepseek-r1-0528": "\\pi_i=frac{p_i}{sum_{j=1}^np_j}=frac{1/o_i}{sum_{j=1}^n1/o_j}\\quad\\text{where}\\quadp_i=\\text{rawimpliedprobability}\\o_i=\\text{decimalodds}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathcal{d}",
        "h",
        "k",
        "m_k",
        "w_k"
      ],
      "openai/gpt-5-mini": [
        "\\ell(s_t|\\theta)",
        "\\kappa",
        "\\phi(s_t\\theta)",
        "\\tau",
        "\\theta",
        "i(s_t)",
        "p_t(\\theta)",
        "s_t",
        "w_t"
      ],
      "deepseek/deepseek-r1-0528": [
        "$\\pi_i$",
        "$o_i$",
        "$p_i$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/3-540-45014-9_1",
        "10.1007/978-0-387-69271-3_1",
        "authors",
        "clemenrtwinklerrl",
        "combiningprobabilitydistributions:areview",
        "doi",
        "ensemblemethodsinmachinelearning",
        "https://link.springer.com/chapter/10.1007/3-540-45014-9_1",
        "https://link.springer.com/chapter/10.1007/978-0-387-69271-3_1",
        "schapirere",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1017/cbo9780511845307",
        "10.1080/01621459.1973.10482577",
        "10.2333/biometrika.2019.0023",
        "combiningprobabilityforecasts"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1111/j.1467-6419.2004.00341.x",
        "10.2307/2294881",
        "authors",
        "dixonm.j.popep.f.",
        "doi",
        "pricesofstatecontingentclaimswithinsidertraders",
        "shinh.s.",
        "thefavourite-longshotbiasandmarketefficiencyinukfootballbetting",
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
      "qwen/qwen3.7-flash": "P(Home)=0.55, P(Draw)=0.25, P(Away)=0.20",
      "openai/gpt-5-mini": "Posterior increases belief in A from 0.4 to ~0.617, lowers B and C accordingly. Weighting w<1 tempers the update relative to full Bayes.",
      "deepseek/deepseek-r1-0528": "Normalized probabilities: [51.48%, 26.47%, 22.05%] (sum=100%)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


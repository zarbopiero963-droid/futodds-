# 258 — Expected Portfolio Return (Linear Expectation)

- Family: `MATH_CALCULATION`
- Category: Money Management e matematica del rischio
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\begin{aligned}
\text{Portfolio expected return: }&\mu_p(\mathbf{w})=\mathbb{E}[R_p]=\mathbf{w}^\top\boldsymbol{\mu}=\sum_{i=1}^n w_i\mu_i.\\
\text{If returns are random variables }&R=(R_1,\dots,R_n)^\top,\ \mathbb{E}[R]=\boldsymbol{\mu}.\\
\text{For multi-period with rebalancing and gross returns }&G_{t+1}=(1+R_{t+1}),\\
\text{one-period log-approximation: }&\mathbb{E}[\ln G_p]\approx \sum_i w_i\mathbb{E}[\ln G_i].
\end{aligned}
$$

## Derivation

\begin{aligned}
\text{Definition: }&R_p=\sum_{i=1}^n w_i R_i.\\
\text{Linearity of expectation: }&\mathbb{E}[R_p]=\mathbb{E}\left[\sum_{i} w_i R_i\right]=\sum_i w_i \mathbb{E}[R_i]=\mathbf{w}^\top\boldsymbol{\mu}.\\
\text{Unbiasedness (sample mean): }&\hat{\mu}_i=\frac{1}{T}\sum_{t=1}^T R_{t,i},\quad \mathbb{E}[\hat{\mu}_i]=\mu_i \text{ if returns iid with finite mean}.\\
\text{Variance of estimator: }&\mathrm{Var}(\mathbf{w}^\top\hat{\boldsymbol{\mu}})=\frac{1}{T}\mathbf{w}^\top\Sigma\mathbf{w}\quad\text{(if observations independent over t).}
\end{aligned}

## Variables

```json
[
  {
    "name": "n",
    "meaning": "number of assets",
    "unit": "dimensionless"
  },
  {
    "name": "\\mathbf{w}=(w_1,\\dots,w_n)^\\top",
    "meaning": "portfolio weights",
    "unit": "dimensionless, sum to 1"
  },
  {
    "name": "\\mu_i",
    "meaning": "expected return of asset i (per period)",
    "unit": "1/time (e.g., annual)"
  },
  {
    "name": "\\boldsymbol{\\mu}",
    "meaning": "vector of asset expected returns",
    "unit": "1/time"
  },
  {
    "name": "R_i",
    "meaning": "random return of asset i over period",
    "unit": "1/time"
  },
  {
    "name": "R_p",
    "meaning": "portfolio return random variable",
    "unit": "1/time"
  }
]
```

## Theoretical algorithm

- 1. Collect returns r_{t,i} for t=1..T and assets i=1..n for chosen period.
- 2. Choose weight vector w satisfying constraints (sum to 1, etc.).
- 3. Estimate asset expected returns: \hat{\mu}_i = \frac{1}{T}\sum_{t=1}^T r_{t,i} or use Bayesian/forecasted expectations.
- 4. Compute portfolio expected return \hat{\mu}_p=\mathbf{w}^\top\hat{\boldsymbol{\mu}}.
- 5. Compute estimator variance Var(\hat{\mu}_p)=\frac{1}{T} \mathbf{w}^\top \hat{\Sigma} \mathbf{w} (adjust for autocorrelation if present).
- 6. Form confidence intervals or use in optimization (e.g., maximize expected return subject to risk).

## Numeric examples

```json
[
  {
    "setup": "n=3, weights w=[0.3,0.5,0.2], estimated returns mu=[0.08,0.12,0.15] (annual).",
    "steps": "Compute mu_p = 0.3*0.08 + 0.5*0.12 + 0.2*0.15 = 0.024 + 0.06 + 0.03 = 0.114.",
    "expected": "Portfolio expected return mu_p = 11.4% per year."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Portfolio Selection", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Harry M. Markowitz", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1540-6261.1952.tb01452.x", "doi": "10.1111/j.1540-6261.1952.tb01452.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2975974", "doi": "", "status": "pending_verification"}
- {"title": "H. Markowitz", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2975974", "doi": "10.2307/2975974", "status": "pending_verification"}
- {"title": "The Black–Litterman Model: Applications and Extensions", "doi": "", "status": "pending_verification"}
- {"title": "R. He, R. Litterman, F. Black (ed.)", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "https://papers.ssrn.com/abstract=3836 (original Black–Litterman papers)", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian and Classical Regression: A Tutorial", "doi": "", "status": "pending_verification"}
- {"title": "C. M. Bishop", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "textbook discussions on Bayesian estimators (no single DOI)", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n\\text{Portfolio expected return: }&\\mu_p(\\mathbf{w})=\\mathbb{E}[R_p]=\\mathbf{w}^\\top\\boldsymbol{\\mu}=\\sum_{i=1}^n w_i\\mu_i.\\\\\n\\text{If returns are random variables }&R=(R_1,\\dots,R_n)^\\top,\\ \\mathbb{E}[R]=\\boldsymbol{\\mu}.\\\\\n\\text{For multi-period with rebalancing and gross returns }&G_{t+1}=(1+R_{t+1}),\\\\\n\\text{one-period log-approximation: }&\\mathbb{E}[\\ln G_p]\\approx \\sum_i w_i\\mathbb{E}[\\ln G_i].\n\\end{aligned}",
    "formula_name": "Expected Portfolio Return (Linear Expectation)"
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
      "qwen/qwen3.7-flash": "mu_p=sum_{i=1}^{n}w_imu_i",
      "openai/gpt-5-mini": "\\begin{aligned}\\text{portfolioexpectedreturn:}&mu_p(\\mathbf{w})=\\mathbb{e}[r_p]=\\mathbf{w}^\\top\\boldsymbol{mu}=sum_{i=1}^nw_imu_i.\\\\\\text{ifreturnsarerandomvariables}&r=(r_1\\dotsr_n)^\\top\\\\mathbb{e}[r]=\\boldsymbol{mu}.\\\\\\text{formulti-periodwithrebalancingandgrossreturns}&g_{t+1}=(1+r_{t+1})\\\\\\text{one-periodlog-approximation:}&\\mathbb{e}[\\lng_p]\\approxsum_iw_i\\mathbb{e}[\\lng_i].\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "mu_i",
        "mu_p",
        "n",
        "w_i"
      ],
      "openai/gpt-5-mini": [
        "\\boldsymbol{mu}",
        "\\mathbf{w}=(w_1\\dotsw_n)^\\top",
        "mu_i",
        "n",
        "r_i",
        "r_p"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1111/j.1540-6261.1952.tb01452.x",
        "authors",
        "doi",
        "harrym.markowitz",
        "https://www.jstor.org/stable/2975974",
        "portfolioselection",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.2307/2975974",
        "authors",
        "bayesianandclassicalregression:atutorial",
        "c.m.bishop",
        "doi",
        "h.markowitz",
        "https://doi.org/10.2307/2975974",
        "https://papers.ssrn.com/abstract=3836(originalblack-littermanpapers)",
        "portfolioselection",
        "r.her.littermanf.black(ed.)",
        "textbookdiscussionsonbayesianestimators(nosingledoi)",
        "theblack-littermanmodel:applicationsandextensions",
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
      "qwen/qwen3.7-flash": "0.082 or 8.2%",
      "openai/gpt-5-mini": "Portfolio expected return mu_p = 11.4% per year."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


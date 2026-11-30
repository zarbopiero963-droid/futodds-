# AN11 — Bayesian Credible Intervals

- Family: `PROBABILISTIC_ENGINE`
- Category: 12 advanced analytical systems
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`, `deepseek/deepseek-r1-0528`

## Equation

$$
\mathbb{P}(\theta_L \leq \theta \leq \theta_U | \mathcal{D}) = 1 - \alpha
$$

## Derivation

From Bayes' theorem: $p(\theta | \mathcal{D}) \propto p(\mathcal{D} | \theta) p(\theta)$. For binomial outcomes, conjugate Beta prior yields posterior: $\text{Beta}(\alpha + k, \beta + n - k)$. Credible interval $[\theta_L, \theta_U]$ satisfies $\int_{\theta_L}^{\theta_U} p(\theta | \mathcal{D})  d\theta = 1 - \alpha$, computed via inverse CDF.

## Variables

```json
[
  {
    "name": "\\theta",
    "meaning": "True probability of event",
    "unit": "dimensionless [0,1]"
  },
  {
    "name": "\\mathcal{D}",
    "meaning": "Observed data (successes/trials)",
    "unit": "dimensionless"
  },
  {
    "name": "\\alpha",
    "meaning": "Significance level",
    "unit": "dimensionless (e.g., 0.05)"
  },
  {
    "name": "k",
    "meaning": "Observed success count",
    "unit": "dimensionless"
  },
  {
    "name": "n",
    "meaning": "Total trials",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Specify prior $p(\theta) = \text{Beta}(\alpha_0, \beta_0)$
- 2. Observe data: $k$ successes in $n$ trials
- 3. Compute posterior: $p(\theta | \mathcal{D}) = \text{Beta}(\alpha_0 + k, \beta_0 + n - k)$
- 4. Find $\theta_L = F^{-1}(\alpha/2; \alpha_0+k, \beta_0+n-k)$
- 5. Find $\theta_U = F^{-1}(1 - \alpha/2; \alpha_0+k, \beta_0+n-k)$ where $F$ is Beta CDF

## Numeric examples

```json
[
  {
    "setup": "Prior: Beta(1,1). Data: 8 wins in 10 matches. 95% credible interval.",
    "steps": "Posterior = Beta(1+8, 1+2) = Beta(9,3). $\\theta_L = \\text{inv-cdf}(0.025;9,3) \\approx 0.48$, $\\theta_U = \\text{inv-cdf}(0.975;9,3) \\approx 0.92$",
    "expected": "$[0.48, 0.92]$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Interval Estimation for a Binomial Proportion", "authors": "Brown, L.D., Cai, T.T., DasGupta, A.", "year": 2001, "doi": "10.1214/ss/1009213286", "url": "https://doi.org/10.1214/ss/1009213286", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Probable Inference, the Law of Succession, and Statistical Inference", "authors": "Wilson, E.B.", "year": 1927, "doi": "10.1080/01621459.1927.10502953", "url": "https://doi.org/10.1080/01621459.1927.10502953", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bayesian Data Analysis (3rd ed.)", "authors": "Gelman, A., Carlin, J.B., Stern, H.S., Dunson, D.B., Vehtari, A., Rubin, D.B.", "year": 2013, "doi": "", "url": "CRC Press", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "A Mathematical Theory of Communication", "authors": "Shannon, C.E.", "year": 1948, "doi": "10.1002/j.1538-7305.1948.tb01338.x", "url": "https://doi.org/10.1002/j.1538-7305.1948.tb01338.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, A. et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b16018", "doi": "10.1201/b16018", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Interval Estimation for a Binomial Proportion", "doi": "", "status": "pending_verification"}
- {"title": "Brown, L.D., Cai, T.T., DasGupta, A.", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Posterior predictive: } p(\\tilde{y}=1 \\mid \\mathcal{D}) = \\int_0^1 \\theta\\,p(\\theta \\mid \\mathcal{D})\\,d\\theta. \\\\ \\text{Beta–Binomial update: } \\theta \\mid k,n \\sim \\text{Beta}(\\alpha_0+k,\\ \\beta_0+n-k). \\\\ \\text{Wilson interval: } \\tilde{p} \\pm z_{\\alpha/2}\\sqrt{\\frac{\\tilde{p}(1-\\tilde{p})}{n}+\\frac{z^2_{\\alpha/2}}{4n^2}}\\Big/\\left(1+\\frac{z^2_{\\alpha/2}}{n}\\right). \\\\ \\text{Binary entropy confidence: } H(p) = -p\\log_2 p-(1-p)\\log_2(1-p),\\quad C(p)=1-H(p). \\\\ \\text{Confidence width: } w = U_\\alpha - L_\\alpha.",
    "formula_name": "Prediction Confidence Engine (theoretical formulation: Bayesian posterior predictive intervals and Wilson/Clopper–Pearson confidence bounds on predicted probabilities, with information-theoretic entropy-based confidence)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\mathbb{P}(\\theta_L \\leq \\theta \\leq \\theta_U | \\mathcal{D}) = 1 - \\alpha",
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
      "qwen/qwen3.7-flash": "c(x)=\\exp(-lambda\\cdotfrac{1}{k}sum_{k=1}^k\\|f_{\\theta_k}(x)-\\bar{f}(x)\\|^2)\\quad\\bar{f}(x)=frac{1}{k}sum_{k=1}^kf_{\\theta_k}(x)",
      "anthropic/claude-haiku-5.5": "\\text{posteriorpredictive:}p(\\tilde{y}=1\\mid\\mathcal{d})=int_0^1\\theta\\p(\\theta\\mid\\mathcal{d})\\d\\theta.\\\\\\text{beta-binomialupdate:}\\theta\\midkn\\sim\\text{beta}(\\alpha_0+k\\\\beta_0+n-k).\\\\\\text{wilsoninterval:}\\tilde{p}\\pmz_{\\alpha/2}\\sqrt{frac{\\tilde{p}(1-\\tilde{p})}{n}+frac{z^2_{\\alpha/2}}{4n^2}}\\big/(1+frac{z^2_{\\alpha/2}}{n}).\\\\\\text{binaryentropyconfidence:}h(p)=-p\\log_2p-(1-p)\\log_2(1-p)\\quadc(p)=1-h(p).\\\\\\text{confidencewidth:}w=u_\\alpha-l_\\alpha.",
      "deepseek/deepseek-r1-0528": "\\mathbb{p}(\\theta_l\\leq\\theta\\leq\\theta_u|\\mathcal{d})=1-\\alpha"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\bar{f}(x)",
        "c(x)",
        "f_{\\theta_k}(x)",
        "lambda"
      ],
      "anthropic/claude-haiku-5.5": [
        "c(p)",
        "h(p)",
        "k",
        "n",
        "p̃",
        "w",
        "z_{α/2}",
        "α0β0",
        "θ"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\alpha",
        "\\mathcal{d}",
        "\\theta",
        "k",
        "n"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "anthropic/claude-haiku-5.5": [
        "10.1002/j.1538-7305.1948.tb01338.x",
        "10.1080/01621459.1927.10502953",
        "10.1214/ss/1009213286",
        "bayesiandataanalysis(3rded.)"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1201/b16018",
        "10.1214/ss/1009213286",
        "authors",
        "bayesiandataanalysis",
        "brownl.d.cait.t.dasguptaa.",
        "doi",
        "gelmana.etal.",
        "intervalestimationforabinomialproportion",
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
      "anthropic/claude-haiku-5.5": "Point forecast ≈ 0.68 with 95% interval roughly [0.54, 0.79]; interval width ≈ 0.25; low entropy-confidence score indicates the forecast is far from certainty, consistent with the wide interval.",
      "deepseek/deepseek-r1-0528": "$[0.48, 0.92]$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


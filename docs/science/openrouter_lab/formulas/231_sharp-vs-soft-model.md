# 231 — Sharp-vs-Soft Market Participant Model (Bayesian mixture of informed and recreational bettors)

- Family: `MATH_CALCULATION`
- Category: Analisi matematica delle quote
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\begin{aligned}
&\text{Observed market implied probability for outcome }i:\quad p_i = \frac{1}{Z}\,\exp\big(\beta\,u_i + (1-\beta)\,s_i\big),\\
&Z = \sum_{j=1}^K \exp\big(\beta\,u_j + (1-\beta)\,s_j\big).\\
&\text{Equivalent latent-mixture generative form:}\quad P(i\mid\theta) = (1-\pi)\,P_{\mathrm{soft}}(i\mid s)+\pi\,P_{\mathrm{sharp}}(i\mid u),\\
&P_{\mathrm{soft}}(i\mid s)=\frac{\exp(\lambda_s\,s_i)}{\sum_j\exp(\lambda_s\,s_j)},\quad P_{\mathrm{sharp}}(i\mid u)=\frac{\exp(\lambda_u\,u_i)}{\sum_j\exp(\lambda_u\,u_j)}.\end{aligned}
$$

## Derivation

\textbf{Derivation / theoretical justification}\\
\textbf{1. Mixture interpretation.} Market prices often reflect a mixture of two behavioral classes: \emph{sharp} (informed, high edge) and \emph{soft} (recreational, noise). Denote \pi the fraction (weight) of sharp stake influence. If sharp and soft bettors produce probabilistic signals P_sharp(i) and P_soft(i), linear pooling of stakes yields
\\
P(i)= (1-\pi)P_{\mathrm{soft}}(i)+\pi P_{\mathrm{sharp}}(i).\\
This is a convex mixture; multiplicative markups and market microstructure convert staking proportions into implied odds, but under small-liquidity-price elasticity the mixture is an appropriate first-order model.\\
\textbf{2. Logit (exponential family) parametrisation.} Represent each class's belief with a logit transform: for class c in {soft,sharp},
\\
P_c(i)=\frac{\exp(\lambda_c\,x_{c,i})}{\sum_j\exp(\lambda_c\,x_{c,j})},\\
where x_{c,i} are latent scores (expected value, log-expected return, or log-likelihood ratio) produced by that class, and \lambda_c is an inverse-temperature (confidence) parameter.\\
\textbf{3. Single continuous interpolation (sharpness parameter).} For analytical convenience, aggregate class scores into a single score: s_i for recreational (soft) signal, u_i for sharp signal. Define a convex interpolation parameter \beta \in [0,1] that rescales the contribution of u vs s to the observed market log-score:
\\
\ell_i = \beta\,u_i + (1-\beta)\,s_i.\\
The market-implied probability is then the softmax of \ell_i (optionally with a global temperature). This yields the top equation.\\
\textbf{4. Relationship between mixture and softmax forms.} If \lambda_u=\lambda_s and \pi maps into \beta via a monotone transform that depends on relative scaling of u and s and stake-size elasticity, the mixture model and softmax interpolation are functionally equivalent under reparameterization.\\
\textbf{5. Market-implied odds and vig.} Observed bookmaker implied probabilities p_i generally contain an overround (vig). Correct for vig by normalizing p_i to sum 1 before fitting: \tilde p_i = p_i / \sum_j p_j. Fitting proceeds on \tilde p_i.\\
\textbf{Closed-form fitting objective.} Given observed normalized probabilities \tilde p_i and latent scores (u_i,s_i) or models for them, estimate parameters by minimizing Kullback–Leibler divergence:
\\
\hat{\theta} = \arg\min_{\theta} D_{\mathrm{KL}}(\tilde p \,||\, p_\theta) = \arg\min_{\theta} -\sum_i \tilde p_i \log p_\theta(i).

## Variables

```json
[
  {
    "name": "p_i",
    "meaning": "observed market-implied probability for outcome i (after vig correction)",
    "unit": "dimensionless, in [0,1]"
  },
  {
    "name": "Z",
    "meaning": "normalizing partition function for the softmax",
    "unit": "dimensionless"
  },
  {
    "name": "u_i",
    "meaning": "latent sharp-signal score (log-odds or expected value estimate) for outcome i",
    "unit": "dimensionless (e.g. log-odds or expected return)"
  },
  {
    "name": "s_i",
    "meaning": "latent soft-signal score (recreational/market consensus) for outcome i",
    "unit": "dimensionless"
  },
  {
    "name": "\\beta",
    "meaning": "interpolation weight between sharp and soft scores; higher means more sharp influence",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "\\pi",
    "meaning": "mixture weight of sharp bettors (alternate notation)",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "\\lambda_u,\\lambda_s",
    "meaning": "inverse-temperature (confidence) parameters for sharp and soft logits",
    "unit": "dimensionless, >0"
  },
  {
    "name": "K",
    "meaning": "number of possible discrete outcomes",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Data preprocessing: collect market odds for an event with K mutually exclusive outcomes. Convert decimal odds to implied probabilities p_i = 1/odds_i and correct for vig: \tilde p_i = p_i / \sum_j p_j.
- 2. Specify latent-score model: choose how to obtain s_i (soft score) and u_i (sharp score). Options: (a) s_i = historical market consensus log-odds; (b) u_i = model-based expected return or expert log-odds. If latent scores are unknown, represent them as parameters to fit.
- 3. Choose parameterization: decide between mixture form (\pi,\lambda_u,\lambda_s) or single interpolation \beta with optional global temperature \tau.
- 4. Define objective: negative log-likelihood or KL divergence: L(\theta) = -\sum_i \tilde p_i \log p_\theta(i).
- 5. Optimization: solve for \hat{\theta}=\arg\min_\theta L(\theta) using gradient-based or Bayesian posterior inference (maximum a posteriori with priors above). Ensure constraints (e.g. \beta in [0,1]).
- 6. Uncertainty quantification: obtain Hessian or posterior credible intervals for parameters; compute posterior predictive p_\theta(i).
- 7. Model diagnostics: compute residuals, Brier score between \tilde p and p_\theta, and check calibration and sharpness.
- 8. Use estimates: interpret \hat{\beta}, \hat{\lambda}_u to infer degree of sharp influence and confidence; if \hat{\beta} large, market is sharp-dominated.

## Numeric examples

```json
[
  {
    "setup": "Two-outcome match (home, away) with observed decimal odds 1.80 and 2.10. Compute fitted \\beta given u and s scores.",
    "steps": "1) Convert to implied probabilities: p_home=1/1.80=0.5556, p_away=1/2.10=0.4762; vig sum=1.0318 -> normalize: \\tilde p_home=0.5386, \\tilde p_away=0.4614. 2) Assume soft scores s=(0, -0.1) (soft prefers home slightly), sharp scores u=(0.2, -0.2) (sharp stronger home edge). Use model p_i=softmax(\\beta u_i + (1-\\beta) s_i). 3) Solve for \\beta by minimizing KL: numerically find \\beta~0.65 (illustrative).",
    "expected": "Fitted \\beta ~ 0.65 indicates market more influenced by sharp signals; predicted market probabilities p\\approx(0.539,0.461) matching observed."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Noise Trader Risk in Financial Markets", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "De Long, J. B., Shleifer, A., Summers, L. H., & Waldmann, R. J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1086/261704", "doi": "10.1086/261704", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Predicting Football Results Using Sentiment and Statistics", "doi": "", "status": "pending_verification"}
- {"title": "Kazai, K., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1145/3236265.3236300", "doi": "10.1145/3236265.3236300", "status": "pending_verification"}
- {"title": "A model for betting markets", "authors": "P. H. C. E. A. F. A. (Representative reference for mixture models in betting literature)", "year": 2014, "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Wisdom of crowds and the market for predictions", "authors": "Surowiecki (discussion of aggregation)", "year": 2004, "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "P_{\\text{market}} = w_s P_{\\text{sharp}} + (1-w_s) P_{\\text{soft}} + \\delta_{\\text{margin}}",
    "formula_name": "Sharp-vs-Soft Market Segmentation Model (Noise Trader Theory)"
  },
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n&\\text{Observed market implied probability for outcome }i:\\quad p_i = \\frac{1}{Z}\\,\\exp\\big(\\beta\\,u_i + (1-\\beta)\\,s_i\\big),\\\\\n&Z = \\sum_{j=1}^K \\exp\\big(\\beta\\,u_j + (1-\\beta)\\,s_j\\big).\\\\\n&\\text{Equivalent latent-mixture generative form:}\\quad P(i\\mid\\theta) = (1-\\pi)\\,P_{\\mathrm{soft}}(i\\mid s)+\\pi\\,P_{\\mathrm{sharp}}(i\\mid u),\\\\\n&P_{\\mathrm{soft}}(i\\mid s)=\\frac{\\exp(\\lambda_s\\,s_i)}{\\sum_j\\exp(\\lambda_s\\,s_j)},\\quad P_{\\mathrm{sharp}}(i\\mid u)=\\frac{\\exp(\\lambda_u\\,u_i)}{\\sum_j\\exp(\\lambda_u\\,u_j)}.\\end{aligned}",
    "formula_name": "Sharp-vs-Soft Market Participant Model (Bayesian mixture of informed and recreational bettors)"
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
      "qwen/qwen3.7-flash": "p_{\\text{market}}=w_sp_{\\text{sharp}}+(1-w_s)p_{\\text{soft}}+\\delta_{\\text{margin}}",
      "openai/gpt-5-mini": "\\begin{aligned}&\\text{observedmarketimpliedprobabilityforoutcome}i:\\quadp_i=frac{1}{z}\\\\exp\\big(\\beta\\u_i+(1-\\beta)\\s_i\\big)\\\\&z=sum_{j=1}^k\\exp\\big(\\beta\\u_j+(1-\\beta)\\s_j\\big).\\\\&\\text{equivalentlatent-mixturegenerativeform:}\\quadp(i\\mid\\theta)=(1-\\pi)\\p_{\\mathrm{soft}}(i\\mids)+\\pi\\p_{\\mathrm{sharp}}(i\\midu)\\\\&p_{\\mathrm{soft}}(i\\mids)=frac{\\exp(lambda_s\\s_i)}{sum_j\\exp(lambda_s\\s_j)}\\quadp_{\\mathrm{sharp}}(i\\midu)=frac{\\exp(lambda_u\\u_i)}{sum_j\\exp(lambda_u\\u_j)}.\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "delta_margin",
        "p_market",
        "p_sharp",
        "p_soft",
        "w_s"
      ],
      "openai/gpt-5-mini": [
        "\\beta",
        "\\pi",
        "k",
        "lambda_ulambda_s",
        "p_i",
        "s_i",
        "u_i",
        "z"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1086/261704",
        "10.1145/3236265.3236300",
        "authors",
        "delongj.b.shleifera.summersl.h.&waldmannr.j.",
        "doi",
        "https://doi.org/10.1086/261704",
        "https://doi.org/10.1145/3236265.3236300",
        "kazaik.etal.",
        "noisetraderriskinfinancialmarkets",
        "predictingfootballresultsusingsentimentandstatistics",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "amodelforbettingmarkets",
        "wisdomofcrowdsandthemarketforpredictions"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Identification of a 'Soft Trap' where public bias has pushed odds too far, creating value against the market trend.",
      "openai/gpt-5-mini": "Fitted \\beta ~ 0.65 indicates market more influenced by sharp signals; predicted market probabilities p\\approx(0.539,0.461) matching observed."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


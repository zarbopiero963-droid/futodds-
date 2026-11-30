# 151 — Binary Logistic Regression (Maximum Likelihood)

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Model: }\; P(Y=1\mid x;\beta)=\sigma(\beta^T x)=\frac{1}{1+e^{-\beta^T x}} \\
\text{Log-likelihood: }\; \ell(\beta)=\sum_{i=1}^n \left[y_i\log\sigma(\beta^T x_i)+(1-y_i)\log(1-\sigma(\beta^T x_i))\right] \\
\text{Gradient: }\; \nabla_\beta\ell(\beta)=\sum_{i=1}^n (y_i-\sigma(\beta^T x_i))x_i \\
\text{Hessian: }\; H(\beta)=-\sum_{i=1}^n \sigma(\beta^T x_i)(1-\sigma(\beta^T x_i))x_i x_i^T \\
\text{MAP with Gaussian prior }\beta\sim\mathcal{N}(0,\tau^2 I):\; \ell_{\text{MAP}}(\beta)=\ell(\beta)-\frac{1}{2\tau^2}\|\beta\|_2^2
$$

## Derivation

We start from the Bernoulli conditional likelihood for independent observations (i=1..n): \\
P(y_i\mid x_i,\beta)=\sigma(\beta^T x_i)^{y_i}(1-\sigma(\beta^T x_i))^{1-y_i}. \\
The log-likelihood is then \\
\ell(\beta)=\sum_i\left[y_i\log\sigma(\beta^T x_i)+(1-y_i)\log(1-\sigma(\beta^T x_i))\right]. \\
Use \sigma'(z)=\sigma(z)(1-\sigma(z)). Differentiating: \\
\nabla_\beta\ell(\beta)=\sum_i \left[\frac{y_i\sigma'(\beta^T x_i)}{\sigma(\beta^T x_i)}-\frac{(1-y_i)\sigma'(\beta^T x_i)}{1-\sigma(\beta^T x_i)}\right]x_i. \\
Substitute \sigma' and simplify: numerator becomes y_i(1-\sigma)- (1-y_i)\sigma = y_i - \sigma(\beta^T x_i). Hence \nabla_\beta\ell(\beta)=\sum_i (y_i-\sigma(\beta^T x_i))x_i. \\
The Hessian uses second derivative: \\
H(\beta)=\sum_i -\sigma(\beta^T x_i)(1-\sigma(\beta^T x_i))x_i x_i^T. \\
Setting gradient to zero yields the ML condition, which has no closed-form solution in general; solve via Newton-Raphson: \\
\beta_{t+1}=\beta_t - H(\beta_t)^{-1}\nabla_\beta\ell(\beta_t). \\
MAP derivation: add log prior -\frac{1}{2\tau^2}\|\beta\|^2 to log-likelihood and differentiate to get \nabla\ell_{MAP}(\beta)=\nabla\ell(\beta)-\frac{1}{\tau^2}\beta.

## Variables

```json
[
  {
    "name": "Y, y_i",
    "meaning": "binary response (0 or 1) for observation i",
    "unit": "dimensionless"
  },
  {
    "name": "x_i",
    "meaning": "feature column vector for observation i (including constant 1 if intercept)",
    "unit": "various; see covariate units"
  },
  {
    "name": "\\beta",
    "meaning": "parameter vector (weights) including intercept",
    "unit": "response-unit per feature-unit"
  },
  {
    "name": "n",
    "meaning": "number of independent observations",
    "unit": "count"
  },
  {
    "name": "\\sigma(z)",
    "meaning": "logistic sigmoid function = 1/(1+e^{-z})",
    "unit": "dimensionless"
  },
  {
    "name": "\\ell(\\beta)",
    "meaning": "log-likelihood",
    "unit": "nats"
  }
]
```

## Theoretical algorithm

- 1. Preprocess: assemble design matrix X\in\mathbb{R}^{n\times p} and response vector y\in\{0,1\}^n; optionally standardize predictors (zero mean, unit variance) to improve conditioning.
- 2. Initialize \beta^{(0)} (e.g., zero vector or small random); set t=0.
- 3. Compute p_i=\sigma(\beta^{(t)T} x_i) for all i.
- 4. Compute gradient g=\sum_i (y_i-p_i)x_i and Hessian H=-\sum_i p_i(1-p_i) x_i x_i^T (or approximate Hessian diagonal if using quasi-Newton).
- 5. Solve H \Delta = g for update direction \Delta (note sign) and set \beta^{(t+1)}=\beta^{(t)}+\Delta. For MAP add -\beta/\tau^2 to g and -I/\tau^2 to H.
- 6. Check convergence: if \|\Delta\|< tolerance or change in log-likelihood small, stop; else t\leftarrow t+1 and repeat from step 3.
- 7. After convergence, compute standard errors from negative inverse Hessian: Var(\hat\beta)\approx -(H(\hat\beta))^{-1}.

## Numeric examples

```json
[
  {
    "setup": "n=4 observations, two predictors with intercept: x_1=(1,0.0,0.0), x_2=(1,1.0,0.0), x_3=(1,0.0,1.0), x_4=(1,1.0,1.0). Responses y=[0,0,1,1]. Initialize \\beta^{(0)}=0.",
    "steps": "Compute p_i=0.5 for all i. Gradient g=\\sum (y_i-p_i)x_i = (0.0, (0-0.5)+(0-0.5)+(1-0.5)+(1-0.5) w.r.t first predictor) = (0,1,1). Hessian H=-\\sum p_i(1-p_i)x_ix_i^T with p_i(1-p_i)=0.25. Compute H = -0.25 \\sum x_ix_i^T = -0.25 [[4,2,2],[2,2,1],[2,1,2]] = negative definite matrix. Solve H\\Delta=g gives an update \\Delta approx (0.5,1,1) (numeric linear solve). Update \\beta^{(1)}=\\Delta.",
    "expected": "After one Newton step parameters move toward separating hyperplane; further iterations converge to \\beta approx (0,2.197,2.197) (log-odds doubling for each predictor) producing probabilities 0.5-> 0/1 pattern consistent with labels."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Elements of Statistical Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hastie, Tibshirani, Friedman", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-84858-7", "doi": "10.1007/978-0-387-84858-7", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Bias reduction of maximum likelihood estimates", "doi": "", "status": "pending_verification"}
- {"title": "Heinze, A., & Schemper, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/sim.1047", "doi": "10.1002/sim.1047", "status": "pending_verification"}
- {"title": "Logistic Regression — A Primer", "doi": "", "status": "pending_verification"}
- {"title": "Agresti, A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781118548387", "doi": "10.1002/9781118548387", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Model: }\\; P(Y=1\\mid x;\\beta)=\\sigma(\\beta^T x)=\\frac{1}{1+e^{-\\beta^T x}} \\\\\n\\text{Log-likelihood: }\\; \\ell(\\beta)=\\sum_{i=1}^n \\left[y_i\\log\\sigma(\\beta^T x_i)+(1-y_i)\\log(1-\\sigma(\\beta^T x_i))\\right] \\\\\n\\text{Gradient: }\\; \\nabla_\\beta\\ell(\\beta)=\\sum_{i=1}^n (y_i-\\sigma(\\beta^T x_i))x_i \\\\\n\\text{Hessian: }\\; H(\\beta)=-\\sum_{i=1}^n \\sigma(\\beta^T x_i)(1-\\sigma(\\beta^T x_i))x_i x_i^T \\\\\n\\text{MAP with Gaussian prior }\\beta\\sim\\mathcal{N}(0,\\tau^2 I):\\; \\ell_{\\text{MAP}}(\\beta)=\\ell(\\beta)-\\frac{1}{2\\tau^2}\\|\\beta\\|_2^2",
    "formula_name": "Binary Logistic Regression (Maximum Likelihood)"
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
      "qwen/qwen3.7-flash": "p(y=1|\\mathbf{x})=sigma(\\mathbf{x}^\\top\\boldsymbol{\\beta})=frac{1}{1+e^{-\\mathbf{x}^\\top\\boldsymbol{\\beta}}}",
      "openai/gpt-5-mini": "\\text{model:}\\p(y=1\\midx\\beta)=sigma(\\beta^tx)=frac{1}{1+e^{-\\beta^tx}}\\\\\\text{log-likelihood:}\\\\ell(\\beta)=sum_{i=1}^n[y_i\\logsigma(\\beta^tx_i)+(1-y_i)\\log(1-sigma(\\beta^tx_i))]\\\\\\text{gradient:}\\\\nabla_\\beta\\ell(\\beta)=sum_{i=1}^n(y_i-sigma(\\beta^tx_i))x_i\\\\\\text{hessian:}\\h(\\beta)=-sum_{i=1}^nsigma(\\beta^tx_i)(1-sigma(\\beta^tx_i))x_ix_i^t\\\\\\text{mapwithgaussianprior}\\beta\\sim\\mathcal{n}(0\\tau^2i):\\\\ell_{\\text{map}}(\\beta)=\\ell(\\beta)-frac{1}{2\\tau^2}\\|\\beta\\|_2^2"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\boldsymbol{\\beta}",
        "\\mathbf{x}",
        "sigma(\\cdot)",
        "y"
      ],
      "openai/gpt-5-mini": [
        "\\beta",
        "\\ell(\\beta)",
        "n",
        "sigma(z)",
        "x_i",
        "yy_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "openai/gpt-5-mini": [
        "10.1002/9781118548387",
        "10.1002/sim.1047",
        "10.1007/978-0-387-84858-7",
        "agrestia.",
        "authors",
        "biasreductionofmaximumlikelihoodestimates",
        "doi",
        "hastietibshiranifriedman",
        "heinzea.&schemperm.",
        "https://doi.org/10.1002/sim.1047",
        "https://link.springer.com/book/10.1007/978-0-387-84858-7",
        "https://onlinelibrary.wiley.com/doi/book/10.1002/9781118548387",
        "logisticregression-aprimer",
        "theelementsofstatisticallearning",
        "title",
        "url",
        "year"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


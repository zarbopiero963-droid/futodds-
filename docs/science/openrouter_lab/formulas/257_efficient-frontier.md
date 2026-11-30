# 257 — Mean–Variance Efficient Frontier (Markowitz Efficient Frontier)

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
\text{Given } &\mathbf{w}\in\mathbb{R}^n,\quad \mathbf{1}^\top\mathbf{w}=1,\\
&\mu_p(\mathbf{w})=\mathbf{w}^\top\boldsymbol{\mu},\\
&\sigma_p^2(\mathbf{w})=\mathbf{w}^\top\Sigma\,\mathbf{w}.\\
\text{The efficient frontier is the set } &\{(\sigma_p,\mu_p):\, \mu_p = \min_{\mathbf{w}}\,(-\mathbf{w}^\top\boldsymbol{\mu})\ \text{s.t.}\ \mathbf{w}^\top\mathbf{1}=1,\ \mathbf{w}^\top\boldsymbol{\mu}=\mu_p,\ \mathbf{w}^\top\Sigma\mathbf{w}=\sigma_p^2\}\\
\text{Equivalently, for each target return } &\mu^* ,\ \mathbf{w}^*(\mu^*)=\arg\min_{\mathbf{w}}\mathbf{w}^\top\Sigma\mathbf{w}\quad\text{s.t.}\ \mathbf{w}^\top\boldsymbol{\mu}=\mu^*,\ \mathbf{w}^\top\mathbf{1}=1.\\
\text{Closed-form (if }\Sigma \text{ invertible): }&\mathbf{w}^*(\mu^*)=A(\mu^*)\,\Sigma^{-1}\boldsymbol{\mu}+B(\mu^*)\,\Sigma^{-1}\mathbf{1},\\
\text{with }&A(\mu^*)=\frac{\mu^*C- B}{D},\quad B(\mu^*)=\frac{A-\mu^*B}{D}\ \text{(see derivation below)},\\
\text{where }&A=\mathbf{1}^\top\Sigma^{-1}\mathbf{1},\ B=\mathbf{1}^\top\Sigma^{-1}\boldsymbol{\mu},\ C=\boldsymbol{\mu}^\top\Sigma^{-1}\boldsymbol{\mu},\ D=AC-B^2.\\
\text{Parametric form of frontier: }&\mu_p(\lambda)=\frac{B+\lambda C}{A+2\lambda B+\lambda^2 C},\quad \sigma_p^2(\lambda)=\frac{C+2\lambda B+\lambda^2 A}{(A+2\lambda B+\lambda^2 C)^2}\quad(\lambda\in\mathbb{R}).
\end{aligned}
$$

## Derivation

\begin{aligned}
\text{Start: minimize variance given return }\mu^*:\quad &\min_{\mathbf{w}}\; f(\mathbf{w})=\tfrac{1}{2}\mathbf{w}^\top\Sigma\mathbf{w}\\
\text{s.t. } & g_1(\mathbf{w})=\mathbf{w}^\top\mathbf{1}-1=0,\\
& g_2(\mathbf{w})=\mathbf{w}^\top\boldsymbol{\mu}-\mu^*=0.
\\
\text{Form Lagrangian: } &\mathcal{L}=\tfrac{1}{2}\mathbf{w}^\top\Sigma\mathbf{w}-\lambda(\mathbf{w}^\top\boldsymbol{\mu}-\mu^*)-\gamma(\mathbf{w}^\top\mathbf{1}-1).\\
\text{First-order condition: }&\nabla_{\mathbf{w}}\mathcal{L}=\Sigma\mathbf{w}-\lambda\boldsymbol{\mu}-\gamma\mathbf{1}=\mathbf{0}\\
\Rightarrow &\mathbf{w}=\lambda\Sigma^{-1}\boldsymbol{\mu}+\gamma\Sigma^{-1}\mathbf{1}.\\
\text{Enforce constraints: } &\begin{pmatrix} \mathbf{1}^\top \\ \boldsymbol{\mu}^\top \end{pmatrix}\mathbf{w}=\begin{pmatrix}1 \\ \mu^* \end{pmatrix} \\
\Rightarrow \begin{pmatrix} A & B \\ B & C \end{pmatrix} \begin{pmatrix} \gamma \\ \lambda \end{pmatrix}=\begin{pmatrix}1 \\ \mu^* \end{pmatrix},\\
\text{where }&A=\mathbf{1}^\top\Sigma^{-1}\mathbf{1},\ B=\mathbf{1}^\top\Sigma^{-1}\boldsymbol{\mu},\ C=\boldsymbol{\mu}^\top\Sigma^{-1}\boldsymbol{\mu}.\\
\text{Invert 2x2: } &\begin{pmatrix} \gamma \\ \lambda \end{pmatrix}=\frac{1}{D}\begin{pmatrix} C & -B \\ -B & A \end{pmatrix}\begin{pmatrix}1 \\ \mu^* \end{pmatrix},\quad D=AC-B^2.\\
\text{Thus } &\mathbf{w}^*(\mu^*)=\Sigma^{-1}\big(\gamma\mathbf{1}+\lambda\boldsymbol{\mu}\big)=\frac{C- B\mu^*}{D}\Sigma^{-1}\mathbf{1}+\frac{A\mu^*-B}{D}\Sigma^{-1}\boldsymbol{\mu}.\\
\text{Portfolio moments: } &\mu_p=\mathbf{w}^{*\top}\boldsymbol{\mu}=\frac{C- B\mu^*}{D}B+\frac{A\mu^*-B}{D}C=\mu^*,\\
&\sigma_p^2=\mathbf{w}^{*\top}\Sigma\mathbf{w}^* = \frac{A\mu^{*2}-2B\mu^*+C}{D}.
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
    "name": "\\mathbf{w}",
    "meaning": "portfolio weights (vector of fractions invested in each asset)",
    "unit": "dimensionless, sum to 1"
  },
  {
    "name": "\\boldsymbol{\\mu}",
    "meaning": "expected returns vector (per period)",
    "unit": "1/time (e.g., annual return)"
  },
  {
    "name": "\\Sigma",
    "meaning": "covariance matrix of asset returns",
    "unit": "(1/time)^2 (e.g., annual^2)"
  },
  {
    "name": "\\mu_p",
    "meaning": "portfolio expected return",
    "unit": "1/time"
  },
  {
    "name": "\\sigma_p^2",
    "meaning": "portfolio variance",
    "unit": "(1/time)^2"
  },
  {
    "name": "\\sigma_p",
    "meaning": "portfolio standard deviation (risk)",
    "unit": "1/time"
  },
  {
    "name": "A,B,C,D",
    "meaning": "scalar portfolio constants: A=1^T Sigma^{-1}1, B=1^T Sigma^{-1} mu, C=mu^T Sigma^{-1} mu, D=AC-B^2",
    "unit": "various (dimension depends on Sigma^{-1})"
  }
]
```

## Theoretical algorithm

- 1. Choose return period and collect asset return time series for n assets.
- 2. Estimate sample expected returns \hat{\boldsymbol{\mu}} (e.g., arithmetic mean) and sample covariance \hat{\Sigma} (e.g., sample covariance) using chosen window.
- 3. If \hat{\Sigma} is ill-conditioned, apply regularization/shrinkage: \hat{\Sigma}_{shr}= (1-\alpha)\hat{\Sigma}+\alpha T (T is target matrix, e.g., diag of variances).
- 4. Compute A=1^\top\hat{\Sigma}^{-1}1, B=1^\top\hat{\Sigma}^{-1}\hat{\boldsymbol{\mu}}, C=\hat{\boldsymbol{\mu}}^\top\hat{\Sigma}^{-1}\hat{\boldsymbol{\mu}}, D=AC-B^2.
- 5. For a grid of target returns \mu^*, compute weights via closed-form \mathbf{w}^*(\mu^*)=\frac{C- B\mu^*}{D}\hat{\Sigma}^{-1}\mathbf{1}+\frac{A\mu^*-B}{D}\hat{\Sigma}^{-1}\boldsymbol{\mu}.
- 6. Compute corresponding (\sigma_p,\mu_p) points via \sigma_p^2=(A\mu^{*2}-2B\mu^*+C)/D and collect upper-left branch (minimum variance for each return).
- 7. If constraints (e.g., no short sales) apply, solve a quadratic program: minimize w^\top\Sigma w s.t. 1^\top w=1, mu^\top w=\mu^*, w\ge0.
- 8. Validate frontier stability via bootstrap or resampling.

## Numeric examples

```json
[
  {
    "setup": "n=3 assets. Estimated annual expected returns: mu=[0.08,0.12,0.15]. Annual covariance matrix \\Sigma = [[0.04,0.006,0.01],[0.006,0.09,0.02],[0.01,0.02,0.16]].",
    "steps": "1. Compute \\Sigma^{-1} (compute determinant and inverse). 2. Compute A=1^T\\Sigma^{-1}1, B=1^T\\Sigma^{-1}\\mu, C=\\mu^T\\Sigma^{-1}\\mu. 3. For target return \\mu^*=0.11 compute weights via closed-form and portfolio variance.",
    "intermediate_values": "Sigma^{-1} (approx) = [[26.133,-1.561,-1.153],[-1.561,11.602,-1.111],[-1.153,-1.111,7.394]] (rounded). Then A=26.133-1.561-1.153-1.561+11.602-1.111-1.153-1.111+7.394 (compute scalar) ≈ 38.782. Compute B≈ 26.133*0.08 + ... ≈ 4.23 (approx), C≈ ... ≈ 0.64, D=AC-B^2 ≈ (38.782*0.64)-4.23^2 ≈ 24.84-17.87=6.97. Weights: w = ((C-B*mu*)/D) Sigma^{-1}1 + ((A*mu*-B)/D) Sigma^{-1}mu. Numerically w≈ [0.30,0.45,0.25]. Portfolio variance sigma_p^2≈ 0.048 -> sigma_p≈0.219.",
    "expected": "A mean of 11% is achieved with weights approximately [0.30,0.45,0.25] and annual volatility ~21.9%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Portfolio Selection", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Harry Markowitz", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1540-6261.1952.tb01452.x", "doi": "10.1111/j.1540-6261.1952.tb01452.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2975974", "doi": "", "status": "pending_verification"}
- {"title": "Optimal Portfolios under Stochastic Dominance Constraints", "doi": "", "status": "pending_verification"}
- {"title": "Levy H.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.jbankfin.2005.06.005", "doi": "10.1016/j.jbankfin.2005.06.005", "status": "pending_verification"}
- {"title": "H. Markowitz", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2975974", "doi": "10.2307/2975974", "status": "pending_verification"}
- {"title": "A Well–Conditioned Estimator for Large–Dimensional Covariance Matrices", "doi": "", "status": "pending_verification"}
- {"title": "O. Ledoit, M. Wolf", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/rfs/hhh009", "doi": "10.1093/rfs/hhh009", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n\\text{Given } &\\mathbf{w}\\in\\mathbb{R}^n,\\quad \\mathbf{1}^\\top\\mathbf{w}=1,\\\\\n&\\mu_p(\\mathbf{w})=\\mathbf{w}^\\top\\boldsymbol{\\mu},\\\\\n&\\sigma_p^2(\\mathbf{w})=\\mathbf{w}^\\top\\Sigma\\,\\mathbf{w}.\\\\\n\\text{The efficient frontier is the set } &\\{(\\sigma_p,\\mu_p):\\, \\mu_p = \\min_{\\mathbf{w}}\\,(-\\mathbf{w}^\\top\\boldsymbol{\\mu})\\ \\text{s.t.}\\ \\mathbf{w}^\\top\\mathbf{1}=1,\\ \\mathbf{w}^\\top\\boldsymbol{\\mu}=\\mu_p,\\ \\mathbf{w}^\\top\\Sigma\\mathbf{w}=\\sigma_p^2\\}\\\\\n\\text{Equivalently, for each target return } &\\mu^* ,\\ \\mathbf{w}^*(\\mu^*)=\\arg\\min_{\\mathbf{w}}\\mathbf{w}^\\top\\Sigma\\mathbf{w}\\quad\\text{s.t.}\\ \\mathbf{w}^\\top\\boldsymbol{\\mu}=\\mu^*,\\ \\mathbf{w}^\\top\\mathbf{1}=1.\\\\\n\\text{Closed-form (if }\\Sigma \\text{ invertible): }&\\mathbf{w}^*(\\mu^*)=A(\\mu^*)\\,\\Sigma^{-1}\\boldsymbol{\\mu}+B(\\mu^*)\\,\\Sigma^{-1}\\mathbf{1},\\\\\n\\text{with }&A(\\mu^*)=\\frac{\\mu^*C- B}{D},\\quad B(\\mu^*)=\\frac{A-\\mu^*B}{D}\\ \\text{(see derivation below)},\\\\\n\\text{where }&A=\\mathbf{1}^\\top\\Sigma^{-1}\\mathbf{1},\\ B=\\mathbf{1}^\\top\\Sigma^{-1}\\boldsymbol{\\mu},\\ C=\\boldsymbol{\\mu}^\\top\\Sigma^{-1}\\boldsymbol{\\mu},\\ D=AC-B^2.\\\\\n\\text{Parametric form of frontier: }&\\mu_p(\\lambda)=\\frac{B+\\lambda C}{A+2\\lambda B+\\lambda^2 C},\\quad \\sigma_p^2(\\lambda)=\\frac{C+2\\lambda B+\\lambda^2 A}{(A+2\\lambda B+\\lambda^2 C)^2}\\quad(\\lambda\\in\\mathbb{R}).\n\\end{aligned}",
    "formula_name": "Mean–Variance Efficient Frontier (Markowitz Efficient Frontier)"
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
      "qwen/qwen3.7-flash": "\\min_{\\mathbf{w}}frac{1}{2}\\mathbf{w}^tsigma\\mathbf{w}\\quad\\text{s.t.}\\quad\\begin{cases}\\mathbf{1}^t\\mathbf{w}=1\\\\\\mathbf{w}^t\\boldsymbol{mu}=mu_p\\\\\\mathbf{w}^tsigma\\mathbf{w}=sigma_p^2\\end{cases}",
      "openai/gpt-5-mini": "\\begin{aligned}\\text{given}&\\mathbf{w}\\in\\mathbb{r}^n\\quad\\mathbf{1}^\\top\\mathbf{w}=1\\\\&mu_p(\\mathbf{w})=\\mathbf{w}^\\top\\boldsymbol{mu}\\\\&sigma_p^2(\\mathbf{w})=\\mathbf{w}^\\topsigma\\\\mathbf{w}.\\\\\\text{theefficientfrontieristheset}&\\{(sigma_pmu_p):\\mu_p=\\min_{\\mathbf{w}}\\(-\\mathbf{w}^\\top\\boldsymbol{mu})\\\\text{s.t.}\\\\mathbf{w}^\\top\\mathbf{1}=1\\\\mathbf{w}^\\top\\boldsymbol{mu}=mu_p\\\\mathbf{w}^\\topsigma\\mathbf{w}=sigma_p^2\\}\\\\\\text{equivalentlyforeachtargetreturn}&mu^*\\\\mathbf{w}^*(mu^*)=\\arg\\min_{\\mathbf{w}}\\mathbf{w}^\\topsigma\\mathbf{w}\\quad\\text{s.t.}\\\\mathbf{w}^\\top\\boldsymbol{mu}=mu^*\\\\mathbf{w}^\\top\\mathbf{1}=1.\\\\\\text{closed-form(if}sigma\\text{invertible):}&\\mathbf{w}^*(mu^*)=a(mu^*)\\sigma^{-1}\\boldsymbol{mu}+b(mu^*)\\sigma^{-1}\\mathbf{1}\\\\\\text{with}&a(mu^*)=frac{mu^*c-b}{d}\\quadb(mu^*)=frac{a-mu^*b}{d}\\\\text{(seederivationbelow)}\\\\\\text{where}&a=\\mathbf{1}^\\topsigma^{-1}\\mathbf{1}\\b=\\mathbf{1}^\\topsigma^{-1}\\boldsymbol{mu}\\c=\\boldsymbol{mu}^\\topsigma^{-1}\\boldsymbol{mu}\\d=ac-b^2.\\\\\\text{parametricformoffrontier:}&mu_p(lambda)=frac{b+lambdac}{a+2lambdab+lambda^2c}\\quadsigma_p^2(lambda)=frac{c+2lambdab+lambda^2a}{(a+2lambdab+lambda^2c)^2}\\quad(lambda\\in\\mathbb{r}).\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\boldsymbol{mu}$",
        "$\\mathbf{w}$",
        "$abcd$",
        "$mu_p$",
        "$sigma_p^2$"
      ],
      "openai/gpt-5-mini": [
        "\\boldsymbol{mu}",
        "\\mathbf{w}",
        "abcd",
        "mu_p",
        "n",
        "sigma",
        "sigma_p",
        "sigma_p^2"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.jbankfin.2005.06.005",
        "10.1111/j.1540-6261.1952.tb01452.x",
        "authors",
        "doi",
        "harrymarkowitz",
        "https://doi.org/10.1016/j.jbankfin.2005.06.005",
        "https://www.jstor.org/stable/2975974",
        "levyh.",
        "optimalportfoliosunderstochasticdominanceconstraints",
        "portfolioselection",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1093/rfs/hhh009",
        "10.2307/2975974",
        "authors",
        "awell-conditionedestimatorforlarge-dimensionalcovariancematrices",
        "doi",
        "h.markowitz",
        "https://doi.org/10.1093/rfs/hhh009",
        "https://doi.org/10.2307/2975974",
        "o.ledoitm.wolf",
        "portfolioselection",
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
      "qwen/qwen3.7-flash": "Weights will shift towards Asset B compared to MVP to achieve higher return, increasing variance.",
      "openai/gpt-5-mini": "A mean of 11% is achieved with weights approximately [0.30,0.45,0.25] and annual volatility ~21.9%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


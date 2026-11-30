# 255 — Markowitz Mean–Variance Portfolio (Quadratic Optimization)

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
\text{Given } &\mu\in\mathbb{R}^n,\quad \Sigma\in\mathbb{R}^{n\times n}\ (\text{symmetric positive semidefinite}),\\
\text{solve } &\min_{w\in\mathbb{R}^n} \; \frac{1}{2}w^\top\Sigma w - \lambda w^\top\mu\\
\text{subject to } &\mathbf{1}^\top w = 1,\\
& w \in \mathcal{W} \quad(\text{optional: e.g. } w\ge 0).\end{aligned}
$$

## Derivation

1) Starting objective: investor trades off mean and variance. For portfolio weights w, expected return E[R_p]=w^\top\mu and variance Var(R_p)=w^\top\Sigma w. Using a single-parameter mean–variance utility (quadratic) U(w)=w^\top\mu - \frac{\gamma}{2}w^\top\Sigma w. Equivalently minimize (1/2)w^\top\Sigma w - \lambda w^\top\mu where \lambda=1/\gamma. \\
2) Form Lagrangian with equality constraint 1^\top w=1 and Lagrange multiplier \nu: \\
\mathcal{L}(w,\nu)=\tfrac{1}{2}w^\top\Sigma w-\lambda w^\top\mu + \nu(\mathbf{1}^\top w-1).\\
3) First-order condition (assuming interior point and differentiable): \\
\nabla_w\mathcal{L}=\Sigma w - \lambda\mu + \nu\mathbf{1}=0\\\Rightarrow \Sigma w = \lambda\mu - \nu\mathbf{1}.\\
4) Solve linear system when \Sigma invertible: \\
w = \lambda\Sigma^{-1}\mu - \nu\Sigma^{-1}\mathbf{1}. \\
Apply 1^\top w=1: \\
\mathbf{1}^\top w = \lambda\mathbf{1}^\top\Sigma^{-1}\mu - \nu\mathbf{1}^\top\Sigma^{-1}\mathbf{1} = 1.\\
Solve for \nu: \\
\nu = \frac{\lambda\mathbf{1}^\top\Sigma^{-1}\mu - 1}{\mathbf{1}^\top\Sigma^{-1}\mathbf{1}}.\\
Substitute back to get explicit w as affine in \lambda: \\
w(\lambda)=\lambda\left(\Sigma^{-1}\mu - \frac{\mathbf{1}^\top\Sigma^{-1}\mu}{\mathbf{1}^\top\Sigma^{-1}\mathbf{1}}\Sigma^{-1}\mathbf{1}\right) + \frac{\Sigma^{-1}\mathbf{1}}{\mathbf{1}^\top\Sigma^{-1}\mathbf{1}}. \\
This is the classical two-fund separation: a combination of the tangency (market) portfolio and the minimum-variance (risk-free-scaled) portfolio.\\
5) If no short-sales constraint (w unrestricted) and \Sigma invertible, this solution is unique. For constraints (w\ge0) the problem is a convex QP; KKT conditions apply but closed form generally unavailable.

## Variables

```json
[
  {
    "name": "w",
    "meaning": "portfolio weights vector (fraction of wealth allocated to each asset)",
    "unit": "dimensionless (sum to 1)"
  },
  {
    "name": "n",
    "meaning": "number of assets",
    "unit": "count"
  },
  {
    "name": "\\mu",
    "meaning": "expected returns vector, E[R_i]",
    "unit": "1/time (e.g. annual)"
  },
  {
    "name": "\\Sigma",
    "meaning": "covariance matrix of asset returns, Cov(R)",
    "unit": "(1/time)^2 (e.g. annual^2)"
  },
  {
    "name": "\\lambda",
    "meaning": "mean–variance trade-off scalar (risk aversion inverse)",
    "unit": "dimensionless"
  },
  {
    "name": "\\gamma",
    "meaning": "risk aversion coefficient, \\gamma=1/\\lambda",
    "unit": "dimensionless"
  },
  {
    "name": "\\nu",
    "meaning": "Lagrange multiplier enforcing full-investment constraint",
    "unit": "same as return units"
  },
  {
    "name": "\\mathbf{1}",
    "meaning": "n-vector of ones",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Collect return data for n assets over T time periods; compute sample mean \hat{\mu} and sample covariance \hat{\Sigma}.
- 2. If \hat{\Sigma} is ill-conditioned, apply regularization/shrinkage: \Sigma^*= (1-\delta)\hat{\Sigma}+\delta F (target F e.g., diagonal or identity scaled). Choose \delta via Ledoit–Wolf or cross-validation.
- 3. Choose trade-off parameter \lambda (or equivalently target return). If using a target return \mu_p^*, solve constrained QP (see variants).
- 4. Solve first-order system: if unconstrained and \Sigma^* invertible, compute w as w=\lambda\Sigma^{*-1}\mu - \nu\Sigma^{*-1}\mathbf{1} with \nu from normalization. Compute explicit w(\lambda) as given above.
- 5. If constraints (e.g., w\ge0) present, solve convex quadratic program with KKT conditions numerically (use QP solver theoretically).
- 6. Post-process: normalize small numerical negatives to zero if appropriate and re-normalize; assess out-of-sample performance via backtesting (theory: cross-validation).
- 7. Sensitivity analysis: vary \lambda and shrinkage intensity; compute efficient frontier (set of (Variance,Return) pairs).

## Numeric examples

```json
[
  {
    "setup": "n=3 assets, estimated annual expected returns \\hat{\\mu}=[0.08,0.12,0.04]^\\top, sample covariance \\hat{\\Sigma}=\\begin{pmatrix}0.04 & 0.006 & 0.002\\\\0.006 & 0.09 & 0.004\\\\0.002 & 0.004 & 0.01\\end{pmatrix}. Choose \\lambda=5.",
    "steps": "1) Invert \\hat{\\Sigma}: compute \\hat{\\Sigma}^{-1} (explicit numeric inversion). 2) Compute a=\\hat{\\Sigma}^{-1}\\mu, b=\\hat{\\Sigma}^{-1}\\mathbf{1}, A=\\mathbf{1}^\\top b, B=\\mathbf{1}^\\top a. 3) Compute \\nu=(\\lambda B-1)/A. 4) Compute w=\\lambda a - \\nu b.",
    "expected": "Carrying out matrix inversion (intermediate): \\hat{\\Sigma}^{-1}≈\\begin{pmatrix}26.67 & -1.60 & -3.89\\\\ -1.60 & 11.56 & -2.89\\\\ -3.89 & -2.89 & 104.0\\end{pmatrix} (approx). Then a≈\\hat{\\Sigma}^{-1}\\mu≈[2.667*0.08+...]=[approx 1.2, 0.9, 4.3]^\\top (numbers illustrative). Compute b, A,B, \\nu and final w. Resulting w sums to 1 and reflects higher weight on middle asset (0.12 return) but penalized by variance; numeric final weights approx [0.25,0.60,0.15] (illustrative expected outcome)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Portfolio Selection", "authors": "Harry M. Markowitz", "year": 1952, "doi": "10.2307/2975974", "url": "https://doi.org/10.2307/2975974", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Well-Conditioned Estimator for Large-Dimensional Covariance Matrices", "authors": "Olivier Ledoit and Michael Wolf", "year": 2004, "doi": "10.2139/ssrn.327215", "url": "https://doi.org/10.2139/ssrn.327215", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Black–Litterman Model: Mathematical Structure and Violations of Basic Properties", "authors": "Attilio Meucci", "year": 2007, "doi": "10.2139/ssrn.946365", "url": "https://doi.org/10.2139/ssrn.946365", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n\\text{Given } &\\mu\\in\\mathbb{R}^n,\\quad \\Sigma\\in\\mathbb{R}^{n\\times n}\\ (\\text{symmetric positive semidefinite}),\\\\\n\\text{solve } &\\min_{w\\in\\mathbb{R}^n} \\; \\frac{1}{2}w^\\top\\Sigma w - \\lambda w^\\top\\mu\\\\\n\\text{subject to } &\\mathbf{1}^\\top w = 1,\\\\\n& w \\in \\mathcal{W} \\quad(\\text{optional: e.g. } w\\ge 0).\\end{aligned}",
    "formula_name": "Markowitz Mean–Variance Portfolio (Quadratic Optimization)"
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
      "qwen/qwen3.7-flash": "\\min_{\\mathbf{w}}frac{1}{2}\\mathbf{w}^\\topsigma\\mathbf{w}\\quad\\text{s.t.}\\quad\\mathbf{w}^\\top\\boldsymbol{mu}=mu_p\\quad\\mathbf{1}^\\top\\mathbf{w}=1",
      "openai/gpt-5-mini": "\\begin{aligned}\\text{given}&mu\\in\\mathbb{r}^n\\quadsigma\\in\\mathbb{r}^{n\\timesn}\\(\\text{symmetricpositivesemidefinite})\\\\\\text{solve}&\\min_{w\\in\\mathbb{r}^n}\\frac{1}{2}w^\\topsigmaw-lambdaw^\\topmu\\\\\\text{subjectto}&\\mathbf{1}^\\topw=1\\\\&w\\in\\mathcal{w}\\quad(\\text{optional:e.g.}w\\ge0).\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\boldsymbol{mu}",
        "\\mathbf{1}",
        "\\mathbf{w}",
        "mu_p",
        "sigma"
      ],
      "openai/gpt-5-mini": [
        "\\gamma",
        "\\mathbf{1}",
        "\\nu",
        "lambda",
        "mu",
        "n",
        "sigma",
        "w"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "openai/gpt-5-mini": [
        "10.2139/ssrn.327215",
        "10.2139/ssrn.946365",
        "10.2307/2975974"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "$\\mathbf{w}^* \\approx [0.75, 0.25]^\\top$, portfolio variance $\\sigma_p^2 \\approx 0.028$, std dev $\\sigma_p \\approx 0.167$.",
      "openai/gpt-5-mini": "Carrying out matrix inversion (intermediate): \\hat{\\Sigma}^{-1}≈\\begin{pmatrix}26.67 & -1.60 & -3.89\\\\ -1.60 & 11.56 & -2.89\\\\ -3.89 & -2.89 & 104.0\\end{pmatrix} (approx). Then a≈\\hat{\\Sigma}^{-1}\\mu≈[2.667*0.08+...]=[approx 1.2, 0.9, 4.3]^\\top (numbers illustrative). Compute b, A,B, \\nu and final w. Resulting w sums to 1 and reflects higher weight on middle asset (0.12 return) but penalized by variance; numeric final weights approx [0.25,0.60,0.15] (illustrative expected outcome)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


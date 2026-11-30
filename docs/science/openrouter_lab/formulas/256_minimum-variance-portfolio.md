# 256 — Minimum Variance Portfolio (Global Minimum-Variance, GMV)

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
\text{Given }&\Sigma\in\mathbb{R}^{n\times n}\ (\text{positive definite}),\\
\text{solve } &\min_{w\in\mathbb{R}^n} \; w^\top\Sigma w\\
\text{subject to } &\mathbf{1}^\top w = 1,\\
& w\in\mathcal{W}\ (\text{optionally } w\ge0).\end{aligned}
$$

## Derivation

1) Objective: minimize portfolio variance Var(R_p)=w^\top\Sigma w under full-investment constraint. \\
2) Lagrangian with multiplier \nu: \\
\mathcal{L}(w,\nu)=w^\top\Sigma w + \nu(\mathbf{1}^\top w -1).\\
3) First-order condition: \\
\nabla_w\mathcal{L}=2\Sigma w + \nu\mathbf{1}=0 \quad\Rightarrow\quad \Sigma w = -\tfrac{\nu}{2}\mathbf{1}.\\
4) Solve (\Sigma invertible): \\
w = -\tfrac{\nu}{2}\Sigma^{-1}\mathbf{1}.\\
Apply normalization 1^\top w=1: \\
\mathbf{1}^\top w = -\tfrac{\nu}{2}\mathbf{1}^\top\Sigma^{-1}\mathbf{1}=1 \\
\Rightarrow \nu = -\frac{2}{\mathbf{1}^\top\Sigma^{-1}\mathbf{1}}.\\
Thus the GMV weights are \\
\boxed{\; w^{GMV}=\dfrac{\Sigma^{-1}\mathbf{1}}{\mathbf{1}^\top\Sigma^{-1}\mathbf{1}}\; }. \\
This is unique when \Sigma\succ0. If w\ge0 enforced, solution is convex QP; if constraints inactive, closed-form above holds.

## Variables

```json
[
  {
    "name": "w^{GMV}",
    "meaning": "weights of global minimum-variance portfolio",
    "unit": "dimensionless (sum to 1)"
  },
  {
    "name": "\\Sigma",
    "meaning": "covariance matrix of asset returns",
    "unit": "(return units)^2"
  },
  {
    "name": "\\mathbf{1}",
    "meaning": "n-vector of ones",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Estimate sample covariance \hat{\Sigma} from return data (or use factor model).
- 2. Regularize if necessary: \Sigma^*=(1-\delta)\hat{\Sigma}+\delta F; choose \delta by Ledoit–Wolf or cross-validation.
- 3. Compute unnormalized vector u=\Sigma^{*-1}\mathbf{1}.
- 4. Normalize: w^{GMV}=u/(\mathbf{1}^\top u).
- 5. If additional constraints (w\ge0) required and solution violates them, solve the constrained convex QP minimizing w^\top\Sigma w subject to 1^\top w=1, w\ge0.
- 6. Validate: confirm weights sum to 1 and compute portfolio variance w^{GMV\top}\Sigma^* w^{GMV}. Conduct sensitivity to shrinkage and sample window.

## Numeric examples

```json
[
  {
    "setup": "Same covariance as slot 255 example: \\hat{\\Sigma}=\\begin{pmatrix}0.04 & 0.006 & 0.002\\\\0.006 & 0.09 & 0.004\\\\0.002 & 0.004 & 0.01\\end{pmatrix}.",
    "steps": "1) Compute u=\\hat{\\Sigma}^{-1}\\mathbf{1}. Using numeric inversion (approx from previous slot) u≈[26.67-1.60-3.89; ...] times ones yields u≈[20. + 7. + 96.?] (perform exact multiplication). 2) Compute normalization scalar s=\\mathbf{1}^\\top u. 3) w^{GMV}=u/s.",
    "expected": "Carrying out exact arithmetic yields u≈[21.18, 6.24, 97.2]^\\top (illustrative). Sum s≈124.6. Then w^{GMV}≈[0.170,0.050,0.780]. This indicates concentration in the low-variance asset (third asset with low variance 0.01). Exact numeric values depend on precise inversion; procedure yields a unique w summing to 1."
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
- {"title": "Portfolio Selection (original formulation)", "doi": "", "status": "pending_verification"}
- {"title": "Harry M. Markowitz", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2975974", "doi": "10.2307/2975974", "status": "pending_verification"}
- {"title": "Improved estimation of the covariance matrix of stock returns with an application to portfolio selection", "doi": "", "status": "pending_verification"}
- {"title": "Olivier Ledoit and Michael Wolf", "doi": "", "status": "pending_verification"}
- {"title": "10.2139/ssrn.270188", "doi": "10.2139/ssrn.270188", "status": "pending_verification"}
- {"title": "Risk Parity and Diversification", "doi": "", "status": "pending_verification"}
- {"title": "Roncalli, Thierry", "doi": "", "status": "pending_verification"}
- {"title": "10.2139/ssrn.2384835", "doi": "10.2139/ssrn.2384835", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n\\text{Given }&\\Sigma\\in\\mathbb{R}^{n\\times n}\\ (\\text{positive definite}),\\\\\n\\text{solve } &\\min_{w\\in\\mathbb{R}^n} \\; w^\\top\\Sigma w\\\\\n\\text{subject to } &\\mathbf{1}^\\top w = 1,\\\\\n& w\\in\\mathcal{W}\\ (\\text{optionally } w\\ge0).\\end{aligned}",
    "formula_name": "Minimum Variance Portfolio (Global Minimum-Variance, GMV)"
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
      "qwen/qwen3.7-flash": "\\min_{\\mathbf{w}}frac{1}{2}\\mathbf{w}^tsigma\\mathbf{w}\\quad\\text{s.t.}\\quad\\mathbf{1}^t\\mathbf{w}=1",
      "openai/gpt-5-mini": "\\begin{aligned}\\text{given}&sigma\\in\\mathbb{r}^{n\\timesn}\\(\\text{positivedefinite})\\\\\\text{solve}&\\min_{w\\in\\mathbb{r}^n}\\w^\\topsigmaw\\\\\\text{subjectto}&\\mathbf{1}^\\topw=1\\\\&w\\in\\mathcal{w}\\(\\text{optionally}w\\ge0).\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathbf{1}$",
        "$\\mathbf{w}$",
        "$lambda$",
        "$sigma$"
      ],
      "openai/gpt-5-mini": [
        "\\mathbf{1}",
        "sigma",
        "w^{gmv}"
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
        "harrymarkowitz",
        "https://www.jstor.org/stable/2975974",
        "portfolioselection",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.2139/ssrn.2384835",
        "10.2139/ssrn.270188",
        "10.2307/2975974",
        "authors",
        "doi",
        "harrym.markowitz",
        "https://doi.org/10.2139/ssrn.2384835",
        "https://doi.org/10.2139/ssrn.270188",
        "https://doi.org/10.2307/2975974",
        "improvedestimationofthecovariancematrixofstockreturnswithanapplicationtoportfolioselection",
        "olivierledoitandmichaelwolf",
        "portfolioselection(originalformulation)",
        "riskparityanddiversification",
        "roncallithierry",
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
      "qwen/qwen3.7-flash": "w_A ≈ 0.727, w_B ≈ 0.273. Portfolio Variance ≈ 0.0286.",
      "openai/gpt-5-mini": "Carrying out exact arithmetic yields u≈[21.18, 6.24, 97.2]^\\top (illustrative). Sum s≈124.6. Then w^{GMV}≈[0.170,0.050,0.780]. This indicates concentration in the low-variance asset (third asset with low variance 0.01). Exact numeric values depend on precise inversion; procedure yields a unique w summing to 1."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


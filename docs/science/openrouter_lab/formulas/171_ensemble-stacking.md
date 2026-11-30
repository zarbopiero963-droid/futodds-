# 171 — Ensemble Stacking (Stacked Generalization) — probabilistic stacking with linear meta-learner and full-variance propagation

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Given base model probabilistic predictions }\hat{p}_{i}^{(m)}=\Pr(Y_i=1\mid X_i, M_m),\quad m=1\dots M,\\
\text{the stacking meta-model (logistic meta-learner) is:}\\
\Pr(Y_i=1\mid X_i) = \sigma\Big(\beta_0 + \sum_{m=1}^M \beta_m \cdot z_{i}^{(m)}\Big),\\
\text{with }z_{i}^{(m)} = \log\frac{\hat{p}_{i}^{(m)}+\epsilon}{1-\hat{p}_{i}^{(m)}+\epsilon} \quad(\text{log-odds transform, }\epsilon>0),\\
\text{or in vector form }\mathbf{z}_i = (1, z_i^{(1)},\dots,z_i^{(M)})^\top,\\
\Pr(Y_i=1\mid X_i)=\sigma(\mathbf{\beta}^\top \mathbf{z}_i),\\
\text{where }\sigma(t)=(1+e^{-t})^{-1}.\\
\text{If base predictions are distributions with covariance }\Sigma_i,\text{ we can propagate uncertainty via a probit latent variable }u_i:\\
u_i \sim \mathcal{N}(\mu_i,\sigma_u^2),\\
\mu_i = \beta_0 + \sum_{m=1}^M \beta_m z_i^{(m)},\\
Y_i = 1\;\text{iff }u_i>0,\\
\Pr(Y_i=1)=1-\Phi\Big(\frac{-\mu_i}{\sqrt{1+\beta^\top \Sigma_i \beta}}\Big),\\
\text{(approximation using linear delta or full Gaussian integral).}
$$

## Derivation

1) Rationale: stacking fits a meta-learner to base-model predictions, treating base outputs as features. For binary outcomes and probabilistic base outputs, use log-odds to map (0,1)\rightarrow\mathbb{R}.\\
2) Start with base predictions for instance i: \hat{p}_i^{(m)}. Apply logit transform: z_i^{(m)}=logit(\hat{p}_i^{(m)})=\log(\hat{p}_i^{(m)}/(1-\hat{p}_i^{(m)})). Small \epsilon added to avoid infinities.\\
3) Meta-learner (generalized linear model with logistic link): P(Y_i=1|z_i)=\sigma(\beta_0+\sum_m\beta_m z_i^{(m)}). This follows from maximum likelihood under Bernoulli observations: maximize L(\beta)=\prod_i \sigma(\beta^\top z_i)^{y_i}(1-\sigma(\beta^\top z_i))^{1-y_i}.\\
4) If base models provide uncertainty (e.g. predictive means and covariances across models: vector \hat{\mathbf{p}}_i with covariance S_i in probability space), we linearize the logit via first-order Taylor: z\approx g(\hat{p}) where g is elementwise logit. Jacobian J_i is diagonal with entries 1/(p(1-p)). Propagate covariance: \Sigma_i = J_i S_i J_i^\top.\\
5) Incorporate \Sigma_i into the meta-predictive distribution by treating the linear predictor as random: \eta_i = \beta^\top \mathbf{z}_i, with Var(\eta_i)=\beta^\top \Sigma_i \beta. For probit or latent Gaussian representation, Y_i=1 iff u_i>0 with u_i\sim\mathcal{N}(\eta_i,1). Marginalizing over \eta_i gives u_i\sim\mathcal{N}(\beta^\top \bar{z}_i,\;1+\beta^\top \Sigma_i \beta) so Pr(Y_i=1)=1-\Phi\left(\frac{-\beta^\top \bar{z}_i}{\sqrt{1+\beta^\top \Sigma_i \beta}}\right).\\
6) For logistic link, similar approximation via logistic-normal integral: E[\sigma(\eta)] with \eta\sim\mathcal{N}(m,s^2) approximated by \sigma\left(\frac{m}{\sqrt{1+\pi s^2/8}}\right) (MacKay/Jaakkola approximation), giving Pr(Y=1)\approx\sigma\left(\frac{\beta^\top \bar{z}_i}{\sqrt{1+\pi\beta^\top \Sigma_i \beta/8}}\right).

## Variables

```json
[
  {
    "name": "Y_i",
    "meaning": "binary target for instance i (1/0)",
    "unit": "dimensionless"
  },
  {
    "name": "X_i",
    "meaning": "raw features for instance i",
    "unit": "context-dependent"
  },
  {
    "name": "M_m",
    "meaning": "m-th base model",
    "unit": "identifier"
  },
  {
    "name": "\\hat{p}_{i}^{(m)}",
    "meaning": "probabilistic prediction P(Y=1) from model m for i",
    "unit": "probability in [0,1]"
  },
  {
    "name": "z_i^{(m)}",
    "meaning": "log-odds (logit) of \\hat{p}_i^{(m)}",
    "unit": "real number"
  },
  {
    "name": "\\mathbf{z}_i",
    "meaning": "stacked meta-features (1 and M log-odds)",
    "unit": "\\mathbb{R}^{M+1}"
  },
  {
    "name": "\\beta=(\\beta_0,\\beta_1,...,\\beta_M)",
    "meaning": "meta-learner coefficients",
    "unit": "real-valued weights"
  },
  {
    "name": "\\sigma_u^2",
    "meaning": "latent observation variance in probit formulation (usually 1)",
    "unit": "variance (dimensionless)"
  },
  {
    "name": "\\Sigma_i",
    "meaning": "covariance matrix of transformed base features z for instance i",
    "unit": "(real)^2"
  },
  {
    "name": "\\epsilon",
    "meaning": "small constant to regularize probabilities away from 0 or 1",
    "unit": "probability (e.g. 1e-6)"
  }
]
```

## Theoretical algorithm

- 1. Collect out-of-sample base-model probabilistic predictions \hat{p}_i^{(m)} for each training instance i using cross-validation or nested holdouts to avoid information leak.
- 2. Clip probabilities: \hat{p}_{i}^{(m)} \leftarrow \min(1-\epsilon,\max(\epsilon,\hat{p}_{i}^{(m)})).
- 3. Transform to meta-features z_i^{(m)}=logit(\hat{p}_i^{(m)}). Form design vector \mathbf{z}_i=(1,z_i^{(1)},...,z_i^{(M)})^\top.
- 4. If available, compute covariance S_i of base probabilities across models (or bootstrap predictive draws) and transform to \Sigma_i via Jacobian J_i: \Sigma_i=J_i S_i J_i^\top.
- 5. Choose meta-learner (e.g., logistic regression). Specify loss (negative log-likelihood) and regularization/prior.
- 6. Fit meta-learner by maximizing penalized likelihood (or posterior) using training data {(\mathbf{z}_i,y_i)}. If using uncertainty, incorporate heteroskedastic variance using probit marginalization or logistic-normal approximation.
- 7. Validate fitted stacking on held-out data or via nested CV; tune regularization \lambda by cross-validation.
- 8. For new instance, obtain base predictions \hat{p}^{(m)}_*, clip and logit-transform to get \mathbf{z}_*, then compute final probability \Pr(Y_*=1)=\sigma(\beta^\top \mathbf{z}_*) or the uncertainty-propagated form if \Sigma_* available.
- 9. Report calibration diagnostics (Brier score, reliability diagram) and ensemble weight stability.

## Numeric examples

```json
[
  {
    "setup": "M=3 base models. For instance i, base predicted probabilities: p^{(1)}=0.7, p^{(2)}=0.6, p^{(3)}=0.1. Clip with \\epsilon=1e-6 (no change). Use logistic meta-learner with fitted \\beta = (\\beta_0= -0.2, \\beta_1=0.8, \\beta_2=0.3, \\beta_3=-0.5).",
    "steps": "1) Compute logit transforms: z^{(1)}=logit(0.7)=\\log(0.7/0.3)=0.8473; z^{(2)}=logit(0.6)=0.4055; z^{(3)}=logit(0.1)=\\log(0.1/0.9)=-2.1972. 2) Linear predictor: \\eta=\\beta_0+\\sum\\beta_m z^{(m)} = -0.2 + 0.8*0.8473 + 0.3*0.4055 + (-0.5)*(-2.1972). Compute terms: 0.8*0.8473=0.6778; 0.3*0.4055=0.1216; -0.5*-2.1972=1.0986. Sum: -0.2 + 0.6778 + 0.1216 + 1.0986 = 1.6979. 3) Final probability: sigmoid(1.6979)=1/(1+e^{-1.6979})=0.845. ",
    "expected": "Final stacked probability ≈ 0.845 (i.e., 84.5% predicted probability of Y=1)."
  },
  {
    "setup": "Variance propagation example: assume transformed meta-features vector \\bar{z}=(1,0.8473,0.4055,-2.1972)^\\top and covariance for the three logits (excluding intercept) \\Sigma_i = diag(0.02^2,0.03^2,0.05^2). Use same \\beta vector (excluding intercept variance).",
    "steps": "Compute Var(\\eta)=\\beta_1^2*0.02^2 + \\beta_2^2*0.03^2 + \\beta_3^2*0.05^2 = 0.8^2*0.0004 + 0.3^2*0.0009 + (-0.5)^2*0.0025 = 0.000256 + 0.000081 + 0.000625 = 0.000962. Using probit marginalization approx: Pr(Y=1)≈1-Φ(-μ/√(1+Var(η))) where μ=1.6979. Denominator √(1+0.000962)=1.00048. So argument= -1.6979/1.00048 = -1.6971. 1-Φ(-1.6971)=Φ(1.6971)=0.955. Expected stacked probability ≈0.955 (note probit vs logistic differences).",
    "expected": "Shows how incorporating uncertainty can change calibration; choice of link matters."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Stacked Generalization", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "David H. Wolpert", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0893-6080(05)80023-1", "doi": "10.1016/S0893-6080(05)80023-1", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/science/article/pii/S0893608005800231", "doi": "", "status": "pending_verification"}
- {"title": "Stacking for Bayesian model averaging", "authors": "Yao, Y., Vehtari, A., Simpson, D., Gelman, A.", "year": 2018, "doi": "10.1080/01621459.2018.1448828", "url": "https://doi.org/10.1080/01621459.2018.1448828", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Super Learner", "authors": "van der Laan, M. J., Polley, E. C., Hubbard, A. E.", "year": 2007, "doi": "10.1080/01621459.2007.12901672", "url": "https://doi.org/10.1080/01621459.2007.12901672", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On the Laplace approximation and logistic-normal integrals (approx.)", "authors": "MacKay, D. J. C.", "year": 1992, "doi": "10.1016/B978-0-08-043728-6.50011-7", "url": "https://doi.org/10.1016/B978-0-08-043728-6.50011-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Breiman on stacking and model averaging", "authors": "Breiman, L.", "year": 1996, "doi": "10.1023/A:1018054314350", "url": "https://doi.org/10.1023/A:1018054314350", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Given base model probabilistic predictions }\\hat{p}_{i}^{(m)}=\\Pr(Y_i=1\\mid X_i, M_m),\\quad m=1\\dots M,\\\\\n\\text{the stacking meta-model (logistic meta-learner) is:}\\\\\n\\Pr(Y_i=1\\mid X_i) = \\sigma\\Big(\\beta_0 + \\sum_{m=1}^M \\beta_m \\cdot z_{i}^{(m)}\\Big),\\\\\n\\text{with }z_{i}^{(m)} = \\log\\frac{\\hat{p}_{i}^{(m)}+\\epsilon}{1-\\hat{p}_{i}^{(m)}+\\epsilon} \\quad(\\text{log-odds transform, }\\epsilon>0),\\\\\n\\text{or in vector form }\\mathbf{z}_i = (1, z_i^{(1)},\\dots,z_i^{(M)})^\\top,\\\\\n\\Pr(Y_i=1\\mid X_i)=\\sigma(\\mathbf{\\beta}^\\top \\mathbf{z}_i),\\\\\n\\text{where }\\sigma(t)=(1+e^{-t})^{-1}.\\\\\n\\text{If base predictions are distributions with covariance }\\Sigma_i,\\text{ we can propagate uncertainty via a probit latent variable }u_i:\\\\\nu_i \\sim \\mathcal{N}(\\mu_i,\\sigma_u^2),\\\\\n\\mu_i = \\beta_0 + \\sum_{m=1}^M \\beta_m z_i^{(m)},\\\\\nY_i = 1\\;\\text{iff }u_i>0,\\\\\n\\Pr(Y_i=1)=1-\\Phi\\Big(\\frac{-\\mu_i}{\\sqrt{1+\\beta^\\top \\Sigma_i \\beta}}\\Big),\\\\\n\\text{(approximation using linear delta or full Gaussian integral).}",
    "formula_name": "Ensemble Stacking (Stacked Generalization) — probabilistic stacking with linear meta-learner and full-variance propagation"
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
      "qwen/qwen3.7-flash": "\\hat{y}_{\\text{stack}}=sigma(\\beta_0+sum_{k=1}^{k}\\beta_k\\hat{y}_k^{(\\text{out-of-fold})})",
      "openai/gpt-5-mini": "\\text{givenbasemodelprobabilisticpredictions}\\hat{p}_{i}^{(m)}=\\pr(y_i=1\\midx_im_m)\\quadm=1\\dotsm\\\\\\text{thestackingmeta-model(logisticmeta-learner)is:}\\\\\\pr(y_i=1\\midx_i)=sigma\\big(\\beta_0+sum_{m=1}^m\\beta_m\\cdotz_{i}^{(m)}\\big)\\\\\\text{with}z_{i}^{(m)}=\\logfrac{\\hat{p}_{i}^{(m)}+\\epsilon}{1-\\hat{p}_{i}^{(m)}+\\epsilon}\\quad(\\text{log-oddstransform}\\epsilon>0)\\\\\\text{orinvectorform}\\mathbf{z}_i=(1z_i^{(1)}\\dotsz_i^{(m)})^\\top\\\\\\pr(y_i=1\\midx_i)=sigma(\\mathbf{\\beta}^\\top\\mathbf{z}_i)\\\\\\text{where}sigma(t)=(1+e^{-t})^{-1}.\\\\\\text{ifbasepredictionsaredistributionswithcovariance}sigma_i\\text{wecanpropagateuncertaintyviaaprobitlatentvariable}u_i:\\\\u_i\\sim\\mathcal{n}(mu_isigma_u^2)\\\\mu_i=\\beta_0+sum_{m=1}^m\\beta_mz_i^{(m)}\\\\y_i=1\\\\text{iff}u_i>0\\\\\\pr(y_i=1)=1-\\phi\\big(frac{-mu_i}{\\sqrt{1+\\beta^\\topsigma_i\\beta}}\\big)\\\\\\text{(approximationusinglineardeltaorfullgaussianintegral).}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\beta_0",
        "\\beta_k",
        "\\hat{y}_k^{(\\text{oof})}",
        "\\hat{y}_{\\text{stack}}",
        "sigma(\\cdot)"
      ],
      "openai/gpt-5-mini": [
        "\\beta=(\\beta_0\\beta_1...\\beta_m)",
        "\\epsilon",
        "\\hat{p}_{i}^{(m)}",
        "\\mathbf{z}_i",
        "m_m",
        "sigma_i",
        "sigma_u^2",
        "x_i",
        "y_i",
        "z_i^{(m)}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/s0893-6080(05)80023-1",
        "authors",
        "davidh.wolpert",
        "doi",
        "https://www.sciencedirect.com/science/article/pii/s0893608005800231",
        "stackedgeneralization",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1016/b978-0-08-043728-6.50011-7",
        "10.1016/s0893-6080(05)80023-1",
        "10.1023/a:1018054314350",
        "10.1080/01621459.2007.12901672",
        "10.1080/01621459.2018.1448828"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Ensemble probability 0.886, higher than individual models due to weighted consensus.",
      "openai/gpt-5-mini": "Shows how incorporating uncertainty can change calibration; choice of link matters."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


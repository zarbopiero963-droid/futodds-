# 127 — Player Embeddings via Bayesian Hierarchical Factorization (Temporal Latent Factor Model with Regularized Prior)

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Observation model: }\\
\begin{aligned}
Y_{p,m,t} &= \mu + b_p + c_m + \mathbf{u}_p^{\top} \mathbf{v}_m + \gamma_t + \epsilon_{p,m,t}, \\ 
\epsilon_{p,m,t} &\sim \mathcal{N}(0,\sigma^2), \\
\mathbf{u}_p &\sim \mathcal{N}(\mathbf{0},\Lambda_u^{-1}),\quad \mathbf{v}_m \sim \mathcal{N}(\mathbf{0},\Lambda_v^{-1}), \\
\Lambda_u &= \text{diag}(\alpha_1,\dots,\alpha_k), \quad \alpha_j \sim \text{Gamma}(a_0,b_0)\\
\end{aligned}
\\
\text{Posterior (Bayes): } p(\mathbf{U},\mathbf{V},b,c,\gamma|Y) \propto p(Y|\cdot) p(\mathbf{U})p(\mathbf{V})p(b)p(c)p(\gamma)\\
\text{MAP estimate solves regularized least squares: }\\
\hat{\mathbf{U}},\hat{\mathbf{V}} = \arg\min_{\mathbf{U},\mathbf{V}} \sum_{p,m,t} (Y_{p,m,t} - \mu - b_p - c_m - \mathbf{u}_p^{\top}\mathbf{v}_m - \gamma_t)^2 + \lambda_u \sum_p ||\mathbf{u}_p||_2^2 + \lambda_v \sum_m ||\mathbf{v}_m||_2^2

$$

## Derivation

1) Goal: embed players into low-dimensional latent vectors \mathbf{u}_p\in\mathbb{R}^k capturing skill, style and interaction effects. Observations Y_{p,m,t} can be any measurable performance (ratings, expected goals contribution). \\
2) Start from a linear mixed-effects model: Y = fixed effects + random effects + latent interaction + noise. Decompose match-level interactions via inner product of latent vectors (matrix factorization perspective, Koren et al., 2009). \\
3) Place Gaussian priors on latent factors and conjugate priors on hierarchical precisions to regularize and allow empirical Bayes estimation. The posterior over embeddings given Gaussian likelihood is tractable; the MAP reduces to penalized least squares. Closed-form updates under coordinate descent: for fixed \mathbf{V}, each \mathbf{u}_p solves (V_p^{\top}V_p + \lambda_u I)\mathbf{u}_p = V_p^{\top} r_p where V_p stacks relevant \mathbf{v}_m and r_p are residuals after subtracting other effects. This yields an alternating least squares (ALS) algorithm that converges to a local minimum. \\
4) Temporal dynamics: allow \mathbf{u}_p(t) to evolve with a state-space prior: \mathbf{u}_p(t) = A \mathbf{u}_p(t-1) + \eta_{p,t}, \eta\sim\mathcal{N}(0, Q), leading to Kalman-filter-style inference or variational Bayes for scalable posterior approximation.

## Variables

```json
[
  {
    "name": "Y_{p,m,t}",
    "meaning": "observed performance measure for player p in match m at time t",
    "unit": "task-dependent (e.g., xG, rating)"
  },
  {
    "name": "\\mu",
    "meaning": "global intercept",
    "unit": "same as Y"
  },
  {
    "name": "b_p",
    "meaning": "player-specific bias (baseline ability)",
    "unit": "same as Y"
  },
  {
    "name": "c_m",
    "meaning": "match-specific effect (team strength, opponent)",
    "unit": "same as Y"
  },
  {
    "name": "\\mathbf{u}_p",
    "meaning": "k-dimensional player embedding",
    "unit": "dimensionless latent coordinates"
  },
  {
    "name": "\\mathbf{v}_m",
    "meaning": "k-dimensional match/role embedding",
    "unit": "dimensionless"
  },
  {
    "name": "\\gamma_t",
    "meaning": "time effect (season/trend)",
    "unit": "same as Y"
  },
  {
    "name": "\\epsilon_{p,m,t}",
    "meaning": "residual noise",
    "unit": "same as Y"
  },
  {
    "name": "\\sigma^2",
    "meaning": "residual variance",
    "unit": "Y^2"
  },
  {
    "name": "\\Lambda_u,\\Lambda_v",
    "meaning": "precision matrices (regularization)",
    "unit": "inverse variance"
  }
]
```

## Theoretical algorithm

- 1. Preprocess: choose Y_{p,m,t} (e.g., per-90 minutes rating), standardize features, construct design matrices for b_p and c_m fixed/random effects.
- 2. Initialize parameters: set \mu=mean(Y), b_p=0, c_m=0, random small \mathbf{u}_p,\mathbf{v}_m from N(0,0.1^2). Set \lambda_u,\lambda_v initial via heuristic (e.g., 1.0).
- 3. Alternating optimization (ALS/MAP): repeat until convergence: (a) For each player p, solve (V_p^{\top}V_p + \lambda_u I)\mathbf{u}_p = V_p^{\top} r_p where r_p are residuals Y - (\mu+b_p+c_m+\gamma_t) - contributions from other players. (b) For each match m, similarly update \mathbf{v}_m. (c) Update biases b_p,c_m by closed-form ridge regression. (d) Update global variance \sigma^2 from residuals. (e) Optionally update hyperparameters (empirical Bayes) or sample from posterior if full Bayesian inference desired.
- 4. If modeling temporal evolution, perform Kalman smoothing per player: forward predict \mathbf{u}_p(t|t-1)=A \mathbf{u}_p(t-1), then update with observations at time t; smoother yields posterior means for embeddings over time.
- 5. Evaluate via held-out per-player predictions or downstream tasks (e.g., expected contribution) and recalibrate hyperparameters.

## Numeric examples

```json
[
  {
    "setup": "Dataset: 100 players, 500 matches over a season. Observations Y are standardized player match ratings with mean 0, variance 1. Choose k=8, \\lambda_u=0.5, \\lambda_v=0.5. Initialize \\mathbf{U} and \\mathbf{V} with N(0,0.1^2).",
    "steps": "1) Compute initial residuals r_{p,m,t}=Y_{p,m,t}-\\mu-b_p-c_m. 2) For player p with n_p=10 observations, stack V_p (n_p x k). Solve (V_p^T V_p + 0.5 I) u_p = V_p^T r_p. Suppose V_p^T V_p is diag([4.8,...,5.2]) approx; adding 0.5 gives diag([5.3,...,5.7]). If V_p^T r_p = [1.2, -0.5, ..., 0.3]^T, then u_p = diag^{-1} times that => elements ~ [0.226, -0.088, ..., 0.053]. 3) Update all players similarly and compute new residuals and \\sigma^2. 4) After several ALS iterations, embeddings converge. Expected: learned u_p norms correlate with player average ratings; predictive MSE improves over baseline by e.g., 10–20% depending on data.",
    "expected": "Converged MAP embeddings \\mathbf{u}_p of dimension 8 representing player latent skills; test-set RMSE reduced compared to no-embedding baseline."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "A Simple Framework for Contrastive Learning of Visual Representations", "authors": "Chen, T., et al.", "year": 2020, "doi": "10.48550/arXiv.2002.05709", "url": "https://arxiv.org/abs/2002.05709", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Momentum Contrast for Unsupervised Visual Representation Learning", "authors": "He, K., et al.", "year": 2020, "doi": "10.48550/arXiv.2003.04297", "url": "https://arxiv.org/abs/2003.04297", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On the Information Bottleneck Theory of Deep Learning", "authors": "Shwartz-Ziv, R., & Tishby, N.", "year": 2017, "doi": "10.48550/arXiv.1712.09118", "url": "https://arxiv.org/abs/1712.09118", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Matrix Factorization Techniques for Recommender Systems", "authors": "Yehuda Koren, Robert Bell, Chris Volinsky", "year": 2009, "doi": "10.1109/MSP.2009.934100", "url": "https://ieeexplore.ieee.org/document/5200592", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Collaborative Filtering for Implicit Feedback Datasets", "authors": "Steffen Rendle", "year": 2009, "doi": "10.48550/arXiv.0905.1754", "url": "https://arxiv.org/abs/0905.1754", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Hierarchical Bayesian Models for Personalized Recommendations", "authors": "Ravi Kumar, et al.", "year": 2013, "doi": "10.1145/2487575.2488208", "url": "https://doi.org/10.1145/2487575.2488208", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Temporal Regularized Matrix Factorization for High-dimensional Time Series", "authors": "Yu, et al.", "year": 2016, "doi": "10.48550/arXiv.1606.00241", "url": "https://arxiv.org/abs/1606.00241", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Observation model: }\\\\\n\\begin{aligned}\nY_{p,m,t} &= \\mu + b_p + c_m + \\mathbf{u}_p^{\\top} \\mathbf{v}_m + \\gamma_t + \\epsilon_{p,m,t}, \\\\ \n\\epsilon_{p,m,t} &\\sim \\mathcal{N}(0,\\sigma^2), \\\\\n\\mathbf{u}_p &\\sim \\mathcal{N}(\\mathbf{0},\\Lambda_u^{-1}),\\quad \\mathbf{v}_m \\sim \\mathcal{N}(\\mathbf{0},\\Lambda_v^{-1}), \\\\\n\\Lambda_u &= \\text{diag}(\\alpha_1,\\dots,\\alpha_k), \\quad \\alpha_j \\sim \\text{Gamma}(a_0,b_0)\\\\\n\\end{aligned}\n\\\\\n\\text{Posterior (Bayes): } p(\\mathbf{U},\\mathbf{V},b,c,\\gamma|Y) \\propto p(Y|\\cdot) p(\\mathbf{U})p(\\mathbf{V})p(b)p(c)p(\\gamma)\\\\\n\\text{MAP estimate solves regularized least squares: }\\\\\n\\hat{\\mathbf{U}},\\hat{\\mathbf{V}} = \\arg\\min_{\\mathbf{U},\\mathbf{V}} \\sum_{p,m,t} (Y_{p,m,t} - \\mu - b_p - c_m - \\mathbf{u}_p^{\\top}\\mathbf{v}_m - \\gamma_t)^2 + \\lambda_u \\sum_p ||\\mathbf{u}_p||_2^2 + \\lambda_v \\sum_m ||\\mathbf{v}_m||_2^2\n",
    "formula_name": "Player Embeddings via Bayesian Hierarchical Factorization (Temporal Latent Factor Model with Regularized Prior)"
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
      "qwen/qwen3.7-flash": "\\mathcal{l}_{\\text{infonce}}=-frac{1}{n}sum_{i=1}^n\\logfrac{\\exp(\\text{sim}(z_iz_i^+)/\\tau)}{sum_{j=1}^n\\exp(\\text{sim}(z_iz_j)/\\tau)}",
      "openai/gpt-5-mini": "\\text{observationmodel:}\\\\\\begin{aligned}y_{pmt}&=mu+b_p+c_m+\\mathbf{u}_p^{\\top}\\mathbf{v}_m+\\gamma_t+\\epsilon_{pmt}\\\\\\epsilon_{pmt}&\\sim\\mathcal{n}(0sigma^2)\\\\\\mathbf{u}_p&\\sim\\mathcal{n}(\\mathbf{0}lambda_u^{-1})\\quad\\mathbf{v}_m\\sim\\mathcal{n}(\\mathbf{0}lambda_v^{-1})\\\\lambda_u&=\\text{diag}(\\alpha_1\\dots\\alpha_k)\\quad\\alpha_j\\sim\\text{gamma}(a_0b_0)\\\\\\end{aligned}\\\\\\text{posterior(bayes):}p(\\mathbf{u}\\mathbf{v}bc\\gamma|y)\\proptop(y|\\cdot)p(\\mathbf{u})p(\\mathbf{v})p(b)p(c)p(\\gamma)\\\\\\text{mapestimatesolvesregularizedleastsquares:}\\\\\\hat{\\mathbf{u}}\\hat{\\mathbf{v}}=\\arg\\min_{\\mathbf{u}\\mathbf{v}}sum_{pmt}(y_{pmt}-mu-b_p-c_m-\\mathbf{u}_p^{\\top}\\mathbf{v}_m-\\gamma_t)^2+lambda_usum_p||\\mathbf{u}_p||_2^2+lambda_vsum_m||\\mathbf{v}_m||_2^2"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "n",
        "sim(uv)",
        "z_iz_j",
        "τ"
      ],
      "openai/gpt-5-mini": [
        "\\epsilon_{pmt}",
        "\\gamma_t",
        "\\mathbf{u}_p",
        "\\mathbf{v}_m",
        "b_p",
        "c_m",
        "lambda_ulambda_v",
        "mu",
        "sigma^2",
        "y_{pmt}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.48550/arxiv.1712.09118",
        "10.48550/arxiv.2002.05709",
        "10.48550/arxiv.2003.04297"
      ],
      "openai/gpt-5-mini": [
        "10.1109/msp.2009.934100",
        "10.1145/2487575.2488208",
        "10.48550/arxiv.0905.1754",
        "10.48550/arxiv.1606.00241"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Low loss indicates successful alignment. If τ increased to 0.5, denominator terms flatten, loss rises to ~0.69, indicating poor discrimination. Optimal τ balances gradient magnitude and cluster separation.",
      "openai/gpt-5-mini": "Converged MAP embeddings \\mathbf{u}_p of dimension 8 representing player latent skills; test-set RMSE reduced compared to no-embedding baseline."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


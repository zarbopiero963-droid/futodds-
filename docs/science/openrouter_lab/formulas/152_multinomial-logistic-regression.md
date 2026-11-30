# 152 — Multinomial Logistic Regression (Softmax, Multiclass)

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Model for }K\text{ classes: }\; P(Y=k\mid x;B)=\frac{\exp(b_k^T x)}{\sum_{j=1}^K \exp(b_j^T x)} \quad (k=1\ldots K) \\
\text{with constraint (identifiability) } b_K=0 \text{ (reference class).} \\
\text{Log-likelihood: }\; \ell(B)=\sum_{i=1}^n \sum_{k=1}^K y_{ik}\log\frac{\exp(b_k^T x_i)}{\sum_j \exp(b_j^T x_i)} \\
\text{Gradient wrt } b_k:\; \nabla_{b_k}\ell=\sum_{i=1}^n (y_{ik}-p_{ik})x_i, \; p_{ik}=P(Y=k|x_i) \\
\text{Block Hessian: }\; H_{kl}=-\sum_{i=1}^n p_{ik}(\delta_{kl}-p_{il}) x_i x_i^T.
$$

## Derivation

Start with categorical likelihood: for each i, P(Y=k|x_i,B)=\frac{e^{b_k^T x_i}}{\sum_j e^{b_j^T x_i}}. Use one-hot indicators y_{ik}=1_{Y_i=k}. Log-likelihood sums: \\
\ell(B)=\sum_i\sum_k y_{ik} (b_k^T x_i - \log \sum_j e^{b_j^T x_i}). \\
Differentiate w.r.t. b_k: the derivative of first term is \sum_i y_{ik} x_i. The derivative of the log-sum-exp term is \sum_i x_i \frac{e^{b_k^T x_i}}{\sum_j e^{b_j^T x_i}} = \sum_i p_{ik} x_i. Hence \nabla_{b_k}\ell=\sum_i (y_{ik}-p_{ik})x_i. \\
Second derivative: differentiate gradient to get block Hessian H_{kl} = -\sum_i p_{ik}(\delta_{kl}-p_{il}) x_i x_i^T, where \delta_{kl} is Kronecker delta. This matrix is negative semidefinite on the unconstrained parameter space; apply identifiability constraint (e.g., b_K=0) to ensure negative definiteness.

## Variables

```json
[
  {
    "name": "Y,y_{ik}",
    "meaning": "categorical response with K classes; y_{ik}=1 if observation i in class k else 0",
    "unit": "dimensionless"
  },
  {
    "name": "x_i",
    "meaning": "feature vector for observation i (including intercept)",
    "unit": "various"
  },
  {
    "name": "b_k",
    "meaning": "parameter vector for class k",
    "unit": "log-odds per feature-unit"
  },
  {
    "name": "B",
    "meaning": "matrix of parameters [b_1,...,b_K]",
    "unit": "as above"
  },
  {
    "name": "p_{ik}",
    "meaning": "predicted probability for class k and observation i",
    "unit": "dimensionless"
  },
  {
    "name": "n",
    "meaning": "number of observations",
    "unit": "count"
  },
  {
    "name": "K",
    "meaning": "number of classes",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Preprocess: build X and one-hot encoded Y matrix Y_{n\times K}. Choose identifiability constraint (e.g., b_K=0) and optional standardization.
- 2. Initialize parameter matrix B^{(0)} (with b_K fixed to zero if chosen).
- 3. For each iteration: compute linear scores s_{ik}=b_k^T x_i and softmax probabilities p_{ik}=e^{s_{ik}}/\sum_j e^{s_{ij}}.
- 4. Compute gradient for each k: g_k=\sum_i (y_{ik}-p_{ik}) x_i; combine into vectorized gradient G.
- 5. Compute block Hessian H with blocks H_{kl}=-\sum_i p_{ik}(\delta_{kl}-p_{il}) x_i x_i^T; for high-dimension use Fisher scoring (expected Hessian) or quasi-Newton (L-BFGS).
- 6. Solve linear system H \Delta = G (or use suitable optimizer) and update unconstrained parameters B\leftarrow B+\Delta (respecting constraints). If using penalization add -\lambda B to gradient and -\lambda I to Hessian.
- 7. Check convergence by change in log-likelihood or parameter norm; stop when below tolerance.
- 8. Compute covariance estimates for parameter contrasts using inverse (negative) Hessian on identifiable subspace.

## Numeric examples

```json
[
  {
    "setup": "K=3 classes, intercept + single predictor x, n=6 observations: x=[0,0,1,1,2,2], labels y=[1,1,2,2,3,3] (two per class at increasing x). Use reference class K=3 with b_3=0. Initialize b_1=b_2=0.",
    "steps": "Iteration 0: scores s_{ik}=0 => p_{ik}=1/3 for all. Compute gradients g_k=\\sum_i (y_{ik}-1/3)x_i. For k=1: y_{i1}=1 for i=1,2; contributions: intercept and x included. Suppose design includes intercept; sum over x gives g_1_x=(1-1/3)+(1-1/3)+0+0+0+0 = 4/3. Similarly g_2_x = 0+0+(1-1/3)+(1-1/3)+0+0 = 4/3. Gradient for intercept components likewise = 2/3 each. Using a simple Fisher scoring step approximating Hessian diagonal p_k(1-p_k)\\approx 2/9 for off-diagonals, compute updates yielding b_1_x \\approx 1.5, b_2_x \\approx 1.5 after first step.",
    "expected": "After convergence parameters b_1 and b_2 positive reflecting that higher x increases chance of classes 1 and 2 relative to class 3; final probabilities for x=2 might be p\\approx [0.5,0.3,0.2] depending on fitted contrasts."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Pattern Recognition and Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Christopher M. Bishop", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-45528-0", "doi": "10.1007/978-0-387-45528-0", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Tutorial on Support Vector Machines for Pattern Recognition", "doi": "", "status": "pending_verification"}
- {"title": "Christopher J.C. Burges", "doi": "", "status": "pending_verification"}
- {"title": "10.1023/A:1009707501075", "doi": "10.1023/A:1009707501075", "status": "pending_verification"}
- {"title": "Generalized Linear Models", "doi": "", "status": "pending_verification"}
- {"title": "McCullagh, P. & Nelder, J.A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9780203734891", "doi": "10.1201/9780203734891", "status": "pending_verification"}
- {"title": "A Note on the Equivalence of Multinomial Logistic Regression and Poisson Log-Linear Models", "doi": "", "status": "pending_verification"}
- {"title": "Baker, R.J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2290799", "doi": "10.2307/2290799", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2290799", "doi": "", "status": "pending_verification"}
- {"title": "Pólya–Gamma Data Augmentation for Bayesian Logistic Regression", "doi": "", "status": "pending_verification"}
- {"title": "Polson, N., Scott, J., & Windle, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/13-BA850", "doi": "10.1214/13-BA850", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Model for }K\\text{ classes: }\\; P(Y=k\\mid x;B)=\\frac{\\exp(b_k^T x)}{\\sum_{j=1}^K \\exp(b_j^T x)} \\quad (k=1\\ldots K) \\\\\n\\text{with constraint (identifiability) } b_K=0 \\text{ (reference class).} \\\\\n\\text{Log-likelihood: }\\; \\ell(B)=\\sum_{i=1}^n \\sum_{k=1}^K y_{ik}\\log\\frac{\\exp(b_k^T x_i)}{\\sum_j \\exp(b_j^T x_i)} \\\\\n\\text{Gradient wrt } b_k:\\; \\nabla_{b_k}\\ell=\\sum_{i=1}^n (y_{ik}-p_{ik})x_i, \\; p_{ik}=P(Y=k|x_i) \\\\\n\\text{Block Hessian: }\\; H_{kl}=-\\sum_{i=1}^n p_{ik}(\\delta_{kl}-p_{il}) x_i x_i^T.",
    "formula_name": "Multinomial Logistic Regression (Softmax, Multiclass)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{model:}p(y=k\\mid\\mathbf{x})=frac{e^{\\mathbf{w}_k^t\\mathbf{x}}}{sum_{j=1}^{k}e^{\\mathbf{w}_j^t\\mathbf{x}}}\\\\&\\text{log-likelihood:}\\ell(\\mathbf{w})=sum_{i=1}^{n}sum_{k=1}^{k}y_{ik}\\ln(frac{e^{\\mathbf{w}_k^t\\mathbf{x}_i}}{sum_{j=1}^{k}e^{\\mathbf{w}_j^t\\mathbf{x}_i}})\\\\&\\text{gradientw.r.t}\\mathbf{w}_c:\\quad\\nabla_{\\mathbf{w}_c}\\ell=sum_{i=1}^{n}(y_{ic}-p_{ic})\\mathbf{x}_i\\end{aligned}",
      "openai/gpt-5-mini": "\\text{modelfor}k\\text{classes:}\\p(y=k\\midxb)=frac{\\exp(b_k^tx)}{sum_{j=1}^k\\exp(b_j^tx)}\\quad(k=1\\ldotsk)\\\\\\text{withconstraint(identifiability)}b_k=0\\text{(referenceclass).}\\\\\\text{log-likelihood:}\\\\ell(b)=sum_{i=1}^nsum_{k=1}^ky_{ik}\\logfrac{\\exp(b_k^tx_i)}{sum_j\\exp(b_j^tx_i)}\\\\\\text{gradientwrt}b_k:\\\\nabla_{b_k}\\ell=sum_{i=1}^n(y_{ik}-p_{ik})x_i\\p_{ik}=p(y=k|x_i)\\\\\\text{blockhessian:}\\h_{kl}=-sum_{i=1}^np_{ik}(\\delta_{kl}-p_{il})x_ix_i^t."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "k",
        "n",
        "w_k",
        "x",
        "y",
        "y_{ik}"
      ],
      "openai/gpt-5-mini": [
        "b",
        "b_k",
        "k",
        "n",
        "p_{ik}",
        "x_i",
        "yy_{ik}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-45528-0",
        "10.1023/a:1009707501075",
        "atutorialonsupportvectormachinesforpatternrecognition",
        "authors",
        "christopherj.c.burges",
        "christopherm.bishop",
        "doi",
        "https://link.springer.com/article/10.1023/a:1009707501075",
        "https://link.springer.com/book/10.1007/978-0-387-45528-0",
        "patternrecognitionandmachinelearning",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1201/9780203734891",
        "10.1214/13-ba850",
        "10.2307/2290799",
        "anoteontheequivalenceofmultinomiallogisticregressionandpoissonlog-linearmodels",
        "authors",
        "bakerr.j.",
        "doi",
        "generalizedlinearmodels",
        "https://doi.org/10.1214/13-ba850",
        "https://onlinelibrary.wiley.com/doi/book/10.1201/9780203734891",
        "https://www.jstor.org/stable/2290799",
        "mccullaghp.&nelderj.a.",
        "polsonn.scottj.&windlej.",
        "pólya-gammadataaugmentationforbayesianlogisticregression",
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
      "qwen/qwen3.7-flash": "Probability of class 1 is ~0.731. Gradient pushes $w_1$ in direction of $x$ to increase score.",
      "openai/gpt-5-mini": "After convergence parameters b_1 and b_2 positive reflecting that higher x increases chance of classes 1 and 2 relative to class 3; final probabilities for x=2 might be p\\approx [0.5,0.3,0.2] depending on fitted contrasts."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


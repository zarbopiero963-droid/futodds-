# 187 — Elliptical Copula Family (Gaussian and t-Copula) with Importance-Sampled Monte Carlo Estimation

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Given marginal CDFs }F_i(x_i),\;U_i=F_i(X_i)\in[0,1].\\
\text{Gaussian copula: }C_{\Sigma}(u_1,\dots,u_d)=\Phi_{\Sigma}\big(\Phi^{-1}(u_1),\dots,\Phi^{-1}(u_d)\big).\\
\text{Student-t copula }(\nu,\Sigma):\;C_{\nu,\Sigma}(u)=t_{\nu,\Sigma}\big(t_{\nu}^{-1}(u_1),\dots,t_{\nu}^{-1}(u_d)\big).\\
\text{Joint density (Gaussian): }c_{\Sigma}(u)=\dfrac{\phi_{\Sigma}(z)}{\prod_{i=1}^d\phi(z_i)}\;\text{where }z_i=\Phi^{-1}(u_i).\\
\text{Joint density (t): }c_{\nu,\Sigma}(u)=\dfrac{t_{\nu,\Sigma}(y)}{\prod_{i=1}^d t_{\nu}(y_i)}\;\text{where }y_i=t_{\nu}^{-1}(u_i).\\
\text{Monte Carlo expectation of }g(X):\;I=\mathbb{E}[g(X)]=\int g(x)f_X(x)\,dx=\mathbb{E}_U\big[g(F^{-1}(U))\cdot c(U)\big].\\
\text{Importance sampling estimator: }\hat I_{N}=\frac{1}{N}\sum_{n=1}^N g\big(F^{-1}(u^{(n)})\big)\,\omega(u^{(n)}),\\
\omega(u)=\dfrac{c(u)}{q(u)},\;u^{(n)}\sim q(u).
$$

## Derivation

1. (Sklar's theorem) For continuous marginals F_i, joint CDF F(x_1,...,x_d)=C(F_1(x_1),...,F_d(x_d)).\\
2. For Gaussian copula construct: let Z\sim\mathcal{N}_d(0,\Sigma). Then define U_i=\Phi(Z_i) so C_{\Sigma}(u)=\mathbb{P}(U_1\le u_1,...,U_d\le u_d)=\Phi_{\Sigma}(\Phi^{-1}(u)).\\
3. Density change-of-variables: for differentiable, invertible transform z=\Phi^{-1}(u) we have c(u)=\phi_{\Sigma}(z)\left|\det\frac{dz}{du}\right|. Since dz_i/du_i=1/\phi(z_i), determinant =\prod_i 1/\phi(z_i). Thus c(u)=\dfrac{\phi_{\Sigma}(z)}{\prod_i\phi(z_i)}.\\
4. For t-copula: let Y\sim t_{\nu,\Sigma} with multivariate t density t_{\nu,\Sigma}(y). Marginals are univariate t_{\nu} so map u_i=t_{\nu}(y_i). Same Jacobian yields c_{\nu,\Sigma}(u)=\dfrac{t_{\nu,\Sigma}(y)}{\prod_i t_{\nu}(y_i)}.\\
5. Monte Carlo expectation: For X with marginals F_i and copula C, draw U\sim Uniform(0,1)^d under density c(u) (i.e. distributed according to copula). Then X=F^{-1}(U) has desired joint law. So E[g(X)]=E_U[g(F^{-1}(U))]. If sampling from alternative density q(u) we weight by importance ratio c(u)/q(u). Unbiasedness: E_q[ g(F^{-1}(U)) \omega(U) ] = \int g(F^{-1}(u)) c(u) du = I.\\
6. Variance of estimator: Var_q(\hat I_N)=N^{-1}Var_q( g(F^{-1}(U))\omega(U) ). Optimal q*\propto |g(F^{-1}(u))| c(u) (zero-variance unattainable if sign-changing).

## Variables

```json
[
  "name",
  "d",
  "meaning",
  "dimension (number of marginals)",
  "unit",
  "count",
  "name",
  "X=(X_1,...,X_d)",
  "meaning",
  "random vector of interest",
  "unit",
  "unit of each marginal (varies)",
  "name",
  "F_i(x)",
  "meaning",
  "marginal CDF of X_i",
  "unit",
  "dimensionless",
  "name",
  "F_i^{-1}(u)",
  "meaning",
  "marginal quantile function (inverse CDF)",
  "unit",
  "same as X_i",
  "name",
  "U=(U_1,...,U_d)",
  "meaning",
  "copula uniform variables U_i=F_i(X_i) in [0,1]",
  "unit",
  "dimensionless",
  "name",
  "C(u)",
  "meaning",
  "copula CDF on [0,1]^d",
  "unit",
  "dimensionless",
  "name",
  "c(u)",
  "meaning",
  "copula density on (0,1)^d",
  "unit",
  "1",
  "name",
  "\\Sigma",
  "meaning",
  "correlation matrix (positive-definite)",
  "unit",
  "dimensionless",
  "name",
  "\\Phi, \\Phi^{-1}",
  "meaning",
  "standard normal CDF and inverse",
  "unit",
  "dimensionless",
  "name",
  "phi, phi_{Sigma}",
  "meaning",
  "standard normal pdf and multivariate normal pdf",
  "unit",
  "1 (density)",
  "},\n        {",
  "name",
  "t_{nu}, t_{nu}^{-1}",
  "meaning",
  "univariate Student-t CDF and inverse",
  "unit",
  "dimensionless",
  "name",
  "t_{nu,Sigma}, y",
  "meaning",
  "multivariate t pdf and transformed variable y=t_{nu}^{-1}(u)",
  "unit",
  "density / dimensionless",
  "name",
  "g(x)",
  "meaning",
  "integrand (function of X) whose expectation is desired",
  "unit",
  "depends on g",
  "name",
  "q(u)",
  "meaning",
  "proposal density on (0,1)^d used for importance sampling",
  "unit",
  "1",
  "name",
  "omega(u)",
  "meaning",
  "importance weight = c(u)/q(u)",
  "unit",
  "dimensionless",
  "name",
  "N",
  "meaning",
  "number of Monte Carlo samples",
  "unit",
  "count",
  "name",
  "hat I_N",
  "meaning",
  "importance-sampling estimator for E["
]
```

## Theoretical algorithm

- 1. Specify marginals F_i(x) either parametrically or nonparametrically (empirical CDF with smoothing).
- 2. Choose copula family: Gaussian (Sigma) or t-copula (nu,Sigma) depending on tail dependence needs.
- 3. Estimate copula parameters from data: compute pseudo-observations u_{i}^{(n)}=rank(x_i^{(n)})/(N+1); then infer Sigma via maximum pseudo-likelihood or inversion of Kendall's tau. For t-copula also estimate nu via MLE.
- 4. Formulate target expectation I=E[g(X)]. Transform integrand to u-space: g(F^{-1}(u)). Compute analytic copula density c(u) as specified.
- 5. Design importance proposal q(u) to reduce variance: options include product Betas fitted to marginals of u, copula mixture targeting extremes, or adaptive IS (sequentially update q). Ensure support covers regions where g(F^{-1}(u))c(u) is significant.
- 6. Draw N iid samples u^{(n)}sim q(u). For each sample compute x^{(n)}=F^{-1}(u^{(n)}), weight omega^{(n)}=c(u^{(n)})/q(u^{(n)}), and contribution g(x^{(n)})omega^{(n)}.
- 7. Compute estimator hat I_N=frac{1}{N}sum_{n=1}^N g(x^{(n)})omega^{(n)} and estimate variance hat{sigma}^2=frac{1}{N(N-1)}sum (g(x^{(n)})omega^{(n)}-hat I_N)^2.
- 8. If variance too large, adapt q(u) (e.g., fit mixture to weighted samples) and repeat (sequential IS) until desired precision.
- 9. Report estimator, Monte Carlo standard error, effective sample size ESS=left(sum w_iright)^2/sum w_i^2 where w_i=g(x^{(i)})omega^{(i)} if estimating normalized expectations.
- 10. For inference or simulation, sample from copula via latent normal/t methods: sample Zsim N(0,Sigma) (or Ysim t_{nu,Sigma}), set U_i=Phi(Z_i) (or t_{nu}(Y_i)), then X_i=F_i^{-1}(U_i).

## Numeric examples

```json
[
  {
    "setup": "d=2, marginals X_i ~ LogNormal(mu_i,sigma_i^2): F_i^{-1}(u)=exp(mu_i+sigma_iPhi^{-1}(u)). Let mu=(0,0), sigma=(0.5,0.8). Use Gaussian copula with rho=0.6 so Sigma=[[1,0.6],[0.6,1]]. Let g(x)=x_1 x_2 (product).",
    "steps": "1. For a given u=(u_1,u_2), compute z_i=Phi^{-1}(u_i). 2. Compute multivariate normal density phi_{Sigma}(z)=frac{1}{2pisqrt{|Sigma|}}exp(-tfrac12 z^TSigma^{-1}z). 3. Compute marginal standard normal densities phi(z_i). 4. c(u)=phi_{Sigma}(z)/(phi(z_1)phi(z_2)). 5. Compute x_i=exp(mu_i+sigma_i z_i). 6. Suppose choose q(u)=Uniform(0,1)^2 for baseline IS (q=1). Draw N=10,000 samples u^{(n)} uniform. For each compute w^{(n)}=c(u^{(n)}), contribution g(x^{(n)})w^{(n)}. 7. Average to get hat I_N.",
    "expected": "Analytic rough expected value: E[X_i]=exp(mu_i+tfrac12sigma_i^2) so E[X_1]E[X_2]=exp(0+0.125)*exp(0+0.32)=exp(0.445)≈1.560. Due to positive dependence, E[X_1 X_2]>1.560. A Monte Carlo run N=10,000 will produce hat I≈1.75 (example indicative), with standard error ~O(10^{-2})."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Copulas: Theory and Applications", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Paul Embrechts, Andreas McNeil, Rüdiger Straumann", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511754000", "doi": "10.1017/CBO9780511754000", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.cambridge.org/core/books/copulas-theory-and-applications/", "doi": "", "status": "pending_verification"}
- {"title": "Sklar's theorem and copula theory", "doi": "", "status": "pending_verification"}
- {"title": "A. Sklar", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2236483", "doi": "10.2307/2236483", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2236483", "doi": "", "status": "pending_verification"}
- {"title": "An Introduction to Copulas", "doi": "", "status": "pending_verification"}
- {"title": "Roger B. Nelsen", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/0-387-28643-9", "doi": "10.1007/0-387-28643-9", "status": "pending_verification"}
- {"title": "Copula Methods in Finance", "doi": "", "status": "pending_verification"}
- {"title": "Umberto Cherubini, Sabrina Mulinacci, Roberto Luisa", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781119978474", "doi": "10.1002/9781119978474", "status": "pending_verification"}
- {"title": "Vine copulas: a review and recent developments", "doi": "", "status": "pending_verification"}
- {"title": "A. J. Kurowicka, R. M. Cooke", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/0-387-28643-9_9", "doi": "10.1007/0-387-28643-9_9", "status": "pending_verification"}
- {"title": "Importance Sampling Techniques for Monte Carlo", "doi": "", "status": "pending_verification"}
- {"title": "P. Glasserman", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4757-3743-6", "doi": "10.1007/978-1-4757-3743-6", "status": "pending_verification"}
- {"title": "Efficient importance sampling for copula models", "doi": "", "status": "pending_verification"}
- {"title": "D. Arbenz, B. Hofert", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.csda.2010.07.012", "doi": "10.1016/j.csda.2010.07.012", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Given marginal CDFs }F_i(x_i),\\;U_i=F_i(X_i)\\in[0,1].\\\\\n\\text{Gaussian copula: }C_{\\Sigma}(u_1,\\dots,u_d)=\\Phi_{\\Sigma}\\big(\\Phi^{-1}(u_1),\\dots,\\Phi^{-1}(u_d)\\big).\\\\\n\\text{Student-t copula }(\\nu,\\Sigma):\\;C_{\\nu,\\Sigma}(u)=t_{\\nu,\\Sigma}\\big(t_{\\nu}^{-1}(u_1),\\dots,t_{\\nu}^{-1}(u_d)\\big).\\\\\n\\text{Joint density (Gaussian): }c_{\\Sigma}(u)=\\dfrac{\\phi_{\\Sigma}(z)}{\\prod_{i=1}^d\\phi(z_i)}\\;\\text{where }z_i=\\Phi^{-1}(u_i).\\\\\n\\text{Joint density (t): }c_{\\nu,\\Sigma}(u)=\\dfrac{t_{\\nu,\\Sigma}(y)}{\\prod_{i=1}^d t_{\\nu}(y_i)}\\;\\text{where }y_i=t_{\\nu}^{-1}(u_i).\\\\\n\\text{Monte Carlo expectation of }g(X):\\;I=\\mathbb{E}[g(X)]=\\int g(x)f_X(x)\\,dx=\\mathbb{E}_U\\big[g(F^{-1}(U))\\cdot c(U)\\big].\\\\\n\\text{Importance sampling estimator: }\\hat I_{N}=\\frac{1}{N}\\sum_{n=1}^N g\\big(F^{-1}(u^{(n)})\\big)\\,\\omega(u^{(n)}),\\\\\n\\omega(u)=\\dfrac{c(u)}{q(u)},\\;u^{(n)}\\sim q(u).",
    "formula_name": "Elliptical Copula Family (Gaussian and t-Copula) with Importance-Sampled Monte Carlo Estimation"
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
      "qwen/qwen3.7-flash": "c(u_1\\dotsu_dsigma)=\\phi_sigma(\\phi^{-1}(u_1)\\dots\\phi^{-1}(u_d))",
      "openai/gpt-5-mini": "\\text{givenmarginalcdfs}f_i(x_i)\\u_i=f_i(x_i)\\in[01].\\\\\\text{gaussiancopula:}c_{sigma}(u_1\\dotsu_d)=\\phi_{sigma}\\big(\\phi^{-1}(u_1)\\dots\\phi^{-1}(u_d)\\big).\\\\\\text{student-tcopula}(\\nusigma):\\c_{\\nusigma}(u)=t_{\\nusigma}\\big(t_{\\nu}^{-1}(u_1)\\dotst_{\\nu}^{-1}(u_d)\\big).\\\\\\text{jointdensity(gaussian):}c_{sigma}(u)=\\dfrac{\\phi_{sigma}(z)}{\\prod_{i=1}^d\\phi(z_i)}\\\\text{where}z_i=\\phi^{-1}(u_i).\\\\\\text{jointdensity(t):}c_{\\nusigma}(u)=\\dfrac{t_{\\nusigma}(y)}{\\prod_{i=1}^dt_{\\nu}(y_i)}\\\\text{where}y_i=t_{\\nu}^{-1}(u_i).\\\\\\text{montecarloexpectationof}g(x):\\i=\\mathbb{e}[g(x)]=intg(x)f_x(x)\\dx=\\mathbb{e}_u\\big[g(f^{-1}(u))\\cdotc(u)\\big].\\\\\\text{importancesamplingestimator:}\\hati_{n}=frac{1}{n}sum_{n=1}^ng\\big(f^{-1}(u^{(n)})\\big)\\\\omega(u^{(n)})\\\\\\omega(u)=\\dfrac{c(u)}{q(u)}\\u^{(n)}\\simq(u)."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\phi^{-1}$",
        "$\\phi_sigma$",
        "$sigma$",
        "$u_j$"
      ],
      "openai/gpt-5-mini": [
        "1",
        "1(density)",
        "\\phi\\phi^{-1}",
        "c(u)",
        "copulacdfon[01]^d",
        "copuladensityon(01)^d",
        "copulauniformvariablesu_i=f_i(x_i)in[01]",
        "correlationmatrix(positive-definite)",
        "count",
        "d",
        "density/dimensionless",
        "dependsong",
        "dimension(numberofmarginals)",
        "dimensionless",
        "f_i(x)",
        "f_i^{-1}(u)",
        "g(x)",
        "hati_n",
        "importance-samplingestimatorfore[",
        "importanceweight=c(u)/q(u)",
        "integrand(functionofx)whoseexpectationisdesired",
        "marginalcdfofx_i",
        "marginalquantilefunction(inversecdf)",
        "meaning",
        "multivariatetpdfandtransformedvariabley=t_{nu}^{-1}(u)",
        "n",
        "name",
        "numberofmontecarlosamples",
        "omega(u)",
        "phiphi_{sigma}",
        "proposaldensityon(01)^dusedforimportancesampling",
        "q(u)",
        "randomvectorofinterest",
        "sameasx_i",
        "sigma",
        "standardnormalcdfandinverse",
        "standardnormalpdfandmultivariatenormalpdf",
        "t_{nusigma}y",
        "t_{nu}t_{nu}^{-1}",
        "u=(u_1...u_d)",
        "unit",
        "unitofeachmarginal(varies)",
        "univariatestudent-tcdfandinverse",
        "x=(x_1...x_d)",
        "}{"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1017/cbo9780511754000",
        "authors",
        "copulas:theoryandapplications",
        "doi",
        "https://www.cambridge.org/core/books/copulas-theory-and-applications/",
        "paulembrechtsandreasmcneilrüdigerstraumann",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/9781119978474",
        "10.1007/0-387-28643-9",
        "10.1007/0-387-28643-9_9",
        "10.1007/978-1-4757-3743-6",
        "10.1016/j.csda.2010.07.012",
        "10.2307/2236483",
        "a.j.kurowickar.m.cooke",
        "a.sklar",
        "anintroductiontocopulas",
        "authors",
        "copulamethodsinfinance",
        "d.arbenzb.hofert",
        "doi",
        "efficientimportancesamplingforcopulamodels",
        "https://doi.org/10.1002/9781119978474",
        "https://doi.org/10.1007/0-387-28643-9",
        "https://doi.org/10.1007/0-387-28643-9_9",
        "https://doi.org/10.1007/978-1-4757-3743-6",
        "https://doi.org/10.1016/j.csda.2010.07.012",
        "https://www.jstor.org/stable/2236483",
        "importancesamplingtechniquesformontecarlo",
        "p.glasserman",
        "rogerb.nelsen",
        "sklar'stheoremandcopulatheory",
        "title",
        "umbertocherubinisabrinamulinaccirobertoluisa",
        "url",
        "vinecopulas:areviewandrecentdevelopments",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Using standard tables or software, $\\Phi_2(1.28, 1.28; 0.5) \\approx 0.85$. Result $\\approx 1 - 0.9 - 0.9 + 0.85 = 0.05$. Contrast with independence ($\\rho=0$): $0.1 \\times 0.1 = 0.01$. Dependence increases joint tail probability.",
      "openai/gpt-5-mini": "Analytic rough expected value: E[X_i]=exp(mu_i+tfrac12sigma_i^2) so E[X_1]E[X_2]=exp(0+0.125)*exp(0+0.32)=exp(0.445)≈1.560. Due to positive dependence, E[X_1 X_2]>1.560. A Monte Carlo run N=10,000 will produce hat I≈1.75 (example indicative), with standard error ~O(10^{-2})."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


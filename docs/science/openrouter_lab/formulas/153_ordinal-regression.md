# 153 — Proportional Odds Ordinal Logistic Regression (POLR)

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{For ordinal outcome }Y\in\{1,2,\dots,K\}:\\
\log\frac{P(Y\le k\mid X)}{P(Y>k\mid X)} = \alpha_k - X^T\beta, \quad k=1,\dots,K-1
$$

## Derivation

1. Start from cumulative probabilities: F_k(X)=P(Y\le k\mid X).\\
2. Define cumulative odds: O_k(X)=\frac{F_k(X)}{1-F_k(X)}.\\
3. Assume a logit link for each threshold: \log O_k(X)=\eta_k(X). Under the proportional odds assumption we set \eta_k(X)=\alpha_k - X^T\beta. \\ 
4. Solving for F_k gives: 
F_k(X)=\frac{\exp(\alpha_k - X^T\beta)}{1+\exp(\alpha_k - X^T\beta)}.\\
5. Category probabilities derived by differences: P(Y=1)=F_1, \; P(Y=k)=F_k-F_{k-1} \; (2\le k\le K-1), \; P(Y=K)=1-F_{K-1}. \\ 
6. Likelihood for iid data (n observations):
L(\alpha,\beta)=\prod_{i=1}^n \prod_{k=1}^K [P(Y_i=k\mid X_i;\alpha,\beta)]^{I(Y_i=k)}.


## Variables

```json
[
  {
    "name": "Y",
    "meaning": "ordinal response (category index)",
    "unit": "dimensionless, {1..K}"
  },
  {
    "name": "X",
    "meaning": "predictor vector (covariates)",
    "unit": "varies with covariate"
  },
  {
    "name": "K",
    "meaning": "number of ordered categories",
    "unit": "dimensionless"
  },
  {
    "name": "\\alpha_k",
    "meaning": "threshold (intercept) parameter for cumulative logit at k",
    "unit": "dimensionless (log-odds)"
  },
  {
    "name": "\\beta",
    "meaning": "regression coefficients (vector)",
    "unit": "per unit of X (log-odds per covariate)"
  },
  {
    "name": "n",
    "meaning": "number of observations",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Define K and the ordered categories for Y and assemble covariate matrix X (n x p).
- 2. Choose link function (here logit) and parameterize thresholds \alpha_1<...<\alpha_{K-1}.
- 3. Write cumulative probabilities F_k(X_i)=sigmoid(\alpha_k - X_i^T\beta).
- 4. Compute category probabilities P(Y_i=k)=F_k(X_i)-F_{k-1}(X_i) with F_0\equiv0, F_K\equiv1.
- 5. Form the log-likelihood: l(\alpha,\beta)=\sum_{i=1}^n \sum_{k=1}^K I(Y_i=k) \log P(Y_i=k).
- 6. Optimize l(\alpha,\beta) subject to ordering constraints on \alpha (e.g. using constrained Newton-Raphson or reparameterize as \alpha_1=\gamma_1, \alpha_k=\gamma_1+\sum_{j=2}^k e^{\delta_j}).
- 7. Compute standard errors from observed Fisher information: I(\theta)=-\nabla^2 l(\theta); invert to get covariance.
- 8. Conduct model checks: proportional odds test (Brant), residual analysis (ordinal residuals), predictive calibration.
- 9. If PO assumption fails, consider partial proportional odds or adjacent-category models.

## Numeric examples

```json
[
  {
    "setup": "K=4 categories, single covariate X (age in years). Observations n=200. Suppose true parameters \\alpha=( -1.5, 0.0, 1.2 ), \\beta=0.05.",
    "steps": "1. For an individual with X=40: compute linear term s=X\\beta=40*0.05=2.0. \n2. Compute cumulative logits: \\eta_1=\\alpha_1 - s = -1.5-2.0=-3.5; F_1=sigmoid(-3.5)=0.029. \n\\eta_2=0.0-2.0=-2.0; F_2=0.119. \n\\eta_3=1.2-2.0=-0.8; F_3=0.310. \n3. Category probabilities: P(1)=0.029; P(2)=0.119-0.029=0.090; P(3)=0.310-0.119=0.191; P(4)=1-0.310=0.690.",
    "expected": "An older individual (age 40) has large s raising the RHS negative logits thus shifting mass to higher categories; P(Y=4)=0.69 as computed."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Applied Linear Statistical Models", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Michael H. Kutner, Christopher J. Nachtsheim, John Neter", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-18381-5", "doi": "10.1007/978-3-642-18381-5", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Regression Modeling Strategies: With Applications to Linear Models, Logistic and Ordinal Regression, and Survival Analysis", "doi": "", "status": "pending_verification"}
- {"title": "Frank E. Harrell Jr.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-19425-7", "doi": "10.1007/978-3-319-19425-7", "status": "pending_verification"}
- {"title": "Regression Models for Ordinal Data", "doi": "", "status": "pending_verification"}
- {"title": "Peter McCullagh", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.2517-6161.1980.tb00297.x", "doi": "10.1111/j.2517-6161.1980.tb00297.x", "status": "pending_verification"}
- {"title": "An Introduction to Cumulative Link Models", "doi": "", "status": "pending_verification"}
- {"title": "Christensen, 2019 (book chapter)", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "https://link.springer.com/chapter/10.1007/978-3-030-15636-7_6", "doi": "10.1007/978-3-030-15636-7_6", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{For ordinal outcome }Y\\in\\{1,2,\\dots,K\\}:\\\\\n\\log\\frac{P(Y\\le k\\mid X)}{P(Y>k\\mid X)} = \\alpha_k - X^T\\beta, \\quad k=1,\\dots,K-1",
    "formula_name": "Proportional Odds Ordinal Logistic Regression (POLR)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{cumulativeprobability:}p(y\\leqj\\mid\\mathbf{x})=\\phi(\\alpha_j-\\mathbf{\\beta}^t\\mathbf{x})\\\\&\\text{log-oddsform:}\\ln(frac{p(y\\leqj\\mid\\mathbf{x})}{1-p(y\\leqj\\mid\\mathbf{x})})=\\alpha_j-\\mathbf{\\beta}^t\\mathbf{x}\\\\&\\text{linkfunction:}g(p(y\\leqj))=\\text{logit}(p(y\\leqj))=\\alpha_j-\\mathbf{\\beta}^t\\mathbf{x}\\\\&\\text{constraints:}\\alpha_1<\\alpha_2<\\dots<\\alpha_{j-1}\\text{and}\\mathbf{\\beta}\\text{isconstantacrossj.}\\end{aligned}",
      "openai/gpt-5-mini": "\\text{forordinaloutcome}y\\in\\{12\\dotsk\\}:\\\\\\logfrac{p(y\\lek\\midx)}{p(y>k\\midx)}=\\alpha_k-x^t\\beta\\quadk=1\\dotsk-1"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "alpha_j",
        "beta",
        "j",
        "x",
        "y"
      ],
      "openai/gpt-5-mini": [
        "\\alpha_k",
        "\\beta",
        "k",
        "n",
        "x",
        "y"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-319-19425-7",
        "10.1007/978-3-642-18381-5",
        "appliedlinearstatisticalmodels",
        "authors",
        "doi",
        "franke.harrelljr.",
        "https://link.springer.com/book/10.1007/978-3-319-19425-7",
        "https://link.springer.com/book/10.1007/978-3-642-18381-5",
        "michaelh.kutnerchristopherj.nachtsheimjohnneter",
        "regressionmodelingstrategies:withapplicationstolinearmodelslogisticandordinalregressionandsurvivalanalysis",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1111/j.2517-6161.1980.tb00297.x",
        "anintroductiontocumulativelinkmodels",
        "authors",
        "christensen2019(bookchapter)",
        "doi",
        "https://doi.org/10.1111/j.2517-6161.1980.tb00297.x",
        "https://link.springer.com/chapter/10.1007/978-3-030-15636-7_6",
        "petermccullagh",
        "regressionmodelsforordinaldata",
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
      "qwen/qwen3.7-flash": "Probabilities: [0.269, 0.462, 0.269]. Sum = 1.0.",
      "openai/gpt-5-mini": "An older individual (age 40) has large s raising the RHS negative logits thus shifting mass to higher categories; P(Y=4)=0.69 as computed."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


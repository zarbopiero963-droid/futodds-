# 178 — Automatic Model Selection (information-criterion-based and cross-validated model choice)

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\hat{M} = \arg\min_{M \in \mathcal{M}} \; \mathrm{IC}(M) = \arg\min_{M \in \mathcal{M}} \Big[ -2\,\ell_M(\hat{\theta}_M) + k_M\, c(n) \Big], \quad \text{with } c(n)=\ln n \ (\mathrm{BIC}) \text{ or } c(n)=2 \ (\mathrm{AIC})
$$

## Derivation

Let $\mathcal{M}=\{M_1,\dots,M_J\}$ be a finite candidate set, each $M_j$ indexed by parameter $\theta_j\in\Theta_j\subseteq\mathbb{R}^{k_j}$. Let $\ell_j(\theta_j)=\sum_{i=1}^{n}\log f_j(y_i\mid x_i;\theta_j)$ be the log-likelihood. Using the Kullback--Leibler divergence $D_{KL}(g\|f_j)=\mathbb{E}_g[\log g - \log f_j]$ from the unknown truth $g$, minimising expected KL is equivalent to maximising $\mathbb{E}_g[\log f_j(Y\mid\theta_j)]$. Akaike (1973) showed the bias of the maximised log-likelihood as an estimate of this expectation is asymptotically $k_j$, giving $\mathrm{AIC}_j=-2\ell_j(\hat\theta_j)+2k_j$. Schwarz (1978) derived BIC via a Laplace approximation to the marginal likelihood $p(y\mid M_j)=\int f_j(y\mid\theta)\pi_j(\theta)d\theta \approx \exp(\ell_j(\hat\theta_j))\,n^{-k_j/2}(2\pi)^{k_j/2}|\hat I|^{-1/2}\pi_j(\hat\theta_j)$, yielding $\mathrm{BIC}_j=-2\ell_j(\hat\theta_j)+k_j\ln n$ as $n\to\infty$. Cross-validation alternatively estimates out-of-sample predictive loss $\mathrm{CV}_j=\frac{1}{K}\sum_{k=1}^K \sum_{i\in\mathcal{I}_k}L(y_i,\hat f_j^{(-k)}(x_i))$ over folds $\mathcal{I}_k$.

## Variables

```json
[
  {
    "name": "M_j",
    "meaning": "candidate model j in the set of alternatives",
    "unit": "dimensionless (index)"
  },
  {
    "name": "n",
    "meaning": "number of observations used for selection",
    "unit": "count"
  },
  {
    "name": "ell_j",
    "meaning": "maximised log-likelihood of model j",
    "unit": "nats (dimensionless)"
  },
  {
    "name": "k_j",
    "meaning": "number of free parameters of model j",
    "unit": "count"
  },
  {
    "name": "IC(M)",
    "meaning": "information criterion value (lower is better)",
    "unit": "nats (dimensionless)"
  },
  {
    "name": "L(.,.)",
    "meaning": "loss function used in cross-validation",
    "unit": "depends on loss, e.g. nats or squared error units"
  },
  {
    "name": "K",
    "meaning": "number of cross-validation folds",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Define the finite candidate family M and a common data set of size n with a consistent response definition.
- 2. For each M_j, estimate theta_j by maximum likelihood (or penalised likelihood) and record ell_j(hat theta_j) and k_j.
- 3. Compute AIC_j or BIC_j using the chosen penalty c(n).
- 4. Alternatively, partition the data into K folds, fit each M_j on K-1 folds and compute the held-out loss; average to obtain CV_j.
- 5. Select the model minimising the chosen criterion; report the margin between the best and second-best criterion values.
- 6. Verify selection stability by bootstrapping the selection step or by checking sensitivity to penalty choice.

## Numeric examples

```json
[
  {
    "setup": "n = 200; M1 with k1 = 3, ell1 = -310.0; M2 with k2 = 6, ell2 = -305.0. Compare AIC and BIC.",
    "steps": "AIC1 = -2(-310.0)+2(3) = 626.0; AIC2 = -2(-305.0)+2(6) = 622.0. BIC1 = 620.0+3 ln200 = 620.0+15.9 = 635.9; BIC2 = 610.0+6 ln200 = 610.0+31.8 = 641.8.",
    "expected": "AIC selects M2 (622.0 < 626.0); BIC selects M1 (635.9 < 641.8). The disagreement illustrates the stronger penalty of BIC at this n."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A new look at the statistical model identification", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Akaike, H.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TAC.1974.1102051", "doi": "10.1109/TAC.1974.1102051", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/1102051", "doi": "", "status": "pending_verification"}
- {"title": "Information Theory and an Extension of the Maximum Likelihood Principle", "authors": "Akaike, H.", "year": 1973, "doi": "", "url": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Estimating the Dimension of a Model", "authors": "Schwarz, G.", "year": 1978, "doi": "10.1214/aos/1176344136", "url": "https://doi.org/10.1214/aos/1176344136", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Model Selection and Multimodel Inference: A Practical Information-Theoretic Approach (2nd ed.)", "authors": "Burnham, K.P. and Anderson, D.R.", "year": 2002, "doi": "10.1007/b97636", "url": "https://doi.org/10.1007/b97636", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Asymptotic Statistics", "authors": "van der Vaart, A.W.", "year": 1998, "doi": "10.1017/CBO9780511802256", "url": "https://doi.org/10.1017/CBO9780511802256", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\hat{M} = \\arg\\min_{M \\in \\mathcal{M}} \\; \\mathrm{IC}(M) = \\arg\\min_{M \\in \\mathcal{M}} \\Big[ -2\\,\\ell_M(\\hat{\\theta}_M) + k_M\\, c(n) \\Big], \\quad \\text{with } c(n)=\\ln n \\ (\\mathrm{BIC}) \\text{ or } c(n)=2 \\ (\\mathrm{AIC})",
    "formula_name": "Automatic Model Selection (information-criterion-based and cross-validated model choice)"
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
      "qwen/qwen3.7-flash": "ic_lambda=-2\\ln\\hat{l}(\\hat{\\theta})+lambda\\cdotk",
      "anthropic/claude-haiku-5.5": "\\hat{m}=\\arg\\min_{m\\in\\mathcal{m}}\\\\mathrm{ic}(m)=\\arg\\min_{m\\in\\mathcal{m}}\\big[-2\\\\ell_m(\\hat{\\theta}_m)+k_m\\c(n)\\big]\\quad\\text{with}c(n)=\\lnn\\(\\mathrm{bic})\\text{or}c(n)=2\\(\\mathrm{aic})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\hat{l}",
        "k",
        "lambda",
        "n"
      ],
      "anthropic/claude-haiku-5.5": [
        "ell_j",
        "ic(m)",
        "k",
        "k_j",
        "l(..)",
        "m_j",
        "n"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1109/tac.1974.1102051",
        "akaikeh.",
        "anewlookatthestatisticalmodelidentification",
        "authors",
        "doi",
        "https://ieeexplore.ieee.org/document/1102051",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/b97636",
        "10.1017/cbo9780511802256",
        "10.1214/aos/1176344136",
        "informationtheoryandanextensionofthemaximumlikelihoodprinciple"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Select cubic model (IC_cub < IC_lin). Difference ΔIC = 5.8 indicates substantial evidence for cubic term.",
      "anthropic/claude-haiku-5.5": "AIC selects M2 (622.0 < 626.0); BIC selects M1 (635.9 < 641.8). The disagreement illustrates the stronger penalty of BIC at this n."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


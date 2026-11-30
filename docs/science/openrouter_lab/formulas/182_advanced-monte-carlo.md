# 182 — Advanced Monte Carlo (variance-reduced Monte Carlo estimation with importance sampling, control variates, and antithetic variates)

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\hat{\mu}_N = \frac{1}{N}\sum_{i=1}^{N} f(X_i), \quad X_i \sim p(x)\ \text{i.i.d.};\qquad \hat{\mu}_{\text{IS}} = \frac{1}{N}\sum_{i=1}^{N} f(Y_i)\,\frac{p(Y_i)}{q(Y_i)},\quad Y_i\sim q;\qquad \hat{\mu}_{\text{CV}} = \frac{1}{N}\sum_{i=1}^{N}\bigl[f(X_i)-\beta(g(X_i)-\mathbb{E}[g])\bigr];\qquad \hat{\mu}_{\text{AV}} = \frac{1}{2N}\sum_{i=1}^{N}\bigl[f(U_i)+f(1-U_i)\bigr]
$$

## Derivation

Let \mu = \mathbb{E}_p[f(X)] = \int f(x)p(x)\,dx. The crude estimator is unbiased with \mathrm{Var}(\hat\mu_N)=\sigma^2/N, \sigma^2=\mathrm{Var}_p[f]. (1) Importance sampling: \mathbb{E}_q[f(Y)w(Y)] = \int f\,(p/q)\,q\,dx = \mu, w=p/q. Variance-minimising proposal is q^*(x)\propto |f(x)|p(x), giving zero variance when f\ge 0. (2) Control variates: for g with known mean m_g, Var(f-\beta(g-m_g)) = \sigma_f^2 - 2\beta\,\mathrm{Cov}(f,g)+\beta^2\sigma_g^2, minimised at \beta^*=\mathrm{Cov}(f,g)/\sigma_g^2, yielding variance \sigma_f^2(1-\rho_{fg}^2). (3) Antithetic variates: with U\sim\mathrm{Unif}(0,1) and f monotone, \mathrm{Cov}(f(U),f(1-U))\le 0, so \mathrm{Var}(\text{pair mean})\le \sigma^2/2. Convergence: by the CLT, \sqrt{N}(\hat\mu_N-\mu)\Rightarrow\mathcal{N}(0,\sigma^2) and the standard error decays as O(N^{-1/2}) for all variants; variance reduction changes only the constant.

## Variables

```json
[
  {
    "name": "f",
    "meaning": "integrand / payoff or quantity of interest",
    "unit": "problem-dependent"
  },
  {
    "name": "p(x)",
    "meaning": "target probability density",
    "unit": "1/[x]"
  },
  {
    "name": "q(x)",
    "meaning": "proposal (importance) density",
    "unit": "1/[x]"
  },
  {
    "name": "w(x)",
    "meaning": "importance weight p(x)/q(x)",
    "unit": "dimensionless"
  },
  {
    "name": "g",
    "meaning": "control variate with known mean m_g",
    "unit": "same as f"
  },
  {
    "name": "beta",
    "meaning": "control-variate coefficient",
    "unit": "unit(f)/unit(g)"
  },
  {
    "name": "N",
    "meaning": "number of samples",
    "unit": "dimensionless"
  },
  {
    "name": "U",
    "meaning": "uniform random number on (0,1)",
    "unit": "dimensionless"
  },
  {
    "name": "sigma^2",
    "meaning": "variance of f under p",
    "unit": "unit(f)^2"
  },
  {
    "name": "rho_fg",
    "meaning": "correlation between f and g",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Specify target p and integrand f; establish the baseline variance sigma^2 from a pilot run.
- 2. Choose a proposal q with support covering supp(p) and heavier tails than p; verify finite variance of f*w.
- 3. Compute ESS to diagnose weight degeneracy; if ESS is too small, adapt q (adaptive IS) or resample.
- 4. Select a control variate g with known E[g] and high |rho_fg|; estimate beta* by regression of f on g.
- 5. Pair samples via U and 1-U (or Gaussian negatives) to form antithetic estimators where f is monotone.
- 6. Combine techniques (e.g. IS + CV) by applying the control variate to the weighted integrand.
- 7. Report the estimate and its standard error s/sqrt(N) with a CLT-based confidence interval.

## Numeric examples

```json
[
  {
    "setup": "Estimate E[X^2] for X ~ N(0,1) with a control variate g=X (known mean 0), N=10000, pilot estimate rho_fg approx 0.6 from f=X^2 vs g=X.",
    "steps": "sigma^2 for f=X^2 is 2 (Var(X^2)=2). Note Cov(X^2,X)=0 for symmetric X, so rho=0 and CV gives no gain here; instead use g=X^2-1 with known mean 0 to achieve rho=1 (perfect control). Antithetic: pair X and -X; f(X)=X^2 is even so antithetic gives zero reduction.",
    "expected": "Crude estimate ~1.00 with s.e. sqrt(2/10000)=0.0141. With g=X^2-1 and beta=1, residual variance is 0 so estimate is exact (1.00). Antithetic on even f gives no gain, illustrating the failure mode."
  },
  {
    "setup": "Estimate P(X>3) for X~N(0,1) via importance sampling with proposal q=N(3.5,1), N=10000.",
    "steps": "Weight w(y)=phi(y)/phi(y-3.5); estimator (1/N)sum 1{Y_i>3} w(Y_i). True value 1.35e-3. Crude MC with N=10000 gives expected ~13.5 hits, s.e. ~3.7e-4 (relative ~27%). IS yields s.e. roughly 10x smaller in relative terms.",
    "expected": "IS estimate near 1.35e-3 with relative standard error well below 5%, versus roughly 27% for crude MC."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Monte Carlo Statistical Methods", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Christian P. Robert, George Casella", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-03844-4", "doi": "10.1007/978-3-642-03844-4", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Monte Carlo Methods in Financial Engineering", "authors": "Glasserman, P.", "year": 2003, "doi": "10.1007/978-0-387-21617-1", "url": "https://doi.org/10.1007/978-0-387-21617-1", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Monte Carlo Statistical Methods", "authors": "Robert, C. P.; Casella, G.", "year": 2004, "doi": "10.1007/978-1-4757-4145-2", "url": "https://doi.org/10.1007/978-1-4757-4145-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Importance Sampling: Promises and Limitations", "authors": "Owen, A. B.", "year": 2013, "doi": "10.1214/13-STS432", "url": "https://doi.org/10.1214/13-STS432", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Monte Carlo Theory, Methods and Examples", "authors": "Owen, A. B.", "year": 2013, "doi": "", "url": "https://statweb.stanford.edu/~owen/mc/", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Multilevel Monte Carlo Path Simulation", "authors": "Giles, M. B.", "year": 2008, "doi": "10.1287/opre.1070.0496", "url": "https://doi.org/10.1287/opre.1070.0496", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\hat{\\mu}_N = \\frac{1}{N}\\sum_{i=1}^{N} f(X_i), \\quad X_i \\sim p(x)\\ \\text{i.i.d.};\\qquad \\hat{\\mu}_{\\text{IS}} = \\frac{1}{N}\\sum_{i=1}^{N} f(Y_i)\\,\\frac{p(Y_i)}{q(Y_i)},\\quad Y_i\\sim q;\\qquad \\hat{\\mu}_{\\text{CV}} = \\frac{1}{N}\\sum_{i=1}^{N}\\bigl[f(X_i)-\\beta(g(X_i)-\\mathbb{E}[g])\\bigr];\\qquad \\hat{\\mu}_{\\text{AV}} = \\frac{1}{2N}\\sum_{i=1}^{N}\\bigl[f(U_i)+f(1-U_i)\\bigr]",
    "formula_name": "Advanced Monte Carlo (variance-reduced Monte Carlo estimation with importance sampling, control variates, and antithetic variates)"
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
      "qwen/qwen3.7-flash": "\\hat{i}_{ss}=sum_{h=1}^{l}w_hfrac{1}{n_h}sum_{i=1}^{n_h}f(x_{hi})",
      "anthropic/claude-haiku-5.5": "\\hat{mu}_n=frac{1}{n}sum_{i=1}^{n}f(x_i)\\quadx_i\\simp(x)\\\\text{i.i.d.}\\qquad\\hat{mu}_{\\text{is}}=frac{1}{n}sum_{i=1}^{n}f(y_i)\\frac{p(y_i)}{q(y_i)}\\quady_i\\simq\\qquad\\hat{mu}_{\\text{cv}}=frac{1}{n}sum_{i=1}^{n}\\bigl[f(x_i)-\\beta(g(x_i)-\\mathbb{e}[g])\\bigr]\\qquad\\hat{mu}_{\\text{av}}=frac{1}{2n}sum_{i=1}^{n}\\bigl[f(u_i)+f(1-u_i)\\bigr]"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "f(x)",
        "i",
        "l",
        "n_h",
        "sigma_h",
        "w_h"
      ],
      "anthropic/claude-haiku-5.5": [
        "beta",
        "f",
        "g",
        "n",
        "p(x)",
        "q(x)",
        "rho_fg",
        "sigma^2",
        "u",
        "w(x)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-642-03844-4",
        "authors",
        "christianp.robertgeorgecasella",
        "doi",
        "https://link.springer.com/book/10.1007/978-3-642-03844-4",
        "montecarlostatisticalmethods",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-0-387-21617-1",
        "10.1007/978-1-4757-4145-2",
        "10.1214/13-sts432",
        "10.1287/opre.1070.0496",
        "montecarlotheorymethodsandexamples"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Exact result 0.5 with zero variance if means are used exactly; reduced variance with random samples.",
      "anthropic/claude-haiku-5.5": "IS estimate near 1.35e-3 with relative standard error well below 5%, versus roughly 27% for crude MC."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


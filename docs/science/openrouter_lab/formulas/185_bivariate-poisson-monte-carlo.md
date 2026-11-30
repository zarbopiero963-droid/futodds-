# 185 — Bivariate Poisson Monte Carlo

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\begin{aligned}
&X = U + W, \quad Y = V + W, \\
&U\sim\operatorname{Pois}(\lambda_1),\quad V\sim\operatorname{Pois}(\lambda_2),\quad W\sim\operatorname{Pois}(\lambda_{12}),\quad U\perp V\perp W, \\
&\Pr\{X=x,Y=y\} = \sum_{k=0}^{\min(x,y)} e^{-(\lambda_1+\lambda_2+\lambda_{12})} \frac{\lambda_1^{x-k}\lambda_2^{y-k}\lambda_{12}^{k}}{(x-k)!(y-k)!k!} 
\end{aligned}
$$

## Derivation

Start from trivariate independent Poisson variables U,V,W with rates \lambda_1,\lambda_2,\lambda_{12}. Define X=U+W and Y=V+W. Joint pmf via convolution: 
\\
\Pr(X=x,Y=y)=\sum_{u=0}^x\sum_{v=0}^y\sum_{w=0}^{\infty}\Pr(U=u)\Pr(V=v)\Pr(W=w)\mathbb{I}\{u+w=x,\;v+w=y\} \\
=\sum_{w=0}^{\min(x,y)} \Pr(U=x-w)\Pr(V=y-w)\Pr(W=w) \\
=\sum_{k=0}^{\min(x,y)} e^{-\lambda_1}\frac{\lambda_1^{x-k}}{(x-k)!} \cdot e^{-\lambda_2}\frac{\lambda_2^{y-k}}{(y-k)!}\cdot e^{-\lambda_{12}}\frac{\lambda_{12}^{k}}{k!} \\
= e^{-(\lambda_1+\lambda_2+\lambda_{12})} \sum_{k=0}^{\min(x,y)} \frac{\lambda_1^{x-k}\lambda_2^{y-k}\lambda_{12}^{k}}{(x-k)!(y-k)!k!}. 

The moment generating function (MGF) is:
\\
M_{X,Y}(t_1,t_2)=\exp\left(\lambda_1(e^{t_1}-1)+\lambda_2(e^{t_2}-1)+\lambda_{12}(e^{t_1+t_2}-1)\right).

From this MGF, means, variances and covariance follow by differentiation: 
\\
E[X]=\lambda_1+\lambda_{12},\quad E[Y]=\lambda_2+\lambda_{12},\quad\mathrm{Var}(X)=\lambda_1+\lambda_{12},\quad\mathrm{Var}(Y)=\lambda_2+\lambda_{12},\quad\mathrm{Cov}(X,Y)=\lambda_{12}.


## Variables

```json
[
  {
    "name": "X",
    "meaning": "first count variable (sum of independent Poisson components)",
    "unit": "counts"
  },
  {
    "name": "Y",
    "meaning": "second count variable (sum of independent Poisson components)",
    "unit": "counts"
  },
  {
    "name": "U",
    "meaning": "idiosyncratic Poisson component for X",
    "unit": "counts"
  },
  {
    "name": "V",
    "meaning": "idiosyncratic Poisson component for Y",
    "unit": "counts"
  },
  {
    "name": "W",
    "meaning": "shared Poisson component inducing covariance",
    "unit": "counts"
  },
  {
    "name": "\\lambda_1",
    "meaning": "rate of U (mean U)",
    "unit": "counts/time or per-trial"
  },
  {
    "name": "\\lambda_2",
    "meaning": "rate of V (mean V)",
    "unit": "counts/time or per-trial"
  },
  {
    "name": "\\lambda_{12}",
    "meaning": "rate of shared component W (covariance component)",
    "unit": "counts/time or per-trial"
  },
  {
    "name": "x,y,k",
    "meaning": "integer realizations, k is summation index",
    "unit": "counts"
  }
]
```

## Theoretical algorithm

- 1. Specify rates \lambda_1, \lambda_2, \lambda_{12} and MC sample size N_MC.
- 2. For i from 1 to N_MC: draw U_i ~ Pois(\lambda_1), V_i ~ Pois(\lambda_2), W_i ~ Pois(\lambda_{12}) independently; set X_i=U_i+W_i and Y_i=V_i+W_i.
- 3. Compute empirical joint histogram or empirical expectation of target function g(X,Y).
- 4. Estimate probabilities via frequencies: \hat{p}(x,y)=\frac{1}{N_MC} \sum_{i} \mathbb{I}\{X_i=x,Y_i=y\}.
- 5. Use importance sampling or variance reduction if required (see edge cases).
- 6. Compute sample covariance and compare to theoretical Cov=\lambda_{12} for validation.

## Numeric examples

```json
[
  {
    "setup": "Let \\lambda_1=2.0, \\lambda_2=3.0, \\lambda_{12}=1.0. Compute P(X=3,Y=4) and verify Monte Carlo estimate with N_MC=10000.",
    "steps": "Analytical: use sum k=0..min(3,4)=3. Compute termwise and sum. Terms:\nk=0: e^{-6}\\lambda_1^{3}\\lambda_2^{4}\\lambda_{12}^{0}/(3!4!0!) = e^{-6}*2^3*3^4/(6*24).\nk=1: e^{-6}*2^{2}*3^{3}*1/(2!3!1!) etc. Evaluate numerically.\nMonte Carlo: simulate N_MC samples as per algorithm, count fraction with X=3,Y=4.",
    "expected": "Analytical numeric: e^{-6}≈0.00247875. Compute terms numerically:\nTerm k=0: 0.00247875*(8)*(81)/(6*24)=0.00247875*648/(144)=0.00247875*4.5=0.0111544\nk=1: 0.00247875*(4)*(27)*1/(2*6*1)=0.00247875*108/(12)=0.00247875*9=0.0223089\nk=2: 0.00247875*(2)*(9)*1^2/(1*2*2)=0.00247875*18/4=0.00247875*4.5=0.0111544\nk=3: 0.00247875*(1)*(3)*1^3/(1*1*6)=0.00247875*3/6=0.00247875*0.5=0.00123938\nSum ≈0.0458571. Monte Carlo with N=10000 expected close to 0.0458 (approx 458 counts)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Bivariate Poisson Distribution", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "R.A. Fisher, E.B. Ford, B.B. Barton", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/biomet/33.3-4.223", "doi": "10.1093/biomet/33.3-4.223", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://academic.oup.com/biomet/article/33/3-4/223/259630", "doi": "", "status": "pending_verification"}
- {"title": "Multivariate Poisson and Poisson–Binomial Distributions", "doi": "", "status": "pending_verification"}
- {"title": "Kocherlakota, S., Kocherlakota, K.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4612-4478-1", "doi": "10.1007/978-1-4612-4478-1", "status": "pending_verification"}
- {"title": "The Bivariate Poisson Distribution as a Cell Count Model", "doi": "", "status": "pending_verification"}
- {"title": "Johnson, N. L., Kotz, S.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "classic reference; see Johnson and Kotz texts", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "P(X=x, Y=y) = e^{-(\\lambda_1+\\lambda_2+\\lambda_3)} \\sum_{k=0}^{\\min(x,y)} \\frac{\\lambda_3^k \\lambda_1^{x-k} \\lambda_2^{y-k}}{k! (x-k)! (y-k)!}",
    "formula_name": "Bivariate Poisson Distribution via Common Shock Model"
  },
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n&X = U + W, \\quad Y = V + W, \\\\\n&U\\sim\\operatorname{Pois}(\\lambda_1),\\quad V\\sim\\operatorname{Pois}(\\lambda_2),\\quad W\\sim\\operatorname{Pois}(\\lambda_{12}),\\quad U\\perp V\\perp W, \\\\\n&\\Pr\\{X=x,Y=y\\} = \\sum_{k=0}^{\\min(x,y)} e^{-(\\lambda_1+\\lambda_2+\\lambda_{12})} \\frac{\\lambda_1^{x-k}\\lambda_2^{y-k}\\lambda_{12}^{k}}{(x-k)!(y-k)!k!} \n\\end{aligned}",
    "formula_name": "Bivariate Poisson Monte Carlo"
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
      "qwen/qwen3.7-flash": "p(x=xy=y)=e^{-(lambda_1+lambda_2+lambda_3)}sum_{k=0}^{\\min(xy)}frac{lambda_3^klambda_1^{x-k}lambda_2^{y-k}}{k!(x-k)!(y-k)!}",
      "openai/gpt-5-mini": "\\begin{aligned}&x=u+w\\quady=v+w\\\\&u\\sim\\operatorname{pois}(lambda_1)\\quadv\\sim\\operatorname{pois}(lambda_2)\\quadw\\sim\\operatorname{pois}(lambda_{12})\\quadu\\perpv\\perpw\\\\&\\pr\\{x=xy=y\\}=sum_{k=0}^{\\min(xy)}e^{-(lambda_1+lambda_2+lambda_{12})}frac{lambda_1^{x-k}lambda_2^{y-k}lambda_{12}^{k}}{(x-k)!(y-k)!k!}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda_1",
        "lambda_2",
        "lambda_3",
        "rho",
        "x",
        "y"
      ],
      "openai/gpt-5-mini": [
        "lambda_1",
        "lambda_2",
        "lambda_{12}",
        "u",
        "v",
        "w",
        "x",
        "xyk",
        "y"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1093/biomet/33.3-4.223",
        "authors",
        "doi",
        "https://academic.oup.com/biomet/article/33/3-4/223/259630",
        "r.a.fishere.b.fordb.b.barton",
        "thebivariatepoissondistribution",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4612-4478-1",
        "authors",
        "classicreferenceseejohnsonandkotztexts",
        "doi",
        "https://doi.org/10.1007/978-1-4612-4478-1",
        "johnsonn.l.kotzs.",
        "kocherlakotas.kocherlakotak.",
        "multivariatepoissonandpoisson-binomialdistributions",
        "thebivariatepoissondistributionasacellcountmodel",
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
      "qwen/qwen3.7-flash": "A valid bivariate Poisson distribution with specified marginals and correlation.",
      "openai/gpt-5-mini": "Analytical numeric: e^{-6}≈0.00247875. Compute terms numerically:\nTerm k=0: 0.00247875*(8)*(81)/(6*24)=0.00247875*648/(144)=0.00247875*4.5=0.0111544\nk=1: 0.00247875*(4)*(27)*1/(2*6*1)=0.00247875*108/(12)=0.00247875*9=0.0223089\nk=2: 0.00247875*(2)*(9)*1^2/(1*2*2)=0.00247875*18/4=0.00247875*4.5=0.0111544\nk=3: 0.00247875*(1)*(3)*1^3/(1*1*6)=0.00247875*3/6=0.00247875*0.5=0.00123938\nSum ≈0.0458571. Monte Carlo with N=10000 expected close to 0.0458 (approx 458 counts)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


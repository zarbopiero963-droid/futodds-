# 186 — Conditional Monte Carlo (CMC) for Variance Reduction

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\begin{aligned}
&\theta = E[f(X,Y)] ,\quad X\in\mathcal{X},\;Y\in\mathcal{Y} \\
&\text{Let }Z=h(X)\text{ be a conditioning variable. Then}\quad \theta = E\big[ E[f(X,Y)\mid Z]\big].
\\
&\widehat{\theta}_{\mathrm{CMC}} = \frac{1}{N}\sum_{i=1}^N \hat{g}(Z_i),\quad \hat{g}(Z_i)=E[f(X,Y)\mid Z=Z_i],
\\
&\mathrm{Var}(\widehat{\theta}_{\mathrm{CMC}})=\frac{1}{N}\mathrm{Var}(E[f(X,Y)\mid Z]).
\end{aligned}
$$

## Derivation

Conditional expectation identity: for integrable f, E[f(X,Y)]=E[E[f(X,Y)\mid Z]]. Variance decomposition (law of total variance): 
\\
\mathrm{Var}(f(X,Y))=E[\mathrm{Var}(f(X,Y)\mid Z)]+\mathrm{Var}(E[f(X,Y)\mid Z]).

Thus an unbiased estimator that averages the conditional expectation across Monte Carlo draws of Z has variance equal to Var(E[f|Z])/N, which is at most Var(f)/N and strictly smaller whenever E[Var(f|Z)]>0. The reduction ratio is:
\\
\frac{\mathrm{Var}(\widehat{\theta}_{\mathrm{CMC}})}{\mathrm{Var}(\widehat{\theta}_{\mathrm{MC}})} = \frac{\mathrm{Var}(E[f\mid Z])}{\mathrm{Var}(f)} = 1 - \frac{E[\mathrm{Var}(f\mid Z)]}{\mathrm{Var}(f)}. 

In practice, computing g(Z)=E[f|Z] exactly may be possible analytically for some Z or approximated via inner simulation (leading to nested Monte Carlo). For inner simulation with m inner draws per outer draw, the combined estimator remains unbiased with variance given by nested MC theory (see Glynn and Szechtman 2002).

## Variables

```json
[
  {
    "name": "X",
    "meaning": "random input vector (possibly high-dimensional)",
    "unit": "domain-dependent"
  },
  {
    "name": "Y",
    "meaning": "other random elements or noise independent or dependent on X",
    "unit": "domain-dependent"
  },
  {
    "name": "Z",
    "meaning": "conditioning variable, function Z=h(X) chosen to reduce variance",
    "unit": "domain-dependent"
  },
  {
    "name": "f(X,Y)",
    "meaning": "target integrand (scalar) whose expectation is sought",
    "unit": "same as expectation units"
  },
  {
    "name": "\\theta",
    "meaning": "true expectation E[f(X,Y)]",
    "unit": "same as f"
  },
  {
    "name": "N",
    "meaning": "number of outer Monte Carlo samples",
    "unit": "samples"
  },
  {
    "name": "m",
    "meaning": "number of inner samples if conditional expectation is approximated by simulation",
    "unit": "samples"
  }
]
```

## Theoretical algorithm

- 1. Identify target expectation \theta=E[f(X,Y)].
- 2. Choose a conditioning variable Z=h(X) that captures variability correlated with f (low dimension preferred).
- 3. For i=1..N (outer loop): sample X_i (and associated Y_i or sample conditional structure); compute or estimate g(Z_i)=E[f(X,Y)\mid Z=Z_i].
- 4. If g(Z_i) not analytic, approximate via m inner MC draws: \hat{g}(Z_i)=\frac{1}{m}\sum_{j=1}^m f(X_{i,j},Y_{i,j}) with draws conditional on Z_i.
- 5. Form the estimator \widehat{\theta}_{CMC}=\frac{1}{N}\sum_{i=1}^N \hat{g}(Z_i).
- 6. Compute variance estimate: if exact g known, use sample variance of g(Z_i)/N; if inner simulation used, use nested-MC variance formulas accounting for inner variance.
- 7. Optionally combine with control variates, importance sampling, or antithetic sampling for further reduction.

## Numeric examples

```json
[
  {
    "setup": "Consider X~N(\\mu,\\sigma^2) and conditional on X, Y~Bernoulli(p(X)) where p(X)=\\Phi(X) (standard normal CDF). Let f(X,Y)=Y and target \\theta=E[Y]=E[p(X)]. Choose Z=X so E[f|Z]=p(Z).",
    "steps": "Analytic: g(Z)=p(Z). So estimator is \\hat{\\theta}=\\frac{1}{N}\\sum_{i=1}^N p(X_i) with X_i~N(\\mu,\\sigma^2). Compare variance to crude MC that samples Y_i and uses \\tilde{\\theta}=\\frac{1}{N}\\sum Y_i. Var reduction factor is Var(p(X))/E[p(X)(1-p(X))].\nNumeric: take \\mu=0,\\sigma=1. Then \\theta=E[\\Phi(X)] = 0.5 by symmetry. Compute Var(p(X)) numerically: Var(\\Phi(X))≈0.0477 (precomputed), E[p(1-p)]=E[\\Phi(X)(1-\\Phi(X))]≈0.25-0.0477=0.2023. Ratio Var(p)/E[p(1-p)]≈0.0477/0.2023≈0.236.\nExpected: CMC reduces variance to ~23.6% of naive MC, i.e., about 4.2x efficiency gain.",
    "expected": "Estimator \\hat{\\theta}_{CMC} unbiased with sample variance about 0.0477/N. Naive MC variance about 0.2023/N. With N=1000, CMC s.d.≈sqrt(0.0477/1000)=0.00691; naive s.d.≈sqrt(0.2023/1000)=0.01422."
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
- {"title": "10.1007/978-1-4757-4145-2", "doi": "10.1007/978-1-4757-4145-2", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Conditional Monte Carlo: Gradient Estimation and Optimization", "authors": "Glasserman, P.", "year": 1991, "doi": "10.1007/978-1-4613-8836-9_13", "url": "https://doi.org/10.1007/978-1-4613-8836-9_13", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Nested Simulation for Risk Measurement", "authors": "Glynn, P. W., Szechtman, R.", "year": 2002, "doi": "10.1287/opre.50.3.498.14485", "url": "https://doi.org/10.1287/opre.50.3.498.14485", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Monte Carlo Methods in Financial Engineering", "authors": "Glasserman, P.", "year": 2004, "doi": "10.1007/978-0-387-21617-1", "url": "https://doi.org/10.1007/978-0-387-21617-1", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n&\\theta = E[f(X,Y)] ,\\quad X\\in\\mathcal{X},\\;Y\\in\\mathcal{Y} \\\\\n&\\text{Let }Z=h(X)\\text{ be a conditioning variable. Then}\\quad \\theta = E\\big[ E[f(X,Y)\\mid Z]\\big].\n\\\\\n&\\widehat{\\theta}_{\\mathrm{CMC}} = \\frac{1}{N}\\sum_{i=1}^N \\hat{g}(Z_i),\\quad \\hat{g}(Z_i)=E[f(X,Y)\\mid Z=Z_i],\n\\\\\n&\\mathrm{Var}(\\widehat{\\theta}_{\\mathrm{CMC}})=\\frac{1}{N}\\mathrm{Var}(E[f(X,Y)\\mid Z]).\n\\end{aligned}",
    "formula_name": "Conditional Monte Carlo (CMC) for Variance Reduction"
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
      "qwen/qwen3.7-flash": "\\hat{\\theta}_{cm}=frac{1}{n}sum_{i=1}^{n}\\mathbb{e}[y_i\\midx_i]",
      "openai/gpt-5-mini": "\\begin{aligned}&\\theta=e[f(xy)]\\quadx\\in\\mathcal{x}\\y\\in\\mathcal{y}\\\\&\\text{let}z=h(x)\\text{beaconditioningvariable.then}\\quad\\theta=e\\big[e[f(xy)\\midz]\\big].\\\\&\\widehat{\\theta}_{\\mathrm{cmc}}=frac{1}{n}sum_{i=1}^n\\hat{g}(z_i)\\quad\\hat{g}(z_i)=e[f(xy)\\midz=z_i]\\\\&\\mathrm{var}(\\widehat{\\theta}_{\\mathrm{cmc}})=frac{1}{n}\\mathrm{var}(e[f(xy)\\midz]).\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\hat{\\theta}_{cm}$",
        "$n$",
        "$x_i$",
        "$y_i$"
      ],
      "openai/gpt-5-mini": [
        "\\theta",
        "f(xy)",
        "m",
        "n",
        "x",
        "y",
        "z"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4757-4145-2",
        "authors",
        "christianp.robertgeorgecasella",
        "doi",
        "https://link.springer.com/book/10.1007/978-1-4757-4145-2",
        "montecarlostatisticalmethods",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-0-387-21617-1",
        "10.1007/978-1-4613-8836-9_13",
        "10.1287/opre.50.3.498.14485"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Variance of estimator based on $f(X)$ is $\\text{Var}(f(X))$, whereas standard MC on $Y$ has variance $\\text{Var}(f(X)) + 1$. Significant reduction if signal-to-noise ratio is low.",
      "openai/gpt-5-mini": "Estimator \\hat{\\theta}_{CMC} unbiased with sample variance about 0.0477/N. Naive MC variance about 0.2023/N. With N=1000, CMC s.d.≈sqrt(0.0477/1000)=0.00691; naive s.d.≈sqrt(0.2023/1000)=0.01422."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


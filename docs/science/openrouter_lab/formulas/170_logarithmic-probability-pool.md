# 170 — Logarithmic Probability Pool (Log Pool / LogOP)

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle f_{Log}(x) = \frac{1}{Z(w)} \prod_{i=1}^N f_i(x)^{w_i}, \quad Z(w)=\int \prod_{i=1}^N f_i(x)^{w_i}\,dx, \; w_i\ge0,\;\sum_i w_i=1
$$

## Derivation

Derivation (geometric pooling and information-theoretic justification):

The Logarithmic Pool takes a weighted geometric mean of component densities and renormalizes. Write
\begin{align*}
\tilde f(x) &= \prod_{i=1}^N f_i(x)^{w_i}, \\
f_{Log}(x) &= \frac{\tilde f(x)}{Z(w)}, \quad Z(w)=\int \tilde f(x)\,dx.
\end{align*}
Taking logarithms gives \log \tilde f(x)=\sum_i w_i \log f_i(x), so the LogOP aggregates log-densities linearly. This is the unique pooling operator that is externally Bayesian and preserves conditional independence under certain conditions (Genest and Zidek 1986). It can be derived as minimizer of weighted Kullback–Leibler divergence: given component densities f_i, the pooled density p that minimizes the weighted sum of KLDs \sum_i w_i KL(p||f_i) is the normalized geometric mean. Proof sketch:

Minimize L[p]=\sum_i w_i \int p(x)\log\frac{p(x)}{f_i(x)}dx subject to \int p(x)dx=1. Use Lagrange multiplier \lambda:
\begin{align*}
\frac{\delta}{\delta p}&\left[ \sum_i w_i \int p\log p - \sum_i w_i \int p\log f_i - \lambda\left(\int p -1\right) \right]=0 \\
\Rightarrow & \log p(x) + 1 - \sum_i w_i \log f_i(x) - \lambda =0 \\
\Rightarrow & p(x) \propto \exp\{ \sum_i w_i \log f_i(x)\} = \prod_i f_i(x)^{w_i},
\end{align*}
which after normalization yields the LogOP.

Normalization constant Z(w) ensures p integrates to 1; closed form rarely available except for conjugate families.


## Variables

```json
[
  {
    "name": "f_i(x)",
    "meaning": "component PDF/PMF from forecaster i",
    "unit": "probability density (1/unit) or unitless probability (discrete)"
  },
  {
    "name": "f_{Log}(x)",
    "meaning": "aggregated PDF/PMF via logarithmic pool",
    "unit": "same as f_i"
  },
  {
    "name": "w_i",
    "meaning": "aggregation weight for forecaster i (exponent weight)",
    "unit": "unitless, often normalized to sum to 1"
  },
  {
    "name": "Z(w)",
    "meaning": "normalizing constant ensuring integration to 1",
    "unit": "same units as integrand so that f_{Log} has proper units"
  },
  {
    "name": "N, x",
    "meaning": "number of forecasters and variable value as in LPP",
    "unit": "count, variable unit respectively"
  }
]
```

## Theoretical algorithm

- 1. Obtain component densities f_i(x), ensure they are defined on a common support and strictly positive (or apply smoothing).
- 2. Choose exponent weights w_i (sum to 1), possibly via optimization: minimize averaged scoring rule equivalent to minimizing KL divergence or maximizing log score.
- 3. Compute unnormalized product \tilde f(x)=\prod_i f_i(x)^{w_i}. For continuous x this may be evaluated on a grid or via analytic expressions when available.
- 4. Compute normalization constant Z(w)=\int \tilde f(x) \,dx. Use quadrature, importance sampling, or analytic integration depending on family.
- 5. Form normalized pooled density f_{Log}(x)=\tilde f(x)/Z(w).
- 6. Use the pooled distribution for decisions or update weights in an online fashion if needed.

## Numeric examples

```json
[
  {
    "setup": "Two Gaussian components with same variance: f_1 = N(0,1), f_2 = N(2,1). Equal exponent weights w_1=w_2=0.5. Compute pooled density at x=1 and normalization is analytic because product of exponentiated Gaussians is Gaussian.",
    "steps": "1) Compute log of unnormalized \\tilde f: \\log\\tilde f(x)=0.5\\log\\phi(x;0,1)+0.5\\log\\phi(x;2,1). Using \\log\\phi(x;\\mu,1) = -0.5\\ln(2\\pi) - 0.5(x-\\mu)^2. So \\log\\tilde f(x)= -0.5\\ln(2\\pi) - 0.25[(x-0)^2+(x-2)^2]. 2) Combine quadratic: (x-0)^2+(x-2)^2 = 2x^2 -4x +4. So exponent is -0.25(2x^2-4x+4) = -0.5 x^2 + x -1. 3) Thus \\tilde f(x) \\propto \\exp(-0.5 x^2 + x -1). This is Gaussian form: exp(-0.5 (x-1)^2) times constant. So normalized pooled density is N(1,1). 4) Evaluate at x=1: f_{Log}(1)=\\phi(1;1,1)=1/\\sqrt{2\\pi}=0.39894.",
    "expected": "Log pool yields N(mean=1,var=1) with density at x=1 about 0.39894. Note: mixture LPP with equal weights gave mean 1 but variance 1.625 in previous example — LogOP is sharper here."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Aggregating Estimates from Judgments of Uncertainty", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Winkler, R. L.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/aoms/1177698918", "doi": "10.1214/aoms/1177698918", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "On the Aggregation of Probability Distributions", "doi": "", "status": "pending_verification"}
- {"title": "Clemen, R. T., & Winkler, R. L.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.ejor.2005.09.036", "doi": "10.1016/j.ejor.2005.09.036", "status": "pending_verification"}
- {"title": "Combining probability distributions: a critique and an annotated bibliography", "doi": "", "status": "pending_verification"}
- {"title": "D. J. Bartholomew (review context), plus Genest & Zidek contributions", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/ss/1177012463", "doi": "10.1214/ss/1177012463", "status": "pending_verification"}
- {"title": "The Logarithmic Opinion Pool", "doi": "", "status": "pending_verification"}
- {"title": "J. V. Zidek, G. B. Evans (chapters in pooling literature)", "doi": "", "status": "pending_verification"}
- {"title": "Optimal linear and logarithmic opinion pools", "doi": "", "status": "pending_verification"}
- {"title": "D. Genest, J. Zidek", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle f_{Log}(x) = \\frac{1}{Z(w)} \\prod_{i=1}^N f_i(x)^{w_i}, \\quad Z(w)=\\int \\prod_{i=1}^N f_i(x)^{w_i}\\,dx, \\; w_i\\ge0,\\;\\sum_i w_i=1",
    "formula_name": "Logarithmic Probability Pool (Log Pool / LogOP)"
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
      "qwen/qwen3.7-flash": "\\hat{p}_{\\text{log}}=frac{\\prod_{i=1}^{n}p_i^{w_i}}{sum_{j=1}^{k}\\prod_{i=1}^{n}p_{ij}^{w_i}}\\quad\\text{fordiscreteevents}j=1..k",
      "openai/gpt-5-mini": "\\displaystylef_{log}(x)=frac{1}{z(w)}\\prod_{i=1}^nf_i(x)^{w_i}\\quadz(w)=int\\prod_{i=1}^nf_i(x)^{w_i}\\dx\\w_i\\ge0\\sum_iw_i=1"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\hat{p}_{\\text{log}}$",
        "$k$",
        "$p_{ij}$",
        "$w_i$"
      ],
      "openai/gpt-5-mini": [
        "f_i(x)",
        "f_{log}(x)",
        "nx",
        "w_i",
        "z(w)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.ejor.2005.09.036",
        "10.1214/aoms/1177698918",
        "aggregatingestimatesfromjudgmentsofuncertainty",
        "authors",
        "clemenr.t.&winklerr.l.",
        "doi",
        "https://doi.org/10.1016/j.ejor.2005.09.036",
        "https://doi.org/10.1214/aoms/1177698918",
        "ontheaggregationofprobabilitydistributions",
        "title",
        "url",
        "winklerr.l.",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1214/ss/1177012463",
        "authors",
        "combiningprobabilitydistributions:acritiqueandanannotatedbibliography",
        "d.genestj.zidek",
        "d.j.bartholomew(reviewcontext)plusgenest&zidekcontributions",
        "doi",
        "https://doi.org/10.1214/ss/1177012463",
        "j.v.zidekg.b.evans(chaptersinpoolingliterature)",
        "optimallinearandlogarithmicopinionpools",
        "thelogarithmicopinionpool",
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
      "qwen/qwen3.7-flash": "Win: 0.710, Loss: 0.290",
      "openai/gpt-5-mini": "Log pool yields N(mean=1,var=1) with density at x=1 about 0.39894. Note: mixture LPP with equal weights gave mean 1 but variance 1.625 in previous example — LogOP is sharper here."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


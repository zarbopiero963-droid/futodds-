# 169 — Linear Probability Pool (LPP)

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle f_{LPP}(x) = \sum_{i=1}^N w_i f_i(x), \quad \sum_{i=1}^N w_i = 1, \; w_i \ge 0
$$

## Derivation

Derivation (theoretical justification as convex mixture):

Start from N probabilistic forecasts represented as probability density functions (continuous) or probability mass functions (discrete) f_i(x). We seek an aggregated distribution f(x) that is itself a valid probability distribution and is a linear (convex) combination of the inputs. The most direct construction that preserves normalization and non-negativity is the convex mixture
\begin{align*}
f(x) &= \sum_{i=1}^N w_i f_i(x), \\
\int f(x)\,dx &= \int \sum_{i=1}^N w_i f_i(x)\,dx = \sum_{i=1}^N w_i \int f_i(x)\,dx = \sum_{i=1}^N w_i = 1.
\end{align*}
Thus selecting weights w_i with w_i\ge0 and summing to 1 ensures f is a valid density. For discrete outcomes the same algebra holds with sums replacing integrals.

If inputs are cumulative distribution functions (CDFs) F_i(x) the analogous linear pool is
\begin{equation*}
F_{LPP}(x) = \sum_{i=1}^N w_i F_i(x).
\end{equation*}
This is the same convex combination applied pointwise to CDFs; the resulting F_{LPP} is non-decreasing and right-continuous if each F_i is.

Relationship to scoring rules (motivation): under strictly proper scoring rules, the LPP is not generally optimal for minimizing expected score unless weights reflect each forecaster's skill under the chosen scoring rule. Weight estimation can be obtained by maximizing expected score (or minimizing Brier/CRPS) over historical forecasts, leading to constrained optimization for w. LPP is linear in parameters so these optimizations are convex for quadratic scoring rules.

Bayesian model averaging vs. LPP: Bayesian model averaging (BMA) gives posterior predictive density p(y|D)=\sum_i p(M_i|D)p(y|M_i,D) where weights are posterior model probabilities; this has identical algebraic form to LPP but weights have probabilistic interpretation derived from a model and prior. LPP more generally allows weights chosen by cross-validation or optimization without Bayesian coherence.


## Variables

```json
[
  {
    "name": "f_i(x)",
    "meaning": "individual predictive probability density function (PDF) or probability mass function (PMF) from model/forecaster i",
    "unit": "probability density (1/unit of x) for continuous, unitless probability for discrete"
  },
  {
    "name": "f_{LPP}(x)",
    "meaning": "aggregated predictive PDF/PMF via linear pool",
    "unit": "same as f_i"
  },
  {
    "name": "F_i(x)",
    "meaning": "individual cumulative distribution function (CDF) for forecaster i",
    "unit": "unitless (probability)"
  },
  {
    "name": "w_i",
    "meaning": "aggregation weight assigned to forecaster i",
    "unit": "unitless (probability weight)"
  },
  {
    "name": "N",
    "meaning": "number of component forecasts",
    "unit": "count"
  },
  {
    "name": "x",
    "meaning": "value of the random variable being forecast",
    "unit": "same unit as the variable of interest (e.g., goals, times, etc.)"
  }
]
```

## Theoretical algorithm

- 1. Collect component predictive densities f_i(x) (or CDFs F_i(x)) for i=1..N for the event(s) of interest.
- 2. Choose a weighting scheme: fixed equal weights, performance-based weights, or Bayesian-derived weights (Dirichlet prior).
- 3. If estimating weights from data: choose scoring rule S (e.g., log score, CRPS), historical window length T, and optimization constraint w_i\ge0, \sum w_i=1.
- 4. Solve constrained optimization: minimize average score (or negative log-likelihood) plus regularization:
- \quad minimize_{w} \; \frac{1}{T}\sum_{t=1}^T S\big( f_{LPP}^{(t)} , y^{(t)}\big) + \lambda R(w),\quad s.t. w_i\ge0,\sum_i w_i=1.
- 5. Form the aggregate density f_{LPP}(x)=\sum_i w_i f_i(x) (or CDF).
- 6. Use the aggregated forecast for decision-making or scoring; optionally update weights online if live/rolling application required.

## Numeric examples

```json
[
  {
    "setup": "Two Gaussian component forecasts for a continuous scalar x: f_1 = N(\\mu_1=0,\\sigma_1=1), f_2 = N(\\mu_2=2,\\sigma_2=0.5). Use equal weights w_1=w_2=0.5.",
    "steps": "1) Compute mixture density: f(x)=0.5\\,\\phi(x;0,1)+0.5\\,\\phi(x;2,0.5), where \\phi is Gaussian PDF. 2) At x=1, compute \\phi(1;0,1)=\\frac{1}{\\sqrt{2\\pi}}e^{-1/2}=0.24197; \\phi(1;2,0.5)=\\frac{1}{0.5\\sqrt{2\\pi}}e^{-(1)^2/(2\\cdot0.5^2)}=\\frac{1}{0.5\\sqrt{2\\pi}}e^{-2}= (\\approx)0.10798. 3) f(1)=0.5\\times0.24197 + 0.5\\times0.10798 = 0.1740 (approx).",
    "expected": "Mixture density at x=1 approximately 0.1740; mixture mean = 0.5*(0)+0.5*(2)=1.0; mixture variance = 0.5*(1+0^2)+0.5*(0.25+2^2) - mean^2 = 0.5*(1)+0.5*(0.25+4)-1 = 0.5+2.125-1=1.625."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Combining Probabilistic Forecasts: A Review of Empirical Evidence", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Winkler, R. L., & Shlyakhter, A. C.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-94-015-8674-1_12", "doi": "10.1007/978-94-015-8674-1_12", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Ensemble Methods in Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "Schapire, R. E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/3-540-45015-4_1", "doi": "10.1007/3-540-45015-4_1", "status": "pending_verification"}
- {"title": "Combining probability forecasts", "doi": "", "status": "pending_verification"}
- {"title": "R. H. R. Gruppa? [Note: canonical source: R. A. Clemen]", "doi": "", "status": "pending_verification"}
- {"title": "10.1287/mnsc.35.4.452", "doi": "10.1287/mnsc.35.4.452", "status": "pending_verification"}
- {"title": "Bayesian Model Averaging: A Tutorial", "doi": "", "status": "pending_verification"}
- {"title": "Julie E. Hoeting, David Madigan, Adrian E. Raftery, Chris T. Volinsky", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/016214599000000056", "doi": "10.1198/016214599000000056", "status": "pending_verification"}
- {"title": "On the Linear Opinion Pool", "doi": "", "status": "pending_verification"}
- {"title": "D. J. Genest, J. V. Zidek", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/ss/1177012463", "doi": "10.1214/ss/1177012463", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\hat{p}_{\\text{pool}} = \\sum_{i=1}^{N} w_i p_i, \\quad \\text{s.t. } \\sum_{i=1}^{N} w_i = 1, \\; w_i \\geq 0",
    "formula_name": "Linear Probability Pool (LPP)"
  },
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle f_{LPP}(x) = \\sum_{i=1}^N w_i f_i(x), \\quad \\sum_{i=1}^N w_i = 1, \\; w_i \\ge 0",
    "formula_name": "Linear Probability Pool (LPP)"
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
      "qwen/qwen3.7-flash": "\\hat{p}_{\\text{pool}}=sum_{i=1}^{n}w_ip_i\\quad\\text{s.t.}sum_{i=1}^{n}w_i=1\\w_i\\geq0",
      "openai/gpt-5-mini": "\\displaystylef_{lpp}(x)=sum_{i=1}^nw_if_i(x)\\quadsum_{i=1}^nw_i=1\\w_i\\ge0"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\hat{p}_{\\text{pool}}$",
        "$n$",
        "$p_i$",
        "$w_i$"
      ],
      "openai/gpt-5-mini": [
        "f_i(x)",
        "f_{lpp}(x)",
        "n",
        "w_i",
        "x"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/3-540-45015-4_1",
        "10.1007/978-94-015-8674-1_12",
        "authors",
        "combiningprobabilisticforecasts:areviewofempiricalevidence",
        "doi",
        "ensemblemethodsinmachinelearning",
        "https://doi.org/10.1007/3-540-45015-4_1",
        "https://doi.org/10.1007/978-94-015-8674-1_12",
        "schapirer.e.",
        "title",
        "url",
        "winklerr.l.&shlyakhtera.c.",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1198/016214599000000056",
        "10.1214/ss/1177012463",
        "10.1287/mnsc.35.4.452",
        "authors",
        "bayesianmodelaveraging:atutorial",
        "combiningprobabilityforecasts",
        "d.j.genestj.v.zidek",
        "doi",
        "https://doi.org/10.1198/016214599000000056",
        "https://doi.org/10.1214/ss/1177012463",
        "https://doi.org/10.1287/mnsc.35.4.452",
        "juliee.hoetingdavidmadiganadriane.rafterychrist.volinsky",
        "onthelinearopinionpool",
        "r.h.r.gruppa?[note:canonicalsource:r.a.clemen]",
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
      "qwen/qwen3.7-flash": "0.66",
      "openai/gpt-5-mini": "Mixture density at x=1 approximately 0.1740; mixture mean = 0.5*(0)+0.5*(2)=1.0; mixture variance = 0.5*(1+0^2)+0.5*(0.25+2^2) - mean^2 = 0.5*(1)+0.5*(0.25+4)-1 = 0.5+2.125-1=1.625."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


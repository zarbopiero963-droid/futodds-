# 299 — Bootstrap Confidence Intervals (percentile, basic, and bias-corrected accelerated BCa)

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\hat F_n(x)=\frac{1}{n}\sum_{i=1}^{n}\mathbf{1}\{X_i\le x\},\qquad \hat\theta^{*}_{b}=t(\mathbf{X}^{*}_{b}),\quad b=1,\dots,B \\ \text{Percentile CI: }\; \big[\hat G^{*-1}(\alpha/2),\;\hat G^{*-1}(1-\alpha/2)\big] \\ \text{BCa CI: }\; \big[\hat G^{*-1}(\alpha_1),\;\hat G^{*-1}(\alpha_2)\big],\quad \alpha_{1,2}=\Phi\!\left(\hat z_0+\frac{\hat z_0+z_{\alpha/2\text{ or }1-\alpha/2}}{1-\hat a(\hat z_0+z_{\alpha/2\text{ or }1-\alpha/2})}\right)
$$

## Derivation

1. Let \mathbf{X}=(X_1,\dots,X_n) be i.i.d. from unknown F, and \theta=t(F) a statistic. 2. The bootstrap replaces F by \hat F_n and approximates the sampling law of \hat\theta-\theta by that of \hat\theta^*-\hat\theta, where \mathbf{X}^* are resamples with replacement. 3. Define the bootstrap distribution \hat G^*(x)=P^*(\hat\theta^*\le x) and estimate it by Monte Carlo over B replicates, with Monte Carlo error O(B^{-1/2}). 4. Percentile interval inverts \hat G^* at symmetric quantiles; it is exact under a transformation \phi such that \phi(\hat\theta)\sim N(\phi(\theta),\sigma^2) with constant \sigma. 5. BCa corrects for bias via \hat z_0=\Phi^{-1}(\hat G^*(\hat\theta)) and for skewness via acceleration \hat a=\frac{\sum_i (\bar\ell-\ell_i)^3}{6\,(\sum_i(\bar\ell-\ell_i)^2)^{3/2}}, where \ell_i are empirical influence (jackknife) values. 6. Substituting into the Edgeworth expansion yields second-order accuracy: coverage error O(n^{-1}) versus O(n^{-1/2}) for the percentile interval (Efron 1987).

## Variables

```json
[
  {
    "name": "X_i",
    "meaning": "i-th observation",
    "unit": "data-dependent"
  },
  {
    "name": "n",
    "meaning": "sample size",
    "unit": "count"
  },
  {
    "name": "B",
    "meaning": "number of bootstrap replicates",
    "unit": "count"
  },
  {
    "name": "t(·)",
    "meaning": "statistic of interest (e.g., mean, ROI, log-loss)",
    "unit": "statistic-specific"
  },
  {
    "name": "\\hat z_0",
    "meaning": "bias-correction constant",
    "unit": "dimensionless"
  },
  {
    "name": "\\hat a",
    "meaning": "acceleration constant",
    "unit": "dimensionless"
  },
  {
    "name": "\\alpha",
    "meaning": "nominal miscoverage (CI level = 1-\\alpha)",
    "unit": "dimensionless"
  },
  {
    "name": "\\ell_i",
    "meaning": "jackknife (empirical influence) value of observation i",
    "unit": "statistic-specific"
  }
]
```

## Theoretical algorithm

- 1. Compute point estimate \hat\theta=t(\mathbf{X}).
- 2. Draw B resamples of size n with replacement and compute \hat\theta^*_b.
- 3. Form the empirical CDF \hat G^* of {\hat\theta^*_b}.
- 4. Percentile: read quantiles α/2 and 1−α/2 from \hat G^*.
- 5. BCa: compute \hat z_0=\Phi^{-1}(\#\{\hat\theta^*_b<\hat\theta\}/B).
- 6. Compute jackknife values \ell_i by leave-one-out, then acceleration \hat a.
- 7. Adjust nominal quantile levels α_1, α_2 via the BCa formula and read them from \hat G^*.
- 8. Report the interval and B used; check stability by increasing B.

## Numeric examples

```json
[
  {
    "setup": "n=5 values, statistic = sample mean, α=0.05, percentile method, illustrative B=4 (theory demonstration only).",
    "steps": "Sample x=(2,4,6,8,10), mean=6. Suppose bootstrap means are {4.2, 5.0, 5.8, 6.4} sorted. Percentile 2.5% and 97.5% under linear interpolation give approximately 4.2 and 6.4.",
    "expected": "Interval ≈ [4.2, 6.4]; with B=10000 the endpoints converge to the true bootstrap quantiles with Monte Carlo error O(B^{-1/2})."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "An Introduction to the Bootstrap", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Bradley Efron, Robert J. Tibshirani", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/ss/1177010902", "doi": "10.1214/ss/1177010902", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/journals/statistical-science/volume-8/issue-3/An-introduction-to-the-bootstrap/10.1214/ss/1177010902.full", "doi": "10.1214/ss/1177010902.full", "status": "pending_verification"}
- {"title": "Bootstrap Methods and Their Application", "doi": "", "status": "pending_verification"}
- {"title": "A.C. Davison, D.V. Hinkley", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511802843", "doi": "10.1017/CBO9780511802843", "status": "pending_verification"}
- {"title": "Bootstrap Methods: Another Look at the Jackknife", "authors": "Efron, B.", "year": 1979, "doi": "10.1214/aos/1176344552", "url": "https://doi.org/10.1214/aos/1176344552", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Better Bootstrap Confidence Intervals", "authors": "Efron, B.", "year": 1987, "doi": "10.1080/01621459.1987.10478410", "url": "https://doi.org/10.1080/01621459.1987.10478410", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "An Introduction to the Bootstrap", "authors": "Efron, B.; Tibshirani, R.J.", "year": 1993, "doi": "10.1201/9780429246593", "url": "https://doi.org/10.1201/9780429246593", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Stationary Bootstrap", "authors": "Politis, D.N.; Romano, J.P.", "year": 1994, "doi": "10.1080/01621459.1994.10476870", "url": "https://doi.org/10.1080/01621459.1994.10476870", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\hat F_n(x)=\\frac{1}{n}\\sum_{i=1}^{n}\\mathbf{1}\\{X_i\\le x\\},\\qquad \\hat\\theta^{*}_{b}=t(\\mathbf{X}^{*}_{b}),\\quad b=1,\\dots,B \\\\ \\text{Percentile CI: }\\; \\big[\\hat G^{*-1}(\\alpha/2),\\;\\hat G^{*-1}(1-\\alpha/2)\\big] \\\\ \\text{BCa CI: }\\; \\big[\\hat G^{*-1}(\\alpha_1),\\;\\hat G^{*-1}(\\alpha_2)\\big],\\quad \\alpha_{1,2}=\\Phi\\!\\left(\\hat z_0+\\frac{\\hat z_0+z_{\\alpha/2\\text{ or }1-\\alpha/2}}{1-\\hat a(\\hat z_0+z_{\\alpha/2\\text{ or }1-\\alpha/2})}\\right)",
    "formula_name": "Bootstrap Confidence Intervals (percentile, basic, and bias-corrected accelerated BCa)"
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
      "qwen/qwen3.7-flash": "\\hat{\\theta}_{\\text{ci}}^{(\\alpha)}=[\\hat{\\theta}^{*(b_{\\alpha})}\\\\hat{\\theta}^{*(b_{1-\\alpha})}]\\quadb_{\\alpha}=\\lceilb\\cdot\\alpha\\rceil",
      "anthropic/claude-haiku-5.5": "\\hatf_n(x)=frac{1}{n}sum_{i=1}^{n}\\mathbf{1}\\{x_i\\lex\\}\\qquad\\hat\\theta^{*}_{b}=t(\\mathbf{x}^{*}_{b})\\quadb=1\\dotsb\\\\\\text{percentileci:}\\\\big[\\hatg^{*-1}(\\alpha/2)\\\\hatg^{*-1}(1-\\alpha/2)\\big]\\\\\\text{bcaci:}\\\\big[\\hatg^{*-1}(\\alpha_1)\\\\hatg^{*-1}(\\alpha_2)\\big]\\quad\\alpha_{12}=\\phi\\!(\\hatz_0+frac{\\hatz_0+z_{\\alpha/2\\text{or}1-\\alpha/2}}{1-\\hata(\\hatz_0+z_{\\alpha/2\\text{or}1-\\alpha/2})})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha",
        "\\hat{\\theta}",
        "\\theta",
        "b",
        "x^n"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\alpha",
        "\\ell_i",
        "\\hata",
        "\\hatz_0",
        "b",
        "n",
        "t(*)",
        "x_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1017/cbo9780511802843",
        "10.1214/ss/1177010902",
        "a.c.davisond.v.hinkley",
        "anintroductiontothebootstrap",
        "authors",
        "bootstrapmethodsandtheirapplication",
        "bradleyefronrobertj.tibshirani",
        "doi",
        "https://doi.org/10.1017/cbo9780511802843",
        "https://projecteuclid.org/journals/statistical-science/volume-8/issue-3/an-introduction-to-the-bootstrap/10.1214/ss/1177010902.full",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1080/01621459.1987.10478410",
        "10.1080/01621459.1994.10476870",
        "10.1201/9780429246593",
        "10.1214/aos/1176344552"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Bootstrap CI: $[6.0, 6.4]$. Note: With $B=3$ the interval is coarse; asymptotic validity requires $B \\to \\infty$.",
      "anthropic/claude-haiku-5.5": "Interval ≈ [4.2, 6.4]; with B=10000 the endpoints converge to the true bootstrap quantiles with Monte Carlo error O(B^{-1/2})."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


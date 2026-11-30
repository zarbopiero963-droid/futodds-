# I05 — Vulnerable Score

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle V = 1 - \prod_{i=1}^{n} \left(1 - w_i \cdot s_i\right),
$$

## Derivation

We define a Vulnerable Score V as the probability that at least one of n independent vulnerability components triggers a failure (or increased loss) when each component i contributes an intrinsic severity-level s_i and an exposure weight w_i. Let X_i be Bernoulli indicators representing whether component i results in a realized vulnerability event, with P(X_i=1)=p_i. If we model p_i = w_i\,s_i with 0\le w_i\le1 and 0\le s_i\le1 and assume independence across components, then
\\
P(\text{no vulnerability}) = P(\cap_{i=1}^n\{X_i=0\}) = \prod_{i=1}^n (1-p_i) = \prod_{i=1}^n (1-w_i s_i).
\\
Hence
\\
V = P(\text{at least one vulnerability}) = 1 - \prod_{i=1}^n (1 - w_i s_i).
\\
If dependencies exist, use inclusion–exclusion or copula transforms. For small p_i, a linear approximation yields V \approx \sum_{i=1}^n w_i s_i - \sum_{i<j} w_i w_j s_i s_j + \cdots. For a first-order risk score, the additive proxy S = \sum_i w_i s_i may be used and then transformed to a probability via sigmoid or calibration: V \approx 1 - e^{-\lambda S} with \lambda calibrated to observed attack frequency.


## Variables

```json
[
  {
    "name": "V",
    "meaning": "Vulnerable Score — probability that at least one vulnerability component leads to realized vulnerability",
    "unit": "unitless (probability, range [0,1])"
  },
  {
    "name": "n",
    "meaning": "number of vulnerability components or indicators",
    "unit": "count"
  },
  {
    "name": "w_i",
    "meaning": "exposure weight for component i (probability-scaling factor reflecting prevalence or exposure)",
    "unit": "unitless (range [0,1])"
  },
  {
    "name": "s_i",
    "meaning": "severity or intrinsic vulnerability score for component i (normalized impact potency)",
    "unit": "unitless (range [0,1])"
  },
  {
    "name": "X_i",
    "meaning": "Bernoulli indicator for component i triggering a realized vulnerability",
    "unit": "binary {0,1}"
  },
  {
    "name": "p_i",
    "meaning": "probability that component i triggers vulnerability; p_i = w_i s_i under base model",
    "unit": "unitless (probability)"
  },
  {
    "name": "\\lambda",
    "meaning": "calibration parameter for Poisson/exponential transform when using additive proxy",
    "unit": "unitless (inverse of S units)"
  }
]
```

## Theoretical algorithm

- 1. Define component set {1,...,n} representing actionable indicators (e.g., missing patches, open ports, weak authentication vectors).
- 2. For each i, elicit or estimate intrinsic severity s_i in [0,1] by normalizing expected conditional loss (e.g., monetary or ordinal) to unit interval.
- 3. For each i, estimate exposure weight w_i in [0,1] representing prevalence, attacker interest, or accessibility; use empirical frequency or expert elicitation with a prior.
- 4. Compute per-component trigger probability p_i = w_i s_i and check 0\le p_i \le 1 for all i.
- 5. Compute base Vulnerable Score V = 1 - \prod_{i=1}^n (1 - p_i).
- 6. If empirical data shows component dependencies, estimate pairwise joint probabilities or a copula and replace product term with P(no vulnerability) = P(\cap_{i}(X_i=0)) computed via multivariate distribution (e.g., Gaussian copula with given marginals), and recompute V.
- 7. Calibrate V to observed incident rates using a monotone mapping (e.g., isotonic regression or logistic calibration) if ground truth is available.
- 8. Report V with uncertainty intervals by propagating uncertainty in w_i and s_i (via Delta method or Monte Carlo sampling from priors).

## Numeric examples

```json
[
  {
    "setup": "Consider n=4 components with (w,s) pairs: (0.2,0.7),(0.05,0.8),(0.1,0.4),(0.01,0.9). Compute V.",
    "steps": "p_1=0.14, p_2=0.04, p_3=0.04, p_4=0.009. Product of (1-p_i) = (0.86)(0.96)(0.96)(0.991)=0.7917 (approx). Then V=1-0.7917=0.2083.",
    "expected": "V \\approx 0.208 (20.8% probability at least one component triggers). Using Poisson approximation \\mu=\\sum p_i=0.229 -> V_approx=1-e^{-0.229}=0.204, close to exact result."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: A New Measure of Shot Quality", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hannah Davis", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sportsanalyticsreview.com/2014/06/10/expected-goals-a-new-measure-of-shot-quality/", "doi": "", "status": "pending_verification"}
- {"title": "A Statistical Analysis of Goal Scoring in Football", "doi": "", "status": "pending_verification"}
- {"title": "Berg, J. et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461391.2018.1533288", "doi": "10.1080/17461391.2018.1533288", "status": "pending_verification"}
- {"title": "Probability models for structural safety and reliability analysis", "authors": "M. J. Grimmett, D. R. Stirzaker (contextual reference to basic probability product rules)", "year": 1992, "doi": "10.1017/CBO9780511623170", "url": "https://doi.org/10.1017/CBO9780511623170", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Dependence modelling with copulas", "authors": "R. B. Nelsen", "year": 2006, "doi": "10.1007/978-3-540-68380-3", "url": "https://doi.org/10.1007/978-3-540-68380-3", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "An introduction to statistical modeling of extreme values", "authors": "S. Coles", "year": 2001, "doi": "10.1007/978-1-4471-3675-0", "url": "https://doi.org/10.1007/978-1-4471-3675-0", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On the use of Poisson approximations in reliability", "authors": "H. C. Tijms", "year": 1989, "doi": "10.1016/0167-7152(89)90067-X", "url": "https://doi.org/10.1016/0167-7152(89)90067-X", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle V = 1 - \\prod_{i=1}^{n} \\left(1 - w_i \\cdot s_i\\right),",
    "formula_name": "Vulnerable Score"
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
      "qwen/qwen3.7-flash": "\\mathcal{v}=frac{1}{n}sum_{i=1}^{n}xga_i-\\alpha\\cdot\\text{goalsconceded}",
      "openai/gpt-5-mini": "\\displaystylev=1-\\prod_{i=1}^{n}(1-w_i\\cdots_i)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\alpha$",
        "$\\mathcal{v}$",
        "$g_i$",
        "$n$",
        "$xga_i$"
      ],
      "openai/gpt-5-mini": [
        "lambda",
        "n",
        "p_i",
        "s_i",
        "v",
        "w_i",
        "x_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/17461391.2018.1533288",
        "astatisticalanalysisofgoalscoringinfootball",
        "authors",
        "bergj.etal.",
        "doi",
        "expectedgoals:anewmeasureofshotquality",
        "hannahdavis",
        "https://www.sportsanalyticsreview.com/2014/06/10/expected-goals-a-new-measure-of-shot-quality/",
        "https://www.tandfonline.com/doi/full/10.1080/17461391.2018.1533288",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4471-3675-0",
        "10.1007/978-3-540-68380-3",
        "10.1016/0167-7152(89)90067-x",
        "10.1017/cbo9780511623170"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "-0.3",
      "openai/gpt-5-mini": "V \\approx 0.208 (20.8% probability at least one component triggers). Using Poisson approximation \\mu=\\sum p_i=0.229 -> V_approx=1-e^{-0.229}=0.204, close to exact result."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


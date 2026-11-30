# I65 — Prediction Stability Index (PSI)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\mathrm{PSI}_{t} = 1 - \frac{\sigma_{t}}{\bar{\mu}_{t} + \varepsilon} \quad\text{with}\quad \sigma_{t}^{2} = \frac{1}{K}\sum_{k=1}^{K}\left(\hat{p}^{(k)}_{t} - \bar{p}_{t}\right)^{2}, \quad \bar{p}_{t} = \frac{1}{K}\sum_{k=1}^{K}\hat{p}^{(k)}_{t}
$$

## Derivation

Let \{\hat{p}^{(k)}_t\}_{k=1}^{K} be K probability estimates for the same event at time t, produced by K perturbed or resampled versions of a fixed model (bootstrap, dropout ensemble, or input-noise replicas). Dispersion is measured by the sample standard deviation \sigma_t. Normalising by the mean level \bar{\mu}_t (the mean of \hat{p}^{(k)}_t, or the mean of the probability complement for symmetry) makes the quantity scale-aware: a dispersion of 0.02 is large near p=0.02 but small near p=0.5. The mapping PSI = 1 - CV yields a bounded-above index equal to 1 at perfect agreement. Because CV can exceed 1 for skewed low-mean distributions, the index can be negative; a clip to [0,1] is a documented convention, not a theorem. The coefficient of variation is the Pearson-type dispersion ratio (Pearson, 1896 origin of CV as a scale-free dispersion measure).

## Variables

```json
[
  {
    "name": "\\hat{p}^{(k)}_t",
    "meaning": "k-th model probability estimate for the target outcome at time t",
    "unit": "dimensionless probability in [0,1]"
  },
  {
    "name": "K",
    "meaning": "number of perturbed replicas or ensemble members",
    "unit": "count (integer >= 2)"
  },
  {
    "name": "\\bar{p}_t",
    "meaning": "ensemble mean probability",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "\\sigma_t",
    "meaning": "ensemble sample standard deviation of probabilities",
    "unit": "dimensionless"
  },
  {
    "name": "\\bar{\\mu}_t",
    "meaning": "normalising level (ensemble mean, or mean of p and 1-p)",
    "unit": "dimensionless"
  },
  {
    "name": "\\varepsilon",
    "meaning": "numerical guard against division by zero",
    "unit": "dimensionless, typically 1e-9"
  },
  {
    "name": "t",
    "meaning": "pre-match information timestamp",
    "unit": "time index (hours before kickoff)"
  }
]
```

## Theoretical algorithm

- 1. Fix a model f_theta and a perturbation distribution D over inputs or parameters.
- 2. At information time t, draw K independent perturbed evaluations producing p^(k)_t.
- 3. Compute the ensemble mean bar{p}_t and sample standard deviation sigma_t with the 1/K (or 1/(K-1)) convention stated explicitly.
- 4. Form the normalising level mu_t and the ratio sigma_t/(mu_t + epsilon).
- 5. Compute PSI_t = 1 - ratio and clip to [0,1] if a bounded index is required.
- 6. Track PSI_t across time to obtain a stability trajectory for the same event.

## Numeric examples

```json
[
  {
    "setup": "K=5 replicas with probabilities 0.52, 0.55, 0.49, 0.53, 0.51; epsilon=1e-9.",
    "steps": "bar p = (0.52+0.55+0.49+0.53+0.51)/5 = 0.52; deviations squared sum = 0.0000+0.0009+0.0009+0.0001+0.0001=0.0020; sigma^2 (1/K) = 0.0004, sigma = 0.02; mu = 0.52; CV = 0.02/0.52 = 0.0385; PSI = 1-0.0385 = 0.9615.",
    "expected": "PSI approximately 0.96, indicating high stability of the prediction."
  },
  {
    "setup": "Same K=5 but probabilities 0.20, 0.35, 0.10, 0.30, 0.25 (mean 0.24).",
    "steps": "sigma approx 0.0939; CV = 0.0939/0.24 = 0.391; PSI = 0.609.",
    "expected": "PSI approximately 0.61, showing materially lower stability despite similar absolute spread."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "On the Stability of Predictive Models: A Survey", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "H. Drucker", "doi": "", "status": "pending_verification"}
- {"title": "R. Freund", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10994-018-5723-1", "doi": "10.1007/s10994-018-5723-1", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Bootstrap Methods: Another Look at the Jackknife", "authors": "Efron, B.", "year": 1979, "doi": "10.1214/aos/1176344552", "url": "https://doi.org/10.1214/aos/1176344552", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Dropout as a Bayesian Approximation: Representing Model Uncertainty in Deep Learning", "authors": "Gal, Y., Ghahramani, Z.", "year": 2016, "doi": "10.48550/arXiv.1506.02142", "url": "https://arxiv.org/abs/1506.02142", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Mathematical Contributions to the Theory of Evolution. On the Law of Reproduction", "authors": "Pearson, K.", "year": 1896, "doi": "10.1098/rspl.1895.0041", "url": "https://doi.org/10.1098/rspl.1895.0041", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\mathrm{PSI}_{t} = 1 - \\frac{\\sigma_{t}}{\\bar{\\mu}_{t} + \\varepsilon} \\quad\\text{with}\\quad \\sigma_{t}^{2} = \\frac{1}{K}\\sum_{k=1}^{K}\\left(\\hat{p}^{(k)}_{t} - \\bar{p}_{t}\\right)^{2}, \\quad \\bar{p}_{t} = \\frac{1}{K}\\sum_{k=1}^{K}\\hat{p}^{(k)}_{t}",
    "formula_name": "Prediction Stability Index (PSI)"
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
      "qwen/qwen3.7-flash": "\\text{psi}=frac{sigma^2_{\\lnl}}{\\bar{\\lnl}^2+\\epsilon}",
      "anthropic/claude-haiku-5.5": "\\mathrm{psi}_{t}=1-frac{sigma_{t}}{\\bar{mu}_{t}+\\varepsilon}\\quad\\text{with}\\quadsigma_{t}^{2}=frac{1}{k}sum_{k=1}^{k}(\\hat{p}^{(k)}_{t}-\\bar{p}_{t})^{2}\\quad\\bar{p}_{t}=frac{1}{k}sum_{k=1}^{k}\\hat{p}^{(k)}_{t}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "k",
        "l_k",
        "lambda",
        "mu_lnl",
        "psi",
        "sigma2_lnl"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\bar{mu}_t",
        "\\bar{p}_t",
        "\\hat{p}^{(k)}_t",
        "\\varepsilon",
        "k",
        "sigma_t",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10994-018-5723-1",
        "authors",
        "doi",
        "h.drucker",
        "https://link.springer.com/article/10.1007/s10994-018-5723-1",
        "onthestabilityofpredictivemodels:asurvey",
        "r.freund",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1098/rspl.1895.0041",
        "10.1214/aos/1176344552",
        "10.48550/arxiv.1506.02142"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "0.944",
      "anthropic/claude-haiku-5.5": "PSI approximately 0.61, showing materially lower stability despite similar absolute spread."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


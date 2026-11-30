# I64 — Model Consensus Index (dispersion-based agreement across independent probability forecasts)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\bar{p}_k = \frac{1}{M}\sum_{m=1}^{M} p_k^{(m)}, \qquad D_{\text{JS}} = H\!\left(\bar{p}\right) - \frac{1}{M}\sum_{m=1}^{M} H\!\left(p^{(m)}\right), \qquad \text{CMI} = 1 - \frac{D_{\text{JS}}}{\log_2 K'}
$$

## Derivation

Given M forecast distributions p^{(m)} over the same outcome set of size K', the Jensen–Shannon-type divergence D_{\text{JS}} (generalised Jensen–Shannon divergence with uniform weights) equals the mutual information between a model index m\sim\text{Uniform}(1..M) and the outcome, which is nonnegative and bounded above by \log_2 M. Normalising by \log_2 M (or \log_2 K' for a bounded scale) yields an index in [0,1]. Derivation: H(\bar p)\ge \frac{1}{M}\sum_m H(p^{(m)}) by concavity of Shannon entropy H, establishing D_{\text{JS}}\ge 0; equality iff all p^{(m)} coincide.

## Variables

```json
[
  {
    "name": "p_k^{(m)}",
    "meaning": "Probability of outcome k assigned by model m",
    "unit": "dimensionless probability"
  },
  {
    "name": "M",
    "meaning": "Number of independent models in consensus",
    "unit": "count"
  },
  {
    "name": "\\bar p_k",
    "meaning": "Consensus (mixture) probability",
    "unit": "dimensionless probability"
  },
  {
    "name": "H(\\cdot)",
    "meaning": "Shannon entropy in bits",
    "unit": "bits"
  },
  {
    "name": "D_{\\text{JS}}",
    "meaning": "Generalised Jensen–Shannon divergence among forecasts",
    "unit": "bits"
  },
  {
    "name": "CMI",
    "meaning": "Model Consensus Index (1 = full agreement)",
    "unit": "dimensionless in [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Collect the M forecast vectors p^{(m)} over a common outcome set.
- 2. Form the mixture \bar p and compute H(\bar p).
- 3. Compute the mean member entropy and D_{\text{JS}}.
- 4. Normalise D_{\text{JS}} by \log_2 M (or \log_2 K') to obtain CMI.
- 5. Report CMI together with the per-model divergence contributions to flag outliers.

## Numeric examples

```json
[
  {
    "setup": "Two models on {home, draw, away}: p^{(1)}=(0.5,0.3,0.2), p^{(2)}=(0.4,0.3,0.3); uniform weights.",
    "steps": "\\bar p=(0.45,0.3,0.25); H(\\bar p)≈1.5407 bits; H(p^{(1)})≈1.4855, H(p^{(2)})≈1.5710; mean≈1.5282; D_{\\text{JS}}≈0.0125; normalise by \\log_2 2=1 → CMI≈1-0.0125≈0.9875.",
    "expected": "CMI≈0.99, indicating very high consensus between the two forecasts."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Divergence measures based on the Shannon entropy", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Lin, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/18.61115", "doi": "10.1109/18.61115", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Combining probability forecasts", "doi": "", "status": "pending_verification"}
- {"title": "Clemen, R. T.; Winkler, R. L.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9892.00146", "doi": "10.1111/1467-9892.00146", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\bar{p}_k = \\frac{1}{M}\\sum_{m=1}^{M} p_k^{(m)}, \\qquad D_{\\text{JS}} = H\\!\\left(\\bar{p}\\right) - \\frac{1}{M}\\sum_{m=1}^{M} H\\!\\left(p^{(m)}\\right), \\qquad \\text{CMI} = 1 - \\frac{D_{\\text{JS}}}{\\log_2 K'}",
    "formula_name": "Model Consensus Index (dispersion-based agreement across independent probability forecasts)"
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
      "qwen/qwen3.7-flash": "k=1-frac{frac{1}{m}sum_{m=1}^{m}(\\hat{y}_m-\\bar{y})^2}{sigma^2_{\\text{prior}}}",
      "anthropic/claude-haiku-5.5": "\\bar{p}_k=frac{1}{m}sum_{m=1}^{m}p_k^{(m)}\\qquadd_{\\text{js}}=h\\!(\\bar{p})-frac{1}{m}sum_{m=1}^{m}h\\!(p^{(m)})\\qquad\\text{cmi}=1-frac{d_{\\text{js}}}{\\log_2k'}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "k",
        "m",
        "sigma2_prior",
        "ŷ_m"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\barp_k",
        "cmi",
        "d_{\\text{js}}",
        "h(\\cdot)",
        "m",
        "p_k^{(m)}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "anthropic/claude-haiku-5.5": [
        "10.1109/18.61115",
        "10.1111/1467-9892.00146",
        "authors",
        "clemenr.t.winklerr.l.",
        "combiningprobabilityforecasts",
        "divergencemeasuresbasedontheshannonentropy",
        "doi",
        "https://doi.org/10.1109/18.61115",
        "https://doi.org/10.1111/1467-9892.00146",
        "linj.",
        "title",
        "url",
        "year"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


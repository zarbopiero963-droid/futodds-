# I57 — Performance Sustainability Indicator (PSI) — Pre-match variant

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{PSI}_{t,T} \;=\; \dfrac{\displaystyle \sum_{i=1}^{N} w_i \cdot S_i(t,T)}{\displaystyle \sum_{i=1}^{N} w_i},\\
\text{where } S_i(t,T) \;=\; \dfrac{\mu_{i,t:T} - \mu^\text{bench}_{i}}{\sigma_{i,t:T} + \sigma^\text{bench}_{i} + \epsilon} \cdot \exp\Big(-\lambda \cdot \dfrac{\mathrm{Var}_{i,t:T}}{\sigma_{i,t:T}^2 + \eta}\Big).
$$

## Derivation

Goal: construct a single scalar in [-\infty,+\infty] summarizing how persistently above-benchmark (or below) a set of performance components are, while discounting volatility and short-run spikes.

1) Begin with normalized performance excess for component i over a pre-specified benchmarking period:
\\
\mu_{i,t:T} = \dfrac{1}{T-t+1} \sum_{\tau=t}^{T} x_{i,\tau}, \quad \mu^{\text{bench}}_{i} = \dfrac{1}{T_0} \sum_{\tau=1}^{T_0} x_{i,\tau}^{\text{bench}}.
\\
Excess mean is \mu_{i,t:T} - \mu^{\text{bench}}_{i}.

2) Scale by realized variability to obtain a unitless signal robust to units and scale:
\\
z_{i} = \dfrac{\mu_{i,t:T} - \mu^{\text{bench}}_{i}}{\sigma_{i,t:T} + \sigma^{\text{bench}}_{i} + \epsilon}.
\\
The denominator adds the benchmark volatility and small constant \epsilon>0 to avoid division by zero.

3) Introduce a sustainability penalization factor that down-weights signals with elevated intra-window variance relative to their standard deviation (i.e. evidence of transient spikes). Define
\\
\mathrm{Var}_{i,t:T} = \dfrac{1}{T-t+1} \sum_{\tau=t}^{T} (x_{i,\tau} - \mu_{i,t:T})^2.
\\
Then the penalty is exponential: \exp\Big(-\lambda \cdot \dfrac{\mathrm{Var}_{i,t:T}}{\sigma_{i,t:T}^2 + \eta}\Big). The ratio is near 1 for well-behaved Gaussian-like series; becomes large when outlier-driven variance dominates.

4) Combine to form per-component sustainability score S_i(t,T) = z_i * penalty.

5) Aggregate components with weights w_i (can represent importance, reliability, or inverse noise) to the portfolio-level PSI_{t,T}.

This form yields a continuous interpretable indicator: positive values indicate sustained above-benchmark performance; negative values sustained underperformance. The exponential penalty ensures multiplicative discounting for non-sustainable patterns.

## Variables

```json
[
  {
    "name": "PSI_{t,T}",
    "meaning": "Performance Sustainability Indicator evaluated over window t..T",
    "unit": "unitless (dimensionless)"
  },
  {
    "name": "x_{i,\\tau}",
    "meaning": "Observed value of performance component i at time \\tau (pre-match metric)",
    "unit": "component-dependent (e.g., goals per match, expected goals, skill score)"
  },
  {
    "name": "\\mu_{i,t:T}",
    "meaning": "Sample mean of x_{i,\\tau} over \\tau=t..T",
    "unit": "same as x_{i,\\tau}"
  },
  {
    "name": "\\mu^{\\text{bench}}_{i}",
    "meaning": "Benchmark mean for component i (pre-match historical baseline)",
    "unit": "same as x_{i,\\tau}"
  },
  {
    "name": "\\sigma_{i,t:T}",
    "meaning": "Sample standard deviation of x_{i,\\tau} over \\tau=t..T",
    "unit": "same as x_{i,\\tau}"
  },
  {
    "name": "\\sigma^{\\text{bench}}_{i}",
    "meaning": "Benchmark standard deviation for component i",
    "unit": "same as x_{i,\\tau}"
  },
  {
    "name": "\\epsilon",
    "meaning": "Small positive regularizer to avoid division by zero",
    "unit": "same as x_{i,\\tau}"
  },
  {
    "name": "\\mathrm{Var}_{i,t:T}",
    "meaning": "Sample variance of x_{i,\\tau} over \\tau=t..T",
    "unit": "(unit of x)^{2}"
  },
  {
    "name": "\\lambda",
    "meaning": "Sustainability penalization hyperparameter (strength of variance penalty)",
    "unit": "dimensionless"
  },
  {
    "name": "\\eta",
    "meaning": "Small positive stabilizer in penalty denominator to avoid division by zero",
    "unit": "same as (unit of x)^2"
  },
  {
    "name": "w_i",
    "meaning": "Aggregation weight for component i (importance or information weight)",
    "unit": "dimensionless, non-negative"
  },
  {
    "name": "N",
    "meaning": "Number of components aggregated",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Choose components i=1..N to reflect aspects of performance (e.g., goals, xG, pass success).
- 2. Select pre-match evaluation window length T and benchmark length T_0; collect x_{i,\tau} for \tau=1..T and benchmark data.
- 3. Compute per-component sample mean \mu_{i,t:T} and sample standard deviation \sigma_{i,t:T} over window t..T.
- 4. Compute benchmark mean \mu^{\text{bench}}_{i} and benchmark sd \sigma^{\text{bench}}_{i} from historical baseline.
- 5. Compute excess normalized z_i = (\mu_{i,t:T} - \mu^{\text{bench}}_{i})/(\sigma_{i,t:T} + \sigma^{\text{bench}}_{i} + \epsilon).
- 6. Compute intra-window variance Var_{i,t:T} and penalty factor P_i = exp(-\lambda * Var_{i,t:T}/(\sigma_{i,t:T}^2 + \eta)).
- 7. Form per-component sustainability score S_i = z_i * P_i.
- 8. Choose aggregation weights w_i (normalized).
- 9. Compute PSI_{t,T} = sum_i w_i S_i / sum_i w_i.
- 10. Interpret magnitude and sign; optionally calibrate thresholds for decision rules using historical outcomes (e.g., ROC analysis).

## Numeric examples

```json
[
  {
    "setup": "N=2 components: x_{1,\\tau}=team xG per match; x_{2,\\tau}=shots on target rate. Window t..T = last 10 matches. Bench length T_0=100 past matches. Choose w_1=0.6, w_2=0.4. Set \\lambda=1.0, \\epsilon=1e-4, \\eta=1e-6.",
    "steps": "Compute means and sds from synthetic numbers: For component 1: \\mu_{1,t:T}=1.8, \\sigma_{1,t:T}=0.4; \\mu^{bench}_1=1.4, \\sigma^{bench}_1=0.5; Var_{1,t:T}=0.16. For component 2: \\mu_{2,t:T}=0.32, \\sigma_{2,t:T}=0.05; \\mu^{bench}_2=0.28, \\sigma^{bench}_2=0.08; Var_{2,t:T}=0.0025.\n\nCompute z_1=(1.8-1.4)/(0.4+0.5+1e-4)=0.4/0.9001=0.4444. P_1=exp(-1.0 * 0.16/(0.4^2+1e-6)) = exp(-0.16/0.16000099999999998) \\approx exp(-0.999994) \\approx 0.36788. So S_1=0.4444*0.36788=0.1635.\n\nCompute z_2=(0.32-0.28)/(0.05+0.08+1e-4)=0.04/0.1301=0.3075. P_2=exp(-1.0 * 0.0025/(0.05^2+1e-6))=exp(-0.0025/0.0025009999999999997)\\approx exp(-0.999600)\\approx 0.36803. So S_2=0.3075*0.36803=0.1132.\n\nAggregate: PSI = (0.6*0.1635 + 0.4*0.1132)/(0.6+0.4)= (0.09810+0.04528)/1 = 0.14338.",
    "expected": "PSI_{t,T} \\approx 0.143 (positive small) indicating modest, but possibly transient, above-benchmark performance; penalty reduced raw z-scores due to intra-window variance."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Methods for Sports Prediction", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-71721-0", "doi": "10.1007/978-0-387-71721-0", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Risk and Performance Measurement: Econometric Foundations", "authors": "Campbell R. Harvey, 1991", "year": 1991, "doi": "10.1016/B978-0-444-88646-8.50007-3", "url": "https://doi.org/10.1016/B978-0-444-88646-8.50007-3", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Robust Statistics: The Approach Based on Influence Functions", "authors": "Frank R. Hampel, E. Ronchetti, P.J. Rousseeuw, W.A. Stahel", "year": 1986, "doi": "10.1002/9780470316785", "url": "https://doi.org/10.1002/9780470316785", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Tutorial on Principal Components and Factor Analysis", "authors": "I.T. Jolliffe", "year": 2002, "doi": "10.1007/978-1-349-12615-9_209", "url": "https://doi.org/10.1007/978-1-349-12615-9_209", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modeling Volatility with GARCH", "authors": "T. Bollerslev", "year": 1986, "doi": "10.2307/2234853", "url": "https://doi.org/10.2307/2234853", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{PSI}_{t,T} \\;=\\; \\dfrac{\\displaystyle \\sum_{i=1}^{N} w_i \\cdot S_i(t,T)}{\\displaystyle \\sum_{i=1}^{N} w_i},\\\\\n\\text{where } S_i(t,T) \\;=\\; \\dfrac{\\mu_{i,t:T} - \\mu^\\text{bench}_{i}}{\\sigma_{i,t:T} + \\sigma^\\text{bench}_{i} + \\epsilon} \\cdot \\exp\\Big(-\\lambda \\cdot \\dfrac{\\mathrm{Var}_{i,t:T}}{\\sigma_{i,t:T}^2 + \\eta}\\Big).",
    "formula_name": "Performance Sustainability Indicator (PSI) — Pre-match variant"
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
      "qwen/qwen3.7-flash": "\\text{psi}_i=frac{sigma_{\\text{baseline}}}{sigma_{\\text{recent}}}\\cdot\\exp(-lambda\\cdot|mu_{\\text{recent}}-mu_{\\text{baseline}}|)",
      "openai/gpt-5-mini": "\\text{psi}_{tt}\\=\\\\dfrac{\\displaystylesum_{i=1}^{n}w_i\\cdots_i(tt)}{\\displaystylesum_{i=1}^{n}w_i}\\\\\\text{where}s_i(tt)\\=\\\\dfrac{mu_{it:t}-mu^\\text{bench}_{i}}{sigma_{it:t}+sigma^\\text{bench}_{i}+\\epsilon}\\cdot\\exp\\big(-lambda\\cdot\\dfrac{\\mathrm{var}_{it:t}}{sigma_{it:t}^2+\\eta}\\big)."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$lambda$",
        "$mu_{\\text{baseline}}$",
        "$mu_{\\text{recent}}$",
        "$sigma_{\\text{baseline}}$",
        "$sigma_{\\text{recent}}$"
      ],
      "openai/gpt-5-mini": [
        "\\epsilon",
        "\\eta",
        "\\mathrm{var}_{it:t}",
        "lambda",
        "mu^{\\text{bench}}_{i}",
        "mu_{it:t}",
        "n",
        "psi_{tt}",
        "sigma^{\\text{bench}}_{i}",
        "sigma_{it:t}",
        "w_i",
        "x_{i\\tau}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-71721-0",
        "authors",
        "doi",
        "https://link.springer.com/book/10.1007/978-0-387-71721-0",
        "pollardr.",
        "statisticalmethodsforsportsprediction",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/9780470316785",
        "10.1007/978-1-349-12615-9_209",
        "10.1016/b978-0-444-88646-8.50007-3",
        "10.2307/2234853"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "0.915",
      "openai/gpt-5-mini": "PSI_{t,T} \\approx 0.143 (positive small) indicating modest, but possibly transient, above-benchmark performance; penalty reduced raw z-scores due to intra-window variance."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


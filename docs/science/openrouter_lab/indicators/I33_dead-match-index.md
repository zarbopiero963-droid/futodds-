# I33 — Dead Match Index

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\mathrm{DMI}(t;\,T_w,\beta,\kappa)=1-\frac{1}{T_w}\int_{t-T_w}^{t}\;S(\mathbf{e}(s);\beta,\kappa)\;\mathrm{d}s,\\[6pt]
\text{where }S(\mathbf{e};\beta,\kappa)=\exp\Big(-\beta\,\mathrm{Activity}(\mathbf{e})\Big)\cdot\frac{1}{1+\kappa\,\mathrm{Dispersion}(\mathbf{e})},
$$

## Derivation

1. Define a match as 'dead' when activity (events, changes in state) and dispersion (spread across metrics) are low. We need an index bounded in [0,1] mapping low activity to near 1.\\
2. Let \mathbf{e}(s) denote the vector of instantaneous event features at time s (counts, meaningful changes). Construct scalar summaries: Activity(\mathbf{e})\ge0 (higher for more events) and Dispersion(\mathbf{e})\ge0 (e.g., variance across components or entropy).\\
3. Map Activity to a decay function exp(-\beta Activity) so high activity gives small S. Map Dispersion to a rational damping 1/(1+\kappa Dispersion) to ensure monotonic decrease and boundedness. Combine multiplicatively so both low activity and low dispersion yield S near 1.\\
4. Time-average S over a sliding window of length T_w and invert (1-mean S) so DMI near 1 indicates a dead match (low activity/dispersion), DMI near 0 indicates lively match.\\
5. Normalize by T_w to ensure time-scale invariance. The full expression above follows directly.

## Variables

```json
[
  {
    "name": "DMI(t;T_w,\\beta,\\kappa)",
    "meaning": "Dead Match Index at time t",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "\\mathbf{e}(s)",
    "meaning": "vector of instantaneous event features at time s (e.g., event counts, shot probability changes)",
    "unit": "component-specific"
  },
  {
    "name": "T_w",
    "meaning": "time window for averaging (backwards-looking)",
    "unit": "seconds or match time units"
  },
  {
    "name": "Activity(\\mathbf{e})",
    "meaning": "scalar activity score computed from events (higher is more active)",
    "unit": "events per unit time or normalized score"
  },
  {
    "name": "Dispersion(\\mathbf{e})",
    "meaning": "spread of activity across channels (e.g., variance, entropy)",
    "unit": "dimensionless or same units as Activity if variance)"
  },
  {
    "name": "\\beta",
    "meaning": "sensitivity parameter scaling activity impact",
    "unit": "(Activity)^{-1}"
  },
  {
    "name": "\\kappa",
    "meaning": "sensitivity parameter scaling dispersion impact",
    "unit": "(Dispersion)^{-1}"
  },
  {
    "name": "S(\\mathbf{e};\\beta,\\kappa)",
    "meaning": "instantaneous 'stillness' score in [0,1] before time averaging",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Choose window length T_w and define the stream of event feature vectors \mathbf{e}(s) over s \in [t-T_w,t].
- 2. Define Activity(\mathbf{e})—for instance the instantaneous event rate r(s) (events per second) or the absolute increment of a control variable aggregated across channels.
- 3. Define Dispersion(\mathbf{e}) — e.g., sample variance across the vector components at time s, or Shannon entropy of discretized event types.
- 4. Choose sensitivity parameters \beta and \kappa. Normalize Activity and Dispersion to comparable scales if necessary.
- 5. For each s compute S(\mathbf{e}(s);\beta,\kappa)=exp(-\beta Activity(\mathbf{e}(s)))/(1+\kappa Dispersion(\mathbf{e}(s))).
- 6. Time-average S over the window: \bar{S}(t)=(1/T_w)\int_{t-T_w}^{t} S(\mathbf{e}(s)) ds. For discrete data use sample mean across observations in the window.
- 7. Compute DMI(t)=1-\bar{S}(t). Optionally threshold DMI>\theta to flag 'dead' phases (choose \theta via validation).
- 8. Report raw DMI and optionally sequence of S(s) for interpretability.

## Numeric examples

```json
[
  {
    "setup": "Soccer live: compute DMI over T_w=300s. At current 5min window we observed event rates sampled per second (discretized): average Activity = 0.02 events/s (i.e., 12 events in 300s). Dispersion measured as normalized variance across 4 channels = 0.05. Choose \\beta=50, \\kappa=5.",
    "steps": "Compute instantaneous representative S (using averages for demonstration): S=exp(-\\beta Activity)/(1+\\kappa Dispersion)=exp(-50*0.02)/(1+5*0.05)=exp(-1)/(1+0.25)=0.3678794/1.25=0.2943035. Time-average assumed equal to this representative value so \\bar{S}=0.2943. DMI=1-0.2943=0.7057.",
    "expected": "DMI\\approx0.706, indicating a moderately dead match region (over 0.7 often considered 'dead' depending on threshold)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Soccer Matches as Competing Risks Processes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karol, K., & Porzycki, P.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10988-017-9220-5", "doi": "10.1007/s10988-017-9220-5", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Point Processes and Applications to Events in Sports", "authors": "E. Jensen and R. Ramsay (chapter)", "year": 2015, "doi": "10.1007/978-3-319-18026-3_7", "url": "https://doi.org/10.1007/978-3-319-18026-3_7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Measuring match intensity in soccer using spatio-temporal event data", "authors": "L. Fernandez, S. Bransen, P. Bornn", "year": 2019, "doi": "10.1016/j.jss.2019.02.011", "url": "https://doi.org/10.1016/j.jss.2019.02.011", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Entropy-based measures for temporal event streams", "authors": "P. Holme and J. Saramäki", "year": 2012, "doi": "10.1016/j.physa.2011.10.033", "url": "https://doi.org/10.1016/j.physa.2011.10.033", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\mathrm{DMI}(t;\\,T_w,\\beta,\\kappa)=1-\\frac{1}{T_w}\\int_{t-T_w}^{t}\\;S(\\mathbf{e}(s);\\beta,\\kappa)\\;\\mathrm{d}s,\\\\[6pt]\n\\text{where }S(\\mathbf{e};\\beta,\\kappa)=\\exp\\Big(-\\beta\\,\\mathrm{Activity}(\\mathbf{e})\\Big)\\cdot\\frac{1}{1+\\kappa\\,\\mathrm{Dispersion}(\\mathbf{e})},",
    "formula_name": "Dead Match Index"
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
      "qwen/qwen3.7-flash": "\\text{dmi}=frac{sum_{t=1}^{t}|r_t-\\mathbb{e}[r_t|\\mathcal{h}_{t-1}]|}{t\\cdotsigma_r}",
      "openai/gpt-5-mini": "\\mathrm{dmi}(t\\t_w\\beta\\kappa)=1-frac{1}{t_w}int_{t-t_w}^{t}\\s(\\mathbf{e}(s)\\beta\\kappa)\\\\mathrm{d}s\\\\[6pt]\\text{where}s(\\mathbf{e}\\beta\\kappa)=\\exp\\big(-\\beta\\\\mathrm{activity}(\\mathbf{e})\\big)\\cdotfrac{1}{1+\\kappa\\\\mathrm{dispersion}(\\mathbf{e})}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "h_{t-1}",
        "r_t",
        "sigma_r",
        "t"
      ],
      "openai/gpt-5-mini": [
        "\\beta",
        "\\kappa",
        "\\mathbf{e}(s)",
        "activity(\\mathbf{e})",
        "dispersion(\\mathbf{e})",
        "dmi(tt_w\\beta\\kappa)",
        "s(\\mathbf{e}\\beta\\kappa)",
        "t_w"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10988-017-9220-5",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/s10988-017-9220-5",
        "karolk.&porzyckip.",
        "modelingsoccermatchesascompetingrisksprocesses",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-319-18026-3_7",
        "10.1016/j.jss.2019.02.011",
        "10.1016/j.physa.2011.10.033"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "DMI = 1.0",
      "openai/gpt-5-mini": "DMI\\approx0.706, indicating a moderately dead match region (over 0.7 often considered 'dead' depending on threshold)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


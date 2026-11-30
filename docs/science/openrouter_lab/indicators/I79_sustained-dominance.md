# I79 — Sustained Dominance (theoretical formalisation of a persistent-control live indicator)

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `INTERPRETATION_ONLY`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
D(t) = \frac{1}{W}\int_{t-W}^{t} \left[\pi_A(s)-\pi_B(s)\right]\,ds \;-\; \kappa\,\sigma_{\pi}(t),\qquad \sigma_{\pi}(t)^2=\frac{1}{W}\int_{t-W}^{t}\left(\pi_A(s)-\pi_B(s)-\bar{\delta}\right)^2 ds
$$

## Derivation

Let \pi_X(s) \in [0,1] be the instantaneous possession share of team X. The window-averaged differential \bar\delta = (1/W)\int \delta(s)\,ds measures mean control over a trailing window W. Subtracting \kappa times the standard deviation \sigma_\pi penalises volatile control, so that persistent dominance is distinguished from transient spells. For \kappa=0 this reduces to a moving-average possession differential; for large \kappa it approaches a mean-minus-risk criterion analogous to a Sharpe-type ratio. The continuous integral is the limit of a discrete mean over sampled timestamps.

## Variables

```json
[
  {
    "name": "D(t)",
    "meaning": "Sustained dominance score",
    "unit": "dimensionless"
  },
  {
    "name": "pi_A, pi_B",
    "meaning": "Instantaneous possession shares",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "W",
    "meaning": "Trailing window length",
    "unit": "minutes"
  },
  {
    "name": "kappa",
    "meaning": "Volatility penalty weight",
    "unit": "dimensionless"
  },
  {
    "name": "sigma_pi",
    "meaning": "Within-window standard deviation of possession differential",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Obtain possession shares pi_A(s), pi_B(s) on a regular time grid.
- 2. Form the differential delta(s) = pi_A(s) - pi_B(s).
- 3. Compute the trailing mean and standard deviation over [t-W, t].
- 4. Evaluate D(t) = mean - kappa * sd.
- 5. Classify sustained dominance when D(t) exceeds a pre-specified threshold.

## Numeric examples

```json
[
  {
    "setup": "Over a 10-min window mean differential = 0.20, sd = 0.08, kappa = 0.5",
    "steps": "D = 0.20 - 0.5(0.08) = 0.16",
    "expected": "D = 0.16, indicating moderate sustained control after volatility adjustment"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Continuous-Time Models of Team Performance Dynamics", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Carroll, J., & Raithel, S.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1287/mksc.2018.1134", "doi": "10.1287/mksc.2018.1134", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Field Tilt and Territorial Control: A Longitudinal Analysis", "doi": "", "status": "pending_verification"}
- {"title": "Haug, E., & Fortuna, B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/24704067.2022.2038451", "doi": "10.1080/24704067.2022.2038451", "status": "pending_verification"}
- {"title": "Possession and team performance in football: an analysis of the relationship", "doi": "", "status": "pending_verification"}
- {"title": "Lago C.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02640410802512304", "doi": "10.1080/02640410802512304", "status": "pending_verification"}
- {"title": "Sharpe ratio: measuring return per unit of risk (mean-minus-volatility criterion)", "doi": "", "status": "pending_verification"}
- {"title": "Sharpe W.F.", "doi": "", "status": "pending_verification"}
- {"title": "10.3905/jpm.1994.409501", "doi": "10.3905/jpm.1994.409501", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "D(t) = \\frac{1}{W}\\int_{t-W}^{t} \\left[\\pi_A(s)-\\pi_B(s)\\right]\\,ds \\;-\\; \\kappa\\,\\sigma_{\\pi}(t),\\qquad \\sigma_{\\pi}(t)^2=\\frac{1}{W}\\int_{t-W}^{t}\\left(\\pi_A(s)-\\pi_B(s)-\\bar{\\delta}\\right)^2 ds",
    "formula_name": "Sustained Dominance (theoretical formalisation of a persistent-control live indicator)"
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
      "qwen/qwen3.7-flash": "$$d_s(t)=e^{-mut}int_{0}^{t}\\nu(\\tau)e^{mu\\tau}\\d\\tau$$",
      "anthropic/claude-haiku-5.5": "d(t)=frac{1}{w}int_{t-w}^{t}[\\pi_a(s)-\\pi_b(s)]\\ds\\-\\\\kappa\\sigma_{\\pi}(t)\\qquadsigma_{\\pi}(t)^2=frac{1}{w}int_{t-w}^{t}(\\pi_a(s)-\\pi_b(s)-\\bar{\\delta})^2ds"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\nu(t)",
        "d_s",
        "mu",
        "t"
      ],
      "anthropic/claude-haiku-5.5": [
        "d(t)",
        "kappa",
        "pi_api_b",
        "sigma_pi",
        "w"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/24704067.2022.2038451",
        "10.1287/mksc.2018.1134",
        "authors",
        "carrollj.&raithels.",
        "continuous-timemodelsofteamperformancedynamics",
        "doi",
        "fieldtiltandterritorialcontrol:alongitudinalanalysis",
        "hauge.&fortunab.",
        "https://doi.org/10.1080/24704067.2022.2038451",
        "https://doi.org/10.1287/mksc.2018.1134",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1080/02640410802512304",
        "10.3905/jpm.1994.409501",
        "authors",
        "doi",
        "https://doi.org/10.1080/02640410802512304",
        "https://doi.org/10.3905/jpm.1994.409501",
        "lagoc.",
        "possessionandteamperformanceinfootball:ananalysisoftherelationship",
        "sharperatio:measuringreturnperunitofrisk(mean-minus-volatilitycriterion)",
        "sharpew.f.",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "STANDARD_SCIENTIFIC",
      "anthropic/claude-haiku-5.5": "INTERPRETATION_ONLY"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "D_S(4) ≈ 0.669 (normalized scale dependent)",
      "anthropic/claude-haiku-5.5": "D = 0.16, indicating moderate sustained control after volatility adjustment"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


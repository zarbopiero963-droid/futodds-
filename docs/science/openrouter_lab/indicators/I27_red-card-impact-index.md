# I27 — Red Card Impact Index

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `INTERPRETATION_ONLY`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\mathrm{RCII} = \frac{\Lambda^{\text{post}}_{\text{team}} - \Lambda^{\text{pre}}_{\text{team}}}{\Lambda^{\text{pre}}_{\text{team}}} \quad\text{or, on a log scale,}\quad \mathrm{RCII}_{\log} = \log\frac{\lambda^{\text{post}}}{\lambda^{\text{pre}}}
$$

## Derivation

Let lambda^pre and lambda^post be the goal intensities of the affected team before and after a red card event at time tau. A log-linear intensity model log lambda(t) = alpha + gamma_R * R(t) + ... with indicator R(t) in {0,1} gives lambda^post/lambda^pre = exp(gamma_R). Thus RCII_log = gamma_R, the red-card coefficient, and RCII = exp(gamma_R) - 1 is the relative multiplicative change. Step 1: estimate gamma_R by Poisson regression on event data. Step 2: transform to a relative change. Step 3: propagate standard errors via the delta method.

## Variables

```json
[
  {
    "name": "tau",
    "meaning": "time of red card event",
    "unit": "minutes"
  },
  {
    "name": "lambda^pre, lambda^post",
    "meaning": "goal intensity before and after red card for the affected team",
    "unit": "goals per minute"
  },
  {
    "name": "R(t)",
    "meaning": "indicator that a red card has been issued to the team",
    "unit": "dimensionless (0 or 1)"
  },
  {
    "name": "gamma_R",
    "meaning": "log-intensity coefficient for red card",
    "unit": "dimensionless (log scale)"
  },
  {
    "name": "RCII",
    "meaning": "relative change in goal intensity",
    "unit": "dimensionless ratio"
  }
]
```

## Theoretical algorithm

- 1. Define pre-event and post-event windows around tau.
- 2. Compute the goal rate in each window as counts divided by window length.
- 3. Fit or compute the log-rate ratio gamma_R = log(lambda^post / lambda^pre).
- 4. Compute RCII = exp(gamma_R) - 1.
- 5. Propagate uncertainty with the delta method: Var(RCII) approx (exp(gamma_R))^2 Var(gamma_R).

## Numeric examples

```json
[
  {
    "setup": "Pre-window: 2 goals in 20 min (lambda^pre = 0.10/min); post-window: 3 goals in 20 min (lambda^post = 0.15/min)",
    "steps": "log ratio = log(0.15/0.10) = log(1.5) = 0.405; RCII = exp(0.405) - 1 = 0.5",
    "expected": "A 50 percent relative increase in the affected team's goal intensity in this illustrative case (small-sample caveat applies)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The impact of red cards on the outcome of football matches", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "McTeer, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461391.2019.1632856", "doi": "10.1080/17461391.2019.1632856", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical analysis of the effect of red cards on football match results", "doi": "", "status": "pending_verification"}
- {"title": "Dimitropoulos, K., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s40747-021-00345-8", "doi": "10.1007/s40747-021-00345-8", "status": "pending_verification"}
- {"title": "Modelling Football (Soccer) Data", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Generalized Linear Models", "doi": "", "status": "pending_verification"}
- {"title": "McCullagh, P.; Nelder, J.A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4899-3242-6", "doi": "10.1007/978-1-4899-3242-6", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\mathrm{RCII} = \\frac{\\Lambda^{\\text{post}}_{\\text{team}} - \\Lambda^{\\text{pre}}_{\\text{team}}}{\\Lambda^{\\text{pre}}_{\\text{team}}} \\quad\\text{or, on a log scale,}\\quad \\mathrm{RCII}_{\\log} = \\log\\frac{\\lambda^{\\text{post}}}{\\lambda^{\\text{pre}}}",
    "formula_name": "Red Card Impact Index"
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
      "qwen/qwen3.7-flash": "\\text{rcii}_{team}=\\deltamu_{win}+lambda_{time}\\cdotfrac{\\partialp(win)}{\\partialt}",
      "anthropic/claude-haiku-5.5": "\\mathrm{rcii}=frac{lambda^{\\text{post}}_{\\text{team}}-lambda^{\\text{pre}}_{\\text{team}}}{lambda^{\\text{pre}}_{\\text{team}}}\\quad\\text{oronalogscale}\\quad\\mathrm{rcii}_{\\log}=\\logfrac{lambda^{\\text{post}}}{lambda^{\\text{pre}}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "deltamu_win",
        "lambda_time",
        "n",
        "p(win)",
        "t"
      ],
      "anthropic/claude-haiku-5.5": [
        "gamma_r",
        "lambda^prelambda^post",
        "r(t)",
        "rcii",
        "tau"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s40747-021-00345-8",
        "10.1080/17461391.2019.1632856",
        "authors",
        "dimitropoulosk.etal.",
        "doi",
        "https://doi.org/10.1007/s40747-021-00345-8",
        "https://doi.org/10.1080/17461391.2019.1632856",
        "mcteerj.",
        "statisticalanalysisoftheeffectofredcardsonfootballmatchresults",
        "theimpactofredcardsontheoutcomeoffootballmatches",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-1-4899-3242-6",
        "10.1111/1467-9876.00065",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "generalizedlinearmodels",
        "https://doi.org/10.1007/978-1-4899-3242-6",
        "https://doi.org/10.1111/1467-9876.00065",
        "mccullaghp.nelderj.a.",
        "modellingfootball(soccer)data",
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
      "qwen/qwen3.7-flash": "An RCII of -0.15 (early) or -0.45 (late), indicating significant loss of win expectancy.",
      "anthropic/claude-haiku-5.5": "A 50 percent relative increase in the affected team's goal intensity in this illustrative case (small-sample caveat applies)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


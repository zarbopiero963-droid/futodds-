# I70 — Threat Accumulation (TA) — Time-Weighted Hazard Sum

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle TA(t) \;=\; \sum_{k=1}^N w_k\,h_k(t) \\ \text{with } w_k=\exp\big(-\lambda\,\Delta t_k\big) \, ,
$$

## Derivation

We begin from the physical intuition that threats are events or objects that contribute additively to an overall instantaneous "threat level" but decay in influence with time since occurrence. Let each threat instance k occur at time t_k and possess an intrinsic instantaneous hazard magnitude \eta_k (dimensionless or in hazard units). The contribution of instance k observed at time t\ge t_k is modeled as h_k(t)=\eta_k\,g(t-t_k) where g(\tau) is a nonincreasing memory kernel (\tau=t-t_k). Choosing an exponential memory kernel g(\tau)=\exp(-\lambda\tau), \lambda>0, yields

\begin{align*}
TA(t) &= \sum_{k: t_k\le t} \eta_k\,\exp\big(-\lambda (t-t_k)\big) \\ &= \sum_{k=1}^N \eta_k\,\exp\big(-\lambda\,\Delta t_k\big),\quad \Delta t_k\equiv t-t_k.
\end{align*}

If threats are continuous in time with an intensity measure \mu(dt,d\eta), the sum generalizes to the integral form

\begin{align*}
TA(t) &= \int_{0}^{\infty}\int_{-\infty}^{t} \eta\,\exp\big(-\lambda(t-s)\big)\,\mu(d s, d\eta). 
\end{align*}

This form is mathematically equivalent to the convolution TA(t)=(\eta\cdot 1_{s\le t}) * e^{-\lambda t} in time domain.


## Variables

```json
[
  {
    "name": "TA(t)",
    "meaning": "Threat Accumulation index at time t",
    "unit": "arbitrary hazard units (AU)"
  },
  {
    "name": "N",
    "meaning": "number of observed threat instances up to time t",
    "unit": "count"
  },
  {
    "name": "\\eta_k",
    "meaning": "intrinsic magnitude of threat instance k at its occurrence time t_k",
    "unit": "AU"
  },
  {
    "name": "t_k",
    "meaning": "occurrence time of threat instance k",
    "unit": "seconds (s) or match time units"
  },
  {
    "name": "\\Delta t_k",
    "meaning": "time elapsed since occurrence: t - t_k",
    "unit": "s"
  },
  {
    "name": "\\lambda",
    "meaning": "temporal decay rate of threat influence",
    "unit": "s^{-1}"
  },
  {
    "name": "w_k",
    "meaning": "weight applied to threat instance k due to decay",
    "unit": "dimensionless"
  },
  {
    "name": "g(\\tau)",
    "meaning": "memory kernel function of age \\tau",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define the event set { (t_k, x_k) } where x_k are observed features per threat instance (position, velocity, type).
- 2. Map x_k to intrinsic magnitude \eta_k via a calibrated scoring function S(x_k); ensure units AU.
- 3. Choose temporal decay parameter \lambda based on desired memory (e.g., half-life t_{1/2}=ln2/\lambda).
- 4. For current time t compute \Delta t_k = t - t_k for all k with t_k \le t.
- 5. Compute weight w_k = exp(-\lambda\Delta t_k) and contribution c_k = \eta_k w_k.
- 6. Sum contributions TA(t)=\sum_k c_k.
- 7. Optionally normalize TA(t) by a baseline or seasonal factor to produce relative threat score.
- 8. Compare TA(t) to threshold_T to trigger alerts or feed as feature into downstream models.

## Numeric examples

```json
[
  {
    "setup": "Three threat events observed at times t_1=10s, t_2=30s, t_3=55s with intrinsic magnitudes \\eta_1=5 AU, \\eta_2=8 AU, \\eta_3=3 AU. Current time t=70s. Choose \\lambda=0.02 s^{-1} (half-life ~34.7s).",
    "steps": "Compute \\Delta t_k: 60, 40, 15s. Compute weights w_k=exp(-0.02*\\Delta t_k): w_1=exp(-1.2)=0.3010, w_2=exp(-0.8)=0.4493, w_3=exp(-0.3)=0.7408. Contributions c_k=\\eta_k w_k: c_1=1.505, c_2=3.594, c_3=2.222. Sum TA=1.505+3.594+2.222=7.321 AU.",
    "expected": "TA(70s) ≈ 7.32 AU; if threshold_T chosen as 10 AU, no alert; if normalized by max possible 20 AU gives relative 0.366."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Cumulative Distribution Functions and Hazard Rates in Survival Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "A Statistical Model for Live Soccer Results", "doi": "", "status": "pending_verification"}
- {"title": "Karlis Ntzoufras, Evangelos Fokianos", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/jbes.2009.06042", "doi": "10.1198/jbes.2009.06042", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Goal-Scoring Rates in Soccer Using Bayesian Hierarchical Models", "doi": "", "status": "pending_verification"}
- {"title": "Reinhard Furrer, et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/07362994.2015.1089638", "doi": "10.1080/07362994.2015.1089638", "status": "pending_verification"}
- {"title": "Self-exciting point processes", "doi": "", "status": "pending_verification"}
- {"title": "A. G. Hawkes", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/biomet/58.1.83", "doi": "10.1093/biomet/58.1.83", "status": "pending_verification"}
- {"title": "Temporal point processes for modelling and predicting online human activities", "doi": "", "status": "pending_verification"}
- {"title": "R. A. Daly, H. Xiang", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/ACCESS.2019.2922979", "doi": "10.1109/ACCESS.2019.2922979", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\lambda(t) = \\frac{d}{dt} H(t) = \\lim_{\\Delta t \\to 0} \\frac{P(t < T \\leq t + \\Delta t \\mid T \\geq t)}{\\Delta t}",
    "formula_name": "Threat Accumulation (Cumulative Hazard Rate)"
  },
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle TA(t) \\;=\\; \\sum_{k=1}^N w_k\\,h_k(t) \\\\ \\text{with } w_k=\\exp\\big(-\\lambda\\,\\Delta t_k\\big) \\, ,",
    "formula_name": "Threat Accumulation (TA) — Time-Weighted Hazard Sum"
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
      "qwen/qwen3.7-flash": "lambda(t)=frac{d}{dt}h(t)=\\lim_{\\deltat\\to0}frac{p(t<t\\leqt+\\deltat\\midt\\geqt)}{\\deltat}",
      "openai/gpt-5-mini": "\\displaystyleta(t)\\=\\sum_{k=1}^nw_k\\h_k(t)\\\\\\text{with}w_k=\\exp\\big(-lambda\\\\deltat_k\\big)\\"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$f(t)$",
        "$lambda(t)$",
        "$s(t)$",
        "$t$"
      ],
      "openai/gpt-5-mini": [
        "\\deltat_k",
        "\\eta_k",
        "g(\\tau)",
        "lambda",
        "n",
        "t_k",
        "ta(t)",
        "w_k"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/07362994.2015.1089638",
        "10.1198/jbes.2009.06042",
        "astatisticalmodelforlivesoccerresults",
        "authors",
        "doi",
        "https://doi.org/10.1080/07362994.2015.1089638",
        "https://doi.org/10.1198/jbes.2009.06042",
        "karlisntzoufrasevangelosfokianos",
        "modelinggoal-scoringratesinsoccerusingbayesianhierarchicalmodels",
        "reinhardfurreretal.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1093/biomet/58.1.83",
        "10.1109/access.2019.2922979",
        "a.g.hawkes",
        "authors",
        "doi",
        "https://doi.org/10.1093/biomet/58.1.83",
        "https://doi.org/10.1109/access.2019.2922979",
        "r.a.dalyh.xiang",
        "self-excitingpointprocesses",
        "temporalpointprocessesformodellingandpredictingonlinehumanactivities",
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
      "qwen/qwen3.7-flash": "Threat drops from 0.5 to 0.184 over 5 minutes post-shot.",
      "openai/gpt-5-mini": "TA(70s) ≈ 7.32 AU; if threshold_T chosen as 10 AU, no alert; if normalized by max possible 20 AU gives relative 0.366."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


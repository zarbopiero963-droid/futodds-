# I31 — Pace Index (PI) — hybrid time-event pace metric

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle PI_{t,W} \;=\; \frac{1}{W}\sum_{\tau=t-W}^{t} \Big( \underbrace{\alpha\,R(\tau)}_{\text{rushing factor}} + \underbrace{\beta\,E(\tau)}_{\text{event density}} + \underbrace{\gamma\,V(\tau)}_{\text{positional velocity}} \Big), \\ \text{where } R(\tau)=\frac{1}{\Delta\tau+\epsilon},\; E(\tau)=\frac{N_{events}[\tau-\delta,\tau]}{\delta},\; V(\tau)=\overline{||\mathbf{v}_p(\tau)||},
$$

## Derivation

1. Motivation: Pace must combine temporal rushiness (short inter-action times), event intensity, and players' positional velocity. A linear index offers interpretability and composability. \\
2. Define R(\tau) = 1/(\Delta\tau + \epsilon) where \Delta\tau is inter-action time (seconds) between the current and previous relevant events (passes, shots, tackles). This yields higher values when actions are close in time. \\
3. Define E(\tau) as event density: number of relevant events in the trailing window of length \delta divided by \delta (events per second). \\
4. Define V(\tau) as average scalar speed of involved players (m/s) at time \tau, optionally averaged over ball carriers or all outfield players. \\
5. Combine the three components linearly with coefficients \alpha,\beta,\gamma chosen so PI is dimensionless and normalized: choose scaling so that historic mean PI ~ 1. \\
6. Average PI over window W for smoothing. Thus the full expression is the time average of the instantaneous linear combination above.

## Variables

```json
[
  {
    "name": "t",
    "meaning": "current (discrete) time index",
    "unit": "s, min, or tick"
  },
  {
    "name": "W",
    "meaning": "smoothing window length (in ticks)",
    "unit": "ticks"
  },
  {
    "name": "\\Delta\\tau",
    "meaning": "inter-action time between consecutive relevant events at time \\tau",
    "unit": "s"
  },
  {
    "name": "\\epsilon",
    "meaning": "small positive constant to prevent division by zero",
    "unit": "s (e.g., 0.1)"
  },
  {
    "name": "N_{events}[\\tau-\\delta,\\tau]",
    "meaning": "number of relevant events in trailing subwindow of length \\delta ending at \\tau",
    "unit": "count"
  },
  {
    "name": "\\delta",
    "meaning": "subwindow length used for event density (seconds)",
    "unit": "s"
  },
  {
    "name": "\\mathbf{v}_p(\\tau)",
    "meaning": "velocity vector of player p at time \\tau",
    "unit": "m/s"
  },
  {
    "name": "V(\\tau)",
    "meaning": "average speed over selected players at time \\tau: \\overline{||\\mathbf{v}_p(\\tau)||}",
    "unit": "m/s"
  },
  {
    "name": "\\alpha,\\beta,\\gamma",
    "meaning": "component weights (scalars) controlling influence of rushing, events, and movement",
    "unit": "chosen to render PI dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define relevant event set (passes, carries, shots, tackles) and the sampling tick resolution (e.g., 1s).
- 2. For each tick \tau, compute inter-action time \Delta\tau (time since previous relevant event). If no prior event within a long bound, cap \Delta\tau to a maximum to avoid near-zero R.
- 3. Compute R(\tau)=1/(\Delta\tau+\epsilon).
- 4. Compute event density E(\tau)=N_{events}[\tau-\delta,\tau]/\delta.
- 5. Compute positional velocity V(\tau)=mean_p ||\mathbf{v}_p(\tau)|| over chosen players (ball carrier or all outfield).
- 6. Choose scaling weights \alpha,\beta,\gamma so that component magnitudes are comparable; set them using historical means: e.g., \alpha=1/mean(R), \beta=1/mean(E), \gamma=1/mean(V) to normalize to mean 1.
- 7. At each tick compute instantaneous PI_inst(\tau)=\alpha R(\tau)+\beta E(\tau)+\gamma V(\tau).
- 8. Smooth over W: PI_{t,W}=(1/W)\sum_{\tau=t-W}^{t} PI_inst(\tau).
- 9. Optionally, z-score PI against historical distribution to obtain a dimensionless scaled pace index.

## Numeric examples

```json
[
  {
    "setup": "Tick resolution 1s, W=60 s, \\delta=10 s, \\epsilon=0.1 s. Historical means: mean(R)=0.2 s^{-1}, mean(E)=0.15 s^{-1}, mean(V)=3.5 m/s. Choose normalizing weights \\alpha=1/0.2=5, \\beta=1/0.15≈6.6667, \\gamma=1/3.5≈0.2857. At time t compute: \\Delta\\tau=1.5 s -> R=1/(1.5+0.1)=0.625, N_{events}[t-10,t]=3 -> E=3/10=0.3, V=4.0 m/s (ball-carrier speed).",
    "steps": "Compute PI_inst = 5*0.625 + 6.6667*0.3 + 0.2857*4.0 = 3.125 + 2.0 + 1.1428 = 6.2678. Average over W with 60 identical ticks yields PI_{t,60}=6.2678. If normalized further by historical mean PI~1, interpret PI~6.27 as high-pace burst.",
    "expected": "PI_{t,60}=6.2678 (raw normalized units). After z-scoring across historical PI distribution with mean 1 and sd 0.8 => z=(6.2678-1)/0.8=6.58475 indicating an extreme high pace period."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Statistical Analysis of Football Data", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Reep, C., Benjamin, B.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2342161", "doi": "10.2307/2342161", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Quantifying physical and tactical characteristics of high-intensity periods in professional team sports", "authors": "J. O. Bourdon, M. C. Drust", "year": 2019, "doi": "10.1093/eurpub/ckz150", "url": "https://doi.org/10.1093/eurpub/ckz150", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A framework for measuring the pace of play in football using event stream data", "authors": "T. Lucey, D. M. C. van Haaren,  et al.", "year": 2015, "doi": "10.1007/978-3-319-27038-0_22", "url": "https://doi.org/10.1007/978-3-319-27038-0_22", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Hawkes processes in high-frequency finance", "authors": "A. Bacry, I. Mastromatteo, J.-F. Muzy", "year": 2015, "doi": "10.1103/RevModPhys.87.541", "url": "https://doi.org/10.1103/RevModPhys.87.541", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle PI_{t,W} \\;=\\; \\frac{1}{W}\\sum_{\\tau=t-W}^{t} \\Big( \\underbrace{\\alpha\\,R(\\tau)}_{\\text{rushing factor}} + \\underbrace{\\beta\\,E(\\tau)}_{\\text{event density}} + \\underbrace{\\gamma\\,V(\\tau)}_{\\text{positional velocity}} \\Big), \\\\ \\text{where } R(\\tau)=\\frac{1}{\\Delta\\tau+\\epsilon},\\; E(\\tau)=\\frac{N_{events}[\\tau-\\delta,\\tau]}{\\delta},\\; V(\\tau)=\\overline{||\\mathbf{v}_p(\\tau)||},",
    "formula_name": "Pace Index (PI) — hybrid time-event pace metric"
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
      "qwen/qwen3.7-flash": "$\\mathcal{i}_{pace}=frac{1}{t_{active}}sum_{i=1}^{n}w_i\\cdot\\mathbb{i}(t_i\\leqt_{active})=\\hat{lambda}$",
      "openai/gpt-5-mini": "\\displaystylepi_{tw}\\=\\frac{1}{w}sum_{\\tau=t-w}^{t}\\big(\\underbrace{\\alpha\\r(\\tau)}_{\\text{rushingfactor}}+\\underbrace{\\beta\\e(\\tau)}_{\\text{eventdensity}}+\\underbrace{\\gamma\\v(\\tau)}_{\\text{positionalvelocity}}\\big)\\\\\\text{where}r(\\tau)=frac{1}{\\delta\\tau+\\epsilon}\\e(\\tau)=frac{n_{events}[\\tau-\\delta\\tau]}{\\delta}\\v(\\tau)=\\overline{||\\mathbf{v}_p(\\tau)||}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathcal{i}_{pace}$",
        "$lambda$",
        "$n$",
        "$t_{active}$",
        "$w_i$"
      ],
      "openai/gpt-5-mini": [
        "\\alpha\\beta\\gamma",
        "\\delta",
        "\\delta\\tau",
        "\\epsilon",
        "\\mathbf{v}_p(\\tau)",
        "n_{events}[\\tau-\\delta\\tau]",
        "t",
        "v(\\tau)",
        "w"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.2307/2342161",
        "authors",
        "doi",
        "https://doi.org/10.2307/2342161",
        "reepc.benjaminb.",
        "thestatisticalanalysisoffootballdata",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-319-27038-0_22",
        "10.1093/eurpub/ckz150",
        "10.1103/revmodphys.87.541"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "$\\mathcal{I}_{pace} \\approx 0.614$ weighted events/min",
      "openai/gpt-5-mini": "PI_{t,60}=6.2678 (raw normalized units). After z-scoring across historical PI distribution with mean 1 and sd 0.8 => z=(6.2678-1)/0.8=6.58475 indicating an extreme high pace period."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


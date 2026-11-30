# 140 — Referee Strictness Index (RSI) with Uncertainty and Trend

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Define per-match strictness }S_{r,t}=\frac{C_{r,t}}{M_{r,t}}\\
\text{where }C_{r,t}=\sum_{m\in M_{r,t}} c_{m}\quad\text{and }c_m\text{ is count of punitive events (cards, fouls) in match }m.\\
\text{Aggregate referee-level RSI over window }W:\quad RSI_{r}(W)=\frac{\sum_{t\in W} w_t S_{r,t}}{\sum_{t\in W} w_t}\\
\text{with exponential time-decay weights }w_t=\exp\big(-\kappa (T_{now}-t)\big).\\
\text{Estimate uncertainty via normal approximation: }SE(RSI_r)=\sqrt{\frac{\hat{\sigma}^2_{S_r}}{n_{eff}}}\\
\text{with }n_{eff}=\frac{(\sum_t w_t)^2}{\sum_t w_t^2}.
$$

## Derivation

1. Per-match strictness S_{r,t} is a normalized count: divide raw punitive events by number of matches (or minutes) to make comparable across varying match lengths.
\\
2. To focus on recent behavior, aggregate across a window W with weights w_t. Exponential weighting with rate \kappa controls memory: the effective sample size n_eff follows from Kish's design effect for unequal weights:
\\
n_{eff} = \frac{(\sum_t w_t)^2}{\sum_t w_t^2}.
\\
3. Sample variance of weighted observations is:
\\
\hat{\sigma}^2_{S_r} = \frac{\sum_t w_t (S_{r,t}-RSI_r)^2}{\sum_t w_t} \cdot \frac{1}{1-\sum_t (w_t/\sum w_t)^2}
\\
(regularized Bessel correction for weights). Then standard error for the weighted mean is SE = sqrt(\hat{\sigma}^2_{S_r} / n_{eff}).
\\
4. For small counts or rare events, use exact Poisson/Bayes interval for rate: model C_{r,W} \sim Poisson(\mu_r N_{minutes}) and compute credible interval for \mu_r with Gamma prior.


## Variables

```json
[
  {
    "name": "S_{r,t}",
    "meaning": "Strictness observed for referee r in match at time t (normalized counts)",
    "unit": "counts per match or per 90 minutes"
  },
  {
    "name": "C_{r,t}",
    "meaning": "Raw count of punitive events by referee r in match t",
    "unit": "counts"
  },
  {
    "name": "M_{r,t}",
    "meaning": "Normalization constant for match t (usually 1 match or minutes played)",
    "unit": "matches or minutes"
  },
  {
    "name": "RSI_r(W)",
    "meaning": "Referee Strictness Index aggregated over window W",
    "unit": "counts per match"
  },
  {
    "name": "w_t",
    "meaning": "Weight for match at time t",
    "unit": "dimensionless"
  },
  {
    "name": "\\kappa",
    "meaning": "Exponential decay rate (1/time unit)",
    "unit": "1/day or 1/match depending on t scale"
  },
  {
    "name": "n_{eff}",
    "meaning": "Effective sample size accounting for weights",
    "unit": "matches"
  },
  {
    "name": "\\hat{\\sigma}^2_{S_r}",
    "meaning": "Weighted sample variance of S_{r,t}",
    "unit": "squared counts per match"
  }
]
```

## Theoretical algorithm

- 1. Choose normalization M_{r,t} (per match or per 90 minutes) and collect C_{r,t} for matches in window W.
- 2. Choose decay rate \kappa or fixed weights; compute weights w_t = exp(-\kappa (T_{now}-t)).
- 3. Compute per-match strictness S_{r,t} = C_{r,t}/M_{r,t}.
- 4. Compute weighted RSI_r(W) = (\sum_t w_t S_{r,t})/(\sum_t w_t).
- 5. Compute effective sample size n_eff = (\sum_t w_t)^2/(\sum_t w_t^2).
- 6. Compute weighted variance \hat{\sigma}^2_{S_r} with correction for weights and then SE(RSI_r)=\sqrt{\hat{\sigma}^2_{S_r}/n_{eff}}.
- 7. If n_eff small or counts low, aggregate counts C_{r,W}=\sum_t C_{r,t} and compute Poisson/Gamma credible interval for rate per match or per minute.
- 8. Optionally, compute trend by fitting a weighted linear regression of S_{r,t} on time to extract slope and test significance.

## Numeric examples

```json
[
  {
    "setup": "Referee r has last 5 matches at times t1..t5 (days relative to now): [1, 10, 30, 60, 120]. Counts C = [4,3,5,2,6] cards per match. Use per-match normalization M=1 and decay rate \\kappa=0.01 per day.",
    "steps": "Compute weights w=exp(-0.01*[1,10,30,60,120]) = [0.99005,0.90484,0.74082,0.54881,0.30119]. Sum w = 3.4857. Compute S values = C (since per match). Weighted sum = sum(w*S)=0.99005*4 + 0.90484*3 + 0.74082*5 + 0.54881*2 + 0.30119*6 = 3.9602+2.7145+3.7041+1.0976+1.8071=13.2835. RSI = 13.2835/3.4857 = 3.81 cards/match. Compute n_eff = (3.4857^2)/(0.99005^2+0.90484^2+0.74082^2+0.54881^2+0.30119^2)=12.145/(0.9802+0.8187+0.5496+0.3012+0.0907)=12.145/2.7404=4.432. Weighted variance numerator sum(w*(S-RSI)^2)=0.99005*(0.19)^2+0.90484*(0.81)^2+0.74082*(1.19)^2+0.54881*(1.81)^2+0.30119*(2.19)^2 ≈0.0358+0.5943+1.0491+1.7977+1.4483=4.925. Weighted variance with correction ≈ (4.925/3.4857)/(1- sum((w/sumw)^2)) compute sum((w/sumw)^2)= (0.284)^2+...≈0.287. So variance ≈(1.412)/(0.713)=1.981. Then SE = sqrt(1.981/4.432)=sqrt(0.447)=0.668. ",
    "expected": "RSI_r = 3.81 cards/match with approximate SE = 0.67; 95% CI ~ 3.81 ± 1.31 => [2.50, 5.12]."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The impact of referee strictness on football match outcomes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dimitris, N., & Kyziridou, O.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461391.2017.1393258", "doi": "10.1080/17461391.2017.1393258", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Weighted averages and effective sample size for complex surveys", "authors": "L. Kish", "year": 1965, "doi": "10.1002/sim.4780050307", "url": "https://doi.org/10.1002/sim.4780050307", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Inference for rates: combining Poisson counts and exposures", "authors": "D. Clayton, 1996", "year": 1996, "doi": "10.1007/s001800050074", "url": "https://doi.org/10.1007/s001800050074", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Estimating and testing rates in small samples", "authors": "A. Gelman et al.", "year": 2013, "doi": "10.1214/13-STS419", "url": "https://doi.org/10.1214/13-STS419", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Define per-match strictness }S_{r,t}=\\frac{C_{r,t}}{M_{r,t}}\\\\\n\\text{where }C_{r,t}=\\sum_{m\\in M_{r,t}} c_{m}\\quad\\text{and }c_m\\text{ is count of punitive events (cards, fouls) in match }m.\\\\\n\\text{Aggregate referee-level RSI over window }W:\\quad RSI_{r}(W)=\\frac{\\sum_{t\\in W} w_t S_{r,t}}{\\sum_{t\\in W} w_t}\\\\\n\\text{with exponential time-decay weights }w_t=\\exp\\big(-\\kappa (T_{now}-t)\\big).\\\\\n\\text{Estimate uncertainty via normal approximation: }SE(RSI_r)=\\sqrt{\\frac{\\hat{\\sigma}^2_{S_r}}{n_{eff}}}\\\\\n\\text{with }n_{eff}=\\frac{(\\sum_t w_t)^2}{\\sum_t w_t^2}.",
    "formula_name": "Referee Strictness Index (RSI) with Uncertainty and Trend"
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
      "qwen/qwen3.7-flash": "\\text{rsi}_r=frac{sum_{i=1}^{n_r}(c_{yi}+2.5c_{ri})}{n_r\\timest_{total}}",
      "openai/gpt-5-mini": "\\text{defineper-matchstrictness}s_{rt}=frac{c_{rt}}{m_{rt}}\\\\\\text{where}c_{rt}=sum_{m\\inm_{rt}}c_{m}\\quad\\text{and}c_m\\text{iscountofpunitiveevents(cardsfouls)inmatch}m.\\\\\\text{aggregatereferee-levelrsioverwindow}w:\\quadrsi_{r}(w)=frac{sum_{t\\inw}w_ts_{rt}}{sum_{t\\inw}w_t}\\\\\\text{withexponentialtime-decayweights}w_t=\\exp\\big(-\\kappa(t_{now}-t)\\big).\\\\\\text{estimateuncertaintyvianormalapproximation:}se(rsi_r)=\\sqrt{frac{\\hat{sigma}^2_{s_r}}{n_{eff}}}\\\\\\text{with}n_{eff}=frac{(sum_tw_t)^2}{sum_tw_t^2}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "c_{ri}",
        "c_{yi}",
        "n_r",
        "rsi_r",
        "t_{total}"
      ],
      "openai/gpt-5-mini": [
        "\\hat{sigma}^2_{s_r}",
        "\\kappa",
        "c_{rt}",
        "m_{rt}",
        "n_{eff}",
        "rsi_r(w)",
        "s_{rt}",
        "w_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/17461391.2017.1393258",
        "authors",
        "dimitrisn.&kyziridouo.",
        "doi",
        "https://doi.org/10.1080/17461391.2017.1393258",
        "theimpactofrefereestrictnessonfootballmatchoutcomes",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/sim.4780050307",
        "10.1007/s001800050074",
        "10.1214/13-sts419"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "RSI_A = 3.5 cards per 90 minutes.",
      "openai/gpt-5-mini": "RSI_r = 3.81 cards/match with approximate SE = 0.67; 95% CI ~ 3.81 ± 1.31 => [2.50, 5.12]."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


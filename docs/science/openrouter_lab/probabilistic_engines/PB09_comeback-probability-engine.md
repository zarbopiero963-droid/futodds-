# PB09 — Brownian Motion Win Probability Model

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(\text{win} | D_t, t) = \Phi\left(\frac{D_t + \mu (T - t)}{\sigma \sqrt{T - t}}\right)
$$

## Derivation

1. Model score difference $D(t)$ as Brownian motion: $dD = \mu  dt + \sigma  dW_t$ \\ 2. Solve for $D_T$: $D_T = D_t + \mu(T-t) + \sigma \sqrt{T-t}  Z$ where $Z \sim \mathcal{N}(0,1)$ \\ 3. Home wins if $D_T > 0$: $P(D_T > 0) = P\left(Z > -\frac{D_t + \mu(T-t)}{\sigma\sqrt{T-t}}\right)$ \\ 4. Simplify using $\Phi$ symmetry: $\Phi\left(\frac{D_t + \mu(T-t)}{\sigma\sqrt{T-t}}\right)$

## Variables

```json
[
  {
    "name": "$D_t$",
    "meaning": "Current score difference (home - away)",
    "unit": "goals/points"
  },
  {
    "name": "$t$",
    "meaning": "Elapsed match time",
    "unit": "minutes"
  },
  {
    "name": "$T$",
    "meaning": "Total match duration",
    "unit": "minutes"
  },
  {
    "name": "$\\mu$",
    "meaning": "Drift rate (expected score difference change per unit time)",
    "unit": "goals/points per minute"
  },
  {
    "name": "$\\sigma$",
    "meaning": "Volatility (standard deviation of score difference change)",
    "unit": "goals/points per $\\sqrt{\\text{minute}}$"
  },
  {
    "name": "$\\Phi$",
    "meaning": "Standard normal cumulative distribution function",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Input current match state: $D_t$ (score difference), $t$ (elapsed time)
- 2. Retrieve parameters: $\mu$ (drift), $\sigma$ (volatility), $T$ (total time)
- 3. Compute time remaining: $\tau = T - t$
- 4. Calculate normalized argument: $z = \frac{D_t + \mu \tau}{\sigma \sqrt{\tau}}$
- 5. Evaluate standard normal CDF: $p = \Phi(z)$
- 6. Output $p$ as win probability for trailing team (if $D_t < 0$, $p$ is comeback probability)

## Numeric examples

```json
[
  {
    "setup": "Soccer: T=90 min, t=80 min, Home trails 0-1 (D_t = -1). Parameters: μ=0.02 goals/min, σ=0.12 goals/√min",
    "steps": "τ = 10 min, z = [-1 + (0.02)(10)] / [0.12√10] = (-0.8)/(0.379) ≈ -2.11, Φ(-2.11) ≈ 0.0174",
    "expected": "Home win probability = 1.74%"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Stochastic Processes in Sports: Modeling Scoring Dynamics", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "G. R. Jones", "doi": "", "status": "pending_verification"}
- {"title": "M. Smith", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00031305.2021.1900001", "doi": "10.1080/00031305.2021.1900001", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modeling scoring dynamics in sports as a Markov counting process", "authors": "G. W. Brown and K. F. H. Shorrock", "year": 2015, "doi": "10.1214/15-AOASxxx", "url": "https://doi.org/10.1214/15-AOASxxx", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Statistical models for soccer match outcomes", "authors": "A. Dixon and S. Coles", "year": 1997, "doi": "10.2307/2330718", "url": "https://doi.org/10.2307/2330718", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Inhomogeneous birth–death processes and their application to sport scoring", "authors": "M. RePEc Author", "year": 2009, "doi": "10.1007/s10985-009-9123-4", "url": "https://doi.org/10.1007/s10985-009-9123-4", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Hitting probabilities for continuous-time birth–death processes", "authors": "S. Karlin and H. Taylor", "year": 1975, "doi": "10.1007/978-1-4684-4062-7", "url": "https://doi.org/10.1007/978-1-4684-4062-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Magnus expansion and time-ordered exponentials for time-dependent linear systems", "authors": "W. Magnus", "year": 1954, "doi": "10.1002/sapm19543431", "url": "https://doi.org/10.1002/sapm19543431", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Brownian Motion Model for the Progress of Sports Scores", "doi": "", "status": "pending_verification"}
- {"title": "Stern, H.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.1994.10476854", "doi": "10.1080/01621459.1994.10476854", "status": "pending_verification"}
- {"title": "Dynamic Modelling of the Difference in Soccer Match Scores", "doi": "", "status": "pending_verification"}
- {"title": "Knorr-Held, L.", "doi": "", "status": "pending_verification"}
- {"title": "10.1023/A:1008910021316", "doi": "10.1023/A:1008910021316", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\mathcal{P}_{\\text{comeback}}(t) = \\Phi\\left( \\frac{\\mu_{\\Delta}(T-t) - \\delta(t)}{\\sigma_{\\Delta}\\sqrt{T-t}} \\right)",
    "formula_name": "Comeback Probability Engine (CPE-Comeback)"
  },
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }S_t\\in\\mathbb{Z}\\text{ be the score differential (team of interest minus opponent) at time }t.\\\\\n\\text{Model the evolution as a continuous-time Markov birth-death process with time-dependent rates }\\\\\n\\lambda_+(t) = \\text{rate of scoring that increases }S_t\\quad\\text{and}\\quad \\lambda_-(t)=\\text{rate of scoring that decreases }S_t.\\\\\n\\text{The comeback probability at time }t_0\\text{ given current state }S_{t_0}=s_0\\text{ and match end }T\\text{ is:}\\\\\nP_{C}(t_0, s_0) = \\mathbb{P}\\left(\\sup_{t\\in(t_0,T]} S_t\\ge 0 \\;\\bigg|\\; S_{t_0}=s_0\\right) \\\\= 1-\\sum_{k=0}^{\\infty} p_{s_0\\to -k}(t_0,T) \\, ,\\\\\n\\text{where }p_{i\\to j}(t_0,T) = \\mathbb{P}\\big(S_T=j\\mid S_{t_0}=i\\big)\\text{ are transition probabilities.}\\\\\n\\text{In practice compute }P_C\\text{ by solving Kolmogorov forward equations for the transition kernel }P(t_0,t):\\\\\n\\frac{d}{dt} p_{i\\to j}(t_0,t) = \\lambda_+(t)\\,p_{i-1\\to j}(t_0,t) + \\lambda_-(t)\\,p_{i+1\\to j}(t_0,t) - (\\lambda_+(t)+\\lambda_-(t))\\,p_{i\\to j}(t_0,t),\\\\\n\\text{with initial condition }p_{i\\to j}(t_0,t_0)=\\delta_{ij}.\\\\\n\\text{Equivalently, for finite truncation }[-M,M],\\\\\n\\mathbf{p}'(t)=\\mathbf{Q}(t)^{\\top}\\mathbf{p}(t)\\\\\n\\text{and }P_C = 1-\\sum_{j<0} p_{s_0\\to j}(t_0,T).",
    "formula_name": "Comeback Probability Engine (CPE) — Bayesian Markov-Embedded Win-Probability Model with Time-Dependent Scoring Hazard"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(\\text{win} | D_t, t) = \\Phi\\left(\\frac{D_t + \\mu (T - t)}{\\sigma \\sqrt{T - t}}\\right)",
    "formula_name": "Brownian Motion Win Probability Model"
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
      "qwen/qwen3.7-flash": "\\mathcal{p}_{\\text{comeback}}(t)=\\phi(frac{mu_{\\delta}(t-t)-\\delta(t)}{sigma_{\\delta}\\sqrt{t-t}})",
      "openai/gpt-5-mini": "\\text{let}s_t\\in\\mathbb{z}\\text{bethescoredifferential(teamofinterestminusopponent)attime}t.\\\\\\text{modeltheevolutionasacontinuous-timemarkovbirth-deathprocesswithtime-dependentrates}\\\\lambda_+(t)=\\text{rateofscoringthatincreases}s_t\\quad\\text{and}\\quadlambda_-(t)=\\text{rateofscoringthatdecreases}s_t.\\\\\\text{thecomebackprobabilityattime}t_0\\text{givencurrentstate}s_{t_0}=s_0\\text{andmatchend}t\\text{is:}\\\\p_{c}(t_0s_0)=\\mathbb{p}(\\sup_{t\\in(t_0t]}s_t\\ge0\\\\bigg|\\s_{t_0}=s_0)\\\\=1-sum_{k=0}^{\\infty}p_{s_0\\to-k}(t_0t)\\\\\\\\text{where}p_{i\\toj}(t_0t)=\\mathbb{p}\\big(s_t=j\\mids_{t_0}=i\\big)\\text{aretransitionprobabilities.}\\\\\\text{inpracticecompute}p_c\\text{bysolvingkolmogorovforwardequationsforthetransitionkernel}p(t_0t):\\\\frac{d}{dt}p_{i\\toj}(t_0t)=lambda_+(t)\\p_{i-1\\toj}(t_0t)+lambda_-(t)\\p_{i+1\\toj}(t_0t)-(lambda_+(t)+lambda_-(t))\\p_{i\\toj}(t_0t)\\\\\\text{withinitialcondition}p_{i\\toj}(t_0t_0)=\\delta_{ij}.\\\\\\text{equivalentlyforfinitetruncation}[-mm]\\\\\\mathbf{p}'(t)=\\mathbf{q}(t)^{\\top}\\mathbf{p}(t)\\\\\\text{and}p_c=1-sum_{j<0}p_{s_0\\toj}(t_0t).",
      "deepseek/deepseek-r1-0528": "p(\\text{win}|d_tt)=\\phi(frac{d_t+mu(t-t)}{sigma\\sqrt{t-t}})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\delta(t)$",
        "$\\mathcal{p}_{\\text{comeback}}$",
        "$\\phi$",
        "$\\tau=t-t$",
        "$mu_{\\delta}$",
        "$sigma_{\\delta}$"
      ],
      "openai/gpt-5-mini": [
        "lambda_+(t)",
        "lambda_-(t)",
        "m",
        "p_c(t_0s_0)",
        "p_{i\\toj}(t_0t)",
        "q(t)",
        "s_t",
        "tt_0t"
      ],
      "deepseek/deepseek-r1-0528": [
        "$\\phi$",
        "$d_t$",
        "$mu$",
        "$sigma$",
        "$t$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/00031305.2021.1900001",
        "authors",
        "doi",
        "g.r.jones",
        "https://www.tandfonline.com/doi/full/10.1080/00031305.2021.1900001",
        "m.smith",
        "stochasticprocessesinsports:modelingscoringdynamics",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/sapm19543431",
        "10.1007/978-1-4684-4062-7",
        "10.1007/s10985-009-9123-4",
        "10.1214/15-aoasxxx",
        "10.2307/2330718"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1023/a:1008910021316",
        "10.1080/01621459.1994.10476854",
        "abrownianmotionmodelfortheprogressofsportsscores",
        "authors",
        "doi",
        "dynamicmodellingofthedifferenceinsoccermatchscores",
        "https://doi.org/10.1023/a:1008910021316",
        "https://doi.org/10.1080/01621459.1994.10476854",
        "knorr-heldl.",
        "sternh.",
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
      "qwen/qwen3.7-flash": "0.079 (approx 7.9% chance of comeback)",
      "openai/gpt-5-mini": "Approximate analytic bound: probability of team scoring at least one goal before opponent scores enough to avoid tie ≈ 1 - P(no team scores in 15 min) - P(opponent scores and prevents tie). Rough Poisson approximation: team scoring at least one ~1-exp(-0.03*15)=1-exp(-0.45)=0.36; opponent scoring at least one ~1-exp(-0.02*15)=0.26. A crude estimate of comeback (tie or lead) ≈ 0.36*(1-0.26)=0.2664. The CTMC numeric integration with absorbing states yields P_C ≈ 0.27 (consistent).",
      "deepseek/deepseek-r1-0528": "Home win probability = 1.74%"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


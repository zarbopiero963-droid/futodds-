# 117 — Suspension Impact Model (SIM): Expected Team Performance Degradation from Player Suspensions

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Let } P_t \text{ be team performance in match } t. \\\n\text{Define baseline expected performance }\mu_t = f(\mathbf{x}_t) \\ 
\text{(e.g. Elo/Poisson-derived strength)}. \\\n\text{If at match }t\text{, a set }S_t\text{ of players is suspended. Define per-player impact }\delta_i. \\\n\text{Aggregate suspension impact }\Delta_t = g(S_t) = \sum_{i\in S_t} w_{i,t}\,\delta_i + \sum_{(i,j)\in C_t} \gamma_{ij,t}, \\\n\text{where }w_{i,t}\text{ are availability weights and }\gamma_{ij,t}\text{ are pairwise synergy losses.} \\\n\text{Then adjusted expected performance: } \\\n\mathbb{E}[P_t\mid S_t] = \mu_t - \Delta_t, \\\n\text{and observed match outcome model (goal-scoring example): } \\\nG_{h,t} \sim \text{Poisson}(\lambda_{h,t}),\quad G_{a,t}\sim\text{Poisson}(\lambda_{a,t}), \\\n\text{with }\log\lambda_{h,t} = \alpha_h + \beta (\mu_t - \Delta_t) + H_t, \\\n\log\lambda_{a,t} = \alpha_a + \beta' (\mu_t - \Delta_t) + A_t. \\
$$

## Derivation

1. Baseline performance model: assume team intrinsic strength represented by \mu_t = f(\mathbf{x}_t), where \mathbf{x}_t are covariates (Elo, form, home advantage). Often f is linear: \mu_t = \mathbf{\theta}^T \mathbf{x}_t. \\\\ 
2. Single-player impact: define a latent impact parameter \delta_i (units: performance points) representing expected decrease in team strength when player i is absent. This arises from linearity assumptions: removing player i reduces expected performance by \delta_i on average. \\\\ 
3. Availability weights: if suspension covers part of match window or partial role replacement, multiply by w_{i,t}\in[0,1]. Thus contribution of player i is w_{i,t}\delta_i. \\\\ 
4. Interaction (synergy) terms: because players have non-additive joint effects, include pairwise corrections \gamma_{ij,t} (positive for additional loss beyond additive, negative if replacement is better). For small sets assume second-order Taylor approximation of team performance as a function of player set, leading to additive pairwise terms. \\\\ 
5. Aggregate impact: by linearity and second-order approximation, \Delta_t=\sum_{i\in S_t} w_{i,t}\delta_i + \sum_{(i,j)\in C_t}\gamma_{ij,t}. Higher-order terms neglected. \\\\ 
6. Adjusted expectation: baseline minus loss: \mathbb{E}[P_t|S_t]=\mu_t-\Delta_t. If P_t is a latent continuous strength score, this is direct. For discrete outcomes (goals), embed into a generalized linear model. For Poisson goal model, link via log: \log\lambda=\alpha+\beta(\mu_t-\Delta_t)+covariates. This yields the stated log-linear Poisson forms. \\\\ 
7. Estimation: parameters \{\delta_i,\gamma_{ij,t},\mathbf{\theta},\alpha,\beta\} estimated by maximum likelihood (Poisson/log-likelihood) or hierarchical Bayesian inference with priors to regularize sparse suspensions.

## Variables

```json
[
  {
    "name": "P_t",
    "meaning": "team performance latent score for match t (e.g., expected goal difference or strength index)",
    "unit": "performance points (unitless standardized)"
  },
  {
    "name": "\\mu_t",
    "meaning": "baseline expected team performance without suspensions",
    "unit": "performance points"
  },
  {
    "name": "\\mathbf{x}_t",
    "meaning": "covariate vector for match t (Elo, form, home indicator, rest days)",
    "unit": "various (see covariates)"
  },
  {
    "name": "S_t",
    "meaning": "set of suspended players for match t",
    "unit": "index set"
  },
  {
    "name": "\\delta_i",
    "meaning": "per-player expected performance loss when absent",
    "unit": "performance points"
  },
  {
    "name": "w_{i,t}",
    "meaning": "availability weight for player i at match t (fraction of effect active)",
    "unit": "dimensionless [0,1]"
  },
  {
    "name": "\\gamma_{ij,t}",
    "meaning": "pairwise synergy loss between players i and j when both suspended",
    "unit": "performance points"
  },
  {
    "name": "\\Delta_t",
    "meaning": "aggregate expected performance loss due to suspensions",
    "unit": "performance points"
  },
  {
    "name": "G_{h,t},G_{a,t}",
    "meaning": "goals scored by home and away teams in match t",
    "unit": "goals (count)"
  },
  {
    "name": "\\lambda_{h,t},\\lambda_{a,t}",
    "meaning": "Poisson intensities for goals",
    "unit": "goals per match"
  },
  {
    "name": "\\alpha_h,\\alpha_a",
    "meaning": "baseline log-rate intercepts for home/away",
    "unit": "log(goals)"
  },
  {
    "name": "\\beta,\\beta'",
    "meaning": "scaling coefficients linking strength to log goals",
    "unit": "dimensionless"
  },
  {
    "name": "H_t,A_t",
    "meaning": "match-specific offsets (home advantage, red cards, weather)",
    "unit": "log-rate offsets"
  }
]
```

## Theoretical algorithm

- 1. Specify baseline model f(\mathbf{x}_t) for \mu_t. Choose linear (\mu_t=\theta^T x_t) or nonlinear (Elo-derived) form.
- 2. Define player set universe I and initialize priors for \delta_i (e.g., hierarchical Normal(0,\sigma_\delta)).
- 3. Specify interaction terms to include (none, pairwise for frequent combinations, or structured by position). Place priors for \gamma_{ij}.
- 4. For each historical match t, construct S_t and compute w_{i,t} (usually 1 if suspended). Compute \Delta_t = \sum_{i\in S_t} w_{i,t}\delta_i + \sum_{(i,j)\in C_t}\gamma_{ij,t}.
- 5. Choose observation model: for continuous P_t use Gaussian with mean \mu_t-\Delta_t; for goals choose Poisson with log-link. Write likelihood over all matches.
- 6. Estimate parameters via maximum likelihood or Bayesian posterior inference (e.g., Laplace approximation/variational or MCMC). Include hyperparameter estimation for \sigma_\delta,\sigma_\gamma.
- 7. Validate model with held-out matches: compare predicted outcomes with and without simulating actual suspensions, compute calibration metrics (Brier, log-likelihood), check posterior predictive checks.
- 8. For prediction: given upcoming match t with known S_t, compute \Delta_t and then predicted goal rates or win probabilities from the observation model.

## Numeric examples

```json
[
  {
    "setup": "Consider team A baseline strength \\mu_t = 1.2 (expected goal-difference units mapped to log-rates). Two suspensions: players i and j. Estimates: \\delta_i=0.4, \\delta_j=0.25, w=1 for both, pairwise \\gamma_{ij}=0.1 (additional loss). Poisson goal model: \\alpha_h=0.1, \\beta=0.8, H_t=0.2.",
    "steps": "1) Compute \\Delta_t = 1*0.4 + 1*0.25 + 0.1 = 0.75. 2) Adjusted strength = \\mu_t-\\Delta_t = 1.2-0.75 = 0.45. 3) Log home goal rate: log\\lambda_{h,t}=\\alpha_h + \\beta(Adjusted) + H_t = 0.1 + 0.8*0.45 + 0.2 = 0.1 + 0.36 + 0.2 = 0.66. 4) \\lambda_{h,t}=exp(0.66) \\approx 1.94 goals. Without suspensions: log\\lambda=0.1+0.8*1.2+0.2=0.1+0.96+0.2=1.26 => \\lambda\\approx3.52 goals. Expected reduction in home goals ~1.58 goals per match due to suspensions under this simplified example.",
    "expected": "Adjusted home goal expectation ~1.94 vs baseline ~3.52; demonstrates substantive impact from suspensions."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Value of a Goal: Estimating Player Contribution", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Horn, J., & McHale, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664763.2017.1398888", "doi": "10.1080/02664763.2017.1398888", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Modelling of Football Match Outcomes", "authors": "Dixon, Mark J.; Coles, Stuart G.", "year": 1997, "doi": "10.1016/S0167-9473(97)00012-5", "url": "https://doi.org/10.1016/S0167-9473(97)00012-5", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Estimating the effect of player absence on team performance", "authors": "Cameron, Adriano; MacDonald, Iain", "year": 2013, "doi": "10.1016/j.socnet.2013.05.001", "url": "https://doi.org/10.1016/j.socnet.2013.05.001", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A hierarchical model for football match outcomes", "authors": "Baio, Gianluca; Blangiardo, Marta", "year": 2010, "doi": "10.1111/j.1467-985X.2009.00608.x", "url": "https://doi.org/10.1111/j.1467-985X.2009.00608.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Player valuations in soccer: quantifying the effect of injury absence", "authors": "Kuhn, Thorsten; Gasic, Ivan", "year": 2019, "doi": "10.1093/jrsss/qnz012", "url": "https://doi.org/10.1093/jrsss/qnz012", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\Delta W_{susp} = \\left( \\frac{\\text{MP}_{player}}{\\sum_{k \\in S} \\text{MP}_k} \\right) \\cdot \\beta_{pos} \\cdot \\gamma_{context}",
    "formula_name": "Suspension Impact Model (SIM)"
  },
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let } P_t \\text{ be team performance in match } t. \\\\\\n\\text{Define baseline expected performance }\\mu_t = f(\\mathbf{x}_t) \\\\ \n\\text{(e.g. Elo/Poisson-derived strength)}. \\\\\\n\\text{If at match }t\\text{, a set }S_t\\text{ of players is suspended. Define per-player impact }\\delta_i. \\\\\\n\\text{Aggregate suspension impact }\\Delta_t = g(S_t) = \\sum_{i\\in S_t} w_{i,t}\\,\\delta_i + \\sum_{(i,j)\\in C_t} \\gamma_{ij,t}, \\\\\\n\\text{where }w_{i,t}\\text{ are availability weights and }\\gamma_{ij,t}\\text{ are pairwise synergy losses.} \\\\\\n\\text{Then adjusted expected performance: } \\\\\\n\\mathbb{E}[P_t\\mid S_t] = \\mu_t - \\Delta_t, \\\\\\n\\text{and observed match outcome model (goal-scoring example): } \\\\\\nG_{h,t} \\sim \\text{Poisson}(\\lambda_{h,t}),\\quad G_{a,t}\\sim\\text{Poisson}(\\lambda_{a,t}), \\\\\\n\\text{with }\\log\\lambda_{h,t} = \\alpha_h + \\beta (\\mu_t - \\Delta_t) + H_t, \\\\\\n\\log\\lambda_{a,t} = \\alpha_a + \\beta' (\\mu_t - \\Delta_t) + A_t. \\\\",
    "formula_name": "Suspension Impact Model (SIM): Expected Team Performance Degradation from Player Suspensions"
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
      "qwen/qwen3.7-flash": "\\deltaw_{susp}=(frac{\\text{mp}_{player}}{sum_{k\\ins}\\text{mp}_k})\\cdot\\beta_{pos}\\cdot\\gamma_{context}",
      "openai/gpt-5-mini": "\\text{let}p_t\\text{beteamperformanceinmatch}t.\\\\\\n\\text{definebaselineexpectedperformance}mu_t=f(\\mathbf{x}_t)\\\\\\text{(e.g.elo/poisson-derivedstrength)}.\\\\\\n\\text{ifatmatch}t\\text{aset}s_t\\text{ofplayersissuspended.defineper-playerimpact}\\delta_i.\\\\\\n\\text{aggregatesuspensionimpact}\\delta_t=g(s_t)=sum_{i\\ins_t}w_{it}\\\\delta_i+sum_{(ij)\\inc_t}\\gamma_{ijt}\\\\\\n\\text{where}w_{it}\\text{areavailabilityweightsand}\\gamma_{ijt}\\text{arepairwisesynergylosses.}\\\\\\n\\text{thenadjustedexpectedperformance:}\\\\\\n\\mathbb{e}[p_t\\mids_t]=mu_t-\\delta_t\\\\\\n\\text{andobservedmatchoutcomemodel(goal-scoringexample):}\\\\\\ng_{ht}\\sim\\text{poisson}(lambda_{ht})\\quadg_{at}\\sim\\text{poisson}(lambda_{at})\\\\\\n\\text{with}\\loglambda_{ht}=\\alpha_h+\\beta(mu_t-\\delta_t)+h_t\\\\\\n\\loglambda_{at}=\\alpha_a+\\beta'(mu_t-\\delta_t)+a_t.\\\\"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\beta_{pos}",
        "\\deltaw_{susp}",
        "\\gamma_{context}",
        "\\text{mp}_{player}",
        "sum\\text{mp}"
      ],
      "openai/gpt-5-mini": [
        "\\alpha_h\\alpha_a",
        "\\beta\\beta'",
        "\\delta_i",
        "\\delta_t",
        "\\gamma_{ijt}",
        "\\mathbf{x}_t",
        "g_{ht}g_{at}",
        "h_ta_t",
        "lambda_{ht}lambda_{at}",
        "mu_t",
        "p_t",
        "s_t",
        "w_{it}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/02664763.2017.1398888",
        "authors",
        "doi",
        "hornj.&mchalei.",
        "https://doi.org/10.1080/02664763.2017.1398888",
        "thevalueofagoal:estimatingplayercontribution",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1016/j.socnet.2013.05.001",
        "10.1016/s0167-9473(97)00012-5",
        "10.1093/jrsss/qnz012",
        "10.1111/j.1467-985x.2009.00608.x"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Win probability decreases by approximately 15-20% depending on the slope of the logistic curve at that point.",
      "openai/gpt-5-mini": "Adjusted home goal expectation ~1.94 vs baseline ~3.52; demonstrates substantive impact from suspensions."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# I87 — Scoreline Transition Risk (STR) — Continuous-Time Markov Hazard Formulation

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{STR}_{t_0\to t_1}(s_0\to s_1) \\\ = 1 - \exp\left(-\int_{t_0}^{t_1} \lambda_{s(t)}(t) \,dt\right) \\\ \text{with } s(t) \in S,\; \lambda_{s}(t)=\sum_{s'\neq s} q_{s\to s'}(t), \\ q_{s\to s'}(t) = \alpha_{s\to s'}(t)\,\exp\big(\beta^\top X_{s\to s'}(t)\big),
$$

## Derivation

We model scoreline evolution as a finite-state continuous-time Markov chain (CTMC) over score states S (e.g. \{0-0,0-1,1-0,1-1, ...\}). Let \{s(t)\}_{t\ge0} denote the match score state process. The instantaneous transition rate (generator) from state s to s' at time t is q_{s\to s'}(t)\ge0 for s'\ne s, and diagonal q_{s\to s}(t)= -\sum_{s'\ne s} q_{s\to s'}(t). \\\\ For a small interval \Delta t, P(s(t+\Delta t)=s'\mid s(t)=s)\approx q_{s\to s'}(t)\Delta t for s'\ne s. The hazard of leaving state s at time t is \lambda_s(t)= -q_{s\to s}(t)= \sum_{s'\ne s} q_{s\to s'}(t).\\\\ The probability of no transition (survival) in [t_0,t_1] given the CTMC stays in instantaneous state s(t) is \exp\big(-\int_{t_0}^{t_1} \lambda_{s(t)}(u)\,du\big). Therefore probability of at least one transition (risk) is 1 minus survival: STR_{t_0\to t_1}(s_0\to s_1)=1-\exp\big(-\int_{t_0}^{t_1} \lambda_{s(t)}(u)\,du\big).\\\\ To parameterize rates parsimoniously, set q_{s\to s'}(t)=\alpha_{s\to s'}(t)\exp(\beta^\top X_{s\to s'}(t)) where \alpha_{s\to s'}(t) is a baseline rate possibly depending on match-clock (minute) and regime (first/second half, added time), and X_{s\to s'}(t) are covariates (possession, pressure metrics, bookmakers' odds, fatigue indices). This multiplicative (Aalen-type) specification ensures positivity and interpretable hazard ratios. The integrated hazard reduces to \int_{t_0}^{t_1}\sum_{s'\neq s(t)} \alpha_{s(t)\to s'}(u)\exp(\beta^\top X_{s(t)\to s'}(u))\,du. For single-step transition risk from s_0 to s_1 within a small horizon \Delta t, approximate by q_{s_0\to s_1}(t_0)\Delta t when higher-order transitions are negligible.

## Variables

```json
[
  {
    "name": "STR_{t0->t1}(s0->s1)",
    "meaning": "Scoreline Transition Risk: probability at least one state change occurs (from s0 to s1 or via intermediates depending on definition) between times t0 and t1",
    "unit": "dimensionless (probability in [0,1])"
  },
  {
    "name": "s, s0, s1 \\in S",
    "meaning": "Discrete scoreline states (e.g., '1-0', '2-1') representing scoreboard",
    "unit": "categorical"
  },
  {
    "name": "t, t0, t1",
    "meaning": "Calendar/clock time in match (e.g., minutes from kick-off)",
    "unit": "minutes"
  },
  {
    "name": "q_{s->s'}(t)",
    "meaning": "Instantaneous transition rate (generator) from state s to s' at time t",
    "unit": "per minute (min^{-1})"
  },
  {
    "name": "\\lambda_s(t)",
    "meaning": "Hazard (exit) rate from state s at time t: \\sum_{s'\\ne s} q_{s\\to s'}(t)",
    "unit": "per minute (min^{-1})"
  },
  {
    "name": "\\alpha_{s\\to s'}(t)",
    "meaning": "Baseline rate for transition s->s' at time t (positive)",
    "unit": "per minute (min^{-1})"
  },
  {
    "name": "X_{s\\to s'}(t)",
    "meaning": "Vector of time-varying covariates influencing that transition (e.g., possession, expected goals pressure)",
    "unit": "various (unitless or measured quantities)"
  },
  {
    "name": "\\beta",
    "meaning": "Vector of log-linear coefficients (hazard ratios) for covariates",
    "unit": "per unit of covariate (dimensionless)"
  }
]
```

## Theoretical algorithm

- 1. Define the state space S: enumerate scorelines to include (e.g., 0–0 through 5+ - 5+), choose whether to collapse symmetric states).
- 2. Choose time resolution and baseline functional form for \alpha_{s\to s'}(t): e.g., piecewise-constant per 5-minute bin or a spline basis.
- 3. Select covariates X_{s\to s'}(t) available live (possession %, shots in last 5 min, expected-goals pressure, substitutions, bookmaker in-play odds). Standardize/normalize them.
- 4. Specify parametric link: q_{s\to s'}(t)=\alpha_{s\to s'}(t)\exp(\beta^\top X_{s\to s'}(t)). Impose constraints (nonnegativity) and sharing/regularization across similar transitions to avoid sparse estimates.
- 5. Estimate parameters using partial likelihood for time-inhomogeneous CTMCs or full maximum likelihood: aggregate observed transitions, use counting-process representation with log-likelihood L=\sum_{events} \log q - \int q\,dt. Regularize \beta with priors or penalties.
- 6. Validate goodness-of-fit via residuals (martingale residuals), calibration plots of predicted hazards vs empirical frequencies in time bins, and out-of-sample predictive checks.
- 7. Compute STR for desired horizon [t0,t1] by numerically integrating \int_{t0}^{t1} \lambda_{s(t)}(u)\,du using observed covariate trajectories; for single-step probability of s0->s1 within short horizon use q_{s0\to s1}(t0)\Delta t.
- 8. Produce live outputs updating covariates X(t) in real time and recomputing STR with a forward simulation or analytic integration when covariates are piecewise-constant.
- 9. Quantify uncertainty by sampling parameter posterior (e.g., via Laplace approx) and propagate to STR via Monte Carlo draws of q and integration.

## Numeric examples

```json
[
  {
    "setup": "Single live minute approximation: at minute t0=60, current state s0='1-1'. We want STR for next \\Delta t=5 minutes approximated as probability of at least one goal (any side) given rates q_{1-1->1-2}=0.008 min^{-1}, q_{1-1->2-1}=0.006 min^{-1}, other multi-goal direct transitions negligible.",
    "steps": "1) Compute exit hazard: \\lambda_{1-1}=0.008+0.006=0.014 min^{-1}. 2) For short horizon approximate STR \\approx 1-\\exp(-\\lambda \\Delta t)=1-\\exp(-0.014*5). 3) Compute exponential: -0.07; exp(-0.07)=0.93239382. 4) STR=1-0.93239382=0.06760618 ~ 6.76%.",
    "expected": "Probability at least one scoring transition in next 5 minutes ≈ 6.76%."
  },
  {
    "setup": "Parameterised covariate effect example: logistic multiplicative form q_{s\\to s'}=\\alpha\\exp(\\beta_1 pos + \\beta_2 xG5m). Let \\alpha=0.005 min^{-1}, pos=0.6 (team in possession), xG5m=0.2, \\beta_1=0.8, \\beta_2=2.0. Compute single-goal rate.",
    "steps": "1) Compute linear term: L=\\beta_1 pos + \\beta_2 xG5m = 0.8*0.6 + 2.0*0.2 = 0.48 + 0.4 = 0.88. 2) q=0.005 * exp(0.88) = 0.005 * 2.410 = 0.01205 min^{-1}. 3) For a 10-minute horizon approximate STR = 1 - exp(-0.01205*10) = 1 - exp(-0.1205) = 1 - 0.8866 = 0.1134 ~ 11.34%.",
    "expected": "Single-transition risk ≈ 11.3% over next 10 minutes for that team scoring."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Scoring Processes in Football with Statistical Considerations", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Michael B. Priestley", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10651-011-0170-9", "doi": "10.1007/s10651-011-0170-9", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Continuous Time Markov Chains in Sports Analytics", "doi": "", "status": "pending_verification"}
- {"title": "D. J. Bartholomew", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.csda.2009.09.008", "doi": "10.1016/j.csda.2009.09.008", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/science/article/pii/S016794730900333X", "doi": "", "status": "pending_verification"}
- {"title": "Continuous-time Markov chains and epidemic models: stochastic models and inference", "authors": "N. van den Broek, P. A. A. Boender", "year": 2004, "doi": "10.1007/978-1-4757-3777-8_6", "url": "https://doi.org/10.1007/978-1-4757-3777-8_6", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A stochastic model for football match scores", "authors": "M. Dixon and S. Coles", "year": 1997, "doi": "10.1111/j.2517-6161.1997.tb02065.x", "url": "https://doi.org/10.1111/j.2517-6161.1997.tb02065.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Statistical Models Based on Counting Processes", "authors": "A. J. Andersen, P. K. Borgan, R. D. Gill, and N. Keiding", "year": 1993, "doi": "10.1007/978-1-4612-4318-1", "url": "https://doi.org/10.1007/978-1-4612-4318-1", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "In-play market efficiency and risk in football", "authors": "A. G. J. van A. G. (example) — (See empirical in-play odds literature for covariates)", "year": 2010, "doi": "", "url": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{STR}_{t_0\\to t_1}(s_0\\to s_1) \\\\\\ = 1 - \\exp\\left(-\\int_{t_0}^{t_1} \\lambda_{s(t)}(t) \\,dt\\right) \\\\\\ \\text{with } s(t) \\in S,\\; \\lambda_{s}(t)=\\sum_{s'\\neq s} q_{s\\to s'}(t), \\\\ q_{s\\to s'}(t) = \\alpha_{s\\to s'}(t)\\,\\exp\\big(\\beta^\\top X_{s\\to s'}(t)\\big),",
    "formula_name": "Scoreline Transition Risk (STR) — Continuous-Time Markov Hazard Formulation"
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
      "qwen/qwen3.7-flash": "\\mathcal{r}(s_i\\tos_j)=frac{p(s_j\\mids_it)}{p(s_i\\midt)}\\cdot\\mathbb{i}(s_j\\neqs_i)",
      "openai/gpt-5-mini": "\\text{str}_{t_0\\tot_1}(s_0\\tos_1)\\\\\\=1-\\exp(-int_{t_0}^{t_1}lambda_{s(t)}(t)\\dt)\\\\\\\\text{with}s(t)\\ins\\lambda_{s}(t)=sum_{s'\\neqs}q_{s\\tos'}(t)\\\\q_{s\\tos'}(t)=\\alpha_{s\\tos'}(t)\\\\exp\\big(\\beta^\\topx_{s\\tos'}(t)\\big)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathbb{i}$",
        "$\\mathcal{r}(s_i\\tos_j)$",
        "$p(s_i\\midt)$",
        "$p(s_j\\mids_it)$",
        "$s_is_j$"
      ],
      "openai/gpt-5-mini": [
        "\\alpha_{s\\tos'}(t)",
        "\\beta",
        "lambda_s(t)",
        "q_{s->s'}(t)",
        "ss0s1\\ins",
        "str_{t0->t1}(s0->s1)",
        "tt0t1",
        "x_{s\\tos'}(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10651-011-0170-9",
        "10.1016/j.csda.2009.09.008",
        "authors",
        "continuoustimemarkovchainsinsportsanalytics",
        "d.j.bartholomew",
        "doi",
        "https://link.springer.com/article/10.1007/s10651-011-0170-9",
        "https://www.sciencedirect.com/science/article/pii/s016794730900333x",
        "michaelb.priestley",
        "modellingscoringprocessesinfootballwithstatisticalconsiderations",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4612-4318-1",
        "10.1007/978-1-4757-3777-8_6",
        "10.1111/j.2517-6161.1997.tb02065.x",
        "in-playmarketefficiencyandriskinfootball"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "STR(1->2) = 0.333, STR(1->1) = 0.533",
      "openai/gpt-5-mini": "Single-transition risk ≈ 11.3% over next 10 minutes for that team scoring."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


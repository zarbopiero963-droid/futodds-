# PB01 — Poisson Process Goal Model

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(K = k) = \frac{(\lambda t)^k e^{-\lambda t}}{k!}
$$

## Derivation

Derived from Poisson process assumptions: 1) Goals are independent events, 2) Constant scoring rate \lambda, 3) Zero probability of simultaneous goals. The probability mass function is obtained by solving the differential equations for event counts in a homogeneous Poisson process over interval t.

## Variables

```json
[
  {
    "name": "k",
    "meaning": "Number of goals scored",
    "unit": "dimensionless (count)"
  },
  {
    "name": "\\lambda",
    "meaning": "Goal scoring rate",
    "unit": "goals per minute"
  },
  {
    "name": "t",
    "meaning": "Time interval duration",
    "unit": "minutes"
  }
]
```

## Theoretical algorithm

- 1. Estimate \lambda from historical goals/min data using MLE or Bayesian inference
- 2. For prediction window t, compute expected goals \mu = \lambda t
- 3. Calculate P(K=k) via Poisson PMF for k=0,1,2,...
- 4. For live matches, update \lambda using in-game state (e.g., red cards)

## Numeric examples

```json
[
  {
    "setup": "Team A: \\lambda=0.022 goals/min (2.0 per 90min), t=90min",
    "steps": "\\mu=0.022×90=1.98, P(K=0)=e^{-1.98}≈0.138, P(K=1)=1.98×e^{-1.98}≈0.273",
    "expected": "P(K≥1)=1−P(K=0)≈0.862"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Markov Model for the Scoring Process in Association Football", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00069", "doi": "10.1111/1467-9876.00069", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Generalized Linear Models", "doi": "", "status": "pending_verification"}
- {"title": "McCullagh, P., & Nelder, J. A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4899-3326-0", "doi": "10.1007/978-1-4899-3326-0", "status": "pending_verification"}
- {"title": "Modelling association between count variables using bivariate Poisson and related distributions", "authors": "Karlis, D. & Ntzoufras, I.", "year": 2003, "doi": "10.1111/1467-9574.00227", "url": "https://doi.org/10.1111/1467-9574.00227", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Poisson regression model for association between team strengths and home advantage in soccer", "authors": "Dixon, M. J. & Coles, S. G.", "year": 1997, "doi": "10.1016/S0047-259X(96)01306-8", "url": "https://doi.org/10.1016/S0047-259X(96)01306-8", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On modelling match scores in football: bivariate Poisson and alliances", "authors": "Karlis, D. & Ntzoufras, I.", "year": 2003, "doi": "10.1007/s10203-003-0096-1", "url": "https://doi.org/10.1007/s10203-003-0096-1", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling football scores and efficiency using a bivariate Poisson model", "authors": "Maher, M. J.", "year": 1982, "doi": "", "url": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Modelling association football scores", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M.J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/0305-0483(82)90050-0", "doi": "10.1016/0305-0483(82)90050-0", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }\\lambda_H(t),\\,\\lambda_A(t)\\text{ be team scoring intensity functions.}\n\\\\\n\\text{Mixture model: } P(G_H=g_H,G_A=g_A\\mid\\Theta)=\\sum_{k=0}^{\\infty} w_k \\,\\mathrm{Poisson}(g_H;\\mu_{H,k})\\,\\mathrm{Poisson}(g_A;\\mu_{A,k}),\n\\\\\\text{with }\\mu_{H,k}=\\int_0^T\\lambda_{H,k}(t)\\,dt,\\;\\mu_{A,k}=\\int_0^T\\lambda_{A,k}(t)\\,dt.\n\\\\\n\\text{A practical parametrisation: }\\lambda_{i,k}(t)=\\theta_{i,k} \\cdot f_i(t;\\phi_i),\\; i\\in\\{H,A\\},\n\\\\\\text{so }\\mu_{i,k}=\\theta_{i,k} \\int_0^T f_i(t;\\phi_i)\\,dt = \\theta_{i,k} F_i(T;\\phi_i).\n\\\\\n\\text{Weights }w_k\\text{ given by a discrete overdispersion prior, e.g. }w_k=\\pi_k,\\;\\sum_k\\pi_k=1. \n\\\\\n\\text{Equivalently a Negative Binomial marginal for goals: }P(G_i=g)=\\binom{g+r_i-1}{g}(1-p_i)^{r_i}p_i^{g},\\;r_i>0,\\;p_i\\in(0,1),\n\\\\\\text{with }\\mathbb{E}[G_i]=r_i\\frac{p_i}{1-p_i}=\\mu_i,\\;\\mathrm{Var}[G_i]=\\mu_i+\\frac{\\mu_i^2}{r_i}.",
    "formula_name": "Goal Probability Engine — Poisson–Negative Binomial Mixture with Time-Varying Intensity"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(K = k) = \\frac{(\\lambda t)^k e^{-\\lambda t}}{k!}",
    "formula_name": "Poisson Process Goal Model"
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
      "qwen/qwen3.7-flash": "p(g=k)=e^{-(lambda_h+lambda_a)}frac{(lambda_h+lambda_a)^k}{k!}\\quadk\\in\\{012\\dots\\}",
      "openai/gpt-5-mini": "\\text{let}lambda_h(t)\\lambda_a(t)\\text{beteamscoringintensityfunctions.}\\\\\\text{mixturemodel:}p(g_h=g_hg_a=g_a\\mid\\theta)=sum_{k=0}^{\\infty}w_k\\\\mathrm{poisson}(g_hmu_{hk})\\\\mathrm{poisson}(g_amu_{ak})\\\\\\text{with}mu_{hk}=int_0^tlambda_{hk}(t)\\dt\\mu_{ak}=int_0^tlambda_{ak}(t)\\dt.\\\\\\text{apracticalparametrisation:}lambda_{ik}(t)=\\theta_{ik}\\cdotf_i(t\\phi_i)\\i\\in\\{ha\\}\\\\\\text{so}mu_{ik}=\\theta_{ik}int_0^tf_i(t\\phi_i)\\dt=\\theta_{ik}f_i(t\\phi_i).\\\\\\text{weights}w_k\\text{givenbyadiscreteoverdispersionpriore.g.}w_k=\\pi_k\\sum_k\\pi_k=1.\\\\\\text{equivalentlyanegativebinomialmarginalforgoals:}p(g_i=g)=\\binom{g+r_i-1}{g}(1-p_i)^{r_i}p_i^{g}\\r_i>0\\p_i\\in(01)\\\\\\text{with}\\mathbb{e}[g_i]=r_ifrac{p_i}{1-p_i}=mu_i\\\\mathrm{var}[g_i]=mu_i+frac{mu_i^2}{r_i}.",
      "deepseek/deepseek-r1-0528": "p(k=k)=frac{(lambdat)^ke^{-lambdat}}{k!}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "g",
        "lambda_a",
        "lambda_h"
      ],
      "openai/gpt-5-mini": [
        "\\theta_{ik}",
        "dimensionless",
        "dimensionless(pertimewhennormalized)",
        "dimensionless(probability)",
        "f_i(t\\phi_i)",
        "g_hg_a",
        "goals(count)",
        "goalspertime(e.g.goals/min)",
        "instantaneousscoringintensityforteamiattimet",
        "int_0^tf_i(t\\phi_i)dttotalshapemassovermatchduration\"\"unit\":\"time(e.g.minutes)\"",
        "lambda_i(t)",
        "match-specificbaselineratemultiplierforteamiinmixturecomponentk",
        "matchduration",
        "meaning",
        "name",
        "negativebinomialshapeandsuccessprobabilityparametersformarginalgoalsofteami",
        "numberofgoalsscoredbyhomeandawayteamsinmatch",
        "r_idimensionlessp_idimensionless",
        "r_ip_i",
        "sharedlatentmatch-levelmultiplicativefactor(tempo)",
        "t",
        "time(e.g.90min)",
        "time-shapefunctionforteami(normalizedorunnormalized)",
        "unit",
        "w_k(or\\pi_k)",
        "weightofmixturecomponentk",
        "z"
      ],
      "deepseek/deepseek-r1-0528": [
        "k",
        "lambda",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4899-3326-0",
        "10.1111/1467-9876.00069",
        "amarkovmodelforthescoringprocessinassociationfootball",
        "authors",
        "dixonm.j.&coless.g.",
        "doi",
        "generalizedlinearmodels",
        "https://doi.org/10.1007/978-1-4899-3326-0",
        "https://doi.org/10.1111/1467-9876.00069",
        "mccullaghp.&nelderj.a.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/s10203-003-0096-1",
        "10.1016/s0047-259x(96)01306-8",
        "10.1111/1467-9574.00227",
        "modellingfootballscoresandefficiencyusingabivariatepoissonmodel"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1016/0305-0483(82)90050-0",
        "authors",
        "doi",
        "https://doi.org/10.1016/0305-0483(82)90050-0",
        "maherm.j.",
        "modellingassociationfootballscores",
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
      "qwen/qwen3.7-flash": "P(G=2) \\u2248 0.224",
      "openai/gpt-5-mini": "With these numbers the model predicts mean goals = 9 for home team over full match, indicating unit mismatch; correct unit-aware choice is to express \\theta in goals per minute so F=90 yields realistic means (e.g. choose \\beta \\approx 100 to get \\mu~1.8). The numerical example demonstrates the algebraic step rather than realistic calibration.",
      "deepseek/deepseek-r1-0528": "P(K≥1)=1−P(K=0)≈0.862"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


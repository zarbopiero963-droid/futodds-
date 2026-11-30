# I51 — Match Openness Index (theoretical reconstruction from standard goal-process models)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `INTERPRETATION_ONLY`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\mathrm{MOI} = \alpha\,\bar{\lambda}_{\text{tot}} + \beta\,\frac{\mathrm{Var}\text{-based dispersion}}{\bar{\lambda}_{\text{tot}}} + \gamma\,\Pr(\text{both teams score}) ,\qquad \alpha+\beta+\gamma = 1,\; \alpha,\beta,\gamma \ge 0
$$

## Derivation

\begin{aligned}
&\text{Step 1: Let } X_H, X_A \sim \text{Poisson}(\lambda_H), \text{Poisson}(\lambda_A) \text{ be home and away goal counts.}\\
&\text{Step 2: Total goals } T = X_H + X_A \sim \text{Poisson}(\lambda_{\text{tot}}),\; \lambda_{\text{tot}} = \lambda_H+\lambda_A.\\
&\text{Step 3: Probability both teams score: } \Pr(X_H\ge1,X_A\ge1)=(1-e^{-\lambda_H})(1-e^{-\lambda_A}).\\
&\text{Step 4: Dispersion ratio } D = \mathrm{Var}(T)/\mathbb{E}[T]=1 \text{ under independence; deviations signal over/under-dispersion.}\\
&\text{Step 5: Combine normalised components into a bounded index on } [0,1] \text{ after rescaling each term.}
\end{aligned}

## Variables

```json
[
  {
    "name": "MOI",
    "meaning": "Match openness index (interpretive composite score)",
    "unit": "dimensionless, on [0,1] after rescaling"
  },
  {
    "name": "\\lambda_H, \\lambda_A",
    "meaning": "Expected home and away goals (Poisson intensities)",
    "unit": "goals per match"
  },
  {
    "name": "\\bar{\\lambda}_{\\text{tot}}",
    "meaning": "Expected total goals, \\lambda_H+\\lambda_A",
    "unit": "goals per match"
  },
  {
    "name": "\\Pr(\\text{both})",
    "meaning": "Probability both teams score at least one goal",
    "unit": "probability in [0,1]"
  },
  {
    "name": "D",
    "meaning": "Variance-to-mean ratio of total goals",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Obtain pre-match expected goal intensities \lambda_H, \lambda_A from a documented team-strength model.
- 2. Compute \bar{\lambda}_{\text{tot}} = \lambda_H + \lambda_A.
- 3. Compute \Pr(\text{both}) = (1-e^{-\lambda_H})(1-e^{-\lambda_A}).
- 4. Compute a dispersion term from the model-implied distribution of total goals; under the pure Poisson model D=1, so the dispersion term carries information only if the model is extended.
- 5. Rescale each term to [0,1] using a fixed, documented transformation (e.g. min–max over a reference set).
- 6. Combine with weights \alpha,\beta,\gamma summing to 1 and report the result as an interpretive score, not a probability.

## Numeric examples

```json
[
  {
    "setup": "\\lambda_H = 1.6,\\; \\lambda_A = 1.1,\\; \\alpha=0.5,\\beta=0.2,\\gamma=0.3 (illustrative weights, not standard).",
    "steps": "\\bar{\\lambda}_{\\text{tot}}=2.7. \\Pr(\\text{both}) = (1-e^{-1.6})(1-e^{-1.1}) = (0.7981)(0.6671)=0.5324. Under pure Poisson D=1 so the dispersion term is set to a reference value. Assume the rescaled terms are 0.60 (goals), 0.50 (dispersion placeholder), 0.53 (both score).",
    "expected": "MOI = 0.5(0.60)+0.2(0.50)+0.3(0.53)=0.30+0.10+0.159=0.559, interpreted as a moderately open match on the chosen scale."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Matches Using Random Invariant Processes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-9876.2009.00673.x", "doi": "10.1111/j.1467-9876.2009.00673.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Markov Model for Scoring in Association Football", "doi": "", "status": "pending_verification"}
- {"title": "Vulple, J.", "doi": "", "status": "pending_verification"}
- {"title": "https://www.researchgate.net/publication/267088888_A_Markov_Model_for_Scoring_in_Association_Football", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J.; Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Bivariate Poisson and Diagonal Inflated Bivariate Poisson Regression Models in R", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D.; Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.18637/jss.v014.i10", "doi": "10.18637/jss.v014.i10", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\mathrm{MOI} = \\alpha\\,\\bar{\\lambda}_{\\text{tot}} + \\beta\\,\\frac{\\mathrm{Var}\\text{-based dispersion}}{\\bar{\\lambda}_{\\text{tot}}} + \\gamma\\,\\Pr(\\text{both teams score}) ,\\qquad \\alpha+\\beta+\\gamma = 1,\\; \\alpha,\\beta,\\gamma \\ge 0",
    "formula_name": "Match Openness Index (theoretical reconstruction from standard goal-process models)"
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
      "qwen/qwen3.7-flash": "\\text{moi}=frac{lambda_h+lambda_a}{lambda_h+lambda_a+\\gamma_{draw}}",
      "anthropic/claude-haiku-5.5": "\\mathrm{moi}=\\alpha\\\\bar{lambda}_{\\text{tot}}+\\beta\\frac{\\mathrm{var}\\text{-baseddispersion}}{\\bar{lambda}_{\\text{tot}}}+\\gamma\\\\pr(\\text{bothteamsscore})\\qquad\\alpha+\\beta+\\gamma=1\\\\alpha\\beta\\gamma\\ge0"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\gamma_{draw}$",
        "$lambda_a$",
        "$lambda_h$",
        "moi"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\bar{lambda}_{\\text{tot}}",
        "\\pr(\\text{both})",
        "d",
        "lambda_hlambda_a",
        "moi"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1111/j.1467-9876.2009.00673.x",
        "amarkovmodelforscoringinassociationfootball",
        "authors",
        "doi",
        "https://doi.org/10.1111/j.1467-9876.2009.00673.x",
        "https://www.researchgate.net/publication/267088888_a_markov_model_for_scoring_in_association_football",
        "karlisd.ntzoufrasi.",
        "modellingassociationfootballmatchesusingrandominvariantprocesses",
        "title",
        "url",
        "vulplej.",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "10.18637/jss.v014.i10",
        "authors",
        "bivariatepoissonanddiagonalinflatedbivariatepoissonregressionmodelsinr",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://doi.org/10.18637/jss.v014.i10",
        "karlisd.ntzoufrasi.",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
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
      "qwen/qwen3.7-flash": "MOI = 0.96",
      "anthropic/claude-haiku-5.5": "MOI = 0.5(0.60)+0.2(0.50)+0.3(0.53)=0.30+0.10+0.159=0.559, interpreted as a moderately open match on the chosen scale."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


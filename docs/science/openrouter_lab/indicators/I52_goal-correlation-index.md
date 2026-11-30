# I52 — Goal Correlation Index (GCI) — theoretical form

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{No documentary original formula for the internal FUTODDS ``Goal Correlation Index'' was supplied in the batch.}
$$

## Derivation

\text{Unresolved. The slot name ``Goal Correlation Index'' and status IMPLEMENTED are given, but no formula, definition, or vendor documentation accompanies them. Any explicit equation would be a guess presented as fact, which the mandate prohibits. Below we state the standard scientific objects that a index of this name most plausibly denotes, classified separately as INTERPRETATION_ONLY, so the reader can see the mathematical neighborhood without it being attributed to FUTODDS.}\\ \text{Candidate (interpretation only): a normalized measure of the association between the goal counts of two teams, e.g. the Pearson correlation } \rho_{XY}=\dfrac{\operatorname{Cov}(X,Y)}{\sigma_X\sigma_Y}, \text{ where } X,Y \text{ are scoring processes.}

## Variables

```json
[
  {
    "name": "X",
    "meaning": "Goals scored by team A in a match (or a windowed sample of matches)",
    "unit": "goals (count, dimensionless)"
  },
  {
    "name": "Y",
    "meaning": "Goals scored by team B, or a second signal (e.g. goals conceded by A)",
    "unit": "goals (count, dimensionless)"
  },
  {
    "name": "rho_XY",
    "meaning": "Candidate correlation coefficient",
    "unit": "dimensionless, in [-1,1]"
  }
]
```

## Theoretical algorithm

- 1. Unresolved: the official construction is not documented. Theoretical placeholder for the candidate only:
- 2. Form the paired sample (X_i, Y_i) over the window of n matches.
- 3. Compute sample means and covariance.
- 4. Compute the correlation coefficient and, for count data, prefer a rank-based or model-based estimate.
- 5. Report uncertainty via the Fisher z-transformation or a bootstrap, and treat the result as an interpretation, not a validated FUTODDS output.

## Numeric examples

```json
[
  {
    "setup": "Interpretation-only candidate: n=6 prior matches, goals for team A X=(2,1,0,3,2,1), goals for team B Y=(1,1,0,2,3,0).",
    "steps": "Means: X̄=1.5, Ȳ=1.1667. Deviations products sum: (0.5)(-0.1667)+(-0.5)(-0.1667)+(-1.5)(-1.1667)+(1.5)(0.8333)+(0.5)(1.8333)+(-0.5)(-1.1667)=−0.0833+0.0833+1.75+1.25+0.9167+0.5833=4.5. Sum sq X=9.5, sum sq Y=7.8333. rho=4.5/√(9.5·7.8333)=4.5/8.6=0.523.",
    "expected": "Candidate rho ≈ 0.52 (moderate positive). This is an illustrative interpretation only and is NOT an output of the FUTODDS Goal Correlation Index."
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
- {"title": "A Bivariate Poisson Distribution Model for Football Match Outcomes", "doi": "", "status": "pending_verification"}
- {"title": "Lambert, D.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.1993.10476340", "doi": "10.1080/01621459.1993.10476340", "status": "pending_verification"}
- {"title": "Analysis of Sports Data by Using Bivariate Poisson Models", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D.; Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9884.00366", "doi": "10.1111/1467-9884.00366", "status": "pending_verification"}
- {"title": "Dixon and Coles: Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Statistical Methods for Sports Betting / Rank correlation: Kendall's tau-b", "doi": "", "status": "pending_verification"}
- {"title": "Kendall, M.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2332226", "doi": "10.2307/2332226", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{No documentary original formula for the internal FUTODDS ``Goal Correlation Index'' was supplied in the batch.}",
    "formula_name": "Goal Correlation Index (GCI) — theoretical form"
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
      "qwen/qwen3.7-flash": "\\text{gci}=\\rho_{ha}=frac{\\text{cov}(x_hx_a)}{\\sqrt{\\text{var}(x_h)\\text{var}(x_a)}}",
      "anthropic/claude-haiku-5.5": "\\text{nodocumentaryoriginalformulafortheinternalfutodds``goalcorrelationindex''wassuppliedinthebatch.}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$lambda_1$",
        "$lambda_2$",
        "$lambda_3$",
        "$x_a$",
        "$x_h$",
        "gci"
      ],
      "anthropic/claude-haiku-5.5": [
        "rho_xy",
        "x",
        "y"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/01621459.1993.10476340",
        "10.1111/j.1467-9876.2009.00673.x",
        "abivariatepoissondistributionmodelforfootballmatchoutcomes",
        "authors",
        "doi",
        "https://doi.org/10.1080/01621459.1993.10476340",
        "https://doi.org/10.1111/j.1467-9876.2009.00673.x",
        "karlisd.ntzoufrasi.",
        "lambertd.",
        "modellingassociationfootballmatchesusingrandominvariantprocesses",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "10.1111/1467-9884.00366",
        "10.2307/2332226",
        "analysisofsportsdatabyusingbivariatepoissonmodels",
        "authors",
        "dixonandcoles:modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://doi.org/10.1111/1467-9884.00366",
        "https://doi.org/10.2307/2332226",
        "karlisd.ntzoufrasi.",
        "kendallm.g.",
        "statisticalmethodsforsportsbetting/rankcorrelation:kendall'stau-b",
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
      "anthropic/claude-haiku-5.5": "STILL_UNRESOLVED"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "GCI = 0.14",
      "anthropic/claude-haiku-5.5": "Candidate rho ≈ 0.52 (moderate positive). This is an illustrative interpretation only and is NOT an output of the FUTODDS Goal Correlation Index."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 124 — Player Synergy Model

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{No documentary original formula has been identified for this slot name in the supplied batch. A candidate interpretation (documented as INTERPRETATION_ONLY below) is: } S_{ij} = \frac{\text{Cov}(\Delta_i, \Delta_j)}{\sigma_{\Delta_i}\,\sigma_{\Delta_j}}, \quad \Delta_i = \text{per-minute contribution of player } i \text{ to team outcome.}
$$

## Derivation

\text{Interpretive derivation only. Let } X_{i,t} \in \mathbb{R} \text{ denote the contribution of player } i \text{ in unit } t. \text{ Pearson correlation between } X_i, X_j \text{ measures linear co-movement; the pairwise matrix } S = [S_{ij}] \text{ is symmetric positive semidefinite when computed from a sample covariance.} \text{ Because no source in the batch defines a canonical 'synergy' score, no further derivation is asserted.}

## Variables

```json
[
  {
    "name": "X_{i,t}",
    "meaning": "Contribution of player i in unit t (e.g. per-possession or per-minute impact)",
    "unit": "contribution units per unit time"
  },
  {
    "name": "S_{ij}",
    "meaning": "Pairwise synergy score between players i and j",
    "unit": "dimensionless in [-1,1]"
  },
  {
    "name": "\\sigma",
    "meaning": "Standard deviation of contribution",
    "unit": "contribution units"
  }
]
```

## Theoretical algorithm

- 1. Define a contribution measure X_{i,t} with explicit units and a unit of time t.
- 2. Form the sample covariance matrix over the window T.
- 3. Normalise to correlations S_{ij}.
- 4. Apply shrinkage if T is small relative to the number of players.
- 5. Report S as a symmetric matrix with diagonal equal to 1.

## Numeric examples

```json
[
  {
    "setup": "Two players, T = 5 units, X_1 = (1,2,3,4,5), X_2 = (2,2,4,4,6)",
    "steps": "Means: 3 and 3.6. Cov = 1.6; sigma_1 = sqrt(2) ~ 1.414; sigma_2 = sqrt(2.64) ~ 1.625; S_12 = 1.6/(1.414*1.625) ~ 0.696",
    "expected": "S_12 ~ 0.70 (illustrative only; not a validated synergy measure)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Shrinkage Algorithms for MMSE Covariance Estimation", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Chen, Wiesel, Eldar, Hero", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TSP.2010.2053029", "doi": "10.1109/TSP.2010.2053029", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Well-Conditioned Estimator for Large-Dimensional Covariance Matrices", "doi": "", "status": "pending_verification"}
- {"title": "Ledoit, Wolf", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0047-259X(03)00096-4", "doi": "10.1016/S0047-259X(03)00096-4", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{No documentary original formula has been identified for this slot name in the supplied batch. A candidate interpretation (documented as INTERPRETATION_ONLY below) is: } S_{ij} = \\frac{\\text{Cov}(\\Delta_i, \\Delta_j)}{\\sigma_{\\Delta_i}\\,\\sigma_{\\Delta_j}}, \\quad \\Delta_i = \\text{per-minute contribution of player } i \\text{ to team outcome.}",
    "formula_name": "Player Synergy Model"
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
      "qwen/qwen3.7-flash": "\\log(frac{p(w)}{1-p(w)})=\\beta_0+sum_{i=1}^{n}\\beta_ix_i+sum_{i<j}^{n}\\gamma_{ij}x_ix_j+\\epsilon",
      "anthropic/claude-haiku-5.5": "\\text{nodocumentaryoriginalformulahasbeenidentifiedforthisslotnameinthesuppliedbatch.acandidateinterpretation(documentedasinterpretation_onlybelow)is:}s_{ij}=frac{\\text{cov}(\\delta_i\\delta_j)}{sigma_{\\delta_i}\\sigma_{\\delta_j}}\\quad\\delta_i=\\text{per-minutecontributionofplayer}i\\text{toteamoutcome.}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\epsilon",
        "\\gamma_{ij}",
        "p(w)",
        "x_i"
      ],
      "anthropic/claude-haiku-5.5": [
        "s_{ij}",
        "sigma",
        "x_{it}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "anthropic/claude-haiku-5.5": [
        "10.1016/s0047-259x(03)00096-4",
        "10.1109/tsp.2010.2053029",
        "authors",
        "awell-conditionedestimatorforlarge-dimensionalcovariancematrices",
        "chenwieseleldarhero",
        "doi",
        "https://doi.org/10.1016/s0047-259x(03)00096-4",
        "https://doi.org/10.1109/tsp.2010.2053029",
        "ledoitwolf",
        "shrinkagealgorithmsformmsecovarianceestimation",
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
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


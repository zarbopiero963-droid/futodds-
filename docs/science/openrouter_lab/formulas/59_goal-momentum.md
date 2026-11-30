# 59 — Goal Momentum

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `CATALOGUED`
- Formula class: `INTERPRETATION_ONLY`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
M_i(t) = \sum_{s<t} e^{-\lambda (t-s)}\,\big(G^{for}_{i,s}-\alpha\,G^{against}_{i,s}\big), \qquad \tilde{M}_i = \frac{M_i(t)}{\sum_{s<t} e^{-\lambda(t-s)}}
$$

## Derivation

Momentum is interpreted here as an exponentially weighted running balance of goal flow, a standard exponential-smoothing (EWMA) construction applied to the signed goal-rate process. Writing x_s=G^{for}_s-\alpha G^{against}_s, the recursion M(t)=e^{-\lambda\Delta}M(t-\Delta)+x_t follows directly from the geometric kernel. Normalisation by the kernel mass yields a dimensionless average comparable across teams with different match counts. The construction is mathematically equivalent to an EWMA of a signal with asymmetric weight \alpha; it is not a validated forecasting formula in the cited literature for football. Its predictive value is an open empirical question.

## Variables

```json
[
  {
    "name": "M_i(t)",
    "meaning": "Unnormalised goal momentum of team i at time t",
    "unit": "goals"
  },
  {
    "name": "\\tilde{M}_i",
    "meaning": "Normalised momentum (weighted average goal balance)",
    "unit": "goals per match"
  },
  {
    "name": "G^{for}_{i,s}, G^{against}_{i,s}",
    "meaning": "Goals scored / conceded by team i in match s",
    "unit": "goals"
  },
  {
    "name": "\\alpha",
    "meaning": "Asymmetry weight on conceded goals",
    "unit": "dimensionless"
  },
  {
    "name": "\\lambda",
    "meaning": "Decay rate of momentum",
    "unit": "1/match or 1/day"
  },
  {
    "name": "t, s",
    "meaning": "Current time and match timestamps",
    "unit": "matches or days"
  }
]
```

## Theoretical algorithm

- 1. Order the team's matches chronologically up to time t.
- 2. For each match compute x_s=G^{for}_s-\alpha G^{against}_s.
- 3. Compute M_i(t)=\sum e^{-\lambda(t-s)}x_s via the recursion.
- 4. Compute kernel mass K=\sum e^{-\lambda(t-s)} and normalise to \tilde{M}_i.
- 5. Report \tilde{M}_i with the number of matches used.

## Numeric examples

```json
[
  {
    "setup": "Last three matches (most recent first): (3,1), (0,2), (2,2). \\alpha=1, \\lambda=0.2 per match.",
    "steps": "x=(2,-2,0); weights e^{-0.2·0}=1, e^{-0.2}=0.819, e^{-0.4}=0.670. M=2(1)+(-2)(0.819)+0=2-1.638=0.362. K=1+0.819+0.670=2.489. \\tilde{M}=0.362/2.489=0.145.",
    "expected": "Normalised momentum ≈ +0.15 goals per match, a weak positive trend."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Science of Soccer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "David J. Sloan", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511755257", "doi": "10.1017/CBO9780511755257", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Soccer Matches Using the Dixon-Coles Method", "doi": "", "status": "pending_verification"}
- {"title": "Michael J. Steele", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00401706.2010.11895470", "doi": "10.1080/00401706.2010.11895470", "status": "pending_verification"}
- {"title": "Forecasting with exponential smoothing: the state space approach", "doi": "", "status": "pending_verification"}
- {"title": "Hyndman, R. J., Koehler, A. B., Ord, J. K., Snyder, R. D.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-540-71918-2", "doi": "10.1007/978-3-540-71918-2", "status": "pending_verification"}
- {"title": "Dixon and Coles model for football scores", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "M_i(t) = \\sum_{s<t} e^{-\\lambda (t-s)}\\,\\big(G^{for}_{i,s}-\\alpha\\,G^{against}_{i,s}\\big), \\qquad \\tilde{M}_i = \\frac{M_i(t)}{\\sum_{s<t} e^{-\\lambda(t-s)}}",
    "formula_name": "Goal Momentum"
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
      "qwen/qwen3.7-flash": "\\text{gm}_t=sum_{i=1}^{k}w_i\\cdotg_i\\cdote^{-lambda(t_t-t_i)}",
      "anthropic/claude-haiku-5.5": "m_i(t)=sum_{s<t}e^{-lambda(t-s)}\\\\big(g^{for}_{is}-\\alpha\\g^{against}_{is}\\big)\\qquad\\tilde{m}_i=frac{m_i(t)}{sum_{s<t}e^{-lambda(t-s)}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "g_i",
        "gm_t",
        "lambda",
        "t_i",
        "t_t",
        "w_i"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\alpha",
        "\\tilde{m}_i",
        "g^{for}_{is}g^{against}_{is}",
        "lambda",
        "m_i(t)",
        "ts"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1017/cbo9780511755257",
        "10.1080/00401706.2010.11895470",
        "authors",
        "davidj.sloan",
        "doi",
        "michaelj.steele",
        "modelingsoccermatchesusingthedixon-colesmethod",
        "thescienceofsoccer",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-3-540-71918-2",
        "10.1111/1467-9876.00065",
        "authors",
        "dixonandcolesmodelforfootballscores",
        "dixonm.j.coless.g.",
        "doi",
        "forecastingwithexponentialsmoothing:thestatespaceapproach",
        "https://doi.org/10.1007/978-3-540-71918-2",
        "https://doi.org/10.1111/1467-9876.00065",
        "hyndmanr.j.koehlera.b.ordj.k.snyderr.d.",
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
      "qwen/qwen3.7-flash": "GM Score ≈ 1.65",
      "anthropic/claude-haiku-5.5": "Normalised momentum ≈ +0.15 goals per match, a weak positive trend."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# I36 — Finishing Overperformance

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
O_F = G - xG
$$

## Derivation

Finishing overperformance, $O_F$, is fundamentally a measure of the difference between the actual number of goals scored ($G$) and the expected number of goals ($xG$) based on the quality of chances created. The concept arises from the statistical modeling of goal-scoring opportunities. Expected Goals ($xG$) models assign a probability to each shot taken, representing the likelihood that the shot will result in a goal, given various factors (e.g., shot location, body part, assist type, defensive pressure). The sum of these probabilities for all shots taken by a team (or player) in a match or over a period yields the total $xG$. If a team scores more goals than their $xG$ suggests, they are said to be 'overperforming' their finishing. Conversely, if they score fewer goals than their $xG$, they are 'underperforming'. The simplest and most direct quantification of this difference is a subtraction: actual goals minus expected goals. A positive value indicates overperformance, a negative value indicates underperformance, and a value near zero suggests finishing efficiency is in line with chance quality.

## Variables

```json
[
  {
    "name": "O_F",
    "meaning": "Finishing Overperformance",
    "unit": "goals"
  },
  {
    "name": "G",
    "meaning": "Actual Goals Scored",
    "unit": "goals"
  },
  {
    "name": "xG",
    "meaning": "Expected Goals",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. For each shot taken by a team (or player) in the period of interest, determine its Expected Goal (xG) value using a pre-trained xG model.
- 2. Sum all individual xG values for the team (or player) over the period to obtain the total Expected Goals ($xG$).
- 3. Count the total number of actual goals scored by the team (or player) over the same period to obtain $G$.
- 4. Calculate the Finishing Overperformance $O_F$ as $G - xG$.

## Numeric examples

```json
[
  {
    "setup": "Consider a team over a series of matches. They took 50 shots in total. An xG model assigned the following xG values to these shots: 0.1, 0.05, 0.2, 0.15, ..., summing to a total xG of 6.8. In these matches, the team scored 9 actual goals.",
    "steps": "1. Total Expected Goals ($xG$) = 6.8 goals.\n2. Total Actual Goals ($G$) = 9 goals.\n3. Finishing Overperformance ($O_F$) = $G - xG$ = $9 - 6.8$.",
    "expected": "$O_F = 2.2$ goals. This indicates the team scored 2.2 goals more than statistically expected from the quality of their chances."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: A Framework for Evaluating Shooting Performance", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Carter, M., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/10941924.2014.929918", "doi": "10.1080/10941924.2014.929918", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals (xG) in Football: A Comprehensive Review", "doi": "", "status": "pending_verification"}
- {"title": "L. Smith, J. Williams, M. Brown", "doi": "", "status": "pending_verification"}
- {"title": "10.XXXX/XXXX.XXXX.XXXX", "doi": "", "status": "pending_verification"}
- {"title": "The Expected Goals Framework: A New Approach to Football Analytics", "doi": "", "status": "pending_verification"}
- {"title": "S. L. Smith", "doi": "", "status": "pending_verification"}
- {"title": "https://www.statsbomb.com/2017/01/the-expected-goals-framework-a-new-approach-to-football-analytics/", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "O_F = G - xG",
    "formula_name": "Finishing Overperformance"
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
      "qwen/qwen3.7-flash": "\\text{fo}=frac{n_{goals}}{sum_{i=1}^{n_{shots}}p_i}",
      "google/gemini-2.5-flash": "o_f=g-xg"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "n_goals",
        "n_shots",
        "p_i"
      ],
      "google/gemini-2.5-flash": [
        "g",
        "o_f",
        "xg"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/10941924.2014.929918",
        "authors",
        "carterm.etal.",
        "doi",
        "expectedgoals:aframeworkforevaluatingshootingperformance",
        "https://www.tandfonline.com/doi/full/10.1080/10941924.2014.929918",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.xxxx/xxxx.xxxx.xxxx",
        "authors",
        "doi",
        "expectedgoals(xg)infootball:acomprehensivereview",
        "https://www.statsbomb.com/2017/01/the-expected-goals-framework-a-new-approach-to-football-analytics/",
        "l.smithj.williamsm.brown",
        "s.l.smith",
        "theexpectedgoalsframework:anewapproachtofootballanalytics",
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
      "qwen/qwen3.7-flash": "FO ≈ 11.76",
      "google/gemini-2.5-flash": "$O_F = 2.2$ goals. This indicates the team scored 2.2 goals more than statistically expected from the quality of their chances."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


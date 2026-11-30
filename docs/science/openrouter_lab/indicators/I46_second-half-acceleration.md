# I46 — Second Half Acceleration

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{SHA} = \frac{\text{Goals}_{2H}}{\text{Goals}_{1H}} - 1
$$

## Derivation

The 'Second Half Acceleration' (SHA) indicator quantifies the relative change in goal-scoring rate between the first half (1H) and the second half (2H) of a football match. It is derived from the fundamental concept of comparing two rates or quantities over sequential periods. If $\text{Goals}_{1H}$ represents the number of goals scored in the first half and $\text{Goals}_{2H}$ represents the number of goals scored in the second half, the ratio $\frac{\text{Goals}_{2H}}{\text{Goals}_{1H}}$ provides a direct comparison of goal production. 

To express this as an 'acceleration' or relative change, we subtract 1 from this ratio. A value of 0 indicates no change in goal-scoring rate. A positive value indicates an increase (acceleration) in goal-scoring in the second half relative to the first, while a negative value indicates a decrease (deceleration). The subtraction of 1 normalizes the indicator such that it represents a percentage change (when multiplied by 100), making it intuitively interpretable as 'X% more/fewer goals in the second half'.

This formulation assumes that the duration of the first and second halves are equal (typically 45 minutes plus stoppage time), allowing a direct comparison of goal counts as proxies for goal rates. If durations were significantly different, a rate per minute would be more appropriate, but for standard football matches, the goal count comparison is sufficient.

## Variables

```json
[
  {
    "name": "SHA",
    "meaning": "Second Half Acceleration indicator",
    "unit": "dimensionless"
  },
  {
    "name": "Goals_{1H}",
    "meaning": "Total number of goals scored in the first half of a match by both teams",
    "unit": "goals"
  },
  {
    "name": "Goals_{2H}",
    "meaning": "Total number of goals scored in the second half of a match by both teams",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. For a given match, record the total number of goals scored by both teams during the first half (Goals_{1H}).
- 2. For the same match, record the total number of goals scored by both teams during the second half (Goals_{2H}).
- 3. If Goals_{1H} is zero, handle as an edge case (division by zero). If a specific convention is not defined, SHA can be considered undefined or set to a large positive value if Goals_{2H} > 0, or 0 if Goals_{2H} = 0.
- 4. Calculate the ratio of second-half goals to first-half goals: Ratio = Goals_{2H} / Goals_{1H}.
- 5. Subtract 1 from the ratio to obtain the Second Half Acceleration: SHA = Ratio - 1.

## Numeric examples

```json
[
  {
    "setup": "Consider a match where the first half ended 1-0, and the second half ended 2-1 (meaning 2 goals were scored in the second half).",
    "steps": "1. Goals_{1H} = 1 (total goals in 1H).\n2. Goals_{2H} = 2 (total goals in 2H).\n3. Ratio = 2 / 1 = 2.\n4. SHA = 2 - 1 = 1.",
    "expected": "SHA = 1.0. This indicates a 100% acceleration in goal scoring in the second half compared to the first."
  },
  {
    "setup": "Consider a match where the first half ended 2-1, and the second half ended 0-0 (meaning 0 goals were scored in the second half).",
    "steps": "1. Goals_{1H} = 3 (total goals in 1H).\n2. Goals_{2H} = 0 (total goals in 2H).\n3. Ratio = 0 / 3 = 0.\n4. SHA = 0 - 1 = -1.",
    "expected": "SHA = -1.0. This indicates a 100% deceleration in goal scoring in the second half compared to the first."
  },
  {
    "setup": "Consider a match where the first half ended 0-0, and the second half ended 1-1 (meaning 2 goals were scored in the second half).",
    "steps": "1. Goals_{1H} = 0.\n2. Goals_{2H} = 2.\n3. Division by zero occurs. Following a convention to assign a large positive value: SHA = +infinity.",
    "expected": "SHA = +infinity (or undefined, depending on convention). This signifies that all goals occurred in the second half after a goalless first half."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The validity of using global positioning systems to measure metabolic power in team sports", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Impellizzeri FM, Marcora SM", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1139/H10-063", "doi": "10.1139/H10-063", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Fatigue in soccer: a review", "doi": "", "status": "pending_verification"}
- {"title": "Bangsbo J", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s40279-014-0168-0", "doi": "10.1007/s40279-014-0168-0", "status": "pending_verification"}
- {"title": "Modelling football matches and tournaments", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/0377-2217(82)90179-7", "doi": "10.1016/0377-2217(82)90179-7", "status": "pending_verification"}
- {"title": "The dynamics of goal scoring in association football", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00402", "doi": "10.1111/1467-9876.00402", "status": "pending_verification"}
- {"title": "Predicting the outcome of football matches", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H., Salvesen, Ø.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00192", "doi": "10.1111/1467-9876.00192", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{SHA} = \\frac{\\text{Goals}_{2H}}{\\text{Goals}_{1H}} - 1",
    "formula_name": "Second Half Acceleration"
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
      "qwen/qwen3.7-flash": "\\text{sha}=frac{int_{t_{ht}}^{t_{ft}}\\max(0\\nabla_{t}e_{met}(t))\\dt}{t_{2h}}\\timesfrac{t_{1h}}{t_{1h}-\\tau_{fatigue}}",
      "google/gemini-2.5-flash": "\\text{sha}=frac{\\text{goals}_{2h}}{\\text{goals}_{1h}}-1"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "e_met(t)",
        "t_2h",
        "t_ft",
        "t_ht",
        "tau_fatigue"
      ],
      "google/gemini-2.5-flash": [
        "goals_{1h}",
        "goals_{2h}",
        "sha"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s40279-014-0168-0",
        "10.1139/h10-063",
        "authors",
        "bangsboj",
        "doi",
        "fatigueinsoccer:areview",
        "https://cdnsciencepub.com/doi/abs/10.1139/h10-063",
        "https://link.springer.com/article/10.1007/s40279-014-0168-0",
        "impellizzerifmmarcorasm",
        "thevalidityofusingglobalpositioningsystemstomeasuremetabolicpowerinteamsports",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1016/0377-2217(82)90179-7",
        "10.1111/1467-9876.00192",
        "10.1111/1467-9876.00402",
        "authors",
        "doi",
        "https://doi.org/10.1016/0377-2217(82)90179-7",
        "https://doi.org/10.1111/1467-9876.00192",
        "https://doi.org/10.1111/1467-9876.00402",
        "karlisd.ntzoufrasi.",
        "maherm.j.",
        "modellingfootballmatchesandtournaments",
        "predictingtheoutcomeoffootballmatches",
        "rueh.salvesenø.",
        "thedynamicsofgoalscoringinassociationfootball",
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
      "qwen/qwen3.7-flash": "~20.56 W/kg adjusted acceleration index",
      "google/gemini-2.5-flash": "SHA = +infinity (or undefined, depending on convention). This signifies that all goals occurred in the second half after a goalless first half."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


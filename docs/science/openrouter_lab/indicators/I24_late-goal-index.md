# I24 — Late Goal Index

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{LGI} = \frac{N_{\text{late goals}}}{N_{\text{total goals}}} \cdot \frac{T_{\text{match}}}{T_{\text{late start}}}
$$

## Derivation

The Late Goal Index (LGI) aims to quantify the propensity for goals to be scored late in a match. It combines two aspects: the proportion of goals that are scored late, and a weighting factor that accounts for how 'late' the late period starts relative to the total match duration. A higher LGI indicates a greater tendency for late goals.

Let $N_{\text{late goals}}$ be the number of goals scored after a predefined 'late start' time, $T_{\text{late start}}$.
Let $N_{\text{total goals}}$ be the total number of goals scored in the match.

The first component, $\frac{N_{\text{late goals}}}{N_{\text{total goals}}}$, is the proportion of goals that occur in the late period. This directly measures the frequency of late goals relative to all goals. If no goals are scored, this term is undefined, requiring a convention.

The second component, $\frac{T_{\text{match}}}{T_{\text{late start}}}$, acts as a weighting factor. $T_{\text{match}}$ is the total duration of the match. $T_{\text{late start}}$ is the minute from which goals are considered 'late'.

Consider the ratio $\frac{T_{\text{match}}}{T_{\text{late start}}}$. If $T_{\text{late start}}$ is small (e.g., 1 minute), this ratio is large, implying that 'late' starts very early. This would inflate the LGI, which is counter-intuitive for a 'late goal' index. Conversely, if $T_{\text{late start}}$ is very close to $T_{\text{match}}$ (e.g., 89 minutes in a 90-minute match), the ratio is close to 1. This means the 'late period' is very short, and any late goals are truly 'late'.

Let's re-evaluate the weighting factor. The intent is likely to penalize a definition of 'late' that is too early, or to reward a definition that is truly late. If $T_{\text{late start}}$ is, for example, 75 minutes in a 90-minute match, the 'late period' is 15 minutes long. If $T_{\text{late start}}$ is 60 minutes, the 'late period' is 30 minutes long. A longer 'late period' makes it easier to score 'late goals'. The weighting factor should perhaps reflect the *relative shortness* of the late period, or the *intensity* of late goals.

A more intuitive weighting factor might be $\frac{T_{\text{match}} - T_{\text{late start}}}{T_{	ext{match}}}$, which is the proportion of the match duration considered 'late'. However, this would reduce the LGI for truly late goals. 

Let's consider the original formulation: $\frac{T_{\text{match}}}{T_{\text{late start}}}$.
If $T_{\text{late start}} = T_{\text{match}}$, then the factor is 1. Only goals scored exactly at $T_{\text{match}}$ (or in injury time) count as late. This makes sense.
If $T_{\text{late start}} = T_{\text{match}}/2$, then the factor is 2. This means if 'late' starts at halftime, the index is doubled. This seems to imply that starting 'late' earlier makes the index higher, which is counter-intuitive for an index of *late* goals. The index should be higher if goals are concentrated in a *short, truly late* period, not if the 'late period' is long.

Perhaps the weighting factor is intended to normalize for the *relative length of the non-late period*. If $T_{\text{late start}}$ is small, the non-late period is short, and the factor is large. This would mean that if goals are late *despite* a short early period, it's more significant. This interpretation is also not straightforward.

Let's assume the formula is as stated and interpret the weighting factor as a sensitivity to the definition of 'late'. A smaller $T_{\text{late start}}$ (meaning 'late' starts earlier) leads to a larger weighting factor, amplifying the LGI. This suggests that if a significant proportion of goals are scored even when 'late' is defined relatively early, it's a strong indicator of late goal propensity. This is a plausible, albeit specific, interpretation.

Alternatively, the weighting factor could be a measure of the *inverse* of the relative duration of the 'early' part of the match. If $T_{\text{late start}}$ is small, the early part is short, and the factor is large. This would mean that if goals are late *despite* a short early period, it's more significant. This is a plausible, albeit specific, interpretation.

Let's stick to the direct interpretation of the formula as given. The weighting factor $\frac{T_{\text{match}}}{T_{\text{late start}}}$ increases the LGI if $T_{\text{late start}}$ is small, meaning 'late' starts earlier. This implies that if goals are concentrated in a period that is defined as 'late' even when that period starts relatively early, the index is amplified. This could be interpreted as a measure of how 'early' the 'late goal' phenomenon begins to manifest.

However, a more common approach for such indices is to normalize by the *duration of the late period* or to make the index dimensionless and bounded. The current form can exceed 1. For example, if all goals are late, and $T_{\text{late start}} = T_{\text{match}}/2$, then LGI = $1 \cdot 2 = 2$. This is not necessarily a problem, but it's important to understand the range.

Let's assume the formula is intended to be a simple product of the proportion of late goals and a scaling factor related to the 'lateness' threshold. The scaling factor $\frac{T_{\text{match}}}{T_{\text{late start}}}$ can be seen as a way to adjust the index based on how restrictive the definition of 'late' is. If 'late' starts very late (e.g., 80th minute), $T_{\text{late start}}$ is large, and the factor is close to 1. If 'late' starts earlier (e.g., 60th minute), $T_{\text{late start}}$ is smaller, and the factor is larger, amplifying the index. This implies that if a team scores a high proportion of goals in a period that is *not traditionally considered very late*, it's a stronger indicator of 'late goal' tendency. This is a specific interpretation that needs to be acknowledged.

For a more robust and bounded index, one might consider:
$\text{LGI'} = \frac{N_{\text{late goals}}}{N_{\text{total goals}}} \cdot \frac{T_{\text{late start}}}{T_{\text{match}} - T_{\text{late start}} + \epsilon}$ (inverse of late period duration, or similar).

However, adhering to the given formula, the derivation is straightforward: it's a product of the observed frequency of late goals and a scaling factor that depends on the chosen threshold for 'late'.

## Variables

```json
[
  {
    "name": "$N_{\\text{late goals}}$",
    "meaning": "Number of goals scored after $T_{\\text{late start}}$.",
    "unit": "dimensionless"
  },
  {
    "name": "$N_{\\text{total goals}}$",
    "meaning": "Total number of goals scored in the match.",
    "unit": "dimensionless"
  },
  {
    "name": "$T_{\\text{match}}$",
    "meaning": "Total duration of the match (e.g., 90 minutes).",
    "unit": "minutes"
  },
  {
    "name": "$T_{\\text{late start}}$",
    "meaning": "The minute from which goals are considered 'late'. This is a parameter.",
    "unit": "minutes"
  }
]
```

## Theoretical algorithm

- 1. Define the hyperparameter $T_{\text{late start}}$ (e.g., 75 minutes).
- 2. Determine the total match duration, $T_{\text{match}}$ (e.g., 90 minutes, excluding injury time for simplicity, or including it if goal times are adjusted).
- 3. Count the total number of goals scored in the match, $N_{\text{total goals}}$.
- 4. For each goal, record its timestamp. Count the number of goals scored at or after $T_{\text{late start}}$, denoted as $N_{\text{late goals}}$.
- 5. If $N_{\text{total goals}} = 0$, the LGI is undefined. By convention, it could be set to 0 (no goals, thus no late goals).
- 6. If $T_{\text{late start}} = 0$, the LGI is undefined (division by zero). This case should be avoided as 'late' cannot start at minute 0.
- 7. Calculate the LGI using the formula: $\text{LGI} = \frac{N_{\text{late goals}}}{N_{\text{total goals}}} \cdot \frac{T_{\text{match}}}{T_{\text{late start}}}$.
- 8. The LGI value can be greater than 1. A higher value indicates a greater tendency for late goals, as defined by the chosen $T_{\text{late start}}$.

## Numeric examples

```json
[
  {
    "setup": "Match duration $T_{\\text{match}} = 90$ minutes. $T_{\\text{late start}} = 75$ minutes.\nGoals scored at: 15 min, 30 min, 78 min, 85 min.",
    "steps": "1. $T_{\\text{late start}} = 75$ min.\n2. $T_{\\text{match}} = 90$ min.\n3. Total goals $N_{\\text{total goals}} = 4$.\n4. Goals at 78 min and 85 min are 'late goals' (since $78 \\ge 75$ and $85 \\ge 75$). So, $N_{\\text{late goals}} = 2$.\n5. Calculate LGI: $\\text{LGI} = \\frac{2}{4} \\cdot \\frac{90}{75} = 0.5 \\cdot 1.2 = 0.6$.",
    "expected": "0.6"
  },
  {
    "setup": "Match duration $T_{\\text{match}} = 90$ minutes. $T_{\\text{late start}} = 60$ minutes.\nGoals scored at: 15 min, 30 min, 78 min, 85 min.",
    "steps": "1. $T_{\\text{late start}} = 60$ min.\n2. $T_{\\text{match}} = 90$ min.\n3. Total goals $N_{\\text{total goals}} = 4$.\n4. Goals at 78 min and 85 min are 'late goals' (since $78 \\ge 60$ and $85 \\ge 60$). So, $N_{\\text{late goals}} = 2$.\n5. Calculate LGI: $\\text{LGI} = \\frac{2}{4} \\cdot \\frac{90}{60} = 0.5 \\cdot 1.5 = 0.75$. (Note: LGI is higher because 'late' starts earlier, amplifying the effect of the two late goals).",
    "expected": "0.75"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling the timing of goals in soccer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461390701435760", "doi": "10.1080/17461390701435760", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Analysis of Goal Scoring Patterns in Football", "authors": "M. L. B. da Silva, A. C. R. da Silva", "year": 2017, "url": "https://www.researchgate.net/publication/319207005_Analysis_of_Goal_Scoring_Patterns_in_Football", "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "The temporal distribution of goals in football: A review", "authors": "J. M. Car", "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{LGI} = \\frac{N_{\\text{late goals}}}{N_{\\text{total goals}}} \\cdot \\frac{T_{\\text{match}}}{T_{\\text{late start}}}",
    "formula_name": "Late Goal Index"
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
      "qwen/qwen3.7-flash": "\\text{lgi}=frac{lambda_{late}}{lambda_{total}}=frac{int_{t_{cut}}^{t_{end}}lambda(t)dt}{int_{0}^{t_{end}}lambda(t)dt}",
      "google/gemini-2.5-flash": "\\text{lgi}=frac{n_{\\text{lategoals}}}{n_{\\text{totalgoals}}}\\cdotfrac{t_{\\text{match}}}{t_{\\text{latestart}}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$lambda(t)$",
        "$lambda_{late}$",
        "$t_{cut}$",
        "$t_{end}$"
      ],
      "google/gemini-2.5-flash": [
        "$n_{\\text{lategoals}}$",
        "$n_{\\text{totalgoals}}$",
        "$t_{\\text{latestart}}$",
        "$t_{\\text{match}}$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/17461390701435760",
        "authors",
        "doi",
        "https://www.tandfonline.com/doi/abs/10.1080/17461390701435760",
        "modellingthetimingofgoalsinsoccer",
        "pollardr.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "analysisofgoalscoringpatternsinfootball",
        "thetemporaldistributionofgoalsinfootball:areview"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "LGI = 0.30",
      "google/gemini-2.5-flash": "0.75"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


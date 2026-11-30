# I07 — Territorial Dominance

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
D_T = \frac{P_{Att} - P_{Def}}{P_{Total}} \times 100
$$

## Derivation

Territorial Dominance ($D_T$) is an indicator designed to quantify a team's control over the playing area, specifically focusing on how much time or how many actions occur in offensive versus defensive zones. The underlying premise is that a team that spends more time or performs more actions in its attacking third is exerting greater pressure and control over the opponent, and vice versa.

1.  **Attacking Zone Presence/Actions ($P_{Att}$):** This term represents the aggregate measure of a team's activity or presence in the attacking third of the pitch. It could be measured by the number of passes, touches, or time spent in the opponent's half or attacking third. A higher value indicates more offensive pressure.

2.  **Defensive Zone Presence/Actions ($P_{Def}$):** This term represents the aggregate measure of a team's activity or presence in its own defensive third. This could be measured by the number of passes, touches, or time spent in its own half or defensive third. A higher value indicates more defensive play, often under pressure.

3.  **Net Offensive Pressure ($P_{Att} - P_{Def}$):** The difference between attacking and defensive presence/actions provides a net measure of territorial advantage. A positive value indicates more activity in the attacking zone than the defensive zone, suggesting dominance. A negative value suggests the opposite.

4.  **Normalization ($P_{Total}$):** The sum of attacking and defensive presence/actions ($P_{Total} = P_{Att} + P_{Def}$) serves as a normalization factor. This ensures that the index is relative to the total activity considered, making it comparable across matches with different overall tempos or data volumes. It scales the net offensive pressure to a proportion of the total relevant activity.

5.  **Scaling:** The factor of 100 converts the proportion into a percentage, making the index more interpretable. The resulting index ranges from -100% (complete defensive dominance by opponent) to +100% (complete attacking dominance by the team).

## Variables

```json
[
  {
    "name": "$P_{Att}$",
    "meaning": "Measure of a team's presence or actions in the attacking third (e.g., number of passes, touches, or time spent).",
    "unit": "dimensionless (count) or time (s)"
  },
  {
    "name": "$P_{Def}$",
    "meaning": "Measure of a team's presence or actions in its own defensive third (e.g., number of passes, touches, or time spent).",
    "unit": "dimensionless (count) or time (s)"
  },
  {
    "name": "$P_{Total}$",
    "meaning": "Total measure of relevant presence or actions ($P_{Att} + P_{Def}$).",
    "unit": "dimensionless (count) or time (s)"
  },
  {
    "name": "$D_T$",
    "meaning": "Territorial Dominance Index.",
    "unit": "percentage (%)"
  }
]
```

## Theoretical algorithm

- 1. Define the spatial zones for 'attacking third' and 'defensive third' on the pitch.
- 2. Choose a specific metric to quantify 'presence or actions' (e.g., passes, touches, time).
- 3. For the team, collect the total count of the chosen metric occurring in the attacking third ($P_{Att}$) over the observation period (e.g., a match).
- 4. For the same team, collect the total count of the chosen metric occurring in its own defensive third ($P_{Def}$) over the same period.
- 5. Calculate the total relevant presence/actions: $P_{Total} = P_{Att} + P_{Def}$.
- 6. Calculate the Territorial Dominance Index: $D_T = \frac{P_{Att} - P_{Def}}{P_{Total}} \times 100$. If $P_{Total} = 0$, $D_T$ should be defined as 0 or 'N/A'.

## Numeric examples

```json
[
  {
    "setup": "Team B in a match: Passes in Attacking Third ($P_{Att}$) = 250, Passes in Defensive Third ($P_{Def}$) = 100.",
    "steps": "1. Calculate total relevant passes: $P_{Total} = 250 + 100 = 350$.\n2. Calculate Territorial Dominance: $D_T = \\frac{250 - 100}{350} \\times 100 = \\frac{150}{350} \\times 100 \\approx 42.86$.",
    "expected": "The Territorial Dominance for Team B is approximately 42.86%, indicating a significant offensive territorial advantage."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Spatial metrics in soccer: A review of current methods and future directions", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dawson, J., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/15438627.2018.1468678", "doi": "10.1080/15438627.2018.1468678", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Measuring spatial control in team sports", "doi": "", "status": "pending_verification"}
- {"title": "McHale, I.G., Scarf, P.A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664763.2011.585410", "doi": "10.1080/02664763.2011.585410", "status": "pending_verification"}
- {"title": "Data Analytics in Football: An Introduction to the Science of Soccer", "doi": "", "status": "pending_verification"}
- {"title": "Javier M. Buldú, David Sumpter", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-030-50269-2", "doi": "10.1007/978-3-030-50269-2", "status": "pending_verification"}
- {"title": "Quantifying the 'Field Tilt' in Soccer: A Novel Approach to Measuring Territorial Dominance", "doi": "", "status": "pending_verification"}
- {"title": "Luke Bornn, Javier Fernandez, Daniel Link", "doi": "", "status": "pending_verification"}
- {"title": "https://www.researchgate.net/publication/327376045_Quantifying_the_Field_Tilt_in_Soccer_A_Novel_Approach_to_Measuring_Territorial_Dominance", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "D_T = \\frac{P_{Att} - P_{Def}}{P_{Total}} \\times 100",
    "formula_name": "Territorial Dominance"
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
      "qwen/qwen3.7-flash": "$\\text{td}(t)=frac{1}{|\\omega|}sum_{i\\in\\mathcal{t}}\\text{area}\\big(v_i(t)\\big)$",
      "google/gemini-2.5-flash": "d_t=frac{p_{att}-p_{def}}{p_{total}}\\times100"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathcal{t}",
        "\\omega",
        "lambda",
        "v_i(t)"
      ],
      "google/gemini-2.5-flash": [
        "$d_t$",
        "$p_{att}$",
        "$p_{def}$",
        "$p_{total}$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/02664763.2011.585410",
        "10.1080/15438627.2018.1468678",
        "authors",
        "dawsonj.etal.",
        "doi",
        "https://doi.org/10.1080/02664763.2011.585410",
        "https://doi.org/10.1080/15438627.2018.1468678",
        "mchalei.g.scarfp.a.",
        "measuringspatialcontrolinteamsports",
        "spatialmetricsinsoccer:areviewofcurrentmethodsandfuturedirections",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-3-030-50269-2",
        "authors",
        "dataanalyticsinfootball:anintroductiontothescienceofsoccer",
        "doi",
        "https://link.springer.com/book/10.1007/978-3-030-50269-2",
        "https://www.researchgate.net/publication/327376045_quantifying_the_field_tilt_in_soccer_a_novel_approach_to_measuring_territorial_dominance",
        "javierm.buldúdavidsumpter",
        "lukebornnjavierfernandezdaniellink",
        "quantifyingthe'fieldtilt'insoccer:anovelapproachtomeasuringterritorialdominance",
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
      "qwen/qwen3.7-flash": "INTERPRETATION_ONLY",
      "google/gemini-2.5-flash": "STANDARD_SCIENTIFIC"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Unweighted TD ≈ 0.60; Weighted TD ≈ 0.21 (scale-adjusted)",
      "google/gemini-2.5-flash": "The Territorial Dominance for Team B is approximately 42.86%, indicating a significant offensive territorial advantage."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


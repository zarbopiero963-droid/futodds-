# I77 — Pressure Asymmetry

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{Pressure Asymmetry} (t) = \frac{\sum_{i=1}^{N_A(t)} P_{A,i}(t) - \sum_{j=1}^{N_B(t)} P_{B,j}(t)}{\sum_{i=1}^{N_A(t)} P_{A,i}(t) + \sum_{j=1}^{N_B(t)} P_{B,j}(t)}
$$

## Derivation

The concept of 'pressure' in sports analytics, particularly in football (soccer), often refers to the intensity and frequency of offensive or defensive actions exerted by one team against another within a given time frame. It is a proxy for dominance, territorial control, and attacking impetus.

Pressure Asymmetry aims to quantify the imbalance of this pressure between two competing teams, Team A and Team B, at a specific moment in time $t$. The fundamental idea is to aggregate individual pressure events or metrics for each team and then normalize their difference by their sum to produce a bounded indicator.

Let $P_{A,i}(t)$ be the $i$-th pressure event or metric attributed to Team A at time $t$, and $N_A(t)$ be the total number of such events for Team A up to time $t$ (or within a recent window). Similarly, $P_{B,j}(t)$ and $N_B(t)$ are for Team B.

The total pressure exerted by Team A up to time $t$ (or within a window) can be defined as $S_A(t) = \sum_{i=1}^{N_A(t)} P_{A,i}(t)$.
Similarly, for Team B, $S_B(t) = \sum_{j=1}^{N_B(t)} P_{B,j}(t)$.

The difference in pressure is $S_A(t) - S_B(t)$. To normalize this difference and ensure the indicator is bounded between -1 and 1, it is divided by the total combined pressure, $S_A(t) + S_B(t)$. This normalization is common in asymmetry or imbalance metrics, ensuring that the magnitude of the pressure itself does not unduly inflate the asymmetry value, but rather the relative difference.

Thus, the Pressure Asymmetry is derived as:
$$ \text{Pressure Asymmetry} (t) = \frac{S_A(t) - S_B(t)}{S_A(t) + S_B(t)} = \frac{\sum_{i=1}^{N_A(t)} P_{A,i}(t) - \sum_{j=1}^{N_B(t)} P_{B,j}(t)}{\sum_{i=1}^{N_A(t)} P_{A,i}(t) + \sum_{j=1}^{N_B(t)} P_{B,j}(t)} $$

This formulation yields a value in $[-1, 1]$. A value of 1 indicates Team A exerts all pressure, -1 indicates Team B exerts all pressure, and 0 indicates equal pressure. The specific definition of 'pressure event' $P$ is crucial and can vary (e.g., high defensive actions, shots, touches in the final third, expected threat contributions).

## Variables

```json
[
  {
    "name": "$P_{A,i}(t)$",
    "meaning": "Value of the $i$-th pressure event or metric for Team A at time $t$. This could be a binary indicator (1 if event occurred, 0 otherwise) or a weighted value (e.g., expected threat from an action).",
    "unit": "Dimensionless or context-specific unit (e.g., xT, count)"
  },
  {
    "name": "$N_A(t)$",
    "meaning": "Total number of pressure events for Team A considered up to time $t$ (or within a defined rolling window ending at $t$).",
    "unit": "Count"
  },
  {
    "name": "$P_{B,j}(t)$",
    "meaning": "Value of the $j$-th pressure event or metric for Team B at time $t$.",
    "unit": "Dimensionless or context-specific unit (e.g., xT, count)"
  },
  {
    "name": "$N_B(t)$",
    "meaning": "Total number of pressure events for Team B considered up to time $t$ (or within a defined rolling window ending at $t$).",
    "unit": "Count"
  },
  {
    "name": "$S_A(t)$",
    "meaning": "Total aggregated pressure exerted by Team A up to time $t$ (or within the window). $S_A(t) = \\sum_{i=1}^{N_A(t)} P_{A,i}(t)$.",
    "unit": "Dimensionless or context-specific unit (e.g., xT, count)"
  },
  {
    "name": "$S_B(t)$",
    "meaning": "Total aggregated pressure exerted by Team B up to time $t$ (or within the window). $S_B(t) = \\sum_{j=1}^{N_B(t)} P_{B,j}(t)$.",
    "unit": "Dimensionless or context-specific unit (e.g., xT, count)"
  },
  {
    "name": "$t$",
    "meaning": "Current time in the match.",
    "unit": "Minutes or seconds"
  }
]
```

## Theoretical algorithm

- 1. Define 'Pressure Event': Establish a clear definition for what constitutes a pressure event. This could be a specific action (e.g., a tackle in the opponent's half, a shot, a pass into the box) or a composite metric (e.g., expected threat generated).
- 2. Define Weighting Scheme: Assign a numerical value $P_{event}$ to each defined pressure event. This can be a constant (e.g., 1 for each event) or a dynamic value based on the event's context (e.g., xT value of a pass, location of a tackle).
- 3. Select Time Window: Determine the rolling time window $\Delta t$ (e.g., 10 minutes) over which pressure events will be aggregated.
- 4. Data Collection (Live): Continuously collect all relevant event data for both Team A and Team B as the match progresses.
- 5. Aggregate Team Pressure: At each time point $t$ (e.g., every second or every minute), sum the weighted pressure events for Team A ($S_A(t)$) and Team B ($S_B(t)$) that occurred within the window $[t - \Delta t, t]$.
- 6. Calculate Pressure Asymmetry: Apply the formula: $\text{Pressure Asymmetry} (t) = \frac{S_A(t) - S_B(t)}{S_A(t) + S_B(t)}$.
- 7. Handle Edge Cases: If $S_A(t) + S_B(t) = 0$ (no pressure events from either team in the window), the asymmetry is undefined. A common approach is to assign 0 or the last valid value, or to indicate 'no pressure'.
- 8. Output and Visualize: Present the calculated Pressure Asymmetry value, typically as a time series plot, to show the ebb and flow of dominance.

## Numeric examples

```json
[
  {
    "setup": "Consider a 10-minute rolling window. 'Pressure events' are defined as successful passes into the final third, each weighted equally (value = 1).",
    "steps": "At $t=60$ minutes into a match, within the window $[50, 60]$ minutes:\nTeam A had 12 successful passes into the final third. So, $S_A(60) = 12 \\times 1 = 12$.\nTeam B had 6 successful passes into the final third. So, $S_B(60) = 6 \\times 1 = 6$.\n\nCalculate Pressure Asymmetry:\nNumerator: $S_A(60) - S_B(60) = 12 - 6 = 6$.\nDenominator: $S_A(60) + S_B(60) = 12 + 6 = 18$.\n\nPressure Asymmetry $(60) = \\frac{6}{18}$.",
    "expected": "Pressure Asymmetry $(60) = 0.333$ (approximately). This indicates Team A exerted more pressure, specifically 33.3% more relative to the total pressure, within that 10-minute window."
  },
  {
    "setup": "Using the same setup, consider a later point where Team B is dominating.",
    "steps": "At $t=75$ minutes, within the window $[65, 75]$ minutes:\nTeam A had 4 successful passes into the final third. $S_A(75) = 4$.\nTeam B had 16 successful passes into the final third. $S_B(75) = 16$.\n\nCalculate Pressure Asymmetry:\nNumerator: $S_A(75) - S_B(75) = 4 - 16 = -12$.\nDenominator: $S_A(75) + S_B(75) = 4 + 16 = 20$.\n\nPressure Asymmetry $(75) = \\frac{-12}{20}$.",
    "expected": "Pressure Asymmetry $(75) = -0.6$. This indicates Team B exerted significantly more pressure, specifically 60% more relative to the total pressure, within that 10-minute window."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The geometry of soccer: A statistical analysis of passing networks", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Glenn McHale", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/10255842.2011.608258", "doi": "10.1080/10255842.2011.608258", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: A Statistical Method for Measuring Soccer Performance", "doi": "", "status": "pending_verification"}
- {"title": "Ben Davis", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sportsanalytics.com/2014/09/expected-goals-a-statistical-method-for-measuring-soccer-performance/", "doi": "", "status": "pending_verification"}
- {"title": "Quantifying the Impact of Defensive Pressure in Soccer", "doi": "", "status": "pending_verification"}
- {"title": "L. Speiser, J. Van Haaren, J. D. G. van der Zwaan", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/BigData50022.2020.9378036", "doi": "10.1109/BigData50022.2020.9378036", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/9378036", "doi": "", "status": "pending_verification"}
- {"title": "Expected Threat (xT): Forecasting Goal-Scoring Opportunities in Soccer", "doi": "", "status": "pending_verification"}
- {"title": "S. Singh, J. Van Haaren, L. Speiser", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/BigData50022.2020.9378051", "doi": "10.1109/BigData50022.2020.9378051", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/9378051", "doi": "", "status": "pending_verification"}
- {"title": "Valuing Actions in Soccer", "doi": "", "status": "pending_verification"}
- {"title": "J. Van Haaren, L. Speiser", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/BigData.2018.8622415", "doi": "10.1109/BigData.2018.8622415", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/8622415", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{Pressure Asymmetry} (t) = \\frac{\\sum_{i=1}^{N_A(t)} P_{A,i}(t) - \\sum_{j=1}^{N_B(t)} P_{B,j}(t)}{\\sum_{i=1}^{N_A(t)} P_{A,i}(t) + \\sum_{j=1}^{N_B(t)} P_{B,j}(t)}",
    "formula_name": "Pressure Asymmetry"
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
      "qwen/qwen3.7-flash": "\\text{pai}_t=frac{\\mathcal{p}_a(t)-\\mathcal{p}_b(t)}{\\mathcal{p}_a(t)+\\mathcal{p}_b(t)}",
      "google/gemini-2.5-flash": "\\text{pressureasymmetry}(t)=frac{sum_{i=1}^{n_a(t)}p_{ai}(t)-sum_{j=1}^{n_b(t)}p_{bj}(t)}{sum_{i=1}^{n_a(t)}p_{ai}(t)+sum_{j=1}^{n_b(t)}p_{bj}(t)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathcal{p}_a(t)",
        "\\mathcal{p}_b(t)",
        "pai_t"
      ],
      "google/gemini-2.5-flash": [
        "$n_a(t)$",
        "$n_b(t)$",
        "$p_{ai}(t)$",
        "$p_{bj}(t)$",
        "$s_a(t)$",
        "$s_b(t)$",
        "$t$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/10255842.2011.608258",
        "authors",
        "bendavis",
        "doi",
        "expectedgoals:astatisticalmethodformeasuringsoccerperformance",
        "glennmchale",
        "https://doi.org/10.1080/10255842.2011.608258",
        "https://www.sportsanalytics.com/2014/09/expected-goals-a-statistical-method-for-measuring-soccer-performance/",
        "thegeometryofsoccer:astatisticalanalysisofpassingnetworks",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1109/bigdata.2018.8622415",
        "10.1109/bigdata50022.2020.9378036",
        "10.1109/bigdata50022.2020.9378051",
        "authors",
        "doi",
        "expectedthreat(xt):forecastinggoal-scoringopportunitiesinsoccer",
        "https://ieeexplore.ieee.org/document/8622415",
        "https://ieeexplore.ieee.org/document/9378036",
        "https://ieeexplore.ieee.org/document/9378051",
        "j.vanhaarenl.speiser",
        "l.speiserj.vanhaarenj.d.g.vanderzwaan",
        "quantifyingtheimpactofdefensivepressureinsoccer",
        "s.singhj.vanhaarenl.speiser",
        "title",
        "url",
        "valuingactionsinsoccer",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "PAI = 0.6",
      "google/gemini-2.5-flash": "Pressure Asymmetry $(75) = -0.6$. This indicates Team B exerted significantly more pressure, specifically 60% more relative to the total pressure, within that 10-minute window."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


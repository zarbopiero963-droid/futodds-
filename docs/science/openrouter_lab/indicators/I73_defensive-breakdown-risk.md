# I73 — Defensive Breakdown Risk

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{DBR}(t) = \frac{\sum_{i=1}^{N_A(t)} w_i \cdot I(\text{Event}_i \in \text{DefensiveErrorSet})}{\sum_{j=1}^{N_P(t)} w_j \cdot I(\text{Event}_j \in \text{DefensiveActionSet})}
$$

## Derivation

The Defensive Breakdown Risk (DBR) is conceptualized as a weighted ratio of observed defensive errors to total defensive actions within a specified time window or match segment. The underlying premise is that a higher proportion of errors relative to overall defensive engagement indicates an increased susceptibility to conceding goals. \newline\newline 1.  **Define Defensive Events:** Identify a set of discrete events that constitute 'defensive errors' (e.g., missed tackles, poor clearances, positional mistakes leading to chances) and 'defensive actions' (e.g., successful tackles, interceptions, blocks, clearances, defensive headers). \newline 2.  **Assign Weights:** Acknowledge that not all defensive actions or errors are equally impactful. Assign a weight $w_i$ to each event $i$ based on its perceived severity or importance. For instance, a missed tackle in the penalty box might have a higher weight than a poor clearance near the halfway line. Similarly, a goal-saving block might have a higher weight than a routine clearance. \newline 3.  **Aggregate Events:** Sum the weighted errors over a given period $t$. Let $N_A(t)$ be the total number of defensive events (errors or actions) observed up to time $t$. The numerator sums the weights of events classified as defensive errors. \newline 4.  **Aggregate Actions:** Sum the weighted defensive actions over the same period $t$. The denominator sums the weights of all events classified as defensive actions (including errors, as an error is still an action, but often a negative one). Alternatively, the denominator could represent all defensive actions, excluding errors, to represent 'successful' defensive engagement, or all defensive events to represent total defensive involvement. The chosen formulation uses 'DefensiveActionSet' to encompass all relevant defensive events, allowing the numerator to isolate the 'error' subset. \newline 5.  **Form the Ratio:** The ratio of weighted errors to weighted actions provides a normalized measure of breakdown risk. A higher ratio implies a greater propensity for defensive failure given the observed defensive activity.

## Variables

```json
[
  {
    "name": "DBR(t)",
    "meaning": "Defensive Breakdown Risk at time t",
    "unit": "dimensionless"
  },
  {
    "name": "$N_A(t)$",
    "meaning": "Total number of defensive events (errors or actions) observed up to time t",
    "unit": "count"
  },
  {
    "name": "$N_P(t)$",
    "meaning": "Total number of defensive actions observed up to time t",
    "unit": "count"
  },
  {
    "name": "$w_i$",
    "meaning": "Weight assigned to event i, reflecting its importance or severity",
    "unit": "dimensionless"
  },
  {
    "name": "$I(\\text{Condition})$",
    "meaning": "Indicator function, equals 1 if Condition is true, 0 otherwise",
    "unit": "dimensionless"
  },
  {
    "name": "DefensiveErrorSet",
    "meaning": "Set of event types classified as defensive errors (e.g., missed tackle, poor clearance, positional mistake)",
    "unit": "set of event types"
  },
  {
    "name": "DefensiveActionSet",
    "meaning": "Set of event types classified as defensive actions (e.g., tackle, interception, block, clearance)",
    "unit": "set of event types"
  }
]
```

## Theoretical algorithm

- 1. Define the 'DefensiveErrorSet' and 'DefensiveActionSet' based on available event data taxonomies (e.g., Opta, Stats Perform).
- 2. Assign a weight $w_i$ to each potential event type within these sets. This can be done manually by experts or through statistical models (e.g., based on the average xG increase associated with an error, or xG decrease associated with a successful action).
- 3. Select a time window $T$ for analysis (e.g., the last 10 minutes of play).
- 4. Continuously monitor live event data. For each event $i$ occurring within the current time window $T$ ending at time $t$:
-    a. If Event$_i$ is in DefensiveErrorSet, add its weight $w_i$ to a running sum of weighted errors (numerator).
-    b. If Event$_i$ is in DefensiveActionSet, add its weight $w_i$ to a running sum of weighted actions (denominator).
- 5. At regular intervals (e.g., every minute, or after every significant event), calculate DBR(t) using the accumulated weighted sums for the current time window.
- 6. Compare DBR(t) to predefined thresholds to identify high-risk periods. For example, if DBR(t) exceeds a certain threshold, a 'defensive breakdown risk' alert could be triggered.

## Numeric examples

```json
[
  {
    "setup": "Consider a 10-minute live window. DefensiveErrorSet = {Missed Tackle (MT), Poor Clearance (PC)}. DefensiveActionSet = {Tackle (T), Interception (I), Block (B), Clearance (C), Missed Tackle (MT), Poor Clearance (PC)}. Weights: MT=0.8, PC=0.5, T=0.6, I=0.7, B=0.9, C=0.4.",
    "steps": "Events in the window: \n- 65:00: Tackle (T) by Player A ($w=0.6$) \n- 67:30: Poor Clearance (PC) by Player B ($w=0.5$) \n- 69:15: Interception (I) by Player C ($w=0.7$) \n- 71:00: Missed Tackle (MT) by Player D ($w=0.8$) \n- 72:45: Clearance (C) by Player E ($w=0.4$) \n- 74:00: Block (B) by Player F ($w=0.9$)\n\nWeighted Errors (Numerator): PC (0.5) + MT (0.8) = 1.3\nWeighted Actions (Denominator): T (0.6) + PC (0.5) + I (0.7) + MT (0.8) + C (0.4) + B (0.9) = 3.9",
    "expected": "DBR(t) = 1.3 / 3.9 \\approx 0.333"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A spatially aware model for football shot locations", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, C., & Coles, S.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-9876.2010.00725.x", "doi": "10.1111/j.1467-9876.2010.00725.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Expected Threat: A new measure of ball progression and end product", "doi": "", "status": "pending_verification"}
- {"title": "Scott, J., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.3390/sports7090198", "doi": "10.3390/sports7090198", "status": "pending_verification"}
- {"title": "Data-driven defensive analysis in football: A survey", "doi": "", "status": "pending_verification"}
- {"title": "Gudmundsson, J., Horton, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.csda.2017.03.003", "doi": "10.1016/j.csda.2017.03.003", "status": "pending_verification"}
- {"title": "Quantifying the Impact of Defensive Actions in Soccer", "doi": "", "status": "pending_verification"}
- {"title": "Decroos, T., Van Haaren, J., Davis, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/ICDM.2019.00045", "doi": "10.1109/ICDM.2019.00045", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{DBR}(t) = \\frac{\\sum_{i=1}^{N_A(t)} w_i \\cdot I(\\text{Event}_i \\in \\text{DefensiveErrorSet})}{\\sum_{j=1}^{N_P(t)} w_j \\cdot I(\\text{Event}_j \\in \\text{DefensiveActionSet})}",
    "formula_name": "Defensive Breakdown Risk"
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
      "qwen/qwen3.7-flash": "\\mathcal{r}_{\\text{break}}(t)=\\exp(-int_{0}^{t}lambda_{\\text{def}}(\\tau\\mid\\mathbf{s}_{\\tau}\\mathbf{p}_{\\tau})\\d\\tau)",
      "google/gemini-2.5-flash": "\\text{dbr}(t)=frac{sum_{i=1}^{n_a(t)}w_i\\cdoti(\\text{event}_i\\in\\text{defensiveerrorset})}{sum_{j=1}^{n_p(t)}w_j\\cdoti(\\text{event}_j\\in\\text{defensiveactionset})}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathbf{p}$",
        "$\\mathbf{s}$",
        "$\\mathcal{r}_{\\text{break}}$",
        "$lambda_{\\text{def}}$",
        "$t$"
      ],
      "google/gemini-2.5-flash": [
        "$i(\\text{condition})$",
        "$n_a(t)$",
        "$n_p(t)$",
        "$w_i$",
        "dbr(t)",
        "defensiveactionset",
        "defensiveerrorset"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1111/j.1467-9876.2010.00725.x",
        "10.3390/sports7090198",
        "aspatiallyawaremodelforfootballshotlocations",
        "authors",
        "dixonc.&coless.",
        "doi",
        "expectedthreat:anewmeasureofballprogressionandendproduct",
        "https://doi.org/10.1111/j.1467-9876.2010.00725.x",
        "https://doi.org/10.3390/sports7090198",
        "scottj.etal.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1016/j.csda.2017.03.003",
        "10.1109/icdm.2019.00045",
        "authors",
        "data-drivendefensiveanalysisinfootball:asurvey",
        "decroost.vanhaarenj.davisj.",
        "doi",
        "gudmundssonj.hortonm.",
        "https://doi.org/10.1016/j.csda.2017.03.003",
        "https://doi.org/10.1109/icdm.2019.00045",
        "quantifyingtheimpactofdefensiveactionsinsoccer",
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
      "qwen/qwen3.7-flash": "Risk $\\approx 0.59$ indicating high vulnerability.",
      "google/gemini-2.5-flash": "DBR(t) = 1.3 / 3.9 \\approx 0.333"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


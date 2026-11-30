# I61 — Schedule Fatigue Index

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
S_F = \sum_{i=1}^{N} w_i \cdot e^{-\lambda \cdot t_i}
$$

## Derivation

The Schedule Fatigue Index ($S_F$) aims to quantify the cumulative physiological and psychological burden on a team due to its recent match schedule. Unlike the simple Rest Advantage Index, which focuses on the immediate prior match, the Schedule Fatigue Index considers a series of recent matches, acknowledging that fatigue accumulates and dissipates over time. \\ 
The core idea is that the impact of a past match on current fatigue diminishes exponentially with time. More recent matches contribute more significantly to current fatigue. \\ 
Let $N$ be the number of recent matches considered within a look-back window. \\ 
Let $t_i$ be the number of days elapsed since the $i$-th past match. \\ 
Let $w_i$ be a weight associated with the $i$-th past match, representing its intensity or importance. For simplicity, $w_i$ can often be set to 1 for all matches, or adjusted based on match type (e.g., league vs. cup). \\ 
Let $\lambda$ be a decay constant, which determines how quickly the impact of past matches diminishes. A larger $\lambda$ means faster decay. \\ 
The exponential decay function $e^{-\lambda \cdot t_i}$ ensures that matches further in the past contribute less to the current fatigue. The sum aggregates these decaying impacts. \\ 
Thus, the Schedule Fatigue Index is defined as the sum of exponentially decaying contributions from recent matches: $S_F = \sum_{i=1}^{N} w_i \cdot e^{-\lambda \cdot t_i}$. \\ 
A higher $S_F$ value indicates greater cumulative fatigue.

## Variables

```json
[
  {
    "name": "S_F",
    "meaning": "Schedule Fatigue Index",
    "unit": "dimensionless (or arbitrary units)"
  },
  {
    "name": "N",
    "meaning": "Number of recent matches considered in the look-back window",
    "unit": "dimensionless"
  },
  {
    "name": "w_i",
    "meaning": "Weight assigned to the i-th past match (e.g., match intensity, importance)",
    "unit": "dimensionless"
  },
  {
    "name": "t_i",
    "meaning": "Number of days elapsed since the i-th past match",
    "unit": "days"
  },
  {
    "name": "\\lambda",
    "meaning": "Decay constant for fatigue dissipation",
    "unit": "days^{-1}"
  }
]
```

## Theoretical algorithm

- 1. Define the look-back window (e.g., last $N$ matches or matches within the last $X$ days).
- 2. For the team in question, identify all competitive matches played within this window.
- 3. For each identified match $i$, calculate $t_i$, the number of full days elapsed between that match date and the upcoming match date.
- 4. Assign a weight $w_i$ to each match $i$. If no specific weighting scheme is used, set $w_i = 1$ for all matches.
- 5. Choose a decay constant $\lambda$. This is typically determined through empirical analysis or literature review.
- 6. For each match $i$, calculate its contribution to fatigue: $C_i = w_i \cdot e^{-\lambda \cdot t_i}$.
- 7. Sum the contributions of all matches within the window to obtain the Schedule Fatigue Index: $S_F = \sum_{i=1}^{N} C_i$.

## Numeric examples

```json
[
  {
    "setup": "Team X has an upcoming match on 2023-11-01. \\\\ \nRecent matches: \\\\ \n- Match 1: 2023-10-28 (3 days ago) \\\\ \n- Match 2: 2023-10-24 (7 days ago) \\\\ \n- Match 3: 2023-10-20 (11 days ago) \\\\ \nParameters: $\\lambda = 0.2$ days$^{-1}$, $w_i = 1$ for all matches.",
    "steps": "1. For Match 1 ($t_1 = 3$ days): Contribution = $1 \\cdot e^{-0.2 \\cdot 3} = e^{-0.6} \\approx 0.5488$ \\\\ \n2. For Match 2 ($t_2 = 7$ days): Contribution = $1 \\cdot e^{-0.2 \\cdot 7} = e^{-1.4} \\approx 0.2466$ \\\\ \n3. For Match 3 ($t_3 = 11$ days): Contribution = $1 \\cdot e^{-0.2 \\cdot 11} = e^{-2.2} \\approx 0.1108$ \\\\ \n4. Sum contributions: $S_F = 0.5488 + 0.2466 + 0.1108$",
    "expected": "$S_F \\approx 0.9062$. This value represents the cumulative fatigue for Team X based on its recent schedule."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Monitoring athlete workloads: practical recommendations", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Gabbett TJ", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1136/bjsports-2016-096137", "doi": "10.1136/bjsports-2016-096137", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://bjsm.bmj.com/content/50/13/787", "doi": "", "status": "pending_verification"}
- {"title": "The acute:chronic workload ratio for injury prevention", "doi": "", "status": "pending_verification"}
- {"title": "10.1136/bjsports-2015-095000", "doi": "10.1136/bjsports-2015-095000", "status": "pending_verification"}
- {"title": "https://bjsm.bmj.com/content/50/4/203", "doi": "", "status": "pending_verification"}
- {"title": "Modelling the impact of fixture congestion on match performance in elite football", "doi": "", "status": "pending_verification"}
- {"title": "Bradley, Paul S.; Lago-Peñas, Carlos", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02640414.2016.1264842", "doi": "10.1080/02640414.2016.1264842", "status": "pending_verification"}
- {"title": "The effects of fixture congestion on physical performance and injury risk in professional football players", "doi": "", "status": "pending_verification"}
- {"title": "Carling, Christopher; Le Gall, Franck; Dupont, Gregory", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02640414.2014.993374", "doi": "10.1080/02640414.2014.993374", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "S_F = \\sum_{i=1}^{N} w_i \\cdot e^{-\\lambda \\cdot t_i}",
    "formula_name": "Schedule Fatigue Index"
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
      "qwen/qwen3.7-flash": "\\text{sfi}_t=frac{sum_{i=1}^{k}w_i\\cdotd_i}{t_{ref}}+\\beta\\cdot(frac{n_{high\\_intensity}}{n_{total}})",
      "google/gemini-2.5-flash": "s_f=sum_{i=1}^{n}w_i\\cdote^{-lambda\\cdott_i}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\beta",
        "d_i",
        "k",
        "n_high_intensity",
        "n_total",
        "sfi_t",
        "t_ref",
        "w_i"
      ],
      "google/gemini-2.5-flash": [
        "lambda",
        "n",
        "s_f",
        "t_i",
        "w_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1136/bjsports-2015-095000",
        "10.1136/bjsports-2016-096137",
        "authors",
        "doi",
        "gabbetttj",
        "https://bjsm.bmj.com/content/50/13/787",
        "https://bjsm.bmj.com/content/50/4/203",
        "monitoringathleteworkloads:practicalrecommendations",
        "theacute:chronicworkloadratioforinjuryprevention",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1080/02640414.2014.993374",
        "10.1080/02640414.2016.1264842",
        "authors",
        "bradleypauls.lago-peñascarlos",
        "carlingchristopherlegallfranckdupontgregory",
        "doi",
        "https://doi.org/10.1080/02640414.2014.993374",
        "https://doi.org/10.1080/02640414.2016.1264842",
        "modellingtheimpactoffixturecongestiononmatchperformanceinelitefootball",
        "theeffectsoffixturecongestiononphysicalperformanceandinjuryriskinprofessionalfootballplayers",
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
      "qwen/qwen3.7-flash": "SFI Score ≈ 0.706",
      "google/gemini-2.5-flash": "$S_F \\approx 0.9062$. This value represents the cumulative fatigue for Team X based on its recent schedule."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# I60 — Rest Advantage Index

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
R_A = D_H - D_A
$$

## Derivation

The Rest Advantage Index ($R_A$) quantifies the difference in the amount of rest (or recovery time) between two competing teams, typically a home team (H) and an away team (A), prior to a specific match. The fundamental premise is that a team with more rest is likely to perform better due to reduced fatigue and increased recovery.  The simplest and most direct way to express this advantage is as the arithmetic difference between the rest days of the home team and the away team. \\ 
Let $D_H$ be the number of days since the home team's last competitive match. \\ 
Let $D_A$ be the number of days since the away team's last competitive match. \\ 
The Rest Advantage Index, $R_A$, is then defined as the difference: $R_A = D_H - D_A$. \\ 
A positive value indicates a rest advantage for the home team, a negative value indicates a rest advantage for the away team, and a zero value indicates equal rest.

## Variables

```json
[
  {
    "name": "R_A",
    "meaning": "Rest Advantage Index",
    "unit": "days"
  },
  {
    "name": "D_H",
    "meaning": "Number of days since the home team's last competitive match",
    "unit": "days"
  },
  {
    "name": "D_A",
    "meaning": "Number of days since the away team's last competitive match",
    "unit": "days"
  }
]
```

## Theoretical algorithm

- 1. Identify the home team (H) and the away team (A) for the upcoming match.
- 2. Determine the date of the home team's most recent competitive match.
- 3. Calculate the number of full days elapsed between the home team's last match date and the upcoming match date. This is $D_H$.
- 4. Determine the date of the away team's most recent competitive match.
- 5. Calculate the number of full days elapsed between the away team's last match date and the upcoming match date. This is $D_A$.
- 6. Compute the Rest Advantage Index: $R_A = D_H - D_A$.

## Numeric examples

```json
[
  {
    "setup": "Upcoming match: Team H vs Team A on 2023-10-28. Team H's last match was on 2023-10-22. Team A's last match was on 2023-10-25.",
    "steps": "1. Calculate $D_H$: Days between 2023-10-22 and 2023-10-28 is 6 days. So, $D_H = 6$. \n2. Calculate $D_A$: Days between 2023-10-25 and 2023-10-28 is 3 days. So, $D_A = 3$. \n3. Compute $R_A = D_H - D_A = 6 - 3$.",
    "expected": "$R_A = 3$ days. This indicates Team H has a 3-day rest advantage over Team A."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Home advantage in sport: An empirical update", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R., & Wolfson, T.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/0264041031000101878", "doi": "10.1080/0264041031000101878", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The Impact of Rest and Schedule Congestion on Team Performance in Professional Soccer", "doi": "", "status": "pending_verification"}
- {"title": "Lago-Peñas, Carlos; Lago-Ballesteros, Jorge", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02640414.2011.565452", "doi": "10.1080/02640414.2011.565452", "status": "pending_verification"}
- {"title": "Match congestion in elite football: a systematic review", "doi": "", "status": "pending_verification"}
- {"title": "Owen, Adam L.; Dunlop, Greg; Newton, Robert U.; French, Duncan N.; Haff, G. Gregory", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461391.2017.1303494", "doi": "10.1080/17461391.2017.1303494", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\text{RAI}_{ij} = \\alpha \\cdot \\left( \\frac{D_j - D_i}{D_{\\max}} \\right) + \\beta \\cdot \\mathbb{I}(\\text{Bye}_j) - \\gamma \\cdot \\left( \\frac{\\Delta t_{travel}}{t_{ref}} \\right)",
    "formula_name": "Rest Advantage Index (RAI)"
  },
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "R_A = D_H - D_A",
    "formula_name": "Rest Advantage Index"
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
      "qwen/qwen3.7-flash": "\\text{rai}_{ij}=\\alpha\\cdot(frac{d_j-d_i}{d_{\\max}})+\\beta\\cdot\\mathbb{i}(\\text{bye}_j)-\\gamma\\cdot(frac{\\deltat_{travel}}{t_{ref}})",
      "google/gemini-2.5-flash": "r_a=d_h-d_a"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\deltat_{travel}$",
        "$\\mathbb{i}(\\text{bye}_j)$",
        "$d_i$",
        "$d_j$",
        "$d_{\\max}$",
        "$t_{ref}$"
      ],
      "google/gemini-2.5-flash": [
        "d_a",
        "d_h",
        "r_a"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/0264041031000101878",
        "authors",
        "doi",
        "homeadvantageinsport:anempiricalupdate",
        "https://www.tandfonline.com/doi/abs/10.1080/0264041031000101878",
        "pollardr.&wolfsont.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1080/02640414.2011.565452",
        "10.1080/17461391.2017.1303494",
        "authors",
        "doi",
        "https://doi.org/10.1080/02640414.2011.565452",
        "https://doi.org/10.1080/17461391.2017.1303494",
        "lago-peñascarloslago-ballesterosjorge",
        "matchcongestioninelitefootball:asystematicreview",
        "owenadaml.dunlopgregnewtonrobertu.frenchduncann.haffg.gregory",
        "theimpactofrestandschedulecongestiononteamperformanceinprofessionalsoccer",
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
      "qwen/qwen3.7-flash": "0.133",
      "google/gemini-2.5-flash": "$R_A = 3$ days. This indicates Team H has a 3-day rest advantage over Team A."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


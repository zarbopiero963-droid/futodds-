# 121 — Player xG Contribution (PxGC)

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{PxGC}_k = \sum_{s \in S_k} \text{xG}_s + \sum_{a \in A_k} w_a \cdot \text{xG}_a
$$

## Derivation

The Player xG Contribution (PxGC) aims to quantify a player's involvement in generating expected goals (xG) for their team, not just through their own shots but also through their direct contributions to shots taken by teammates. This concept extends the basic xG metric, which only attributes value to the player taking the shot. \\ \\ The first term, $\sum_{s \in S_k} \text{xG}_s$, represents the sum of expected goals from all shots ($S_k$) taken by player $k$. This is the most straightforward component, directly measuring the quality of goal-scoring opportunities player $k$ creates for themselves. \\ \\ The second term, $\sum_{a \in A_k} w_a \cdot \text{xG}_a$, accounts for player $k$'s contribution to shots taken by teammates. Here, $A_k$ is the set of shots where player $k$ provided a direct assist or a key pass leading to a shot. $\text{xG}_a$ is the expected goal value of the shot taken by the teammate. The weight $w_a$ is introduced to reflect the degree of player $k$'s contribution to that specific shot. For a direct assist, $w_a$ might be 1, meaning player $k$ gets full credit for the xG of the resulting shot. For a 'second assist' or a key pass that isn't the final pass, $w_a$ might be a fractional value (e.g., 0.5 or 0.3), acknowledging their role in the build-up without giving full credit. \\ \\ The PxGC thus provides a more holistic view of a player's offensive impact, encompassing both their direct shooting prowess and their ability to create high-quality chances for others. It moves beyond simple goal and assist counts by using the underlying quality of chances.

## Variables

```json
[
  {
    "name": "$\\text{PxGC}_k$",
    "meaning": "Player $k$'s Expected Goals Contribution",
    "unit": "goals"
  },
  {
    "name": "$S_k$",
    "meaning": "Set of all shots taken by player $k$",
    "unit": "dimensionless"
  },
  {
    "name": "$\\text{xG}_s$",
    "meaning": "Expected Goals value of shot $s$ (taken by player $k$)",
    "unit": "goals"
  },
  {
    "name": "$A_k$",
    "meaning": "Set of shots taken by teammates where player $k$ provided a direct assist or key pass",
    "unit": "dimensionless"
  },
  {
    "name": "$\\text{xG}_a$",
    "meaning": "Expected Goals value of shot $a$ (taken by a teammate, assisted by player $k$)",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. For a given player $k$ and a specific match or period, identify all shots taken by player $k$. For each shot $s$, retrieve its associated Expected Goals (xG) value, $\text{xG}_s$. Sum these values to get the player's direct xG from their own shots.
- 2. Identify all shots taken by player $k$'s teammates where player $k$ provided a direct assist (the final pass before the shot). For each such shot $a$, retrieve its associated xG value, $\text{xG}_a$. Assign a weight $w_a$ (typically 1 for direct assists). Sum these weighted values.
- 3. (Optional, for advanced models) Identify all shots taken by player $k$'s teammates where player $k$ provided a 'key pass' or 'second assist' (a pass that directly led to the assist, or a significant pass in the build-up to the shot, but not the final pass). For each such shot $a'$, retrieve its associated xG value, $\text{xG}_{a'}$. Assign a fractional weight $w_{a'}$ (e.g., 0.5 or 0.3) based on the degree of contribution. Sum these weighted values.
- 4. Calculate $\text{PxGC}_k$ by summing the results from steps 1, 2, and 3 (if applicable): $\text{PxGC}_k = \sum_{s \in S_k} \text{xG}_s + \sum_{a \in A_k} w_a \cdot \text{xG}_a$.
- 5. The resulting $\text{PxGC}_k$ represents player $k$'s total expected goal contribution.

## Numeric examples

```json
[
  {
    "setup": "Player K played in a match. \\\\   - Shot 1 (by K): xG = 0.15 \\\\   - Shot 2 (by K): xG = 0.08 \\\\   - Shot 3 (by Teammate A, assisted by K): xG = 0.30, $w_a=1$ (direct assist) \\\\   - Shot 4 (by Teammate B, K made a key pass 2 steps before the shot): xG = 0.20, $w_a=0.5$ (fractional credit for key pass) \\\\   - Shot 5 (by Teammate C, K was not involved in the direct build-up): xG = 0.10",
    "steps": "1. **Direct Shots by K:** \\\\   - Shot 1: 0.15 \\\\   - Shot 2: 0.08 \\\\   - Sum of K's own xG = $0.15 + 0.08 = 0.23$. \\\\ 2. **Assists by K:** \\\\   - Shot 3 (Teammate A): $1 \\cdot 0.30 = 0.30$. \\\\ 3. **Key Passes by K:** \\\\   - Shot 4 (Teammate B): $0.5 \\cdot 0.20 = 0.10$. \\\\ 4. **Total PxGC for K:** Sum of all contributions.",
    "expected": "PxGC$_K = 0.23 + 0.30 + 0.10 = 0.63$ goals."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals and Other Measures of Shot Quality", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Cawley, J., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/13600818.2019.1630858", "doi": "10.1080/13600818.2019.1630858", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals (xG): The story so far", "doi": "", "status": "pending_verification"}
- {"title": "R. L. Spearman", "doi": "", "status": "pending_verification"}
- {"title": "https://www.statsbomb.com/2018/08/expected-goals-xg-the-story-so-far/", "doi": "", "status": "pending_verification"}
- {"title": "Valuing actions in soccer", "doi": "", "status": "pending_verification"}
- {"title": "L. Pappalardo, C. Cintia, A. Ferragina, E. Massucco, P. Pedreschi, D. Giannotti", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10618-019-00632-w", "doi": "10.1007/s10618-019-00632-w", "status": "pending_verification"}
- {"title": "Quantifying the value of individual player actions in soccer", "doi": "", "status": "pending_verification"}
- {"title": "J. Decroos, J. Van Haaren, J. Davis", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/ICDM.2019.00041", "doi": "10.1109/ICDM.2019.00041", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/8969188", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{PxGC}_k = \\sum_{s \\in S_k} \\text{xG}_s + \\sum_{a \\in A_k} w_a \\cdot \\text{xG}_a",
    "formula_name": "Player xG Contribution (PxGC)"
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
      "qwen/qwen3.7-flash": "\\text{xg}_{\\text{player}}=sum_{i=1}^{n}w_i\\cdot\\text{xg}_i",
      "google/gemini-2.5-flash": "\\text{pxgc}_k=sum_{s\\ins_k}\\text{xg}_s+sum_{a\\ina_k}w_a\\cdot\\text{xg}_a"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "n",
        "w_i",
        "xg_i",
        "xg_player"
      ],
      "google/gemini-2.5-flash": [
        "$\\text{pxgc}_k$",
        "$\\text{xg}_a$",
        "$\\text{xg}_s$",
        "$a_k$",
        "$s_k$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/13600818.2019.1630858",
        "authors",
        "cawleyj.etal.",
        "doi",
        "expectedgoalsandothermeasuresofshotquality",
        "https://www.tandfonline.com/doi/full/10.1080/13600818.2019.1630858",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/s10618-019-00632-w",
        "10.1109/icdm.2019.00041",
        "authors",
        "doi",
        "expectedgoals(xg):thestorysofar",
        "https://ieeexplore.ieee.org/document/8969188",
        "https://link.springer.com/article/10.1007/s10618-019-00632-w",
        "https://www.statsbomb.com/2018/08/expected-goals-xg-the-story-so-far/",
        "j.decroosj.vanhaarenj.davis",
        "l.pappalardoc.cintiaa.ferraginae.massuccop.pedreschid.giannotti",
        "quantifyingthevalueofindividualplayeractionsinsoccer",
        "r.l.spearman",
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
      "qwen/qwen3.7-flash": "0.52",
      "google/gemini-2.5-flash": "PxGC$_K = 0.23 + 0.30 + 0.10 = 0.63$ goals."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


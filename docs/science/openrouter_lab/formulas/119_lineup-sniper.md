# 119 — Lineup Sniper

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `INTERPRETATION_ONLY`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{LSM}_k = \sum_{i=1}^{N_k} w_i \cdot S_i
$$

## Derivation

The term 'Lineup Sniper' is not a standard, universally recognized scientific or mathematical model in sports analytics literature. It appears to be a proprietary or informal designation for a method that likely aims to identify key players or assess the impact of specific players within a lineup, potentially focusing on their 'sniping' ability (i.e., goal-scoring or decisive actions). \newline\newline Given the context of 'Lineup Strength Model' (Slot 118), 'Lineup Sniper' is most plausibly an application or a specialized variant of a general lineup strength assessment, with a particular emphasis on offensive impact or the contribution of 'star' players. It could also refer to a method that identifies discrepancies between expected and actual player performance within a lineup, or a model that pinpoints players who are likely to have an outsized impact on the match outcome. \newline\newline Without a specific documented definition, the most robust interpretation is that it is a variant of a weighted sum model, similar to the Lineup Strength Model, but with weights or player strength metrics specifically tailored to emphasize offensive output or the contribution of 'game-changer' players. For instance, the $S_i$ for 'snipers' might be heavily influenced by goals, expected goals (xG), or shots on target, and their $w_i$ might be significantly higher than other players. \newline\newline Therefore, the underlying mathematical structure is likely to be a weighted sum, where the 'sniping' aspect is captured either in the definition of $S_i$ (player strength focused on offensive metrics) or in the assignment of $w_i$ (higher weights for offensive players or those with high 'sniping' potential).

## Variables

```json
[
  {
    "name": "LSM_k",
    "meaning": "Lineup Strength Model score for lineup k (interpreted as 'Sniper' score)",
    "unit": "dimensionless (or arbitrary strength units)"
  },
  {
    "name": "N_k",
    "meaning": "Number of players in lineup k",
    "unit": "dimensionless"
  },
  {
    "name": "w_i",
    "meaning": "Weighting factor for player i, potentially emphasizing offensive impact",
    "unit": "dimensionless"
  },
  {
    "name": "S_i",
    "meaning": "Individual strength rating for player i, potentially focused on offensive metrics (e.g., goals, xG, key passes)",
    "unit": "dimensionless (or arbitrary strength units)"
  }
]
```

## Theoretical algorithm

- 1. For each player $i$ in the potential pool, determine or retrieve their individual offensive strength rating $S_i$. This rating should specifically quantify their 'sniping' ability (e.g., expected goals per 90 minutes, shot conversion rate, key passes leading to shots).
- 2. For each player $i$, assign a weighting factor $w_i$. These weights should be designed to emphasize offensive roles, with higher values for players typically responsible for scoring or creating goals.
- 3. For a given lineup $k$, identify all $N_k$ players selected for that lineup.
- 4. For each player $i$ in lineup $k$, multiply their offensive strength rating $S_i$ by their assigned weighting factor $w_i$.
- 5. Sum these weighted individual offensive strengths for all players in lineup $k$ to obtain the total 'Lineup Sniper' score, $\text{LSM}_k$ (interpreted as offensive lineup strength).

## Numeric examples

```json
[
  {
    "setup": "Consider a simplified lineup of 3 players. Player A (Striker), Player B (Attacking Midfielder), Player C (Defensive Midfielder). We use an offensive strength scale of 0-100, focusing on xG per 90.",
    "steps": "1. Player Offensive Strength Ratings (xG/90 equivalent): $S_A = 0.75$ (high xG), $S_B = 0.40$ (moderate xG), $S_C = 0.05$ (low xG). \n2. Weighting Factors (emphasizing offensive roles): Strikers $w=1.5$, Attacking Midfielders $w=1.2$, Defensive Midfielders $w=0.5$. \n3. Calculate weighted offensive strengths: \n   - Player A: $1.5 \\times 0.75 = 1.125$ \n   - Player B: $1.2 \\times 0.40 = 0.480$ \n   - Player C: $0.5 \\times 0.05 = 0.025$ \n4. Sum for 'Lineup Sniper' score: $1.125 + 0.480 + 0.025 = 1.630$",
    "expected": "The 'Lineup Sniper' score for this lineup is 1.630, indicating its aggregated offensive potential based on individual 'sniping' abilities."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Expected Goals (xG): A New Way of Assessing Shooting Opportunities", "authors": "Sam Green", "year": 2012, "url": "https://www.optasports.com/news/expected-goals-xg-a-new-way-of-assessing-shooting-opportunities/", "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "The Numbers Game: Why Everything You Know About Football Is Wrong", "authors": "Chris Anderson, David Sally", "year": 2013, "doi": "10.1142/9781783263004", "url": "https://doi.org/10.1142/9781783263004", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{LSM}_k = \\sum_{i=1}^{N_k} w_i \\cdot S_i",
    "formula_name": "Lineup Sniper"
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
      "qwen/qwen3.7-flash": "u(t)=\\max_{\\mathbf{s}\\in\\mathcal{s}}[sum_{k=1}^{k}\\omega_k\\cdot\\deltamu_k(\\mathbf{s}t)\\cdote^{-\\eta(t-t)}]\\quad\\text{s.t.}\\quad\\mathbf{c}(\\mathbf{s})\\leq\\mathbf{b}",
      "google/gemini-2.5-flash": "\\text{lsm}_k=sum_{i=1}^{n_k}w_i\\cdots_i"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "c(s)",
        "deltamu_k",
        "eta",
        "s",
        "t",
        "u(t)"
      ],
      "google/gemini-2.5-flash": [
        "lsm_k",
        "n_k",
        "s_i",
        "w_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "google/gemini-2.5-flash": [
        "10.1142/9781783263004",
        "expectedgoals(xg):anewwayofassessingshootingopportunities"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


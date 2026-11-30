# 105 — Substitution Impact Model

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\Delta P_{\text{sub}} = \sum_{j=1}^{N_S} w_j \cdot \left( E_{\text{out}}(P_{\text{in},j}, t_j) - E_{\text{in}}(P_{\text{out},j}, t_j) \right) \cdot \Delta T_j
$$

## Derivation

The Substitution Impact Model quantifies the change in match outcome probabilities or expected values due to a player substitution. Similar to card impacts, substitutions perturb the underlying stochastic process of a football match by altering the on-field player composition. \newline\newline A substitution involves removing one player ($P_{\text{out},j}$) and introducing another ($P_{\text{in},j}$) at time $t_j$. The core assumption is that players have different performance profiles (e.g., offensive contribution, defensive solidity, stamina). Therefore, a substitution changes the aggregate strength of the team. \newline\newline The term $E_{\text{out}}(P_{\text{in},j}, t_j)$ represents the expected contribution of the incoming player $P_{\text{in},j}$ from the time of substitution $t_j$ until the end of the match. This contribution can be measured in terms of expected goals (xG) generated, xG prevented, defensive actions, or other relevant metrics. Similarly, $E_{\text{in}}(P_{\text{out},j}, t_j)$ represents the expected contribution of the outgoing player $P_{\text{out},j}$ for the same remaining duration, had they stayed on the field. \newline\newline The difference $(E_{\text{out}}(P_{\text{in},j}, t_j) - E_{\text{in}}(P_{\text{out},j}, t_j))$ quantifies the net change in expected performance due to the substitution. This difference is then weighted by $w_j$ (e.g., to account for tactical importance or match context) and scaled by $\Delta T_j$, the remaining duration of the match, as the impact is realized over this period. \newline\newline More formally, if we consider a team's expected goal rate $\lambda$ and expected goals conceded rate $\mu$, a substitution can change these rates. Let $\delta \lambda_j$ be the change in expected goal rate and $\delta \mu_j$ be the change in expected goals conceded rate for team $k$ due to substitution $j$. These changes are derived from the difference in player-specific contributions. \newline $\delta \lambda_j = \lambda(P_{\text{in},j}) - \lambda(P_{\text{out},j})$ \newline $\delta \mu_j = \mu(P_{\text{in},j}) - \mu(P_{\text{out},j})$ \newline The total impact on the team's expected goal difference for the remaining time $T_{\text{rem}}$ would be: \newline $\Delta E[GD] = (\delta \lambda_j - \delta \mu_j) \cdot T_{\text{rem}}$. \newline This change in expected goal difference can then be translated into changes in win/draw/loss probabilities using a suitable statistical distribution (e.g., Poisson, Skellam). \newline\newline The model must account for the fact that outgoing players might be fatigued, injured, or underperforming, meaning their 'expected contribution had they stayed on' might be lower than their average full-match contribution.

## Variables

```json
[
  {
    "name": "$\\Delta P_{\\text{sub}}$",
    "meaning": "Total change in a match outcome probability (e.g., win probability) or an expected value (e.g., expected goal difference) due to substitution events.",
    "unit": "dimensionless (probability) or goals (expected goal difference)"
  },
  {
    "name": "$N_S$",
    "meaning": "Total number of substitution events considered.",
    "unit": "dimensionless"
  },
  {
    "name": "$w_j$",
    "meaning": "Weight assigned to the $j$-th substitution event, reflecting its importance or tactical context.",
    "unit": "dimensionless"
  },
  {
    "name": "$E_{\\text{out}}(P_{\\text{in},j}, t_j)$",
    "meaning": "Expected contribution of the incoming player $P_{\\text{in},j}$ from the time of substitution $t_j$ until the end of the match.",
    "unit": "goals (expected goals) or dimensionless (expected win probability contribution)"
  },
  {
    "name": "$E_{\\text{in}}(P_{\\text{out},j}, t_j)$",
    "meaning": "Expected contribution of the outgoing player $P_{\\text{out},j}$ had they remained on the field from time $t_j$ until the end of the match.",
    "unit": "goals (expected goals) or dimensionless (expected win probability contribution)"
  },
  {
    "name": "$P_{\\text{in},j}$",
    "meaning": "The player coming onto the field in the $j$-th substitution.",
    "unit": "N/A"
  },
  {
    "name": "$P_{\\text{out},j}$",
    "meaning": "The player leaving the field in the $j$-th substitution.",
    "unit": "N/A"
  },
  {
    "name": "$t_j$",
    "meaning": "Time of the $j$-th substitution event.",
    "unit": "minutes"
  },
  {
    "name": "$\\Delta T_j$",
    "meaning": "Remaining duration of the match after the $j$-th substitution.",
    "unit": "minutes"
  }
]
```

## Theoretical algorithm

- 1. Establish baseline player performance profiles: For each player, quantify their average offensive and defensive contributions per unit of time (e.g., per 90 minutes) using metrics like xG/90, xA/90, defensive actions/90. These profiles should ideally be context-adjusted (e.g., for opponent strength).
- 2. Estimate expected contribution of incoming player: For the player entering the field ($P_{\text{in},j}$), calculate their expected contribution for the remaining match duration ($\Delta T_j$) based on their performance profile.
- 3. Estimate expected contribution of outgoing player: For the player leaving the field ($P_{\text{out},j}$), estimate their expected contribution had they stayed on for the remaining match duration. This step must account for potential fatigue, injury, or underperformance that might have prompted the substitution (e.g., by applying a fatigue decay factor to their average performance profile).
- 4. Calculate net change in team strength: Determine the difference between the incoming player's expected contribution and the outgoing player's adjusted expected contribution. This yields the net change in offensive and defensive capabilities for the team.
- 5. Translate to match outcome probabilities: Use the net change in team strength (e.g., change in expected goal difference) to perturb the parameters of the underlying match model (e.g., Poisson rates). Re-calculate the probabilities of Home Win, Draw, and Away Win.
- 6. Aggregate impacts: If multiple substitutions occur, sum their individual impacts (potentially with interaction terms if non-linear effects are significant) to get the total change in match outcome probabilities.

## Numeric examples

```json
[
  {
    "setup": "Team A has an xG/90 of 1.5 and xG conceded/90 of 1.0. They make a substitution in the 75th minute (15 minutes remaining). Player Out (PO) has an average xG/90 of 0.2 and xA/90 of 0.1. Player In (PI) has an average xG/90 of 0.3 and xA/90 of 0.15. Assume PO was slightly fatigued, so their expected contribution for the remaining 15 minutes would have been 80% of their average rate. Assume defensive contributions are neutral for this example.",
    "steps": "1. Calculate remaining time: $\\Delta T_j = 15$ minutes = 0.1667 of a full match. \\newline 2. Calculate PI's expected offensive contribution for 15 min: $(0.3 + 0.15) \\times 0.1667 = 0.45 \\times 0.1667 \\approx 0.075$ xG/xA. \\newline 3. Calculate PO's adjusted expected offensive contribution for 15 min: $(0.2 + 0.1) \\times 0.1667 \\times 0.8 = 0.3 \\times 0.1667 \\times 0.8 \\approx 0.04$ xG/xA. \\newline 4. Calculate net change in offensive contribution: $0.075 - 0.04 = 0.035$ xG/xA. \\newline 5. This means Team A's expected offensive output for the remaining 15 minutes increases by 0.035 xG. If we assume this translates directly to a change in their overall xG rate for the remaining period, their new xG rate for the remaining 15 minutes would be their original rate plus this increment. \\newline   Original xG for 15 min: $(1.5 / 90) \\times 15 = 0.25$. \\newline   New xG for 15 min: $0.25 + 0.035 = 0.285$. \\newline 6. Re-evaluate full match xG: If the match was 0-0 at 75 minutes, and the original full match xG was (1.5, 1.0), the new expected goals for Team A for the full match would be approximately $1.5 - 0.25 + 0.285 = 1.535$. Team B's xG remains 1.0. \\newline 7. Map new xG (1.535, 1.0) to probabilities. If original (1.5, 1.0) gave (50%, 30%, 20%), the new (1.535, 1.0) might shift probabilities to (51%, 29%, 20%).",
    "expected": "The win probability for Team A increases by approximately 1% due to the substitution. The total impact $\\Delta P_{\\text{sub}}$ on Team A's win probability is +1%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Quantifying the Impact of Player Substitutions in Soccer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Haug, T.", "doi": "", "status": "pending_verification"}
- {"title": "Fuhl, A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10462-020-09834-5", "doi": "10.1007/s10462-020-09834-5", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Quantifying the Impact of Player Substitutions in Football", "authors": "Decroos, T., Van Haaren, J., & Davis, J.", "year": 2017, "doi": "10.1109/ICDM.2017.10", "url": "https://ieeexplore.ieee.org/document/8215579", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Expected Goals (xG) in Football: A Data-Driven Approach to Assessing Shot Quality", "authors": "Rathke, A.", "year": 2017, "doi": "N/A", "url": "https://www.statsperform.com/resource/expected-goals-xg-in-football-a-data-driven-approach-to-assessing-shot-quality/", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\Delta P_{\\text{sub}} = \\sum_{j=1}^{N_S} w_j \\cdot \\left( E_{\\text{out}}(P_{\\text{in},j}, t_j) - E_{\\text{in}}(P_{\\text{out},j}, t_j) \\right) \\cdot \\Delta T_j",
    "formula_name": "Substitution Impact Model"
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
      "qwen/qwen3.7-flash": "\\delta\\psi_i(t)=sum_{j\\in\\mathcal{n}_{out}}w_{ij}\\cdot(frac{e_j^{new}-e_j^{old}}{sigma_j})\\cdote^{-\\delta(t-t_{sub})}",
      "google/gemini-2.5-flash": "\\deltap_{\\text{sub}}=sum_{j=1}^{n_s}w_j\\cdot(e_{\\text{out}}(p_{\\text{in}j}t_j)-e_{\\text{in}}(p_{\\text{out}j}t_j))\\cdot\\deltat_j"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\delta$",
        "$\\delta\\psi_i(t)$",
        "$e_j^{new}$",
        "$e_j^{old}$",
        "$sigma_j$",
        "$t_{sub}$",
        "$w_{ij}$"
      ],
      "google/gemini-2.5-flash": [
        "$\\deltap_{\\text{sub}}$",
        "$\\deltat_j$",
        "$e_{\\text{in}}(p_{\\text{out}j}t_j)$",
        "$e_{\\text{out}}(p_{\\text{in}j}t_j)$",
        "$n_s$",
        "$p_{\\text{in}j}$",
        "$p_{\\text{out}j}$",
        "$t_j$",
        "$w_j$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10462-020-09834-5",
        "authors",
        "doi",
        "fuhla.",
        "haugt.",
        "https://doi.org/10.1007/s10462-020-09834-5",
        "quantifyingtheimpactofplayersubstitutionsinsoccer",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1109/icdm.2017.10",
        "n/a"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "1.21",
      "google/gemini-2.5-flash": "The win probability for Team A increases by approximately 1% due to the substitution. The total impact $\\Delta P_{\\text{sub}}$ on Team A's win probability is +1%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


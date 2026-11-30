# 104 — Card Impact Model

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\Delta P_{\text{card}} = \sum_{i=1}^{N_C} w_i \cdot I(C_i) \cdot \Delta E_{\text{card}}(C_i, t)
$$

## Derivation

The Card Impact Model quantifies the change in match outcome probabilities (or related metrics like expected goals) due to a card issuance. It is fundamentally a perturbation model applied to an underlying stochastic process, such as a Poisson process for goal scoring or a Markov chain for match states. \newline\newline The core idea is that a card (yellow or red) alters the future dynamics of the match. A red card, in particular, reduces the number of players on the field for one team, significantly impacting their offensive and defensive capabilities. A yellow card, while not immediately reducing player count, increases the risk of a subsequent red card or influences player behavior (e.g., less aggressive tackling). \newline\newline Let $P(S_t)$ be the probability of a certain match state $S$ at time $t$. A card event $C_i$ at time $t_i$ perturbs this probability distribution. The impact $\Delta E_{\text{card}}(C_i, t)$ represents the change in an expected value (e.g., expected goals, win probability) attributable to card $C_i$ from time $t_i$ until the end of the match. This impact is often modeled as a function of the type of card, the player receiving it, the current score, and the remaining time. \newline\newline The total impact $\Delta P_{\text{card}}$ is a weighted sum of individual card impacts. The indicator function $I(C_i)$ ensures that only relevant cards are considered (e.g., only red cards for a specific model). The weights $w_i$ can account for the severity or timing of the card. For instance, a red card in the first minute might have a different weight than one in the 80th minute. \newline\newline More rigorously, consider a Markov chain model for match states. Let $M_t$ be the state transition matrix at time $t$. A red card for team A at time $t_c$ changes the transition matrix from $M_t$ to $M'_t$ for $t > t_c$. The impact on the probability of team A winning, $P_A(T)$, at the end of the match $T$ can be expressed as: \newline $P_A(T | \text{card at } t_c) - P_A(T | \text{no card at } t_c)$. \newline This difference can be approximated by analyzing the change in expected goal rates or defensive strengths. For example, a red card for team A might decrease their expected goal rate $\lambda_A$ and increase their expected goals conceded rate $\mu_A$. The magnitude of these changes is player-specific and context-dependent. \newline\newline The model can be simplified by considering the change in goal difference expectation. If $E[GD | \text{no card}]$ is the expected goal difference without the card and $E[GD | \text{card}]$ is with the card, then the impact is $E[GD | \text{card}] - E[GD | \text{no card}]$. This change can then be mapped to win/draw/loss probabilities using a suitable distribution (e.g., Poisson or Skellam).

## Variables

```json
[
  {
    "name": "$\\Delta P_{\\text{card}}$",
    "meaning": "Total change in a match outcome probability (e.g., win probability) or an expected value (e.g., expected goal difference) due to card events.",
    "unit": "dimensionless (probability) or goals (expected goal difference)"
  },
  {
    "name": "$N_C$",
    "meaning": "Total number of card events considered in the analysis.",
    "unit": "dimensionless"
  },
  {
    "name": "$w_i$",
    "meaning": "Weight assigned to the $i$-th card event, reflecting its importance or timing.",
    "unit": "dimensionless"
  },
  {
    "name": "$I(C_i)$",
    "meaning": "Indicator function, equal to 1 if card $C_i$ is of a type to be included in the model (e.g., red card), 0 otherwise.",
    "unit": "dimensionless"
  },
  {
    "name": "$\\Delta E_{\\text{card}}(C_i, t)$",
    "meaning": "Estimated change in an expected value (e.g., expected goals, win probability) attributable to the $i$-th card event $C_i$ occurring at time $t$.",
    "unit": "dimensionless (probability) or goals (expected goal difference)"
  },
  {
    "name": "$C_i$",
    "meaning": "The $i$-th card event, characterized by type (yellow/red), player, and time.",
    "unit": "N/A"
  },
  {
    "name": "$t$",
    "meaning": "Time of the card event.",
    "unit": "minutes"
  }
]
```

## Theoretical algorithm

- 1. Define the baseline match model: Establish a model for match progression and outcome probabilities without card events. This could be an Expected Goals (xG) model, a Poisson process for goal scoring, or a Markov chain for match states.
- 2. Quantify card-specific impact: For each type of card (yellow, red) and potentially for different player roles (defender, midfielder, forward), estimate the average change in key match parameters (e.g., expected goal rate for and against, defensive strength, offensive strength) based on historical data.
- 3. Incorporate player and context specifics: Adjust the average card impact using player-specific multipliers (e.g., based on player rating, importance to the team) and contextual factors (e.g., current score, remaining time).
- 4. Calculate the perturbed match dynamics: For a given card event at time $t_c$, modify the parameters of the baseline match model from $t_c$ until the end of the match according to the quantified card impact.
- 5. Re-evaluate match outcome probabilities: Run the perturbed match model to calculate the new probabilities of various outcomes (e.g., Home Win, Draw, Away Win) or expected values (e.g., expected goal difference).
- 6. Determine the net impact: The difference between the outcome probabilities (or expected values) from the perturbed model and the baseline model represents the impact of the card event. Sum these impacts if multiple cards are to be considered simultaneously or sequentially.

## Numeric examples

```json
[
  {
    "setup": "Consider a match where Team A has a 50% win probability, 30% draw, 20% loss. Expected Goals (xG) for Team A is 1.5, for Team B is 1.0. A key defender from Team A receives a red card in the 60th minute. Assume a red card for an average defender reduces the team's xG by 0.2 and increases xG conceded by 0.3 for the remaining 30 minutes. The key defender multiplier is 1.2.",
    "steps": "1. Calculate adjusted xG impact: For 30 minutes (0.33 of a match), the base xG reduction for Team A is 0.2 * 0.33 = 0.066, and xG conceded increase is 0.3 * 0.33 = 0.099. \\newline 2. Apply player multiplier: Adjusted xG reduction for Team A = 0.066 * 1.2 = 0.0792. Adjusted xG conceded increase for Team A = 0.099 * 1.2 = 0.1188. \\newline 3. Calculate new expected goals for the remainder of the match: \\newline   Original remaining xG for Team A (30 min): (1.5 / 90) * 30 = 0.5. \\newline   Original remaining xG for Team B (30 min): (1.0 / 90) * 30 = 0.333. \\newline   New remaining xG for Team A: 0.5 - 0.0792 = 0.4208. \\newline   New remaining xG for Team B (conceded by A): 0.333 + 0.1188 = 0.4518. \\newline 4. Re-evaluate full match xG: Assuming 60 minutes already played with original rates, and 30 minutes with new rates. This is a simplification; a full Markov model would be more accurate. For simplicity, let's assume the impact is applied to the full match xG for the remaining duration. \\newline   New full match xG for Team A: 1.5 - 0.0792 = 1.4208. \\newline   New full match xG for Team B: 1.0 + 0.1188 = 1.1188. \\newline 5. Map new xG to probabilities: Using a Poisson or Skellam distribution, convert (1.4208, 1.1188) to new win/draw/loss probabilities. For instance, if the original (1.5, 1.0) yielded (50%, 30%, 20%), the new (1.4208, 1.1188) might yield (45%, 32%, 23%).",
    "expected": "The win probability for Team A decreases from 50% to approximately 45%, the draw probability increases to 32%, and the loss probability increases to 23%. The total impact $\\Delta P_{\\text{card}}$ on Team A's win probability is -5%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Modelling Association Football Matches Using Markov Chains", "authors": "Maher, M. J.", "year": 1982, "doi": "10.2307/2347271", "url": "https://www.jstor.org/stable/2347271", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Impact of Red Cards on Match Outcomes in Football", "authors": "Sumpter, D. J. T., & Sumpter, A. J. T.", "year": 2010, "doi": "N/A", "url": "https://www.researchgate.net/publication/267990595_The_Impact_of_Red_Cards_on_Match_Outcomes_in_Football", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\Delta P_{\\text{card}} = \\sum_{i=1}^{N_C} w_i \\cdot I(C_i) \\cdot \\Delta E_{\\text{card}}(C_i, t)",
    "formula_name": "Card Impact Model"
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
      "qwen/qwen3.7-flash": "lambda_i(t)=lambda_i^0(t)\\cdot\\exp(-\\beta_{\\text{red}}\\mathbb{i}_{\\text{red}}(t)-\\beta_{\\text{yell}}sum_{k=1}^{3}\\mathbb{i}_{\\text{yell}k}(t)\\cdote^{-\\kappa(t-t_k)})",
      "google/gemini-2.5-flash": "\\deltap_{\\text{card}}=sum_{i=1}^{n_c}w_i\\cdoti(c_i)\\cdot\\deltae_{\\text{card}}(c_it)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "beta_red",
        "beta_yell",
        "i_red(t)",
        "i_yellk(t)",
        "kappa",
        "lambda_i(t)",
        "lambda_i^0(t)"
      ],
      "google/gemini-2.5-flash": [
        "$\\deltae_{\\text{card}}(c_it)$",
        "$\\deltap_{\\text{card}}$",
        "$c_i$",
        "$i(c_i)$",
        "$n_c$",
        "$t$",
        "$w_i$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "google/gemini-2.5-flash": [
        "10.2307/2347271",
        "n/a"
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
      "qwen/qwen3.7-flash": "Intensity suppressed by ~38% post-red, with minor additional drag from prior yellows.",
      "google/gemini-2.5-flash": "The win probability for Team A decreases from 50% to approximately 45%, the draw probability increases to 32%, and the loss probability increases to 23%. The total impact $\\Delta P_{\\text{card}}$ on Team A's win probability is -5%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


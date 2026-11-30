# 88 — Live Markov Model

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\mathbf{P}_{t+\Delta t} = \mathbf{P}_t \mathbf{T}(\text{current_score}, \text{time_elapsed}, \text{team_strengths}, \text{live_events})
$$

## Derivation

The 'Live Markov Model' is an extension of the standard Markov Chain Match-State model, specifically adapted for real-time application during a live match. The fundamental principle remains the same: predicting future match states based on the current state. However, the key difference lies in the dynamic nature of the transition probability matrix $\mathbf{T}$. Instead of a single, static $\mathbf{T}$ for the entire match, a live model typically employs a time-inhomogeneous Markov chain, where the transition probabilities are updated or re-estimated at each time step or upon significant match events. \n\nThe core equation $\mathbf{P}_{t+\Delta t} = \mathbf{P}_t \mathbf{T}$ still holds, but $\mathbf{T}$ is now a function of various live parameters. This addresses a major limitation of the basic Markov chain: the assumption of stationary transition probabilities. In a live football match, the probability of a goal or a score change is not constant; it depends on the current score, the time remaining, the relative strengths of the teams, and crucially, on real-time events like red cards, penalties, substitutions, or periods of sustained pressure. \n\nLet $\mathbf{T}(\cdot)$ denote a transition matrix that is dynamically calculated or selected based on the current context. This context includes: \n*   **Current Score:** The actual scoreline at time $t$. This directly determines the current state $s_i$. \n*   **Time Elapsed/Remaining:** Goal-scoring rates are known to vary throughout a match. For example, rates might be higher towards the end of halves. \n*   **Team Strengths:** Pre-match ratings of team attacking and defensive capabilities. \n*   **Live Events/Match Flow:** Real-time data such as shots on target, corners, possession, dangerous attacks, red cards, penalties, or even subjective measures of 'pressure'. These events can significantly alter the immediate future probabilities. \n\nThe derivation involves: \n1.  **Defining Dynamic Goal Rates:** Instead of fixed probabilities, goal-scoring rates (e.g., $\lambda_A$ for Team A, $\lambda_B$ for Team B) are modeled as functions of the live context. For instance, $\lambda_A(t, \text{score}, \text{events})$. These rates are often assumed to follow Poisson processes for goal events within small time intervals. \n2.  **Calculating Conditional Transition Probabilities:** For a small time interval $\Delta t$, the probability of Team A scoring is approximately $\lambda_A \Delta t$, Team B scoring is $\lambda_B \Delta t$, and no goal is $1 - (\lambda_A + \lambda_B) \Delta t$ (assuming $\Delta t$ is small enough that simultaneous goals are negligible). These probabilities form the elements of $\mathbf{T}$ for the current time step. \n3.  **Updating State Vector:** The probability distribution over future states is then updated using the dynamically calculated $\mathbf{T}$ for the current time step. \n\nThis approach allows the model to adapt to the unfolding narrative of the match, providing more realistic and responsive predictions.

## Variables

```json
[
  {
    "name": "$P_t(s_i)$",
    "meaning": "Probability of the match being in state $s_i$ at time $t$",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathbf{P}_t$",
    "meaning": "Row vector representing the probability distribution over all possible match states at time $t$",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathbf{T}(\\cdot)$",
    "meaning": "Transition probability matrix, dynamically calculated based on current match context",
    "unit": "dimensionless"
  },
  {
    "name": "$\\Delta t$",
    "meaning": "Duration of the time step for which transitions are calculated",
    "unit": "minutes or seconds"
  },
  {
    "name": "current_score",
    "meaning": "The actual scoreline at time $t$",
    "unit": "N/A"
  },
  {
    "name": "time_elapsed",
    "meaning": "Minutes played since the start of the match",
    "unit": "minutes"
  },
  {
    "name": "team_strengths",
    "meaning": "Pre-match or dynamically updated ratings for team attacking and defensive capabilities",
    "unit": "N/A (e.g., ELO points, arbitrary units)"
  },
  {
    "name": "live_events",
    "meaning": "Vector or set of real-time match events (e.g., shots, corners, red cards, penalties)",
    "unit": "N/A"
  },
  {
    "name": "$\\lambda_A, \\lambda_B$",
    "meaning": "Instantaneous goal-scoring rates for Team A and Team B, respectively",
    "unit": "goals/minute"
  }
]
```

## Theoretical algorithm

- 1. Initialize the match state: Set the current score to (0-0) and time elapsed to 0. The initial probability vector $\mathbf{P}_0$ is $[1, 0, \dots, 0]$ (assuming $s_1$ is (0-0)).
- 2. At each time step $t$ (e.g., every minute or every 30 seconds) or upon a significant live event:
- 3. Observe the current match context: This includes the current score, time elapsed, and any relevant live events (e.g., a shot on target, a red card, a penalty).
- 4. Estimate the instantaneous goal-scoring rates: Using pre-trained statistical models (e.g., Poisson regression), calculate the current expected goal rates for Team A ($\lambda_A$) and Team B ($\lambda_B$) based on the observed context. These models are typically trained on historical data that links match context to goal occurrences.
- 5. Construct the dynamic transition matrix $\mathbf{T}_t$: For the current time step $\Delta t$, calculate the probabilities of score changes (e.g., Team A scores, Team B scores, no goal) using the estimated rates $\lambda_A$ and $\lambda_B$. For example, $P(\text{A scores}) \approx \lambda_A \Delta t$, $P(\text{B scores}) \approx \lambda_B \Delta t$, $P(\text{no goal}) \approx 1 - (\lambda_A + \lambda_B) \Delta t$. Populate $\mathbf{T}_t$ with these probabilities for all relevant state transitions.
- 6. Update the state probability vector: Multiply the previous state probability vector $\mathbf{P}_t$ by the current dynamic transition matrix $\mathbf{T}_t$ to get $\mathbf{P}_{t+\Delta t}$: $\mathbf{P}_{t+\Delta t} = \mathbf{P}_t \mathbf{T}_t$. If a goal has just occurred, the current state becomes deterministic (e.g., if the score was 0-0 and Team A scored, the current state is 1-0, and $\mathbf{P}_t$ is reset to reflect this certainty).
- 7. Aggregate probabilities: From $\mathbf{P}_{t+\Delta t}$, calculate the probabilities of various match outcomes (e.g., Team A wins, Draw, Team B wins) by summing the probabilities of all states corresponding to that outcome for the remainder of the match (e.g., by projecting $\mathbf{P}_{t+\Delta t}$ to the end of the match using future $\mathbf{T}$ matrices).
- 8. Repeat steps 2-7 until the end of the match.

## Numeric examples

```json
[
  {
    "setup": "A live match is at 60 minutes, score is (1-0) for Team A. A penalty has just been awarded to Team B. Time step $\\Delta t = 1$ minute. \\nPre-match goal rates (per minute) for Team A and B were $\\lambda_A^{pre} = 0.015$, $\\lambda_B^{pre} = 0.010$. \\nModel for penalty impact: A penalty increases the scoring rate for the penalty-taking team by a factor of 10 for the next minute, and the opponent's rate is halved for the next minute (simplified for example).",
    "steps": "1. **Current State:** Score (1-0), Time 60 min. $\\mathbf{P}_{60} = [0, \\dots, 1, \\dots, 0]$ where 1 is at the index for (1-0). \\n2. **Live Event:** Penalty awarded to Team B. \\n3. **Estimate Dynamic Goal Rates for next minute (60-61 min):** \\n   $\\lambda_A^{live} = \\lambda_A^{pre} / 2 = 0.015 / 2 = 0.0075$ goals/min. \\n   $\\lambda_B^{live} = \\lambda_B^{pre} \\times 10 = 0.010 \\times 10 = 0.100$ goals/min. \\n4. **Construct Dynamic Transition Matrix $\\mathbf{T}_{60}$ for $\\Delta t = 1$ min:** \\n   Probabilities for the next minute, starting from (1-0): \\n   $P(\\text{A scores}) \\approx \\lambda_A^{live} \\Delta t = 0.0075 \\times 1 = 0.0075$ \\n   $P(\\text{B scores}) \\approx \\lambda_B^{live} \\Delta t = 0.100 \\times 1 = 0.100$ \\n   $P(\\text{no goal}) \\approx 1 - (0.0075 + 0.100) = 1 - 0.1075 = 0.8925$ \\n   \\n   The relevant part of $\\mathbf{T}_{60}$ for the current state (1-0) would be: \\n   - Transition from (1-0) to (2-0) (A scores): $0.0075$ \\n   - Transition from (1-0) to (1-1) (B scores): $0.100$ \\n   - Transition from (1-0) to (1-0) (no goal): $0.8925$ \\n   (Other transitions from (1-0) to other states are assumed negligible for this $\\Delta t$ and simplified example). \\n5. **Update State Probability Vector $\\mathbf{P}_{61}$:** \\n   If the current state is deterministically (1-0), then $\\mathbf{P}_{61}$ will reflect these probabilities directly: \\n   $P_{61}(2-0) = 0.0075$ \\n   $P_{61}(1-1) = 0.100$ \\n   $P_{61}(1-0) = 0.8925$ \\n   All other states have 0 probability at this immediate next step.",
    "expected": "After 1 minute (at 61 minutes), the probability of the score being (1-1) (Team B scoring the penalty) is 10.0%, (2-0) is 0.75%, and (1-0) (no goal) is 89.25%. This shows a significant increase in the probability of Team B scoring due to the penalty, compared to pre-match expectations."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "A dynamic model for forecasting football match results during play", "authors": "Dixon, M. J., & Robinson, M. E.", "year": 1997, "doi": "10.1007/BF02769446", "url": "https://doi.org/10.1007/BF02769446", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling in-play football using a bivariate Poisson distribution with dynamic updates", "authors": "McHale, I. G., & Davies, G. A.", "year": 2007, "doi": "10.1080/02664760701265882", "url": "https://doi.org/10.1080/02664760701265882", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Dynamic modelling of football matches using a time-varying Poisson process", "authors": "O'Malley, M. J., & McHale, I. G.", "year": 2015, "doi": "10.1080/02664763.2014.990479", "url": "https://doi.org/10.1080/02664763.2014.990479", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\mathbf{P}_{t+\\Delta t} = \\mathbf{P}_t \\mathbf{T}(\\text{current_score}, \\text{time_elapsed}, \\text{team_strengths}, \\text{live_events})",
    "formula_name": "Live Markov Model"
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
      "qwen/qwen3.7-flash": "\\pi_t(\\boldsymbol{\\theta})\\propto[\\prod_{k=1}^{n_t}lambda_{s_k}(t_k|\\boldsymbol{\\theta})]\\exp(-int_0^tlambda(u|\\boldsymbol{\\theta})du)\\pi_0(\\boldsymbol{\\theta})",
      "google/gemini-2.5-flash": "\\mathbf{p}_{t+\\deltat}=\\mathbf{p}_t\\mathbf{t}(\\text{current_score}\\text{time_elapsed}\\text{team_strengths}\\text{live_events})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\boldsymbol{\\theta}",
        "\\pi_0(\\boldsymbol{\\theta})",
        "lambda(u|\\boldsymbol{\\theta})",
        "n_t"
      ],
      "google/gemini-2.5-flash": [
        "$\\deltat$",
        "$\\mathbf{p}_t$",
        "$\\mathbf{t}(\\cdot)$",
        "$lambda_alambda_b$",
        "$p_t(s_i)$",
        "current_score",
        "live_events",
        "team_strengths",
        "time_elapsed"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "google/gemini-2.5-flash": [
        "10.1007/bf02769446",
        "10.1080/02664760701265882",
        "10.1080/02664763.2014.990479"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


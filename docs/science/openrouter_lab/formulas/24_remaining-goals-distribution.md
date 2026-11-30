# 24 — Remaining Goals Distribution

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P(S_H' = h', S_A' = a' | t, S_H(t), S_A(t)) &= P(S_H' = h' | \lambda_H', t_{rem}) \cdot P(S_A' = a' | \lambda_A', t_{rem}) \\ &= \frac{e^{-\lambda_H' t_{rem}} (\lambda_H' t_{rem})^{h'}}{h'!} \cdot \frac{e^{-\lambda_A' t_{rem}} (\lambda_A' t_{rem})^{a'}}{a'!} \end{aligned}
$$

## Derivation

The 'Remaining Goals Distribution' model extends the fundamental Poisson process assumption to a dynamic, in-play scenario. Instead of predicting the total goals for a full match, it predicts the number of goals that will be scored from a given point in time $t$ until the end of the match. \\ \\ 1.  **Poisson Process for Goal Scoring:** We assume that goal scoring for each team continues to follow a Poisson process, but now over a remaining time interval. The rate parameters $\lambda_H$ and $\lambda_A$ might be adjusted based on the current match state (e.g., current score, time elapsed). Let's denote these adjusted rates as $\lambda_H'$ and $\lambda_A'$. \\ \\ 2.  **Remaining Time:** Let $T_{total}$ be the total duration of a match (e.g., 90 minutes plus injury time). If the current time is $t$, then the remaining time is $t_{rem} = T_{total} - t$. \\ \\ 3.  **Expected Goals in Remaining Time:** For a Poisson process with rate $\lambda'$ over a time interval $t_{rem}$, the expected number of events (goals) is $\lambda' \cdot t_{rem}$. This product becomes the new mean parameter for the Poisson distribution for the remaining goals. \\ \\ 4.  **Probability of Remaining Goals:** Let $S_H'$ be the number of goals the home team scores in the remaining time, and $S_A'$ be the number of goals the away team scores in the remaining time. Assuming independence between teams' remaining goals, the joint probability is: \\ $P(S_H' = h', S_A' = a' | t, S_H(t), S_A(t)) = P(S_H' = h' | \lambda_H', t_{rem}) \cdot P(S_A' = a' | \lambda_A', t_{rem})$ \\ \\ 5.  **Poisson PMF Application:** Applying the Poisson probability mass function for each team's remaining goals: \\ $P(S_H' = h' | \lambda_H', t_{rem}) = \frac{e^{-(\lambda_H' t_{rem})} (\lambda_H' t_{rem})^{h'}}{h'!}$ \\ $P(S_A' = a' | \lambda_A', t_{rem}) = \frac{e^{-(\lambda_A' t_{rem})} (\lambda_A' t_{rem})^{a'}}{a'!}$ \\ \\ Combining these gives the final equation. The current score $S_H(t), S_A(t)$ is used to inform the adjusted rates $\lambda_H', \lambda_A'$, but does not directly enter the Poisson PMF for *remaining* goals, only indirectly through the rate adjustment. The total final score would then be $(S_H(t) + h', S_A(t) + a')$.

## Variables

```json
[
  {
    "name": "$S_H'$",
    "meaning": "Number of goals scored by the home team in the remaining time",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$S_A'$",
    "meaning": "Number of goals scored by the away team in the remaining time",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$h'$",
    "meaning": "Specific number of remaining goals for the home team",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$a'$",
    "meaning": "Specific number of remaining goals for the away team",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$t$",
    "meaning": "Current time elapsed in the match",
    "unit": "minutes"
  },
  {
    "name": "$S_H(t)$",
    "meaning": "Current score of the home team at time $t$",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$S_A(t)$",
    "meaning": "Current score of the away team at time $t$",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$t_{rem}$",
    "meaning": "Remaining time in the match ($T_{total} - t$)",
    "unit": "minutes"
  },
  {
    "name": "$P(S_H' = h', S_A' = a' | t, S_H(t), S_A(t))$",
    "meaning": "Joint probability of $h'$ and $a'$ remaining goals given current match state",
    "unit": "dimensionless (probability)"
  }
]
```

## Theoretical algorithm

- 1.  **Establish Base Goal Rates:** Start with pre-match estimated average goal rates for each team per minute, derived from historical data (e.g., $\lambda_{H,base}, \lambda_{A,base}$). These are typically total match rates divided by $T_{total}$.
- 2.  **Determine Current Match State:** Identify the current time $t$, the current score $(S_H(t), S_A(t))$, and any other relevant in-play events (e.g., red cards, injuries).
- 3.  **Calculate Remaining Time:** $t_{rem} = T_{total} - t$. Ensure $t_{rem} \ge 0$.
- 4.  **Adjust Goal Rates ($\lambda_H', \lambda_A'$):** Apply dynamic adjustments to the base rates based on the current match state. This is a critical step and can involve:
    *   **Score Effects:** A team that is trailing might increase its attacking intensity, while a team that is leading might become more defensive. These effects can be modeled as multiplicative factors on the base $\lambda$ values.
    *   **Time Effects:** Goal rates might change as the match progresses (e.g., higher intensity in the last 15 minutes).
    *   **Player Events:** Red cards significantly alter team strength and should lead to substantial adjustments in $\lambda$ values.
    *   **Fatigue/Momentum:** More complex models might incorporate these factors.
- 5.  **Calculate Expected Remaining Goals:** For each team, calculate the expected number of goals in the remaining time: $\mu_H' = \lambda_H' \cdot t_{rem}$ and $\mu_A' = \lambda_A' \cdot t_{rem}$.
- 6.  **Calculate Remaining Goal Probabilities:** For a range of possible remaining goals $h'$ and $a'$ (e.g., 0 to 5), calculate the Poisson probability for each team: $P(S_H' = h' | \mu_H') = \frac{e^{-\mu_H'} (\mu_H')^{h'}}{h'!}$ and $P(S_A' = a' | \mu_A') = \frac{e^{-\mu_A'} (\mu_A')^{a'}}{a'!}$.
- 7.  **Calculate Joint Remaining Score Probabilities:** Multiply the individual probabilities for each pair $(h', a')$: $P(S_H' = h', S_A' = a') = P(S_H' = h' | \mu_H') \cdot P(S_A' = a' | \mu_A')$.
- 8.  **Derive Final Score Probabilities (Optional):** If interested in final score probabilities, sum the current score with the remaining goals: Final Score = $(S_H(t) + h', S_A(t) + a')$. Sum probabilities for identical final scores if multiple $(h', a')$ pairs lead to the same final score.

## Numeric examples

```json
[
  {
    "setup": "A match is at 75 minutes (out of 95 total minutes expected, including injury time). The current score is Home 1 - Away 0. The pre-match base goal rates per minute were $\\lambda_{H,base} = 1.5/95 \\approx 0.0158$ and $\\lambda_{A,base} = 0.8/95 \\approx 0.0084$. Due to the home team leading and the late stage, we apply score effect adjustments: home team's rate is reduced by 10% (defensive posture), away team's rate is increased by 20% (attacking urgency).",
    "steps": "1.  **Current Time:** $t = 75$ minutes.\n2.  **Total Match Time:** $T_{total} = 95$ minutes.\n3.  **Remaining Time:** $t_{rem} = 95 - 75 = 20$ minutes.\n4.  **Current Score:** $S_H(t) = 1, S_A(t) = 0$.\n5.  **Adjusted Goal Rates:**\n    *   $\\lambda_H' = \\lambda_{H,base} \\cdot (1 - 0.10) = 0.0158 \\cdot 0.9 = 0.01422$ goals/minute.\n    *   $\\lambda_A' = \\lambda_{A,base} \\cdot (1 + 0.20) = 0.0084 \\cdot 1.2 = 0.01008$ goals/minute.\n6.  **Expected Remaining Goals:**\n    *   $\\mu_H' = \\lambda_H' \\cdot t_{rem} = 0.01422 \\cdot 20 = 0.2844$ goals.\n    *   $\\mu_A' = \\lambda_A' \\cdot t_{rem} = 0.01008 \\cdot 20 = 0.2016$ goals.\n7.  **Calculate Remaining Goal Probabilities (up to 2 goals for simplicity):**\n    *   $P(S_H'=0) = e^{-0.2844} \\cdot (0.2844)^0 / 0! \\approx 0.7524$\n    *   $P(S_H'=1) = e^{-0.2844} \\cdot (0.2844)^1 / 1! \\approx 0.2140$\n    *   $P(S_H'=2) = e^{-0.2844} \\cdot (0.2844)^2 / 2! \\approx 0.0304$\n\n    *   $P(S_A'=0) = e^{-0.2016} \\cdot (0.2016)^0 / 0! \\approx 0.8172$\n    *   $P(S_A'=1) = e^{-0.2016} \\cdot (0.2016)^1 / 1! \\approx 0.1648$\n    *   $P(S_A'=2) = e^{-0.2016} \\cdot (0.2016)^2 / 2! \\approx 0.0166$\n\n8.  **Calculate Joint Remaining Score Probabilities:**\n    *   $P(S_H'=0, S_A'=0) = 0.7524 \\cdot 0.8172 \\approx 0.6149$\n    *   $P(S_H'=1, S_A'=0) = 0.2140 \\cdot 0.8172 \\approx 0.1749$\n    *   $P(S_H'=0, S_A'=1) = 0.7524 \\cdot 0.1648 \\approx 0.1240$\n    *   $P(S_H'=1, S_A'=1) = 0.2140 \\cdot 0.1648 \\approx 0.0353$\n    *   $P(S_H'=2, S_A'=0) = 0.0304 \\cdot 0.8172 \\approx 0.0248$\n    *   $P(S_H'=0, S_A'=2) = 0.7524 \\cdot 0.0166 \\approx 0.0125$\n\n9.  **Final Score Probabilities (example for 1-0 final score):**\n    *   Current score is 1-0. To remain 1-0, remaining goals must be 0-0. So, $P(\\text{Final 1-0}) = P(S_H'=0, S_A'=0) \\approx 0.6149$.\n    *   To become 2-0, remaining goals must be 1-0. So, $P(\\text{Final 2-0}) = P(S_H'=1, S_A'=0) \\approx 0.1749$.\n    *   To become 1-1, remaining goals must be 0-1. So, $P(\\text{Final 1-1}) = P(S_H'=0, S_A'=1) \\approx 0.1240$.",
    "expected": "The most likely remaining score is 0-0 (probability ~0.6149), meaning the final score is most likely to remain 1-0. The next most likely final scores are 2-0 (probability ~0.1749) and 1-1 (probability ~0.1240)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Markov model for dynamic win probability in soccer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Groll A., Tutz G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10463-018-00671-8", "doi": "10.1007/s10463-018-00671-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modeling the evolution of the score in soccer matches", "doi": "", "status": "pending_verification"}
- {"title": "Carling C., Bloomfield J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/1750984X.2012.664655", "doi": "10.1080/1750984X.2012.664655", "status": "pending_verification"}
- {"title": "Modelling in-play football using a bivariate Poisson distribution with dynamic covariates", "authors": ["Karlis, D.", "Ntzoufras, I."], "year": 2009, "doi": "10.1007/s11222-008-9092-y", "url": "https://link.springer.com/article/10.1007/s11222-008-9092-y", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Dynamic modelling of football matches", "authors": ["McHale, I. G.", "Davies, G. B."], "year": 2007, "doi": "10.1007/s11222-007-9032-4", "url": "https://link.springer.com/article/10.1007/s11222-007-9032-4", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Predicting the outcome of football matches: a comparison of statistical models", "authors": ["Groll, A.", "Schauberger, G."], "year": 2015, "doi": "10.1007/s10182-015-0251-4", "url": "https://link.springer.com/article/10.1007/s10182-015-0251-4", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\begin{aligned}\n& \\text{Let } S_H(t), S_A(t) \\text{ be current scores at time } t. \\\\\n& \\text{Let } \\Lambda_H(T-t) \\text{ be the conditional expected remaining goals for Home.} \\\\\n& P(R_H = r | S_H(t)=s_H) = \\frac{e^{-\\Lambda_H} \\Lambda_H^r}{r!} \\\\\n& \\text{Where } \\Lambda_H = \\int_t^{T} \\lambda_H(\\tau) d\\tau \\text{ or approximated as } \\lambda_H \\cdot \\frac{T-t}{T} \\cdot \\phi(t,s) \\\\\n& \\text{Joint Remaining: } P(R_H=r, R_A=k) = P(R_H=r) \\cdot P(R_A=k) \\quad \\text{(assuming conditional independence)}\n\\end{aligned}",
    "formula_name": "Conditional Remaining Goals Distribution (Markovian Approach)"
  },
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P(S_H' = h', S_A' = a' | t, S_H(t), S_A(t)) &= P(S_H' = h' | \\lambda_H', t_{rem}) \\cdot P(S_A' = a' | \\lambda_A', t_{rem}) \\\\ &= \\frac{e^{-\\lambda_H' t_{rem}} (\\lambda_H' t_{rem})^{h'}}{h'!} \\cdot \\frac{e^{-\\lambda_A' t_{rem}} (\\lambda_A' t_{rem})^{a'}}{a'!} \\end{aligned}",
    "formula_name": "Remaining Goals Distribution"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{let}s_h(t)s_a(t)\\text{becurrentscoresattime}t.\\\\&\\text{let}lambda_h(t-t)\\text{betheconditionalexpectedremaininggoalsforhome.}\\\\&p(r_h=r|s_h(t)=s_h)=frac{e^{-lambda_h}lambda_h^r}{r!}\\\\&\\text{where}lambda_h=int_t^{t}lambda_h(\\tau)d\\tau\\text{orapproximatedas}lambda_h\\cdotfrac{t-t}{t}\\cdot\\phi(ts)\\\\&\\text{jointremaining:}p(r_h=rr_a=k)=p(r_h=r)\\cdotp(r_a=k)\\quad\\text{(assumingconditionalindependence)}\\end{aligned}",
      "google/gemini-2.5-flash": "\\begin{aligned}p(s_h'=h's_a'=a'|ts_h(t)s_a(t))&=p(s_h'=h'|lambda_h't_{rem})\\cdotp(s_a'=a'|lambda_a't_{rem})\\\\&=frac{e^{-lambda_h't_{rem}}(lambda_h't_{rem})^{h'}}{h'!}\\cdotfrac{e^{-lambda_a't_{rem}}(lambda_a't_{rem})^{a'}}{a'!}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda_{hrem}",
        "r_h",
        "s_a(t)",
        "s_h(t)",
        "t"
      ],
      "google/gemini-2.5-flash": [
        "$a'$",
        "$h'$",
        "$p(s_h'=h's_a'=a'|ts_h(t)s_a(t))$",
        "$s_a'$",
        "$s_a(t)$",
        "$s_h'$",
        "$s_h(t)$",
        "$t$",
        "$t_{rem}$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10463-018-00671-8",
        "10.1080/1750984x.2012.664655",
        "amarkovmodelfordynamicwinprobabilityinsoccer",
        "authors",
        "carlingc.bloomfieldj.",
        "doi",
        "grolla.tutzg.",
        "https://doi.org/10.1007/s10463-018-00671-8",
        "https://doi.org/10.1080/1750984x.2012.664655",
        "modelingtheevolutionofthescoreinsoccermatches",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/s10182-015-0251-4",
        "10.1007/s11222-007-9032-4",
        "10.1007/s11222-008-9092-y"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Expected remaining goals: Home 0.20, Away 0.217. Probability of another goal in last 15 mins is roughly 35%.",
      "google/gemini-2.5-flash": "The most likely remaining score is 0-0 (probability ~0.6149), meaning the final score is most likely to remain 1-0. The next most likely final scores are 2-0 (probability ~0.1749) and 1-1 (probability ~0.1240)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


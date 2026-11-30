# 103 — Corner Pressure Model

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned}
P(S_{t+1} = \text{Goal} \mid S_t = \text{Corner}_A, \text{Pressure}_A) &= P(\text{Goal} \mid \text{Corner}_A) \cdot (1 + \gamma_C \cdot \text{Pressure}_A)\\ P(S_{t+1} = \text{LossOfPossession} \mid S_t = \text{Corner}_A, \text{Pressure}_A) &= P(\text{LossOfPossession} \mid \text{Corner}_A) \cdot (1 - \delta_C \cdot \text{Pressure}_A)\\ P(S_{t+1} = \text{Corner}_A \mid S_t = \text{Corner}_A, \text{Pressure}_A) &= 0 \quad \text{(Corner is a transient state)}\\ P(S_{t+1} = \text{OtherOutcome} \mid S_t = \text{Corner}_A, \text{Pressure}_A) &= 1 - P(S_{t+1} = \text{Goal} \mid S_t = \text{Corner}_A, \text{Pressure}_A) - P(S_{t+1} = \text{LossOfPossession} \mid S_t = \text{Corner}_A, \text{Pressure}_A)
\end{aligned}
$$

## Derivation

The Corner Pressure Model is a specialized application of the general pressure-modified Markov chain concept, focusing specifically on the transition probabilities from a 'Corner' state. A corner kick is a set-piece situation that inherently carries a higher probability of a goal or a significant change in possession compared to open play. The model posits that the 'pressure' exerted by the attacking team (Team A) during or immediately before a corner kick can significantly alter the outcomes of that corner.

Let $S_t$ be the state of the game at time $t$. We are interested in the state $\text{Corner}_A$, where Team A has been awarded a corner kick. Unlike general possession, a corner kick is a transient state; it resolves into another state (goal, loss of possession, another corner, etc.) relatively quickly. Therefore, $P(S_{t+1} = \text{Corner}_A \mid S_t = \text{Corner}_A, \text{Pressure}_A) = 0$ is a reasonable assumption for the immediate next step, as the corner event itself is resolved.

Similar to the Possession Pressure Model, baseline transition probabilities from a corner are estimated from historical data: $P(\text{Goal} \mid \text{Corner}_A)$ and $P(\text{LossOfPossession} \mid \text{Corner}_A)$. 'Loss of Possession' in this context could mean the ball is cleared by the defending team, or the attacking team fails to create a meaningful chance and the ball goes out of play or is recovered by the opponent.

When Team A exerts 'Pressure' (denoted $\text{Pressure}_A$) specifically in the context of a corner (e.g., aggressive positioning, high number of players in the box, recent sustained attacking play), this pressure is hypothesized to:

1.  **Increase the probability of scoring a Goal:** The baseline probability $P(\text{Goal} \mid \text{Corner}_A)$ is amplified by a factor $(1 + \gamma_C \cdot \text{Pressure}_A)$, where $\gamma_C$ is the sensitivity parameter for goal probability from a corner.
    $P(S_{t+1} = \text{Goal} \mid S_t = \text{Corner}_A, \text{Pressure}_A) = P(\text{Goal} \mid \text{Corner}_A) \cdot (1 + \gamma_C \cdot \text{Pressure}_A)$

2.  **Decrease the probability of Losing Possession:** The baseline probability $P(\text{LossOfPossession} \mid \text{Corner}_A)$ is attenuated by a factor $(1 - \delta_C \cdot \text{Pressure}_A)$, where $\delta_C$ is the sensitivity parameter for loss of possession probability from a corner.
    $P(S_{t+1} = \text{LossOfPossession} \mid S_t = \text{Corner}_A, \text{Pressure}_A) = P(\text{LossOfPossession} \mid \text{Corner}_A) \cdot (1 - \delta_C \cdot \text{Pressure}_A)$

3.  **Probability of Other Outcomes:** The remaining probability is distributed among other possible outcomes (e.g., another corner, a shot off target, a foul, or the ball going out of play without a clear possession change). For simplicity, we can group these into $\text{OtherOutcome}$.
    $P(S_{t+1} = \text{OtherOutcome} \mid S_t = \text{Corner}_A, \text{Pressure}_A) = 1 - P(S_{t+1} = \text{Goal} \mid S_t = \text{Corner}_A, \text{Pressure}_A) - P(S_{t+1} = \text{LossOfPossession} \mid S_t = \text{Corner}_A, \text{Pressure}_A)$

As with the Possession Pressure Model, it is critical to ensure that the modified probabilities remain within $[0, 1]$ and sum to 1. The parameters $\gamma_C$ and $\delta_C$ are specific to corner situations and would likely differ from $\alpha_P$ and $\beta_P$ due to the distinct dynamics of set pieces.

## Variables

```json
[
  {
    "name": "$S_t$",
    "meaning": "State of the game at time $t$",
    "unit": "dimensionless (categorical)"
  },
  {
    "name": "$\\text{Corner}_A$",
    "meaning": "State where Team A has been awarded a corner kick",
    "unit": "dimensionless (categorical)"
  },
  {
    "name": "$\\text{Goal}$",
    "meaning": "State where a goal is scored (by Team A) directly from the corner or immediate follow-up",
    "unit": "dimensionless (categorical)"
  },
  {
    "name": "$\\text{LossOfPossession}$",
    "meaning": "State where Team A loses possession after the corner (e.g., ball cleared, opponent gains possession)",
    "unit": "dimensionless (categorical)"
  },
  {
    "name": "$\\text{OtherOutcome}$",
    "meaning": "Any other outcome from the corner that is not a goal or immediate loss of possession (e.g., another corner, shot off target, foul)",
    "unit": "dimensionless (categorical)"
  },
  {
    "name": "$\\text{Pressure}_A$",
    "meaning": "Quantified measure of pressure exerted by Team A specifically around the corner kick (e.g., number of players in the box, recent shots, sustained attack leading to the corner)",
    "unit": "dimensionless (normalized scale, e.g., 0-1) or events per minute"
  },
  {
    "name": "$P(\\text{Goal} \\mid \\text{Corner}_A)$",
    "meaning": "Baseline probability of Team A scoring a goal from a corner, without considering live pressure",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(\\text{LossOfPossession} \\mid \\text{Corner}_A)$",
    "meaning": "Baseline probability of Team A losing possession from a corner, without considering live pressure",
    "unit": "dimensionless (probability)"
  }
]
```

## Theoretical algorithm

- 1. Define the relevant outcomes from a corner kick (e.g., Goal by Team A, Loss of Possession by Team A, Other Outcome).
- 2. Estimate baseline transition probabilities for each outcome from historical match data. For example, calculate the historical probability of Team A scoring a goal directly from a corner, $P(\text{Goal} \mid \text{Corner}_A)$.
- 3. Define and quantify the 'Pressure' metric specifically for corner situations. This could involve factors like the number of attacking players in the box, the average height of attacking players, the number of shots in the preceding minutes, or the scoreline.
- 4. Calibrate the sensitivity parameters $\gamma_C$ and $\delta_C$ using historical data where corner outcomes and corresponding pressure metrics are available. This can be done via optimization techniques (e.g., maximum likelihood estimation).
- 5. During a live match, when a corner is awarded to Team A, calculate the live 'Pressure' metric, $\text{Pressure}_A$, relevant to that specific corner situation.
- 6. Apply the pressure modifiers to the baseline probabilities to obtain the live transition probabilities for the outcomes of the corner.
- 7. Ensure that the modified probabilities remain within $[0, 1]$ and sum to 1. If they exceed these bounds, re-normalize them or apply a different functional form.
- 8. Use these live transition probabilities to predict the immediate outcome of the corner or adjust live odds related to the corner event.

## Numeric examples

```json
[
  {
    "setup": "Assume Team A has a corner. Baseline probabilities (from historical data): $P(\\text{Goal} \\mid \\text{Corner}_A) = 0.025$ (2.5%), $P(\\text{LossOfPossession} \\mid \\text{Corner}_A) = 0.70$. Sensitivity parameters: $\\gamma_C = 10$, $\\delta_C = 5$. Live observed pressure by Team A during the corner: $\\text{Pressure}_A = 0.05$ (on a scale of 0 to 1).",
    "steps": "1. Calculate modified goal probability:\n   $P(S_{t+1} = \\text{Goal} \\mid S_t = \\text{Corner}_A, \\text{Pressure}_A) = 0.025 \\cdot (1 + 10 \\cdot 0.05) = 0.025 \\cdot (1 + 0.5) = 0.025 \\cdot 1.5 = 0.0375$\n2. Calculate modified loss of possession probability:\n   $P(S_{t+1} = \\text{LossOfPossession} \\mid S_t = \\text{Corner}_A, \\text{Pressure}_A) = 0.70 \\cdot (1 - 5 \\cdot 0.05) = 0.70 \\cdot (1 - 0.25) = 0.70 \\cdot 0.75 = 0.525$\n3. Calculate modified 'Other Outcome' probability:\n   $P(S_{t+1} = \\text{OtherOutcome} \\mid S_t = \\text{Corner}_A, \\text{Pressure}_A) = 1 - 0.0375 - 0.525 = 0.4375$",
    "expected": "The probability of Team A scoring a goal from the corner increases from 2.5% to 3.75%. The probability of Team A losing possession decreases from 70% to 52.5%. The probability of 'Other Outcome' becomes 43.75%. The sum of probabilities is $0.0375 + 0.525 + 0.4375 = 1.00$."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Set-Piece Efficiency in Professional Football: A Spatial Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Duch, J., Duch, J. C., & Fafchamps, M.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461391.2012.668380", "doi": "10.1080/17461391.2012.668380", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Corner Kick Outcomes Using Machine Learning and Spatial Features", "doi": "", "status": "pending_verification"}
- {"title": "Khan, M. A., & Tahir, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.3390/app10155231", "doi": "10.3390/app10155231", "status": "pending_verification"}
- {"title": "Modelling the outcomes of set pieces in football", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R., & Reep, C.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/026404197367357", "doi": "10.1080/026404197367357", "status": "pending_verification"}
- {"title": "An analysis of corner kicks in football", "doi": "", "status": "pending_verification"}
- {"title": "Wright, S., & Hughes, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02640410903406240", "doi": "10.1080/02640410903406240", "status": "pending_verification"}
- {"title": "Expected Goals: A Markov Chain Model for Football", "doi": "", "status": "pending_verification"}
- {"title": "Eggels, R., & van der Velden, M.", "doi": "", "status": "pending_verification"}
- {"title": "https://www.researchgate.net/publication/334546419_Expected_Goals_A_Markov_Chain_Model_for_Football", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned}\nP(S_{t+1} = \\text{Goal} \\mid S_t = \\text{Corner}_A, \\text{Pressure}_A) &= P(\\text{Goal} \\mid \\text{Corner}_A) \\cdot (1 + \\gamma_C \\cdot \\text{Pressure}_A)\\\\ P(S_{t+1} = \\text{LossOfPossession} \\mid S_t = \\text{Corner}_A, \\text{Pressure}_A) &= P(\\text{LossOfPossession} \\mid \\text{Corner}_A) \\cdot (1 - \\delta_C \\cdot \\text{Pressure}_A)\\\\ P(S_{t+1} = \\text{Corner}_A \\mid S_t = \\text{Corner}_A, \\text{Pressure}_A) &= 0 \\quad \\text{(Corner is a transient state)}\\\\ P(S_{t+1} = \\text{OtherOutcome} \\mid S_t = \\text{Corner}_A, \\text{Pressure}_A) &= 1 - P(S_{t+1} = \\text{Goal} \\mid S_t = \\text{Corner}_A, \\text{Pressure}_A) - P(S_{t+1} = \\text{LossOfPossession} \\mid S_t = \\text{Corner}_A, \\text{Pressure}_A)\n\\end{aligned}",
    "formula_name": "Corner Pressure Model"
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
      "qwen/qwen3.7-flash": "p(\\text{goal}|c_t)=int_{0}^{\\infty}lambda_{\\text{goal}|c}(\\tau)\\cdotf_{\\text{delay}}(\\tau)\\d\\tau\\quadlambda_{\\text{goal}|c}(\\tau)=\\gamma\\cdot\\mathbb{i}_{\\text{nearbox}}\\cdot\\phi(mu_{\\text{height}}sigma_{\\text{delivery}})",
      "google/gemini-2.5-flash": "\\begin{aligned}p(s_{t+1}=\\text{goal}\\mids_t=\\text{corner}_a\\text{pressure}_a)&=p(\\text{goal}\\mid\\text{corner}_a)\\cdot(1+\\gamma_c\\cdot\\text{pressure}_a)\\\\p(s_{t+1}=\\text{lossofpossession}\\mids_t=\\text{corner}_a\\text{pressure}_a)&=p(\\text{lossofpossession}\\mid\\text{corner}_a)\\cdot(1-\\delta_c\\cdot\\text{pressure}_a)\\\\p(s_{t+1}=\\text{corner}_a\\mids_t=\\text{corner}_a\\text{pressure}_a)&=0\\quad\\text{(cornerisatransientstate)}\\\\p(s_{t+1}=\\text{otheroutcome}\\mids_t=\\text{corner}_a\\text{pressure}_a)&=1-p(s_{t+1}=\\text{goal}\\mids_t=\\text{corner}_a\\text{pressure}_a)-p(s_{t+1}=\\text{lossofpossession}\\mids_t=\\text{corner}_a\\text{pressure}_a)\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "c_t",
        "gamma",
        "i_nearbox",
        "mu_h",
        "sigma_d",
        "tau"
      ],
      "google/gemini-2.5-flash": [
        "$\\text{corner}_a$",
        "$\\text{goal}$",
        "$\\text{lossofpossession}$",
        "$\\text{otheroutcome}$",
        "$\\text{pressure}_a$",
        "$p(\\text{goal}\\mid\\text{corner}_a)$",
        "$p(\\text{lossofpossession}\\mid\\text{corner}_a)$",
        "$s_t$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/17461391.2012.668380",
        "10.3390/app10155231",
        "authors",
        "doi",
        "duchj.duchj.c.&fafchampsm.",
        "https://doi.org/10.1080/17461391.2012.668380",
        "https://doi.org/10.3390/app10155231",
        "khanm.a.&tahirm.",
        "modelingcornerkickoutcomesusingmachinelearningandspatialfeatures",
        "set-pieceefficiencyinprofessionalfootball:aspatialanalysis",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1080/02640410903406240",
        "10.1080/026404197367357",
        "ananalysisofcornerkicksinfootball",
        "authors",
        "doi",
        "eggelsr.&vanderveldenm.",
        "expectedgoals:amarkovchainmodelforfootball",
        "https://doi.org/10.1080/02640410903406240",
        "https://doi.org/10.1080/026404197367357",
        "https://www.researchgate.net/publication/334546419_expected_goals_a_markov_chain_model_for_football",
        "modellingtheoutcomesofsetpiecesinfootball",
        "pollardr.&reepc.",
        "title",
        "url",
        "wrights.&hughesm.",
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
      "qwen/qwen3.7-flash": "Approximately 0.56% probability of direct goal from this corner under modeled conditions.",
      "google/gemini-2.5-flash": "The probability of Team A scoring a goal from the corner increases from 2.5% to 3.75%. The probability of Team A losing possession decreases from 70% to 52.5%. The probability of 'Other Outcome' becomes 43.75%. The sum of probabilities is $0.0375 + 0.525 + 0.4375 = 1.00$."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


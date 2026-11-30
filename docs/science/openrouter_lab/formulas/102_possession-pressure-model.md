# 102 — Possession Pressure Model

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
P(S_{t+1} = \text{Goal} \mid S_t = \text{Possession}_A, \text{Pressure}_A) &= P(\text{Goal} \mid \text{Possession}_A) \cdot (1 + \alpha_P \cdot \text{Pressure}_A)\\ P(S_{t+1} = \text{LossOfPossession} \mid S_t = \text{Possession}_A, \text{Pressure}_A) &= P(\text{LossOfPossession} \mid \text{Possession}_A) \cdot (1 - \beta_P \cdot \text{Pressure}_A)\\ P(S_{t+1} = \text{Possession}_A \mid S_t = \text{Possession}_A, \text{Pressure}_A) &= 1 - P(S_{t+1} = \text{Goal} \mid S_t = \text{Possession}_A, \text{Pressure}_A) - P(S_{t+1} = \text{LossOfPossession} \mid S_t = \text{Possession}_A, \text{Pressure}_A)
\end{aligned}
$$

## Derivation

The Possession Pressure Model extends a basic Markov chain model of football possession by introducing a dynamic modifier based on 'pressure'. In a standard Markov model, the transition probabilities between states (e.g., 'Possession by Team A', 'Goal', 'Loss of Possession') are assumed to be constant or time-varying based on pre-match statistics. This model postulates that the 'pressure' exerted by a team (e.g., Team A on Team B, or vice-versa) directly influences these transition probabilities.

Let $S_t$ be the state of the game at time $t$. Possible states include $\text{Possession}_A$ (Team A has possession), $\text{Possession}_B$ (Team B has possession), $\text{Goal}_A$, $\text{Goal}_B$, $\text{LossOfPossession}_A$, $\text{LossOfPossession}_B$, etc. For simplicity, we focus on the transitions from a state of possession by Team A, $\text{Possession}_A$.

Without pressure, the baseline transition probabilities are $P(\text{Goal} \mid \text{Possession}_A)$ and $P(\text{LossOfPossession} \mid \text{Possession}_A)$. These can be estimated from historical data.

When Team A exerts 'Pressure' (denoted $\text{Pressure}_A$), it is hypothesized that this increases the probability of scoring a goal and decreases the probability of losing possession. Conversely, if Team B exerts pressure on Team A, it would decrease Team A's goal probability and increase its loss of possession probability. The model uses linear scaling factors to represent this influence.

For Team A exerting pressure $\text{Pressure}_A$ (a positive value indicating higher pressure):

1.  **Probability of Scoring a Goal:** The baseline probability $P(\text{Goal} \mid \text{Possession}_A)$ is amplified. The amplification factor is $(1 + \alpha_P \cdot \text{Pressure}_A)$, where $\alpha_P$ is a sensitivity parameter. This assumes that higher pressure leads to a higher chance of scoring, up to a point.
    $P(S_{t+1} = \text{Goal} \mid S_t = \text{Possession}_A, \text{Pressure}_A) = P(\text{Goal} \mid \text{Possession}_A) \cdot (1 + \alpha_P \cdot \text{Pressure}_A)$

2.  **Probability of Losing Possession:** The baseline probability $P(\text{LossOfPossession} \mid \text{Possession}_A)$ is attenuated. The attenuation factor is $(1 - \beta_P \cdot \text{Pressure}_A)$, where $\beta_P$ is another sensitivity parameter. This assumes that higher pressure reduces the chance of losing possession, as the team is more dominant.
    $P(S_{t+1} = \text{LossOfPossession} \mid S_t = \text{Possession}_A, \text{Pressure}_A) = P(\text{LossOfPossession} \mid \text{Possession}_A) \cdot (1 - \beta_P \cdot \text{Pressure}_A)$

3.  **Probability of Retaining Possession:** The probability of retaining possession is then derived to ensure that the sum of probabilities for all possible next states equals 1. Assuming a simplified state space where from 'Possession' one can either 'Score a Goal', 'Lose Possession', or 'Retain Possession':
    $P(S_{t+1} = \text{Possession}_A \mid S_t = \text{Possession}_A, \text{Pressure}_A) = 1 - P(S_{t+1} = \text{Goal} \mid S_t = \text{Possession}_A, \text{Pressure}_A) - P(S_{t+1} = \text{LossOfPossession} \mid S_t = \text{Possession}_A, \text{Pressure}_A)$

It is crucial that the modified probabilities remain within $[0, 1]$. This implies constraints on $\text{Pressure}_A$, $\alpha_P$, and $\beta_P$. For instance, $1 + \alpha_P \cdot \text{Pressure}_A \ge 0$ and $1 - \beta_P \cdot \text{Pressure}_A \ge 0$. Also, the sum of the modified probabilities must not exceed 1 before normalization, or the model needs to be re-normalized. A common approach is to use a softmax or logistic function to ensure probabilities sum to one and remain bounded, but the linear scaling is simpler for initial modeling.

This model can be extended to include pressure exerted by the opposing team, which would have the opposite effect on the probabilities.

## Variables

```json
[
  {
    "name": "$S_t$",
    "meaning": "State of the game at time $t$",
    "unit": "dimensionless (categorical)"
  },
  {
    "name": "$\\text{Possession}_A$",
    "meaning": "State where Team A has possession of the ball",
    "unit": "dimensionless (categorical)"
  },
  {
    "name": "$\\text{Goal}$",
    "meaning": "State where a goal is scored (by Team A)",
    "unit": "dimensionless (categorical)"
  },
  {
    "name": "$\\text{LossOfPossession}$",
    "meaning": "State where Team A loses possession of the ball",
    "unit": "dimensionless (categorical)"
  },
  {
    "name": "$\\text{Pressure}_A$",
    "meaning": "Quantified measure of pressure exerted by Team A (e.g., intensity of pressing, number of high-intensity runs, ball recoveries in opponent's half)",
    "unit": "dimensionless (normalized scale, e.g., 0-1) or events per minute"
  },
  {
    "name": "$P(\\text{Goal} \\mid \\text{Possession}_A)$",
    "meaning": "Baseline probability of Team A scoring a goal given they have possession, without considering live pressure",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(\\text{LossOfPossession} \\mid \\text{Possession}_A)$",
    "meaning": "Baseline probability of Team A losing possession given they have possession, without considering live pressure",
    "unit": "dimensionless (probability)"
  }
]
```

## Theoretical algorithm

- 1. Define the relevant states of the game (e.g., Possession by Team A, Possession by Team B, Goal by Team A, Goal by Team B, Ball Out of Play).
- 2. Estimate baseline transition probabilities for each state transition from historical match data. For example, calculate the historical probability of Team A scoring a goal given they have possession, $P(\text{Goal} \mid \text{Possession}_A)$.
- 3. Define and quantify the 'Pressure' metric. This could involve real-time tracking data (e.g., number of defensive actions in the opponent's half, average speed of players, number of passes under pressure). Normalize this metric to a suitable scale (e.g., 0 to 1).
- 4. Calibrate the sensitivity parameters $\alpha_P$ and $\beta_P$ using historical data where pressure metrics are available. This can be done via optimization techniques (e.g., maximum likelihood estimation) to best fit observed outcomes given varying pressure levels.
- 5. During a live match, at each time step $t$, observe the current state $S_t$ and calculate the live 'Pressure' metric, $\text{Pressure}_A$.
- 6. Apply the pressure modifiers to the baseline probabilities to obtain the live transition probabilities for the next state $S_{t+1}$. For example, calculate $P(S_{t+1} = \text{Goal} \mid S_t = \text{Possession}_A, \text{Pressure}_A)$.
- 7. Ensure that the modified probabilities remain within $[0, 1]$ and sum to 1. If they exceed these bounds, re-normalize them or apply a different functional form (e.g., logistic).
- 8. Use these live transition probabilities to update the Markov chain state, predict future outcomes, or adjust live odds.

## Numeric examples

```json
[
  {
    "setup": "Assume Team A has possession. Baseline probabilities (from historical data): $P(\\text{Goal} \\mid \\text{Possession}_A) = 0.02$, $P(\\text{LossOfPossession} \\mid \\text{Possession}_A) = 0.60$. Sensitivity parameters: $\\alpha_P = 5$, $\\beta_P = 2$. Live observed pressure by Team A: $\\text{Pressure}_A = 0.1$ (on a scale of 0 to 1).",
    "steps": "1. Calculate modified goal probability:\n   $P(S_{t+1} = \\text{Goal} \\mid S_t = \\text{Possession}_A, \\text{Pressure}_A) = 0.02 \\cdot (1 + 5 \\cdot 0.1) = 0.02 \\cdot (1 + 0.5) = 0.02 \\cdot 1.5 = 0.03$\n2. Calculate modified loss of possession probability:\n   $P(S_{t+1} = \\text{LossOfPossession} \\mid S_t = \\text{Possession}_A, \\text{Pressure}_A) = 0.60 \\cdot (1 - 2 \\cdot 0.1) = 0.60 \\cdot (1 - 0.2) = 0.60 \\cdot 0.8 = 0.48$\n3. Calculate modified retention of possession probability:\n   $P(S_{t+1} = \\text{Possession}_A \\mid S_t = \\text{Possession}_A, \\text{Pressure}_A) = 1 - 0.03 - 0.48 = 0.49$",
    "expected": "The probability of Team A scoring a goal increases from 2% to 3%. The probability of Team A losing possession decreases from 60% to 48%. The probability of Team A retaining possession becomes 49%. The sum of probabilities is $0.03 + 0.48 + 0.49 = 1.00$."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: Nowcasting and Forecasting", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Auger, J., Balyan, A., & Groll, A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664763.2018.1466388", "doi": "10.1080/02664763.2018.1466388", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Continuous-Time Markov Chain Model for Football Match Dynamics", "doi": "", "status": "pending_verification"}
- {"title": "Reep, C., & Taylor, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461390410001675032", "doi": "10.1080/17461390410001675032", "status": "pending_verification"}
- {"title": "Modelling association football matches using a Markov chain model with time-varying attacking and defending strengths", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF02599728", "doi": "10.1007/BF02599728", "status": "pending_verification"}
- {"title": "A Markov chain model for football", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H., & Salvesen, G. S.", "doi": "", "status": "pending_verification"}
- {"title": "https://www.ntnu.no/wiki/download/attachments/10485880/RueSalvesen2000.pdf", "doi": "", "status": "pending_verification"}
- {"title": "Dynamic modelling of football matches", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00407", "doi": "10.1111/1467-9876.00407", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned}\nP(S_{t+1} = \\text{Goal} \\mid S_t = \\text{Possession}_A, \\text{Pressure}_A) &= P(\\text{Goal} \\mid \\text{Possession}_A) \\cdot (1 + \\alpha_P \\cdot \\text{Pressure}_A)\\\\ P(S_{t+1} = \\text{LossOfPossession} \\mid S_t = \\text{Possession}_A, \\text{Pressure}_A) &= P(\\text{LossOfPossession} \\mid \\text{Possession}_A) \\cdot (1 - \\beta_P \\cdot \\text{Pressure}_A)\\\\ P(S_{t+1} = \\text{Possession}_A \\mid S_t = \\text{Possession}_A, \\text{Pressure}_A) &= 1 - P(S_{t+1} = \\text{Goal} \\mid S_t = \\text{Possession}_A, \\text{Pressure}_A) - P(S_{t+1} = \\text{LossOfPossession} \\mid S_t = \\text{Possession}_A, \\text{Pressure}_A)\n\\end{aligned}",
    "formula_name": "Possession Pressure Model"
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
      "qwen/qwen3.7-flash": "frac{d\\mathbf{p}(t)}{dt}=\\mathbf{q}(t)\\mathbf{p}(t)\\quad\\mathbf{q}_{ij}(t)=\\begin{cases}lambda_{i\\toj}(t)&i\\neqj\\\\-sum_{k\\neqi}lambda_{i\\tok}(t)&i=j\\end{cases}",
      "google/gemini-2.5-flash": "\\begin{aligned}p(s_{t+1}=\\text{goal}\\mids_t=\\text{possession}_a\\text{pressure}_a)&=p(\\text{goal}\\mid\\text{possession}_a)\\cdot(1+\\alpha_p\\cdot\\text{pressure}_a)\\\\p(s_{t+1}=\\text{lossofpossession}\\mids_t=\\text{possession}_a\\text{pressure}_a)&=p(\\text{lossofpossession}\\mid\\text{possession}_a)\\cdot(1-\\beta_p\\cdot\\text{pressure}_a)\\\\p(s_{t+1}=\\text{possession}_a\\mids_t=\\text{possession}_a\\text{pressure}_a)&=1-p(s_{t+1}=\\text{goal}\\mids_t=\\text{possession}_a\\text{pressure}_a)-p(s_{t+1}=\\text{lossofpossession}\\mids_t=\\text{possession}_a\\text{pressure}_a)\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "alphabeta",
        "lambda_{i->j}(t)",
        "p_i(t)",
        "pi_i(t)",
        "t"
      ],
      "google/gemini-2.5-flash": [
        "$\\text{goal}$",
        "$\\text{lossofpossession}$",
        "$\\text{possession}_a$",
        "$\\text{pressure}_a$",
        "$p(\\text{goal}\\mid\\text{possession}_a)$",
        "$p(\\text{lossofpossession}\\mid\\text{possession}_a)$",
        "$s_t$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/02664763.2018.1466388",
        "10.1080/17461390410001675032",
        "acontinuous-timemarkovchainmodelforfootballmatchdynamics",
        "augerj.balyana.&grolla.",
        "authors",
        "doi",
        "expectedgoals:nowcastingandforecasting",
        "https://doi.org/10.1080/02664763.2018.1466388",
        "https://doi.org/10.1080/17461390410001675032",
        "reepc.&taylorr.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/bf02599728",
        "10.1111/1467-9876.00407",
        "amarkovchainmodelforfootball",
        "authors",
        "doi",
        "dynamicmodellingoffootballmatches",
        "https://doi.org/10.1007/bf02599728",
        "https://doi.org/10.1111/1467-9876.00407",
        "https://www.ntnu.no/wiki/download/attachments/10485880/ruesalvesen2000.pdf",
        "karlisd.&ntzoufrasi.",
        "maherm.j.",
        "modellingassociationfootballmatchesusingamarkovchainmodelwithtime-varyingattackinganddefendingstrengths",
        "rueh.&salveseng.s.",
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
      "qwen/qwen3.7-flash": "Approximate 30% chance of entering attack state within 2 minutes under elevated pressure.",
      "google/gemini-2.5-flash": "The probability of Team A scoring a goal increases from 2% to 3%. The probability of Team A losing possession decreases from 60% to 48%. The probability of Team A retaining possession becomes 49%. The sum of probabilities is $0.03 + 0.48 + 0.49 = 1.00$."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


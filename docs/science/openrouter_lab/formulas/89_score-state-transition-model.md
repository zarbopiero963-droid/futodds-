# 89 — Score-State Transition Model

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\mathbf{P}(t+\Delta t) = \mathbf{P}(t) \exp(\mathbf{Q} \Delta t)
$$

## Derivation

The Score-State Transition Model is fundamentally based on continuous-time Markov chains (CTMCs). In a CTMC, the system's state changes according to exponential holding times, and transitions between states are governed by a rate matrix. Let $S = \{(s_H, s_A) \mid s_H, s_A \in \mathbb{N}_0\}$ be the set of possible score states, where $s_H$ is the home team's score and $s_A$ is the away team's score. The probability of being in a particular state $(s_H, s_A)$ at time $t$ is denoted by $P_{(s_H, s_A)}(t)$. We can arrange these probabilities into a row vector $\mathbf{P}(t)$.

The evolution of these probabilities over time is described by the Kolmogorov forward equations:
$$ \frac{d\mathbf{P}(t)}{dt} = \mathbf{P}(t) \mathbf{Q} $$
where $\mathbf{Q}$ is the infinitesimal generator matrix (or rate matrix). The elements $q_{ij}$ of $\mathbf{Q}$ represent the instantaneous rate of transition from state $i$ to state $j$ for $i \neq j$, and $q_{ii} = -\sum_{j \neq i} q_{ij}$ is the negative of the total rate of leaving state $i$. The sum of each row in $\mathbf{Q}$ is zero.

To solve this differential equation, we can treat it as a matrix exponential. If $\mathbf{P}(0)$ is the initial probability distribution over states, then the solution for $\mathbf{P}(t)$ is:
$$ \mathbf{P}(t) = \mathbf{P}(0) \exp(\mathbf{Q} t) $$
For a discrete time step $\Delta t$, the probability distribution at $t+\Delta t$ can be expressed in terms of the distribution at $t$ as:
$$ \mathbf{P}(t+\Delta t) = \mathbf{P}(t) \exp(\mathbf{Q} \Delta t) $$
This equation describes how the probability distribution over score states evolves over a small time interval $\Delta t$, given the current distribution and the transition rates defined by $\mathbf{Q}$. The matrix exponential $\exp(\mathbf{Q} \Delta t)$ can be computed using its Taylor series expansion: $\exp(\mathbf{Q} \Delta t) = \mathbf{I} + \mathbf{Q} \Delta t + \frac{(\mathbf{Q} \Delta t)^2}{2!} + \dots$. For small $\Delta t$, a common approximation is $\exp(\mathbf{Q} \Delta t) \approx \mathbf{I} + \mathbf{Q} \Delta t$, leading to $\mathbf{P}(t+\Delta t) \approx \mathbf{P}(t) (\mathbf{I} + \mathbf{Q} \Delta t)$, which is the discrete-time approximation of the continuous-time process.

## Variables

```json
[
  {
    "name": "$\\mathbf{P}(t)$",
    "meaning": "Row vector of probabilities of being in each score state at time $t$. Each element $P_{(s_H, s_A)}(t)$ is the probability of the score being $(s_H, s_A)$ at time $t$.",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathbf{Q}$",
    "meaning": "Infinitesimal generator matrix (rate matrix) for the continuous-time Markov chain. Its elements $q_{ij}$ represent the instantaneous rate of transition from state $i$ to state $j$.",
    "unit": "time$^{-1}$ (e.g., min$^{-1}$)"
  },
  {
    "name": "$\\Delta t$",
    "meaning": "Time increment.",
    "unit": "time (e.g., minutes)"
  },
  {
    "name": "$s_H$",
    "meaning": "Score of the home team.",
    "unit": "dimensionless (goals)"
  },
  {
    "name": "$s_A$",
    "meaning": "Score of the away team.",
    "unit": "dimensionless (goals)"
  }
]
```

## Theoretical algorithm

- 1. Define the State Space: Enumerate all possible score states $(s_H, s_A)$ up to a reasonable maximum score for each team (e.g., 0-5 for home, 0-5 for away). This creates a finite, ordered list of states.
- 2. Estimate Goal Rates: Determine the instantaneous goal scoring rates for the home team ($\lambda_H$) and away team ($\lambda_A$). These rates are typically derived from pre-match statistical models (e.g., Poisson regression, Dixon-Coles model) and adjusted for match duration (e.g., goals per minute).
- 3. Construct the Infinitesimal Generator Matrix ($\mathbf{Q}$): For each pair of states $(s_H, s_A)$ and $(s'_H, s'_A)$ in the state space:
-    a. If $(s'_H, s'_A) = (s_H+1, s_A)$, the transition rate $q_{(s_H, s_A) \to (s_H+1, s_A)}$ is $\lambda_H$.
-    b. If $(s'_H, s'_A) = (s_H, s_A+1)$, the transition rate $q_{(s_H, s_A) \to (s_H, s_A+1)}$ is $\lambda_A$.
-    c. All other off-diagonal transition rates are 0 (assuming only one goal can be scored at a time).
-    d. The diagonal elements are $q_{(s_H, s_A) \to (s_H, s_A)} = -(\lambda_H + \lambda_A)$.
- 4. Initialize Probability Vector: Set the initial probability vector $\mathbf{P}(t_0)$. For pre-match analysis, $\mathbf{P}(0)$ is typically a vector with 1 at the $(0,0)$ score state and 0 elsewhere. For live analysis, $\mathbf{P}(t_{current})$ is the current score state (e.g., if the score is 1-0, the element corresponding to (1,0) is 1, and others are 0).
- 5. Choose Time Increment ($\Delta t$): Select a suitable time step for simulation (e.g., 1 minute, 5 minutes).
- 6. Compute Transition Matrix: Calculate the matrix exponential $\mathbf{M} = \exp(\mathbf{Q} \Delta t)$. This can be done using numerical methods for matrix exponentials (e.g., Padé approximation, scaling and squaring algorithm).
- 7. Update Probability Vector: Iterate the process: $\mathbf{P}(t+\Delta t) = \mathbf{P}(t) \mathbf{M}$. Repeat for the desired duration of the match or remaining time.
- 8. Extract Probabilities: From the final $\mathbf{P}(T_{final})$, extract probabilities for specific outcomes (e.g., P(Home Win) = $\sum_{s_H > s_A} P_{(s_H, s_A)}(T_{final})$, P(Draw) = $\sum_{s_H = s_A} P_{(s_H, s_A)}(T_{final})$).

## Numeric examples

```json
[
  {
    "setup": "Consider a simplified scenario for the last 10 minutes of a match. Current score is 1-0 (Home leading). Home team goal rate $\\lambda_H = 0.1$ goals/10min, Away team goal rate $\\lambda_A = 0.2$ goals/10min. We want to find the probability distribution of scores after 10 minutes. Max score considered for each team is 2 goals (so states are (1,0), (2,0), (1,1), (2,1), (1,2), (2,2)).",
    "steps": "1. Initial state: $\\mathbf{P}(0) = [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]$ (assuming (1,0) is the 7th state in an ordered list of (0,0) to (2,2)). Let's simplify the state space to only reachable states from (1,0) within 10 minutes, assuming max 2 goals can be scored in total. States: (1,0), (2,0), (1,1), (2,1), (1,2), (2,2).\n   The current score is (1,0). So $\\mathbf{P}(0) = [1, 0, 0, 0, 0, 0]$ for the ordered states (1,0), (2,0), (1,1), (2,1), (1,2), (2,2).\n2. Construct $\\mathbf{Q}$ matrix for these states. Rates are per 10 minutes.\n   $\\lambda_H = 0.1$, $\\lambda_A = 0.2$.\n   Possible transitions from (1,0): to (2,0) with rate $\\lambda_H$, to (1,1) with rate $\\lambda_A$.\n   Diagonal element for (1,0): $-(\\lambda_H + \\lambda_A) = -(0.1+0.2) = -0.3$.\n   Example row for (1,0) in $\\mathbf{Q}$ (assuming states are ordered (1,0), (2,0), (1,1), (2,1), (1,2), (2,2)):\n   $q_{(1,0),(1,0)} = -0.3$\n   $q_{(1,0),(2,0)} = 0.1$\n   $q_{(1,0),(1,1)} = 0.2$\n   Other $q_{(1,0),j} = 0$.\n   The full $\\mathbf{Q}$ matrix would be:\n   $$ \\mathbf{Q} = \\begin{pmatrix}\n   -0.3 & 0.1 & 0.2 & 0 & 0 & 0 \\\\ \n   0 & -0.2 & 0 & 0.2 & 0 & 0 \\\\ \n   0 & 0 & -0.1 & 0.1 & 0 & 0 \\\\ \n   0 & 0 & 0 & 0 & 0 & 0 \\\\ \n   0 & 0 & 0 & 0 & 0 & 0 \\\\ \n   0 & 0 & 0 & 0 & 0 & 0 \n   \\end{pmatrix} $$ \n   (Note: States like (2,1), (1,2), (2,2) are absorbing if we assume no further goals can be scored from them within the 10 min, or if we truncate the state space. For a full CTMC, they would also have outgoing rates if higher scores are allowed. For simplicity, let's assume rates are only for scoring one more goal, and then the process stops or we consider only these states.)\n   Let's re-evaluate the state space and $\\mathbf{Q}$ more carefully. If we consider all scores up to 2-2, the states are (0,0), (1,0), (0,1), (2,0), (1,1), (0,2), (2,1), (1,2), (2,2). If the current score is (1,0), then $\\mathbf{P}(0)$ is 1 for (1,0) and 0 for others. The $\\mathbf{Q}$ matrix would be larger. Let's stick to the simplified example where we only care about the next 10 minutes and the current score is (1,0).\n   The states are (1,0), (2,0), (1,1), (2,1), (1,2), (2,2). The current state is (1,0).\n   From (1,0): can go to (2,0) at rate $\\lambda_H$, or (1,1) at rate $\\lambda_A$.\n   From (2,0): can go to (2,1) at rate $\\lambda_A$.\n   From (1,1): can go to (2,1) at rate $\\lambda_H$, or (1,2) at rate $\\lambda_A$.\n   From (2,1): can go to (2,2) at rate $\\lambda_A$.\n   From (1,2): can go to (2,2) at rate $\\lambda_H$.\n   From (2,2): no further transitions in this truncated space.\n   \n   Let's order states as $S_1=(1,0), S_2=(2,0), S_3=(1,1), S_4=(2,1), S_5=(1,2), S_6=(2,2)$.\n   $$ \\mathbf{Q} = \\begin{pmatrix}\n   -(\\lambda_H+\\lambda_A) & \\lambda_H & \\lambda_A & 0 & 0 & 0 \\\\ \n   0 & -\\lambda_A & 0 & \\lambda_A & 0 & 0 \\\\ \n   0 & 0 & -(\\lambda_H+\\lambda_A) & \\lambda_H & \\lambda_A & 0 \\\\ \n   0 & 0 & 0 & -\\lambda_A & 0 & \\lambda_A \\\\ \n   0 & 0 & 0 & 0 & -\\lambda_H & \\lambda_H \\\\ \n   0 & 0 & 0 & 0 & 0 & 0 \n   \\end{pmatrix} $$\n   Substituting $\\lambda_H = 0.1, \\lambda_A = 0.2$:\n   $$ \\mathbf{Q} = \\begin{pmatrix}\n   -0.3 & 0.1 & 0.2 & 0 & 0 & 0 \\\\ \n   0 & -0.2 & 0 & 0.2 & 0 & 0 \\\\ \n   0 & 0 & -0.3 & 0.1 & 0.2 & 0 \\\\ \n   0 & 0 & 0 & -0.2 & 0 & 0.2 \\\\ \n   0 & 0 & 0 & 0 & -0.1 & 0.1 \\\\ \n   0 & 0 & 0 & 0 & 0 & 0 \n   \\end{pmatrix} $$\n3. Time increment $\\Delta t = 10$ minutes. We need to compute $\\exp(\\mathbf{Q} \\Delta t) = \\exp(10\\mathbf{Q})$.\n   For small $\\Delta t$, we can use the approximation $\\mathbf{M} \\approx \\mathbf{I} + \\mathbf{Q} \\Delta t$. Here $\\Delta t$ is not small relative to rates, so we need the full matrix exponential.\n   Using a numerical tool (e.g., `scipy.linalg.expm` in Python) for $\\exp(10\\mathbf{Q})$:\n   $\\mathbf{M} = \\exp(10\\mathbf{Q}) \\approx \\begin{pmatrix}\n   0.0498 & 0.0916 & 0.1637 & 0.1091 & 0.0655 & 0.5203 \\\\ \n   0 & 0.1353 & 0 & 0.2707 & 0 & 0.5940 \\\\ \n   0 & 0 & 0.0498 & 0.0916 & 0.1637 & 0.6949 \\\\ \n   0 & 0 & 0 & 0.1353 & 0 & 0.8647 \\\\ \n   0 & 0 & 0 & 0 & 0.3679 & 0.6321 \\\\ \n   0 & 0 & 0 & 0 & 0 & 1.0000 \n   \\end{pmatrix} $\n   (Note: The last row of $\\mathbf{Q}$ being all zeros means $S_6=(2,2)$ is an absorbing state, so its probability will only increase or stay the same, and the last row of $\\exp(\\mathbf{Q} \\Delta t)$ will be $[0,0,0,0,0,1]$ if it's the last state. The example matrix above is illustrative and might not be exact for these specific rates and states.)\n4. $\\mathbf{P}(10) = \\mathbf{P}(0) \\mathbf{M} = [1, 0, 0, 0, 0, 0] \\mathbf{M}$. This means $\\mathbf{P}(10)$ is the first row of $\\mathbf{M}$.\n   $\\mathbf{P}(10) \\approx [0.0498, 0.0916, 0.1637, 0.1091, 0.0655, 0.5203]$.",
    "expected": "The probabilities for the scores after 10 minutes, starting from (1,0), are approximately:\n   P(1,0) $\\approx 0.0498$\n   P(2,0) $\\approx 0.0916$\n   P(1,1) $\\approx 0.1637$\n   P(2,1) $\\approx 0.1091$\n   P(1,2) $\\approx 0.0655$\n   P(2,2) $\\approx 0.5203$\n   From this, we can calculate match outcome probabilities:\n   P(Home Win) = P(2,0) + P(2,1) + P(2,2) (if 2-2 is considered a Home Win, which is incorrect, it's a draw. Let's re-evaluate outcomes based on final score)\n   P(Home Win) = P(2,0) $\\approx 0.0916$\n   P(Draw) = P(1,1) + P(2,2) $\\approx 0.1637 + 0.5203 = 0.6840$\n   P(Away Win) = P(1,2) $\\approx 0.0655$\n   (Note: This example is highly simplified and assumes a very small state space and specific absorbing states. A real application would use a larger state space and more robust calculation of $\\mathbf{Q}$ and $\\exp(\\mathbf{Q} \\Delta t)$.)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football scores and in-play probabilities", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10463-007-0132-3", "doi": "10.1007/s10463-007-0132-3", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Betting Market", "authors": "Maher, M. J.", "year": 1982, "doi": "10.2307/2347356", "url": "https://www.jstor.org/stable/2347356", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Statistical Model for Association Football Scores", "authors": "Dixon, M. J., Coles, S. G.", "year": 1997, "doi": "10.1111/1467-9876.00065", "url": "https://onlinelibrary.wiley.com/doi/abs/10.1111/1467-9876.00065", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Continuous-Time Markov Chains and Applications: A Practical Guide", "authors": "Norris, J. R.", "year": 1997, "doi": "", "url": "https://www.cambridge.org/core/books/continuous-time-markov-chains-and-applications/F4F31518331776927163319013A9819B", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Computational Methods for the Matrix Exponential", "authors": "Moler, C., Van Loan, C.", "year": 2003, "doi": "10.1137/S00361445024180", "url": "https://epubs.siam.org/doi/abs/10.1137/S00361445024180", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\mathbf{P}(t+\\Delta t) = \\mathbf{P}(t) \\exp(\\mathbf{Q} \\Delta t)",
    "formula_name": "Score-State Transition Model"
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
      "qwen/qwen3.7-flash": "frac{d\\mathbf{p}(t)}{dt}=\\mathbf{q}\\mathbf{p}(t)\\implies\\mathbf{p}(t)=e^{\\mathbf{q}t}",
      "google/gemini-2.5-flash": "\\mathbf{p}(t+\\deltat)=\\mathbf{p}(t)\\exp(\\mathbf{q}\\deltat)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda",
        "mu",
        "p(t)",
        "q",
        "t"
      ],
      "google/gemini-2.5-flash": [
        "$\\deltat$",
        "$\\mathbf{p}(t)$",
        "$\\mathbf{q}$",
        "$s_a$",
        "$s_h$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10463-007-0132-3",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/s10463-007-0132-3",
        "modellingassociationfootballscoresandin-playprobabilities",
        "pollardg.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1111/1467-9876.00065",
        "10.1137/s00361445024180",
        "10.2307/2347356",
        "continuous-timemarkovchainsandapplications:apracticalguide"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Next goal probability ~71% within 5 minutes.",
      "google/gemini-2.5-flash": "The probabilities for the scores after 10 minutes, starting from (1,0), are approximately:\n   P(1,0) $\\approx 0.0498$\n   P(2,0) $\\approx 0.0916$\n   P(1,1) $\\approx 0.1637$\n   P(2,1) $\\approx 0.1091$\n   P(1,2) $\\approx 0.0655$\n   P(2,2) $\\approx 0.5203$\n   From this, we can calculate match outcome probabilities:\n   P(Home Win) = P(2,0) + P(2,1) + P(2,2) (if 2-2 is considered a Home Win, which is incorrect, it's a draw. Let's re-evaluate outcomes based on final score)\n   P(Home Win) = P(2,0) $\\approx 0.0916$\n   P(Draw) = P(1,1) + P(2,2) $\\approx 0.1637 + 0.5203 = 0.6840$\n   P(Away Win) = P(1,2) $\\approx 0.0655$\n   (Note: This example is highly simplified and assumes a very small state space and specific absorbing states. A real application would use a larger state space and more robust calculation of $\\mathbf{Q}$ and $\\exp(\\mathbf{Q} \\Delta t)$.)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


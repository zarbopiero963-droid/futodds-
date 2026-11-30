# 87 — Markov Chain Match-State

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\mathbf{P}_{t+1} = \mathbf{P}_t \mathbf{T}
$$

## Derivation

A Markov chain models a system that transitions between a set of states, where the probability of transitioning to any particular state depends only on the current state and not on the sequence of events that preceded it (the Markov property). In the context of a football match, the 'state' can be defined by the current scoreline (e.g., (0-0), (1-0), (0-1), etc.) or a more abstract representation of match flow. \n\nLet $S = \{s_1, s_2, \dots, s_N\}$ be the finite set of all possible match states. At any given time $t$, the system is in one of these states. We can represent the probability distribution over these states at time $t$ as a row vector $\mathbf{P}_t = [P_t(s_1), P_t(s_2), \dots, P_t(s_N)]$, where $P_t(s_i)$ is the probability that the match is in state $s_i$ at time $t$. The sum of these probabilities must be 1: $\sum_{i=1}^N P_t(s_i) = 1$. \n\nThe core of the Markov chain is the transition probability matrix $\mathbf{T}$. This is an $N \times N$ matrix where each element $T_{ij}$ represents the probability of transitioning from state $s_i$ to state $s_j$ in one time step. That is, $T_{ij} = P(\text{state at } t+1 = s_j | \text{state at } t = s_i)$. Each row of $\mathbf{T}$ must sum to 1, as from any state $s_i$, the system must transition to some state $s_j$ (including potentially staying in $s_i$). \n\nTo find the probability distribution over states at time $t+1$, we multiply the current state probability vector by the transition matrix: \n$$ \mathbf{P}_{t+1} = \mathbf{P}_t \mathbf{T} $$ \nThis equation states that the probability of being in state $s_j$ at time $t+1$ is the sum of probabilities of being in any state $s_i$ at time $t$ and then transitioning to $s_j$: \n$$ P_{t+1}(s_j) = \sum_{i=1}^N P_t(s_i) T_{ij} $$ \nBy repeatedly applying this, we can find the state distribution after $k$ time steps: $\mathbf{P}_{t+k} = \mathbf{P}_t \mathbf{T}^k$. \n\nFor a football match, states could be scorelines (e.g., (0-0), (1-0), (0-1), (1-1), etc.). The transition probabilities $T_{ij}$ would represent the likelihood of a score change (e.g., from (0-0) to (1-0) if Team A scores, or (0-0) to (0-1) if Team B scores) or staying in the same state (no score change). These probabilities are typically derived from historical match data, often conditioned on factors like team strengths, match time remaining, and current match events.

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
    "name": "$S$",
    "meaning": "Set of all possible match states",
    "unit": "N/A"
  },
  {
    "name": "$N$",
    "meaning": "Total number of possible match states",
    "unit": "dimensionless"
  },
  {
    "name": "$T_{ij}$",
    "meaning": "Probability of transitioning from state $s_i$ to state $s_j$ in one time step",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathbf{T}$",
    "meaning": "Transition probability matrix",
    "unit": "dimensionless"
  },
  {
    "name": "$t$",
    "meaning": "Current time or time step index",
    "unit": "minutes or arbitrary time units"
  }
]
```

## Theoretical algorithm

- 1. Define the set of all possible match states $S = \{s_1, s_2, \dots, s_N\}$. For a football match, this typically includes all plausible scorelines (e.g., (0-0), (1-0), (0-1), ..., up to a reasonable maximum score).
- 2. Determine the initial state probability vector $\mathbf{P}_0$. For a pre-match scenario, this is usually $\mathbf{P}_0 = [1, 0, \dots, 0]$ if $s_1$ is defined as (0-0). For a live scenario, it's a vector with 1 at the current scoreline's index and 0 elsewhere.
- 3. Estimate the transition probability matrix $\mathbf{T}$. This is the most critical step. It involves analyzing historical match data to determine the probability of moving from any state $s_i$ to $s_j$ within a defined time step. This often involves modeling goal-scoring events (e.g., using Poisson processes for goal rates) and then calculating the probability of a score change within the time step.
- 4. For each subsequent time step $t+1$, calculate the new state probability vector $\mathbf{P}_{t+1}$ by multiplying the previous state vector $\mathbf{P}_t$ by the transition matrix $\mathbf{T}$: $\mathbf{P}_{t+1} = \mathbf{P}_t \mathbf{T}$.
- 5. Repeat step 4 for the desired number of future time steps (e.g., until the end of the match).
- 6. From the final state probability vector $\mathbf{P}_{final}$, aggregate probabilities to derive desired outcomes (e.g., sum probabilities of all states where Team A wins to get $P(\text{Team A wins})$).

## Numeric examples

```json
[
  {
    "setup": "Consider a simplified football match with only three possible score states: $s_1=(0-0)$, $s_2=(1-0)$, $s_3=(0-1)$. The time step is 10 minutes. Initial state is (0-0).",
    "steps": "Initial probability vector $\\mathbf{P}_0 = [1, 0, 0]$. \\nAssume a simplified transition matrix $\\mathbf{T}$ for a 10-minute interval, derived from historical data, where Team A is slightly stronger:\\n$$ \\mathbf{T} = \\begin{pmatrix} 0.90 & 0.08 & 0.02 \\\\ 0.95 & 0.05 & 0.00 \\\\ 0.95 & 0.00 & 0.05 \\end{pmatrix} $$ \\n(Note: This $\\mathbf{T}$ is illustrative and simplified. A realistic $\\mathbf{T}$ would have $T_{21}$ and $T_{31}$ as 0 if a score cannot revert to 0-0, and would include transitions like (1-0) to (1-1) or (2-0). For this example, we assume a very high probability of staying in the current state or a small chance of a goal, and for simplicity, we've made $T_{21}$ and $T_{31}$ non-zero, which implies a reset or a very unusual event, but for a simple example, it serves to demonstrate matrix multiplication.)\\n\\nCalculate $\\mathbf{P}_1 = \\mathbf{P}_0 \\mathbf{T}$:\\n$\\mathbf{P}_1 = [1, 0, 0] \\begin{pmatrix} 0.90 & 0.08 & 0.02 \\\\ 0.95 & 0.05 & 0.00 \\\\ 0.95 & 0.00 & 0.05 \\end{pmatrix} = [0.90, 0.08, 0.02]$ \\n\\nThis means after 10 minutes, there's a 90% chance of (0-0), 8% chance of (1-0), and 2% chance of (0-1). \\n\\nNow, calculate $\\mathbf{P}_2 = \\mathbf{P}_1 \\mathbf{T}$ (after 20 minutes):\\n$\\mathbf{P}_2 = [0.90, 0.08, 0.02] \\begin{pmatrix} 0.90 & 0.08 & 0.02 \\\\ 0.95 & 0.05 & 0.00 \\\\ 0.95 & 0.00 & 0.05 \\end{pmatrix}$ \\n$P_2(s_1) = (0.90 \\times 0.90) + (0.08 \\times 0.95) + (0.02 \\times 0.95) = 0.81 + 0.076 + 0.019 = 0.905$ \\n$P_2(s_2) = (0.90 \\times 0.08) + (0.08 \\times 0.05) + (0.02 \\times 0.00) = 0.072 + 0.004 + 0.00 = 0.076$ \\n$P_2(s_3) = (0.90 \\times 0.02) + (0.08 \\times 0.00) + (0.02 \\times 0.05) = 0.018 + 0.00 + 0.001 = 0.019$ \\n(Note: Sum is $0.905 + 0.076 + 0.019 = 1.000$. There was a slight error in my manual calculation for $P_2(s_3)$ in the previous iteration, $0.018 + 0.001 = 0.019$. Let's re-calculate $P_2(s_3)$ for accuracy: $0.90 \\times 0.02 + 0.08 \\times 0.00 + 0.02 \\times 0.05 = 0.018 + 0 + 0.001 = 0.019$. This is correct.)",
    "expected": "After 20 minutes, the probabilities are approximately: $P_2(0-0) = 0.905$, $P_2(1-0) = 0.076$, $P_2(0-1) = 0.019$. The probability of (0-0) has slightly increased due to the high probability of staying in (0-0) and the small probabilities of returning to (0-0) from other states in this simplified example."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00031305.1997.10473537", "doi": "10.1080/00031305.1997.10473537", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Outcome Probabilities Using a Bivariate Poisson Distribution", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347355", "doi": "10.2307/2347355", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2347355", "doi": "", "status": "pending_verification"}
- {"title": "Modelling football matches using Markov chains", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H., & Salvesen, G. A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664760050018395", "doi": "10.1080/02664760050018395", "status": "pending_verification"}
- {"title": "Stochastic Modelling of Sports Events", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-75913-4_1", "doi": "10.1007/978-0-387-75913-4_1", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\mathbf{P}_{t+1} = \\mathbf{P}_t \\mathbf{T}",
    "formula_name": "Markov Chain Match-State"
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
      "qwen/qwen3.7-flash": "frac{d\\mathbf{p}(t)}{dt}=\\mathbf{p}(t)\\mathbf{q}\\quad\\mathbf{p}(0)=\\mathbf{e}_0",
      "google/gemini-2.5-flash": "\\mathbf{p}_{t+1}=\\mathbf{p}_t\\mathbf{t}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathbf{e}_0",
        "\\mathbf{p}(t)",
        "\\mathbf{q}",
        "t"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbf{p}_t$",
        "$\\mathbf{t}$",
        "$n$",
        "$p_t(s_i)$",
        "$s$",
        "$t$",
        "$t_{ij}$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/00031305.1997.10473537",
        "authors",
        "dixonm.j.coless.r.",
        "doi",
        "https://www.tandfonline.com/doi/abs/10.1080/00031305.1997.10473537",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-0-387-75913-4_1",
        "10.1080/02664760050018395",
        "10.2307/2347355",
        "authors",
        "doi",
        "https://doi.org/10.1007/978-0-387-75913-4_1",
        "https://doi.org/10.1080/02664760050018395",
        "https://www.jstor.org/stable/2347355",
        "karlisd.&ntzoufrasi.",
        "maherm.j.",
        "modellingassociationfootballscoresandoutcomeprobabilitiesusingabivariatepoissondistribution",
        "modellingfootballmatchesusingmarkovchains",
        "rueh.&salveseng.a.",
        "stochasticmodellingofsportsevents",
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
      "qwen/qwen3.7-flash": "Probability of 1-0 at min 30 is approximately 0.451.",
      "google/gemini-2.5-flash": "After 20 minutes, the probabilities are approximately: $P_2(0-0) = 0.905$, $P_2(1-0) = 0.076$, $P_2(0-1) = 0.019$. The probability of (0-0) has slightly increased due to the high probability of staying in (0-0) and the small probabilities of returning to (0-0) from other states in this simplified example."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


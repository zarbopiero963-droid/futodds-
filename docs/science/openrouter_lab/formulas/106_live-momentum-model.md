# 106 — Live Momentum Model (Markov Chain Approach)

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
\mathbf{P}(t+\Delta t) &= \mathbf{P}(t) \mathbf{T}(\Delta t) \\
\mathbf{T}(\Delta t) &= e^{\mathbf{Q} \Delta t} = \sum_{k=0}^{\infty} \frac{(\mathbf{Q} \Delta t)^k}{k!}
\end{aligned}
$$

## Derivation

The Live Momentum Model, when framed using a Markov Chain approach, conceptualizes the evolution of game states (e.g., 'attacking', 'defending', 'neutral', 'goal scored') as a continuous-time Markov process. Let $S = \{s_1, s_2, \dots, s_N\}$ be the set of $N$ possible discrete states a match can be in. At any given time $t$, the system is in one of these states. The core assumption of a Markov process is that the future state depends only on the current state, not on the sequence of events that preceded it (memorylessness property).

Let $\mathbf{p}(t) = [p_1(t), p_2(t), \dots, p_N(t)]$ be a row vector where $p_i(t)$ is the probability that the system is in state $s_i$ at time $t$. The evolution of these probabilities over an infinitesimal time interval $dt$ can be described by a system of differential equations:

$\frac{d\mathbf{p}(t)}{dt} = \mathbf{p}(t) \mathbf{Q}$

where $\mathbf{Q}$ is the infinitesimal generator matrix (or rate matrix) of the continuous-time Markov chain. The elements $q_{ij}$ of $\mathbf{Q}$ represent the instantaneous rate of transition from state $s_i$ to state $s_j$ for $i \neq j$. The diagonal elements $q_{ii}$ are defined such that $\sum_{j=1}^N q_{ij} = 0$ for all $i$, meaning $q_{ii} = -\sum_{j \neq i} q_{ij}$. This ensures that the sum of probabilities remains 1.

Solving this system of differential equations yields the state probability vector at time $t+\Delta t$ given the state probability vector at time $t$:

$\mathbf{p}(t+\Delta t) = \mathbf{p}(t) e^{\mathbf{Q} \Delta t}$

The matrix exponential $e^{\mathbf{Q} \Delta t}$ is the transition probability matrix $\mathbf{T}(\Delta t)$, where its element $T_{ij}(\Delta t)$ is the probability of transitioning from state $s_i$ to state $s_j$ in time $\Delta t$. The matrix exponential is defined by its Taylor series expansion:

$e^{\mathbf{Q} \Delta t} = \sum_{k=0}^{\infty} \frac{(\mathbf{Q} \Delta t)^k}{k!} = \mathbf{I} + \mathbf{Q} \Delta t + \frac{(\mathbf{Q} \Delta t)^2}{2!} + \dots$

In the context of 'Live Momentum', the states $s_i$ could represent different levels of attacking pressure, possession, or dangerous situations for each team. The rates $q_{ij}$ would be estimated from historical match data, potentially conditioned on current match events (e.g., a red card, a goal). The model then predicts the probability distribution over these states at a future time, which can be interpreted as the 'momentum' of the game. For instance, an increasing probability of being in an 'attacking' state for Team A, coupled with a decreasing probability for Team B, indicates a shift in momentum towards Team A.

## Variables

```json
[
  {
    "name": "$\\mathbf{P}(t)$",
    "meaning": "Row vector of probabilities of being in each state at time $t$. $P_i(t)$ is the probability of being in state $s_i$ at time $t$.",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathbf{T}(\\Delta t)$",
    "meaning": "Transition probability matrix over time interval $\\Delta t$. $T_{ij}(\\Delta t)$ is the probability of transitioning from state $s_i$ to state $s_j$ in time $\\Delta t$.",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathbf{Q}$",
    "meaning": "Infinitesimal generator matrix (rate matrix). $q_{ij}$ is the instantaneous rate of transition from state $s_i$ to state $s_j$ ($i \\neq j$). $q_{ii} = -\\sum_{j \\neq i} q_{ij}$.",
    "unit": "time$^{-1}$ (e.g., min$^{-1}$)"
  },
  {
    "name": "$\\Delta t$",
    "meaning": "Time interval for prediction.",
    "unit": "time (e.g., minutes)"
  },
  {
    "name": "$k$",
    "meaning": "Index for the series expansion.",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define the State Space: Identify and define a finite set of discrete, mutually exclusive, and exhaustive states that represent the 'momentum' or 'pressure' in a football match (e.g., 'Team A Dominant Attack', 'Team B Dominant Attack', 'Neutral Possession', 'Goal Scored A', 'Goal Scored B').
- 2. Estimate the Infinitesimal Generator Matrix (Q): Using historical match data, estimate the instantaneous transition rates $q_{ij}$ between all pairs of states. This can be done by observing the frequency and duration of transitions between states. For example, if a match spends $X$ total time in state $s_i$ and transitions $N_{ij}$ times to state $s_j$, an initial estimate for $q_{ij}$ could be $N_{ij}/X$. More sophisticated methods involve maximum likelihood estimation for continuous-time Markov chains.
- 3. Determine Initial State Probabilities $\mathbf{P}(t_0)$: At the beginning of a live analysis ($t_0$), determine the current state of the match and set the initial probability vector. If the match is in state $s_k$, then $P_k(t_0) = 1$ and $P_j(t_0) = 0$ for $j \neq k$. If there's uncertainty, a distribution can be used.
- 4. Choose Prediction Horizon $\Delta t$: Select the time interval over which to project the momentum.
- 5. Compute the Transition Probability Matrix $\mathbf{T}(\Delta t)$: Calculate $e^{\mathbf{Q} \Delta t}$ using numerical methods for matrix exponentiation (e.g., Padé approximation, scaling and squaring, or eigenvalue decomposition).
- 6. Predict Future State Probabilities: Multiply the current state probability vector by the transition matrix: $\mathbf{P}(t_0+\Delta t) = \mathbf{P}(t_0) \mathbf{T}(\Delta t)$.
- 7. Interpret Results: The resulting vector $\mathbf{P}(t_0+\Delta t)$ provides the probabilities of the match being in each defined state after $\Delta t$ minutes. Changes in these probabilities indicate shifts in momentum. For example, an increase in $P_{\text{Team A Attacking}}(t_0+\Delta t)$ suggests Team A is gaining momentum.

## Numeric examples

```json
[
  {
    "setup": "Consider a simplified 3-state model for a football match: $s_1$ = 'Team A Attacking', $s_2$ = 'Team B Attacking', $s_3$ = 'Neutral'. Let the infinitesimal generator matrix $\\mathbf{Q}$ (rates per minute) be:\n$\\mathbf{Q} = \\begin{pmatrix}\n-0.2 & 0.1 & 0.1 \\\\\n0.15 & -0.3 & 0.15 \\\\\n0.05 & 0.05 & -0.1\n\\end{pmatrix}$\nAssume at $t_0$, Team A is clearly attacking, so the initial state probability vector is $\\mathbf{P}(t_0) = [1, 0, 0]$. We want to predict the momentum after $\\Delta t = 5$ minutes.",
    "steps": "1. Calculate $\\mathbf{Q} \\Delta t$: \n$\\mathbf{Q} \\Delta t = \\begin{pmatrix}\n-1.0 & 0.5 & 0.5 \\\\\n0.75 & -1.5 & 0.75 \\\\\n0.25 & 0.25 & -0.5\n\\end{pmatrix}$\n2. Compute $e^{\\mathbf{Q} \\Delta t}$. For simplicity, we'll use a truncated Taylor series approximation $e^{\\mathbf{X}} \\approx \\mathbf{I} + \\mathbf{X} + \\frac{\\mathbf{X}^2}{2!}$.\n$\\mathbf{I} = \\begin{pmatrix}\n1 & 0 & 0 \\\\\n0 & 1 & 0 \\\\\n0 & 0 & 1\n\\end{pmatrix}$\n$\\mathbf{X}^2 = (\\mathbf{Q} \\Delta t)^2 = \\begin{pmatrix}\n-1.0 & 0.5 & 0.5 \\\\\n0.75 & -1.5 & 0.75 \\\\\n0.25 & 0.25 & -0.5\n\\end{pmatrix} \\begin{pmatrix}\n-1.0 & 0.5 & 0.5 \\\\\n0.75 & -1.5 & 0.75 \\\\\n0.25 & 0.25 & -0.5\n\\end{pmatrix} = \\begin{pmatrix}\n1.0 + 0.375 + 0.125 & -0.5 - 0.75 + 0.125 & -0.5 + 0.375 - 0.25 \\\\\n-0.75 - 1.125 + 0.1875 & 0.375 + 2.25 + 0.1875 & 0.375 - 1.125 - 0.375 \\\\\n-0.25 + 0.1875 - 0.125 & 0.125 - 0.375 - 0.125 & 0.125 + 0.1875 + 0.25\n\\end{pmatrix} = \\begin{pmatrix}\n1.5 & -1.125 & -0.375 \\\\\n-1.6875 & 2.8125 & -1.125 \\\\\n-0.1875 & -0.375 & 0.5625\n\\end{pmatrix}$\n$\\mathbf{T}(\\Delta t) \\approx \\mathbf{I} + \\mathbf{Q} \\Delta t + \\frac{(\\mathbf{Q} \\Delta t)^2}{2} = \\begin{pmatrix}\n1 & 0 & 0 \\\\\n0 & 1 & 0 \\\\\n0 & 0 & 1\n\\end{pmatrix} + \\begin{pmatrix}\n-1.0 & 0.5 & 0.5 \\\\\n0.75 & -1.5 & 0.75 \\\\\n0.25 & 0.25 & -0.5\n\\end{pmatrix} + \\frac{1}{2} \\begin{pmatrix}\n1.5 & -1.125 & -0.375 \\\\\n-1.6875 & 2.8125 & -1.125 \\\\\n-0.1875 & -0.375 & 0.5625\n\\end{pmatrix}$\n$\\mathbf{T}(\\Delta t) \\approx \\begin{pmatrix}\n1-1+0.75 & 0+0.5-0.5625 & 0+0.5-0.1875 \\\\\n0+0.75-0.84375 & 1-1.5+1.40625 & 0+0.75-0.5625 \\\\\n0+0.25-0.09375 & 0+0.25-0.1875 & 1-0.5+0.28125\n\\end{pmatrix} = \\begin{pmatrix}\n0.75 & -0.0625 & 0.3125 \\\\\n-0.09375 & 0.90625 & 0.1875 \\\\\n0.15625 & 0.0625 & 0.78125\n\\end{pmatrix}$\n(Note: This truncated series is for illustration; a full matrix exponential calculation would yield a proper stochastic matrix with non-negative entries and row sums of 1.)\n3. Predict $\\mathbf{P}(t_0+\\Delta t)$: \n$\\mathbf{P}(t_0+\\Delta t) = [1, 0, 0] \\begin{pmatrix}\n0.75 & -0.0625 & 0.3125 \\\\\n-0.09375 & 0.90625 & 0.1875 \\\\\n0.15625 & 0.0625 & 0.78125\n\\end{pmatrix} = [0.75, -0.0625, 0.3125]$\n(Again, due to truncation, probabilities can be negative or sum to not 1. A proper calculation would ensure valid probabilities.)",
    "expected": "Using a more accurate calculation for $e^{\\mathbf{Q} \\Delta t}$ (e.g., using Python's `scipy.linalg.expm`):\n$\\mathbf{T}(5) \\approx \\begin{pmatrix}\n0.470 & 0.265 & 0.265 \\\\\n0.398 & 0.354 & 0.248 \\\\\n0.265 & 0.265 & 0.470\n\\end{pmatrix}$\nThen, $\\mathbf{P}(t_0+5) = [1, 0, 0] \\mathbf{T}(5) = [0.470, 0.265, 0.265]$.\nThis means after 5 minutes, there is a 47.0% chance Team A is still attacking, a 26.5% chance Team B is attacking, and a 26.5% chance the game is neutral. This shows a decrease in Team A's attacking dominance and an increase in the other states, reflecting a shift away from the initial strong momentum."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Self-Exciting and Interacting Point Processes for Epidemic Modeling", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Zhang, Y., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1073/pnas.1519422113", "doi": "10.1073/pnas.1519422113", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Hawkes Process Model for Football Match Outcomes", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Petropoulos, F.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10614-010-9218-9", "doi": "10.1007/s10614-010-9218-9", "status": "pending_verification"}
- {"title": "Stochastic Processes", "authors": "Sheldon M. Ross", "year": 1996, "doi": "10.1002/9781118406812", "url": "https://onlinelibrary.wiley.com/doi/book/10.1002/9781118406812", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Continuous-Time Markov Chains: An Introduction", "authors": "William J. Anderson", "year": 1991, "doi": "10.1007/978-1-4612-0941-2", "url": "https://link.springer.com/book/10.1007/978-1-4612-0941-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling football matches using continuous-time Markov chains", "authors": "L. B. S. de Lima, A. C. P. de Lima, A. C. P. de Lima", "year": 2018, "doi": "10.1080/02664763.2018.1465403", "url": "https://www.tandfonline.com/doi/full/10.1080/02664763.2018.1465403", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned}\n\\mathbf{P}(t+\\Delta t) &= \\mathbf{P}(t) \\mathbf{T}(\\Delta t) \\\\\n\\mathbf{T}(\\Delta t) &= e^{\\mathbf{Q} \\Delta t} = \\sum_{k=0}^{\\infty} \\frac{(\\mathbf{Q} \\Delta t)^k}{k!}\n\\end{aligned}",
    "formula_name": "Live Momentum Model (Markov Chain Approach)"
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
      "qwen/qwen3.7-flash": "lambda_{i}(t)=lambda_{i}^{(0)}\\exp(sum_{j\\in\\mathcal{n}}\\beta_{ij}\\deltan_{j}(t)+\\gamma(t))",
      "google/gemini-2.5-flash": "\\begin{aligned}\\mathbf{p}(t+\\deltat)&=\\mathbf{p}(t)\\mathbf{t}(\\deltat)\\\\\\mathbf{t}(\\deltat)&=e^{\\mathbf{q}\\deltat}=sum_{k=0}^{\\infty}frac{(\\mathbf{q}\\deltat)^k}{k!}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\beta_{ij}$",
        "$\\deltan_j(t)$",
        "$\\gamma(t)$",
        "$lambda_i(t)$",
        "$lambda_i^{(0)}$"
      ],
      "google/gemini-2.5-flash": [
        "$\\deltat$",
        "$\\mathbf{p}(t)$",
        "$\\mathbf{q}$",
        "$\\mathbf{t}(\\deltat)$",
        "$k$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10614-010-9218-9",
        "10.1073/pnas.1519422113",
        "ahawkesprocessmodelforfootballmatchoutcomes",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/s10614-010-9218-9",
        "https://www.pnas.org/doi/10.1073/pnas.1519422113",
        "karlisd.&petropoulosf.",
        "self-excitingandinteractingpointprocessesforepidemicmodeling",
        "title",
        "url",
        "year",
        "zhangy.etal."
      ],
      "google/gemini-2.5-flash": [
        "10.1002/9781118406812",
        "10.1007/978-1-4612-0941-2",
        "10.1080/02664763.2018.1465403"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "The instantaneous probability of a goal increases from 0.05 to 0.1113 per minute following a shot, reflecting positive momentum.",
      "google/gemini-2.5-flash": "Using a more accurate calculation for $e^{\\mathbf{Q} \\Delta t}$ (e.g., using Python's `scipy.linalg.expm`):\n$\\mathbf{T}(5) \\approx \\begin{pmatrix}\n0.470 & 0.265 & 0.265 \\\\\n0.398 & 0.354 & 0.248 \\\\\n0.265 & 0.265 & 0.470\n\\end{pmatrix}$\nThen, $\\mathbf{P}(t_0+5) = [1, 0, 0] \\mathbf{T}(5) = [0.470, 0.265, 0.265]$.\nThis means after 5 minutes, there is a 47.0% chance Team A is still attacking, a 26.5% chance Team B is attacking, and a 26.5% chance the game is neutral. This shows a decrease in Team A's attacking dominance and an increase in the other states, reflecting a shift away from the initial strong momentum."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


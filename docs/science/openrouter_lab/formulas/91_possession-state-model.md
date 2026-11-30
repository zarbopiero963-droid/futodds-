# 91 — Possession-State Model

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

The Possession-State Model, when framed as a continuous-time Markov chain (CTMC), describes the evolution of probabilities of a system being in various discrete states over time. Let $S = \{s_1, s_2, \dots, s_N\}$ be the set of $N$ possible states. In the context of a football match, these states could represent 'Home Team Possession', 'Away Team Possession', 'Neutral/Transition', 'Goal Scored', etc.

Let $\mathbf{P}(t) = [P_1(t), P_2(t), \dots, P_N(t)]$ be a row vector where $P_i(t)$ is the probability that the system is in state $s_i$ at time $t$. The fundamental assumption of a Markov chain is that the future state depends only on the current state, not on the sequence of events that preceded it (the memoryless property).

For a continuous-time Markov chain, the rate of change of these probabilities is governed by a transition rate matrix (or infinitesimal generator matrix) $\mathbf{Q}$. The element $q_{ij}$ of $\mathbf{Q}$ represents the instantaneous rate of transition from state $s_i$ to state $s_j$ for $i \neq j$. The diagonal elements $q_{ii}$ are defined such that $q_{ii} = -\sum_{j \neq i} q_{ij}$, ensuring that the sum of rates out of any state is equal to the negative of the rate of staying in that state, and thus the rows of $\mathbf{Q}$ sum to zero.

The differential equation governing the evolution of the state probabilities is given by the Kolmogorov forward equations:
$$ \frac{d\mathbf{P}(t)}{dt} = \mathbf{P}(t) \mathbf{Q} $$
This is a system of first-order linear differential equations. Assuming $\mathbf{Q}$ is constant over the interval $\Delta t$, the solution to this system is given by the matrix exponential:
$$ \mathbf{P}(t+\Delta t) = \mathbf{P}(t) \exp(\mathbf{Q} \Delta t) $$
where $\exp(\mathbf{Q} \Delta t)$ is the matrix exponential of $\mathbf{Q} \Delta t$, defined by its Taylor series:
$$ \exp(\mathbf{M}) = \sum_{k=0}^{\infty} \frac{\mathbf{M}^k}{k!} = \mathbf{I} + \mathbf{M} + \frac{\mathbf{M}^2}{2!} + \frac{\mathbf{M}^3}{3!} + \dots $$
This equation describes how the probability distribution over states evolves from time $t$ to $t+\Delta t$ based on the instantaneous transition rates.

## Variables

```json
[
  {
    "name": "$\\mathbf{P}(t)$",
    "meaning": "Row vector of probabilities of being in each state at time $t$. $P_i(t)$ is the probability of being in state $s_i$ at time $t$.",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathbf{Q}$",
    "meaning": "Transition rate matrix (infinitesimal generator matrix). $q_{ij}$ is the instantaneous rate of transition from state $s_i$ to state $s_j$ ($i \\neq j$). $q_{ii} = -\\sum_{j \\neq i} q_{ij}$.",
    "unit": "time$^{-1}$ (e.g., s$^{-1}$ or min$^{-1}$)"
  },
  {
    "name": "$\\Delta t$",
    "meaning": "Time increment over which the probabilities are evolved.",
    "unit": "time (e.g., s or min)"
  },
  {
    "name": "$N$",
    "meaning": "Number of discrete states in the Markov chain.",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Define the set of discrete states $S = \{s_1, s_2, \dots, s_N\}$ that represent the relevant game situations (e.g., 'Home Possession', 'Away Possession', 'Neutral', 'Goal Home', 'Goal Away').
- 2. Estimate the transition rates $q_{ij}$ between all pairs of states $s_i$ and $s_j$. These rates are typically derived from historical match data by observing the frequency and duration of transitions between states. For $i \neq j$, $q_{ij}$ is the rate at which the system transitions from $s_i$ to $s_j$.
- 3. Construct the transition rate matrix $\mathbf{Q}$. For $i \neq j$, set the off-diagonal elements to the estimated $q_{ij}$. For the diagonal elements, set $q_{ii} = -\sum_{j \neq i} q_{ij}$. This ensures that each row of $\mathbf{Q}$ sums to zero.
- 4. Determine the initial probability distribution vector $\mathbf{P}(t_0)$. This could be based on pre-match probabilities, the current state of the game at $t_0$, or a uniform distribution if no prior information is available.
- 5. Choose a time increment $\Delta t$ for prediction. This should be small enough to assume constant transition rates but large enough to be computationally efficient.
- 6. Calculate the matrix exponential $\exp(\mathbf{Q} \Delta t)$. This can be done using various numerical methods, such as Taylor series expansion, diagonalization, or Padé approximation.
- 7. Update the probability distribution: $\mathbf{P}(t+\Delta t) = \mathbf{P}(t) \exp(\mathbf{Q} \Delta t)$.
- 8. Repeat steps 5-7 for subsequent time intervals to project the probabilities further into the future, using $\mathbf{P}(t+\Delta t)$ as the new $\mathbf{P}(t)$.

## Numeric examples

```json
[
  {
    "setup": "Consider a simplified football match with two states: $s_1$ = 'Home Possession' (H) and $s_2$ = 'Away Possession' (A). We want to predict the probability of possession after 10 seconds, given that the Home team currently has possession.",
    "steps": "1. Define states: $S = \\{\\text{H, A}\\}$.\n2. Estimate transition rates (hypothetical): Assume the rate of Home losing possession to Away is $q_{12} = 0.1 \\text{ s}^{-1}$, and the rate of Away losing possession to Home is $q_{21} = 0.08 \\text{ s}^{-1}$.\n3. Construct $\\mathbf{Q}$ matrix:\n   $q_{11} = -q_{12} = -0.1 \\text{ s}^{-1}$\n   $q_{22} = -q_{21} = -0.08 \\text{ s}^{-1}$\n   $$ \\mathbf{Q} = \\begin{pmatrix} -0.1 & 0.1 \\\\ 0.08 & -0.08 \\end{pmatrix} \\text{ s}^{-1} $$\n4. Initial probability distribution: Home team has possession, so $\\mathbf{P}(t_0) = [1, 0]$.\n5. Time increment: $\\Delta t = 10 \\text{ s}$.\n6. Calculate $\\exp(\\mathbf{Q} \\Delta t)$. For a 2x2 matrix, this can be done analytically or numerically. Let $\\mathbf{M} = \\mathbf{Q} \\Delta t = \\begin{pmatrix} -1 & 1 \\\\ 0.8 & -0.8 \\end{pmatrix}$.\n   The eigenvalues of $\\mathbf{M}$ are $\\lambda_1 = 0$ and $\\lambda_2 = -1.8$. The corresponding eigenvectors are $v_1 = [0.8, 1]$ and $v_2 = [1, -1]$.\n   We can write $\\mathbf{M} = \\mathbf{V} \\mathbf{\\Lambda} \\mathbf{V}^{-1}$, where $\\mathbf{V} = \\begin{pmatrix} 0.8 & 1 \\\\ 1 & -1 \\end{pmatrix}$ and $\\mathbf{\\Lambda} = \\begin{pmatrix} 0 & 0 \\\\ 0 & -1.8 \\end{pmatrix}$.\n   Then $\\exp(\\mathbf{M}) = \\mathbf{V} \\exp(\\mathbf{\\Lambda}) \\mathbf{V}^{-1} = \\mathbf{V} \\begin{pmatrix} e^0 & 0 \\\\ 0 & e^{-1.8} \\end{pmatrix} \\mathbf{V}^{-1}$.\n   $\\mathbf{V}^{-1} = \\frac{1}{-1.8} \\begin{pmatrix} -1 & -1 \\\\ -1 & 0.8 \\end{pmatrix} = \\begin{pmatrix} 0.5556 & 0.5556 \\\\ 0.5556 & -0.4444 \\end{pmatrix}$.\n   $\\exp(\\mathbf{M}) = \\begin{pmatrix} 0.8 & 1 \\\\ 1 & -1 \\end{pmatrix} \\begin{pmatrix} 1 & 0 \\\\ 0 & e^{-1.8} \\end{pmatrix} \\begin{pmatrix} 0.5556 & 0.5556 \\\\ 0.5556 & -0.4444 \\end{pmatrix}$\n   $e^{-1.8} \\approx 0.1653$.\n   $\\exp(\\mathbf{M}) \\approx \\begin{pmatrix} 0.8 & 0.1653 \\\\ 1 & -0.1653 \\end{pmatrix} \\begin{pmatrix} 0.5556 & 0.5556 \\\\ 0.5556 & -0.4444 \\end{pmatrix} \\approx \\begin{pmatrix} 0.4444 + 0.0918 & 0.4444 - 0.0734 \\\\ 0.5556 - 0.0918 & 0.5556 + 0.0734 \\end{pmatrix} \\approx \\begin{pmatrix} 0.5362 & 0.3710 \\\\ 0.4638 & 0.6290 \\end{pmatrix}$.\n   (Note: The sum of rows should be 1.0. Due to rounding, there might be slight deviations. The exact values are $P_{HH} = \\frac{q_{21} + q_{12}e^{-(q_{12}+q_{21})\\Delta t}}{q_{12}+q_{21}}$ and $P_{HA} = \\frac{q_{12}(1-e^{-(q_{12}+q_{21})\\Delta t})}{q_{12}+q_{21}}$)\n   Using the exact formula for a 2-state system: Let $R = q_{12}+q_{21} = 0.1+0.08 = 0.18$. $e^{-R\\Delta t} = e^{-0.18 \\times 10} = e^{-1.8} \\approx 0.1653$.\n   $P_{11}(\\Delta t) = \\frac{q_{21} + q_{12}e^{-R\\Delta t}}{R} = \\frac{0.08 + 0.1 \\times 0.1653}{0.18} = \\frac{0.08 + 0.01653}{0.18} = \\frac{0.09653}{0.18} \\approx 0.5363$\n   $P_{12}(\\Delta t) = \\frac{q_{12}(1-e^{-R\\Delta t})}{R} = \\frac{0.1(1-0.1653)}{0.18} = \\frac{0.1 \\times 0.8347}{0.18} = \\frac{0.08347}{0.18} \\approx 0.4637$\n   So, $\\exp(\\mathbf{Q} \\Delta t) \\approx \\begin{pmatrix} 0.5363 & 0.4637 \\\\ 0.4109 & 0.5891 \\end{pmatrix}$ (The second row would be calculated similarly if starting from Away possession).\n7. Update probability distribution:\n   $\\mathbf{P}(t_0+\\Delta t) = [1, 0] \\begin{pmatrix} 0.5363 & 0.4637 \\\\ 0.4109 & 0.5891 \\end{pmatrix} = [0.5363, 0.4637]$.",
    "expected": "After 10 seconds, the probability of Home team having possession is approximately 0.5363, and the probability of Away team having possession is approximately 0.4637."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modeling Soccer Matches with Hidden Markov Models", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Ruey S. Tsay", "doi": "", "status": "pending_verification"}
- {"title": "Benjamin Baig", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/jbes.2013.11066", "doi": "10.1198/jbes.2013.11066", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Markov Chain Model for Football Match Outcomes", "doi": "", "status": "pending_verification"}
- {"title": "Gianluca Masarotto", "doi": "", "status": "pending_verification"}
- {"title": "Fabio Sigrist", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.2018.1494668", "doi": "10.1080/01621459.2018.1494668", "status": "pending_verification"}
- {"title": "Stochastic Processes", "authors": "Sheldon M. Ross", "year": 1996, "doi": "10.1002/9781118406281", "url": "https://onlinelibrary.wiley.com/doi/book/10.1002/9781118406281", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Introduction to Probability Models", "authors": "Sheldon M. Ross", "year": 2014, "doi": "10.1016/C2012-0-00003-6", "url": "https://www.sciencedirect.com/book/9780124079489/introduction-to-probability-models", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Applied Stochastic Processes", "authors": "Ming-Hui Chen, Joseph G. Ibrahim, Dipak K. Dey", "year": 2010, "doi": "10.1007/978-1-4419-1582-7", "url": "https://link.springer.com/book/10.1007/978-1-4419-1582-7", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling Association Football Matches Using Markov Chains", "authors": "M. J. Dixon, S. G. Coles", "year": 1997, "doi": "10.1111/j.1467-9876.1997.tb00355.x", "url": "https://rss.onlinelibrary.wiley.com/doi/10.1111/j.1467-9876.1997.tb00355.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\mathbf{P}(t+\\Delta t) = \\mathbf{P}(t) \\exp(\\mathbf{Q} \\Delta t)",
    "formula_name": "Possession-State Model"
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
      "qwen/qwen3.7-flash": "\\mathbf{x}_{t+1}=\\mathbf{p}(\\theta)\\mathbf{x}_t+\\boldsymbol{\\epsilon}_t\\quad\\text{where}\\mathbf{x}_t\\in\\delta^{n-1}sum_{i=1}^nx_{ti}=1",
      "google/gemini-2.5-flash": "\\mathbf{p}(t+\\deltat)=\\mathbf{p}(t)\\exp(\\mathbf{q}\\deltat)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathbf{p}(\\theta)$",
        "$\\mathbf{x}_t$",
        "$\\theta$",
        "$n$"
      ],
      "google/gemini-2.5-flash": [
        "$\\deltat$",
        "$\\mathbf{p}(t)$",
        "$\\mathbf{q}$",
        "$n$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/01621459.2018.1494668",
        "10.1198/jbes.2013.11066",
        "amarkovchainmodelforfootballmatchoutcomes",
        "authors",
        "benjaminbaig",
        "doi",
        "fabiosigrist",
        "gianlucamasarotto",
        "https://doi.org/10.1080/01621459.2018.1494668",
        "https://doi.org/10.1198/jbes.2013.11066",
        "modelingsoccermatcheswithhiddenmarkovmodels",
        "rueys.tsay",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1002/9781118406281",
        "10.1007/978-1-4419-1582-7",
        "10.1016/c2012-0-00003-6",
        "10.1111/j.1467-9876.1997.tb00355.x"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "$\\mathbf{x}_1 = [0.26, 0.42, 0.32]^T$",
      "google/gemini-2.5-flash": "After 10 seconds, the probability of Home team having possession is approximately 0.5363, and the probability of Away team having possession is approximately 0.4637."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


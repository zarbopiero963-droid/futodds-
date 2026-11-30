# I44 — Goal Distribution Entropy

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
H = - \sum_{k=0}^{G_{max}} P(X=k) \log_2(P(X=k))
$$

## Derivation

Goal Distribution Entropy quantifies the unpredictability or 'spread' of a team's goal-scoring (or conceding) pattern. It is derived from Shannon's entropy formula, which measures the average amount of information, or uncertainty, in a random variable's possible outcomes. In this context, the random variable $X$ represents the number of goals scored (or conceded) by a team in a match. The probability $P(X=k)$ is the observed frequency of scoring (or conceding) exactly $k$ goals. If a team consistently scores the same number of goals (e.g., always 1 goal), its goal distribution is highly predictable, and the entropy will be low (approaching 0). If a team scores a wide variety of goals with similar probabilities (e.g., 0, 1, 2, 3 goals all with roughly equal likelihood), its goal distribution is highly unpredictable, and the entropy will be high. The logarithm base 2 is standard in information theory, resulting in entropy measured in 'bits'. The summation covers all possible goal counts from 0 up to a practical maximum $G_{max}$. The negative sign ensures that entropy is a positive value, as $\log_2(P(X=k))$ is negative for probabilities between 0 and 1. The formula essentially averages the 'surprise' (inverse probability) of each outcome, weighted by its probability of occurrence. A higher entropy value indicates a more diverse and less predictable goal-scoring (or conceding) profile.

## Variables

```json
[
  {
    "name": "$H$",
    "meaning": "Goal Distribution Entropy",
    "unit": "bits"
  },
  {
    "name": "$P(X=k)$",
    "meaning": "Probability of scoring (or conceding) exactly $k$ goals in a match",
    "unit": "dimensionless"
  },
  {
    "name": "$k$",
    "meaning": "Number of goals scored (or conceded)",
    "unit": "goals"
  },
  {
    "name": "$G_{max}$",
    "meaning": "Maximum number of goals considered in the distribution",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. Define the scope: Decide whether to calculate entropy for goals scored (offensive entropy) or goals conceded (defensive entropy).
- 2. Collect historical data: Gather the number of goals scored (or conceded) by the team in a defined number of recent matches ($N_{hist}$).
- 3. Determine $G_{max}$: Identify the maximum number of goals scored (or conceded) in the collected data, or set a reasonable upper bound (e.g., 5 or 6 goals).
- 4. Calculate empirical probabilities: For each possible goal count $k$ from 0 to $G_{max}$, count how many times the team scored (or conceded) exactly $k$ goals. Then, calculate the empirical probability $P(X=k) = \frac{\text{count}(X=k)}{N_{hist}}$.
- 5. Apply the entropy formula: For each $k$ where $P(X=k) > 0$, calculate $-P(X=k) \log_2(P(X=k))$. If $P(X=k) = 0$, the term is $0$ (as $x \log x \to 0$ as $x \to 0$).
- 6. Sum the terms: Sum all calculated terms to obtain the total Goal Distribution Entropy $H$.

## Numeric examples

```json
[
  {
    "setup": "Consider a team's last 10 matches. Goals scored ($X$) were: 1, 2, 1, 0, 3, 1, 2, 1, 0, 1. We want to calculate the offensive Goal Distribution Entropy. $N_{hist}=10$. $G_{max}$ can be set to 3, as no goals higher than 3 were scored.",
    "steps": "1. Count occurrences: \n   - $k=0$: 2 times \n   - $k=1$: 5 times \n   - $k=2$: 2 times \n   - $k=3$: 1 time \n2. Calculate probabilities: \n   - $P(X=0) = 2/10 = 0.2$ \n   - $P(X=1) = 5/10 = 0.5$ \n   - $P(X=2) = 2/10 = 0.2$ \n   - $P(X=3) = 1/10 = 0.1$ \n3. Calculate terms for entropy: \n   - $k=0: -0.2 \\log_2(0.2) \\approx -0.2 \\cdot (-2.3219) = 0.46438$ \n   - $k=1: -0.5 \\log_2(0.5) \\approx -0.5 \\cdot (-1) = 0.5$ \n   - $k=2: -0.2 \\log_2(0.2) \\approx -0.2 \\cdot (-2.3219) = 0.46438$ \n   - $k=3: -0.1 \\log_2(0.1) \\approx -0.1 \\cdot (-3.3219) = 0.33219$ \n4. Sum the terms.",
    "expected": "$H = 0.46438 + 0.5 + 0.46438 + 0.33219 = 1.76095$ bits"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Mathematical Theory of Communication", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Claude E. Shannon", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/j.1538-7305.1948.tb01338.x", "doi": "10.1002/j.1538-7305.1948.tb01338.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/6773024", "doi": "", "status": "pending_verification"}
- {"title": "Information Theory, Inference, and Learning Algorithms", "doi": "", "status": "pending_verification"}
- {"title": "David J.C. MacKay", "doi": "", "status": "pending_verification"}
- {"title": "http://www.inference.org.uk/itprbook/book.html", "doi": "", "status": "pending_verification"}
- {"title": "The Application of Information Theory to Football Match Analysis", "doi": "", "status": "pending_verification"}
- {"title": "J. M. L. Marques, J. A. M. P. de Carvalho, J. M. S. P. de Carvalho", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-69550-1_24", "doi": "10.1007/978-3-319-69550-1_24", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "H = - \\sum_{k=0}^{G_{max}} P(X=k) \\log_2(P(X=k))",
    "formula_name": "Goal Distribution Entropy"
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
      "qwen/qwen3.7-flash": "h_g=-sum_{i=1}^{m}p_i\\log_b(p_i)\\quadp_i=frac{n_i}{n}",
      "google/gemini-2.5-flash": "h=-sum_{k=0}^{g_{max}}p(x=k)\\log_2(p(x=k))"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "b",
        "m",
        "n",
        "n_i"
      ],
      "google/gemini-2.5-flash": [
        "$g_{max}$",
        "$h$",
        "$k$",
        "$p(x=k)$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "google/gemini-2.5-flash": [
        "10.1002/j.1538-7305.1948.tb01338.x",
        "10.1007/978-3-319-69550-1_24",
        "amathematicaltheoryofcommunication",
        "authors",
        "claudee.shannon",
        "davidj.c.mackay",
        "doi",
        "http://www.inference.org.uk/itprbook/book.html",
        "https://ieeexplore.ieee.org/document/6773024",
        "https://link.springer.com/chapter/10.1007/978-3-319-69550-1_24",
        "informationtheoryinferenceandlearningalgorithms",
        "j.m.l.marquesj.a.m.p.decarvalhoj.m.s.p.decarvalho",
        "theapplicationofinformationtheorytofootballmatchanalysis",
        "title",
        "url",
        "year"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


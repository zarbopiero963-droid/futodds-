# I91 — Corner Burst Probability

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P(\text{Corner Burst}) &= P(C_1 \cap C_2 \cap \dots \cap C_k) \\ &= P(C_1) \cdot P(C_2 | C_1) \cdot P(C_3 | C_1 \cap C_2) \cdot \dots \cdot P(C_k | C_1 \cap \dots \cap C_{k-1}) \end{aligned}
$$

## Derivation

Similar to the Goal Chain Probability, the probability of a 'Corner Burst' – a rapid succession of corner kicks – is derived using the chain rule of probability. A corner kick is a significant event in football, often indicating sustained attacking pressure. A 'burst' implies that these events are not independent but are clustered in time, suggesting a period of dominance or tactical focus by one team. The conditional probabilities $P(C_i | \text{previous corners})$ are critical. For example, winning one corner might increase the likelihood of winning another shortly after if the attacking pressure is maintained, or decrease it if the ball is cleared effectively. The definition of a 'burst' typically involves a minimum number of corners ($k$) within a specified short time window ($\Delta t$). If corners were independent, the formula would simplify to $P(C_1) \cdot P(C_2) \cdot \dots \cdot P(C_k)$, but this is generally not the case in live football.

## Variables

```json
[
  {
    "name": "$P(\\text{Corner Burst})$",
    "meaning": "The probability of a specific sequence of $k$ corner kicks occurring.",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(C_i)$",
    "meaning": "The marginal probability of the $i$-th corner kick in the sequence occurring.",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(C_i | C_1 \\cap \\dots \\cap C_{i-1})$",
    "meaning": "The conditional probability of the $i$-th corner kick occurring, given that the previous $i-1$ corner kicks in the sequence have already occurred.",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$k$",
    "meaning": "The number of corner kicks in the specific 'burst' being considered.",
    "unit": "dimensionless (count)"
  }
]
```

## Theoretical algorithm

- 1. Define the specific 'Corner Burst' event: Specify the minimum number of corners ($k_{min}$), the team involved (e.g., Team A), and the maximum time window ($\Delta t$) within which these corners must occur to constitute a burst.
- 2. Estimate the initial probability of the first corner ($P(C_1)$): This can be derived from pre-match statistics, live attacking pressure metrics (e.g., possession in final third, shots blocked), and current match state.
- 3. For each subsequent corner $i$ in the burst (from $i=2$ to $k_{min}$):
-    a. Update the match state: Account for the previous $i-1$ corners having occurred, including changes in possession, field position, and potential momentum shifts.
-    b. Estimate the conditional probability $P(C_i | C_1 \cap \dots \cap C_{i-1})$: This estimation should incorporate the updated match state, the time elapsed since the previous corner, and any pressure factors. For example, a Poisson rate might be adjusted: $\mu' = \mu \cdot \beta$, where $\beta$ is a pressure factor.
-    c. The probability of a corner occurring within the remaining time of the window $\Delta t$ after the previous corner can be calculated using a survival function or exponential distribution if a Poisson process is assumed: $P(\text{Corner within } \Delta t') = 1 - e^{-\mu' \Delta t'}$.
- 4. Multiply all probabilities: $P(\text{Corner Burst}) = P(C_1) \cdot P(C_2 | C_1) \cdot \dots \cdot P(C_{k_{min}} | C_1 \cap \dots \cap C_{k_{min}-1})$.
- 5. If the exact number of corners is not fixed but a minimum is specified, sum the probabilities for $k_{min}, k_{min}+1, \dots$ corners within the window, or use a negative binomial distribution if appropriate.

## Numeric examples

```json
[
  {
    "setup": "Consider a 'Corner Burst' defined as Team B winning 3 corners within a 3-minute window. Current match state: 0-0 in the 60th minute. Team B's average corner rate is $\\mu_B = 0.1$ corners/min. Assume a pressure factor $\\beta = 1.1$ for Team B after winning a corner, reflecting sustained attack.",
    "steps": "1. Probability of Team B winning the first corner ($P(C_1)$) within the next 3 minutes: $P(C_1 \\text{ in } 3 \\text{ min}) = 1 - e^{-\\mu_B \\cdot 3} = 1 - e^{-0.1 \\cdot 3} = 1 - e^{-0.3} \\approx 0.2592$.\n2. After Team B wins the first corner, its rate is adjusted by the pressure factor: $\\mu_B' = \\mu_B \\cdot \\beta = 0.1 \\cdot 1.1 = 0.11$ corners/min.\n3. Assume the second corner must occur within the remaining time of the 3-minute window. For simplicity, let's use an average remaining time of $3/2 = 1.5$ minutes for the conditional probability of the second corner.\n4. Probability of Team B winning the second corner ($P(C_2 | C_1)$) within 1.5 minutes: $P(C_2 \\text{ in } 1.5 \\text{ min} | C_1) = 1 - e^{-\\mu_B' \\cdot 1.5} = 1 - e^{-0.11 \\cdot 1.5} = 1 - e^{-0.165} \\approx 0.1523$.\n5. After Team B wins the second corner, its rate is adjusted again (assuming sustained pressure): $\\mu_B'' = \\mu_B' \\cdot \\beta = 0.11 \\cdot 1.1 = 0.121$ corners/min.\n6. Assume the third corner must occur within the remaining time of the 3-minute window. For simplicity, let's use an average remaining time of $3/3 = 1$ minute for the conditional probability of the third corner (or more accurately, $3/3$ if the first two were evenly spaced, or $3/N$ for N events).\n7. Probability of Team B winning the third corner ($P(C_3 | C_1 \\cap C_2)$) within 1 minute: $P(C_3 \\text{ in } 1 \\text{ min} | C_1 \\cap C_2) = 1 - e^{-\\mu_B'' \\cdot 1} = 1 - e^{-0.121 \\cdot 1} = 1 - e^{-0.121} \\approx 0.1140$.\n8. Total Corner Burst Probability: $P(\\text{Corner Burst}) = P(C_1) \\cdot P(C_2 | C_1) \\cdot P(C_3 | C_1 \\cap C_2) = 0.2592 \\cdot 0.1523 \\cdot 0.1140 \\approx 0.00450$.",
    "expected": "The probability of Team B winning 3 corners within a 3-minute window, given the assumptions, is approximately 0.450%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical analysis of corner kicks in professional soccer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dimitriadis T, Leung HW, Dobson S", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/1750984X.2011.11928913", "doi": "10.1080/1750984X.2011.11928913", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling the number of corners in English Premier League matches", "doi": "", "status": "pending_verification"}
- {"title": "McHale IG, Atkins BA", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10479-011-0956-6", "doi": "10.1007/s10479-011-0956-6", "status": "pending_verification"}
- {"title": "Modelling football matches using a time-varying Poisson process", "authors": "Maher, M. J.", "year": 1982, "doi": "10.2307/2347356", "url": "https://doi.org/10.2307/2347356", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Bayesian hierarchical model for predicting the outcome of football matches", "authors": "Karlis, D., Ntzoufras, I.", "year": 2003, "doi": "10.1111/1467-9876.00406", "url": "https://doi.org/10.1111/1467-9876.00406", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling the number of goals and corners in football matches", "authors": "Dixon, M. J., Coles, S. G.", "year": 1997, "doi": "10.1111/1467-9876.00065", "url": "https://doi.org/10.1111/1467-9876.00065", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P(\\text{Corner Burst}) &= P(C_1 \\cap C_2 \\cap \\dots \\cap C_k) \\\\ &= P(C_1) \\cdot P(C_2 | C_1) \\cdot P(C_3 | C_1 \\cap C_2) \\cdot \\dots \\cdot P(C_k | C_1 \\cap \\dots \\cap C_{k-1}) \\end{aligned}",
    "formula_name": "Corner Burst Probability"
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
      "qwen/qwen3.7-flash": "\\mathcal{p}_{\\text{burst}}(k|t)=frac{(mu(t))^ke^{-mu(t)}}{k!}",
      "google/gemini-2.5-flash": "\\begin{aligned}p(\\text{cornerburst})&=p(c_1\\capc_2\\cap\\dots\\capc_k)\\\\&=p(c_1)\\cdotp(c_2|c_1)\\cdotp(c_3|c_1\\capc_2)\\cdot\\dots\\cdotp(c_k|c_1\\cap\\dots\\capc_{k-1})\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathcal{p}_{\\text{burst}}(k|t)$",
        "$k$",
        "$mu(t)$",
        "$t$"
      ],
      "google/gemini-2.5-flash": [
        "$k$",
        "$p(\\text{cornerburst})$",
        "$p(c_i)$",
        "$p(c_i|c_1\\cap\\dots\\capc_{i-1})$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10479-011-0956-6",
        "10.1080/1750984x.2011.11928913",
        "authors",
        "dimitriadistleunghwdobsons",
        "doi",
        "https://doi.org/10.1007/s10479-011-0956-6",
        "https://doi.org/10.1080/1750984x.2011.11928913",
        "mchaleigatkinsba",
        "modellingthenumberofcornersinenglishpremierleaguematches",
        "statisticalanalysisofcornerkicksinprofessionalsoccer",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1111/1467-9876.00065",
        "10.1111/1467-9876.00406",
        "10.2307/2347356"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Approximately 3.7% chance of 2 or more corners in the next 2 minutes.",
      "google/gemini-2.5-flash": "The probability of Team B winning 3 corners within a 3-minute window, given the assumptions, is approximately 0.450%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


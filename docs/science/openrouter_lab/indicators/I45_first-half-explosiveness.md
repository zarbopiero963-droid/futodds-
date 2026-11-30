# I45 — First Half Explosiveness

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{FHE} = \frac{\sum_{i=1}^{N} (G_{1H,i} - E_{1H,i})}{\sum_{i=1}^{N} E_{1H,i}}
$$

## Derivation

The concept of 'explosiveness' in a sporting context often refers to a rapid and significant deviation from an expected baseline, particularly in the initial phases of an event. For football, 'First Half Explosiveness' (FHE) quantifies how much a team's actual goal-scoring performance in the first half of matches deviates from its expected performance over a series of games. A positive FHE indicates that a team tends to score more goals than expected in the first half, suggesting an ability to start matches strongly. Conversely, a negative FHE suggests a slower start.

Let $G_{1H,i}$ be the actual number of goals scored by a team in the first half of match $i$. Let $E_{1H,i}$ be the expected number of goals for that team in the first half of match $i$. The difference $(G_{1H,i} - E_{1H,i})$ represents the deviation from expectation for a single match. Summing these deviations over $N$ matches gives the total deviation: $\sum_{i=1}^{N} (G_{1H,i} - E_{1H,i})$.

To normalize this total deviation and make it comparable across teams with different overall scoring rates, it is divided by the total expected goals over the same period: $\sum_{i=1}^{N} E_{1H,i}$. This normalization ensures that a team that consistently scores slightly more than expected in low-scoring games is not disproportionately penalized or rewarded compared to a team in high-scoring games. The ratio thus represents the average fractional deviation from expected first-half goals.

The expected goals $E_{1H,i}$ are typically derived from a statistical model (e.g., Poisson regression, xG models) that considers various match factors such as shot quality, location, and pre-match probabilities.

## Variables

```json
[
  {
    "name": "FHE",
    "meaning": "First Half Explosiveness indicator",
    "unit": "dimensionless"
  },
  {
    "name": "$G_{1H,i}$",
    "meaning": "Actual goals scored by the team in the first half of match $i$",
    "unit": "goals"
  },
  {
    "name": "$E_{1H,i}$",
    "meaning": "Expected goals (xG) for the team in the first half of match $i$",
    "unit": "goals"
  },
  {
    "name": "$N$",
    "meaning": "Total number of matches considered",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. For each of the $N$ historical matches for the team, collect the actual goals scored in the first half ($G_{1H,i}$).
- 2. For each of the $N$ historical matches, calculate the Expected Goals (xG) for the team in the first half ($E_{1H,i}$). This typically involves summing the xG values of all shots taken by the team in the first half of match $i$, as determined by a pre-trained xG model.
- 3. Sum all actual first-half goals: $\sum_{i=1}^{N} G_{1H,i}$.
- 4. Sum all expected first-half goals: $\sum_{i=1}^{N} E_{1H,i}$.
- 5. Calculate the First Half Explosiveness (FHE) using the formula: $\text{FHE} = \frac{\sum_{i=1}^{N} G_{1H,i} - \sum_{i=1}^{N} E_{1H,i}}{\sum_{i=1}^{N} E_{1H,i}}$. Note that this is equivalent to $\frac{\sum_{i=1}^{N} (G_{1H,i} - E_{1H,i})}{\sum_{i=1}^{N} E_{1H,i}}$.

## Numeric examples

```json
[
  {
    "setup": "Consider a team over 5 matches. We want to calculate its First Half Explosiveness.",
    "steps": "Match 1: $G_{1H,1}=1$, $E_{1H,1}=0.8$\nMatch 2: $G_{1H,2}=0$, $E_{1H,2}=0.5$\nMatch 3: $G_{1H,3}=2$, $E_{1H,3}=1.2$\nMatch 4: $G_{1H,4}=1$, $E_{1H,4}=1.0$\nMatch 5: $G_{1H,5}=0$, $E_{1H,5}=0.7$\n\n1. Sum of actual first-half goals: $\\sum G_{1H,i} = 1 + 0 + 2 + 1 + 0 = 4$\n2. Sum of expected first-half goals: $\\sum E_{1H,i} = 0.8 + 0.5 + 1.2 + 1.0 + 0.7 = 4.2$\n3. Calculate FHE: $\\text{FHE} = \\frac{4 - 4.2}{4.2} = \\frac{-0.2}{4.2} \\approx -0.0476$",
    "expected": "FHE $\\approx -0.0476$. This indicates that, over these 5 matches, the team scored slightly fewer goals than expected in the first half."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "External and internal load: the use of acute:chronic workload ratios in sport", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Gabbett TJ", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1136/bjsports-2016-096583", "doi": "10.1136/bjsports-2016-096583", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://bjsm.bmj.com/content/50/11/634", "doi": "", "status": "pending_verification"}
- {"title": "Quantifying the metabolic cost of locomotion in elite soccer players", "doi": "", "status": "pending_verification"}
- {"title": "Di Prampero PE, Fusi S, Sepulcri L", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s00421-005-0003-8", "doi": "10.1007/s00421-005-0003-8", "status": "pending_verification"}
- {"title": "Expected Goals (xG) in Football: An Introduction", "authors": "S. L. G. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L", "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{FHE} = \\frac{\\sum_{i=1}^{N} (G_{1H,i} - E_{1H,i})}{\\sum_{i=1}^{N} E_{1H,i}}",
    "formula_name": "First Half Explosiveness"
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
      "qwen/qwen3.7-flash": "\\text{fhe}=frac{1}{t_{1h}}int_{0}^{t_{1h}}(\\alpha\\cdotfrac{d^2x_i(t)}{dt^2}+\\beta\\cdot\\|\\mathbf{v}_i(t)\\|^2)dt-\\gamma\\cdotsigma_{\\text{noise}}",
      "google/gemini-2.5-flash": "\\text{fhe}=frac{sum_{i=1}^{n}(g_{1hi}-e_{1hi})}{sum_{i=1}^{n}e_{1hi}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "alpha",
        "beta",
        "t_1h",
        "v_i(t)",
        "x_i(t)"
      ],
      "google/gemini-2.5-flash": [
        "$e_{1hi}$",
        "$g_{1hi}$",
        "$n$",
        "fhe"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s00421-005-0003-8",
        "10.1136/bjsports-2016-096583",
        "authors",
        "dipramperopefusissepulcril",
        "doi",
        "externalandinternalload:theuseofacute:chronicworkloadratiosinsport",
        "gabbetttj",
        "https://bjsm.bmj.com/content/50/11/634",
        "https://link.springer.com/article/10.1007/s00421-005-0003-8",
        "quantifyingthemetaboliccostoflocomotioninelitesoccerplayers",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "expectedgoals(xg)infootball:anintroduction"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "~31.13 units of explosive intensity",
      "google/gemini-2.5-flash": "FHE $\\approx -0.0476$. This indicates that, over these 5 matches, the team scored slightly fewer goals than expected in the first half."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


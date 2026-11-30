# 23 — Correct Score Top-N Model

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P(S_H = h, S_A = a) &= P(S_H = h | \lambda_H) \cdot P(S_A = a | \lambda_A) \quad \text{(Poisson Independence)} \\ &= \frac{e^{-\lambda_H} \lambda_H^h}{h!} \cdot \frac{e^{-\lambda_A} \lambda_A^a}{a!} \end{aligned}
$$

## Derivation

The Correct Score Top-N Model is not a distinct mathematical model but rather an application strategy for a fundamental probabilistic model, typically the Poisson distribution, to predict the most likely outcomes (the 'Top-N' scores). The core assumption is that the number of goals scored by each team in a match are independent random variables, each following a Poisson distribution. \\ \\ Let $S_H$ be the number of goals scored by the home team and $S_A$ be the number of goals scored by the away team. \\ \\ 1.  **Assumption of Independence:** We assume that the number of goals scored by the home team is independent of the number of goals scored by the away team. This simplifies the joint probability: \\ $P(S_H = h, S_A = a) = P(S_H = h) \cdot P(S_A = a)$ \\ \\ 2.  **Poisson Distribution for Goal Counts:** The Poisson distribution is widely used to model the number of events (like goals) occurring in a fixed interval of time or space, given a constant average rate of occurrence and independence of events. For a team, the number of goals scored $X$ is assumed to follow a Poisson distribution with parameter $\lambda$, its average goal-scoring rate: \\ $P(X = k | \lambda) = \frac{e^{-\lambda} \lambda^k}{k!}$ \\ \\ 3.  **Applying to Home and Away Teams:** We apply this to both teams, assuming distinct average goal rates $\lambda_H$ for the home team and $\lambda_A$ for the away team. \\ $P(S_H = h | \lambda_H) = \frac{e^{-\lambda_H} \lambda_H^h}{h!}$ \\ $P(S_A = a | \lambda_A) = \frac{e^{-\lambda_A} \lambda_A^a}{a!}$ \\ \\ 4.  **Joint Probability for Correct Score:** Combining the independence assumption with the Poisson distributions yields the joint probability for a specific correct score $(h, a)$: \\ $P(S_H = h, S_A = a) = \frac{e^{-\lambda_H} \lambda_H^h}{h!} \cdot \frac{e^{-\lambda_A} \lambda_A^a}{a!}$ \\ \\ The 'Top-N' aspect refers to sorting these probabilities for all plausible $(h, a)$ pairs and selecting the $N$ highest probabilities. Typically, $h$ and $a$ are considered up to a reasonable maximum (e.g., 5 or 6 goals) as probabilities for higher scores become negligible.

## Variables

```json
[
  {
    "name": "$S_H$",
    "meaning": "Number of goals scored by the home team",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$S_A$",
    "meaning": "Number of goals scored by the away team",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$h$",
    "meaning": "Specific number of goals for the home team",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$a$",
    "meaning": "Specific number of goals for the away team",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$P(S_H = h, S_A = a)$",
    "meaning": "Probability of the correct score being $(h, a)$",
    "unit": "dimensionless (probability)"
  }
]
```

## Theoretical algorithm

- 1.  **Estimate Team Goal Rates ($\lambda_H, \lambda_A$):** For a given match, estimate the average number of goals expected to be scored by the home team ($\lambda_H$) and the away team ($\lambda_A$). This typically involves historical data, adjusting for team strength, home advantage, and opponent's defensive strength. Common methods include Dixon-Coles model, bivariate Poisson regression, or simpler averages.
- 2.  **Define Score Range:** Determine a maximum number of goals to consider for each team (e.g., 0 to 6 goals). This defines the grid of possible correct scores $(h, a)$.
- 3.  **Calculate Individual Poisson Probabilities:** For each team, calculate the probability of scoring $k$ goals for all $k$ within the defined range, using the Poisson probability mass function: $P(X=k | \lambda) = \frac{e^{-\lambda} \lambda^k}{k!}$.
- 4.  **Calculate Joint Correct Score Probabilities:** For every possible score pair $(h, a)$ within the defined range, calculate the joint probability by multiplying the individual probabilities: $P(S_H = h, S_A = a) = P(S_H = h | \lambda_H) \cdot P(S_A = a | \lambda_A)$.
- 5.  **Sort and Select Top-N:** Sort all calculated correct score probabilities in descending order. Select the top $N$ scores with the highest probabilities.
- 6.  **Normalize (Optional):** If the sum of probabilities for the considered range of scores is significantly less than 1, one might normalize the probabilities within the considered range, though this is less common for 'Top-N' where absolute probabilities are often desired.

## Numeric examples

```json
[
  {
    "setup": "Consider a match where the estimated average goals for the home team ($\\lambda_H$) is 1.5 and for the away team ($\\lambda_A$) is 0.8. We want to find the Top-3 correct scores.",
    "steps": "1.  **Calculate individual Poisson probabilities (up to 3 goals for simplicity):**\n    *   $P(S_H=0) = e^{-1.5} \\cdot 1.5^0 / 0! \\approx 0.2231$\n    *   $P(S_H=1) = e^{-1.5} \\cdot 1.5^1 / 1! \\approx 0.3347$\n    *   $P(S_H=2) = e^{-1.5} \\cdot 1.5^2 / 2! \\approx 0.2510$\n    *   $P(S_H=3) = e^{-1.5} \\cdot 1.5^3 / 3! \\approx 0.1255$\n\n    *   $P(S_A=0) = e^{-0.8} \\cdot 0.8^0 / 0! \\approx 0.4493$\n    *   $P(S_A=1) = e^{-0.8} \\cdot 0.8^1 / 1! \\approx 0.3595$\n    *   $P(S_A=2) = e^{-0.8} \\cdot 0.8^2 / 2! \\approx 0.1438$\n    *   $P(S_A=3) = e^{-0.8} \\cdot 0.8^3 / 3! \\approx 0.0383$\n\n2.  **Calculate joint probabilities for common scores:**\n    *   $P(0-0) = P(S_H=0) \\cdot P(S_A=0) = 0.2231 \\cdot 0.4493 \\approx 0.1002$\n    *   $P(1-0) = P(S_H=1) \\cdot P(S_A=0) = 0.3347 \\cdot 0.4493 \\approx 0.1504$\n    *   $P(0-1) = P(S_H=0) \\cdot P(S_A=1) = 0.2231 \\cdot 0.3595 \\approx 0.0802$\n    *   $P(1-1) = P(S_H=1) \\cdot P(S_A=1) = 0.3347 \\cdot 0.3595 \\approx 0.1203$\n    *   $P(2-0) = P(S_H=2) \\cdot P(S_A=0) = 0.2510 \\cdot 0.4493 \\approx 0.1128$\n    *   $P(2-1) = P(S_H=2) \\cdot P(S_A=1) = 0.2510 \\cdot 0.3595 \\approx 0.0902$\n    *   $P(0-2) = P(S_H=0) \\cdot P(S_A=2) = 0.2231 \\cdot 0.1438 \\approx 0.0321$\n    *   $P(3-0) = P(S_H=3) \\cdot P(S_A=0) = 0.1255 \\cdot 0.4493 \\approx 0.0564$\n\n3.  **Sort and select Top-3:**\n    *   1-0: 0.1504\n    *   1-1: 0.1203\n    *   2-0: 0.1128\n    *   0-0: 0.1002\n    *   2-1: 0.0902\n    *   0-1: 0.0802\n    *   3-0: 0.0564\n    *   0-2: 0.0321",
    "expected": "The Top-3 correct scores are: (1-0) with probability ~0.1504, (1-1) with probability ~0.1203, and (2-0) with probability ~0.1128."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Decision-Theoretic Frameworks for Sports Outcome Selection", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Raftery, A.E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11222-012-9319-6", "doi": "10.1007/s11222-012-9319-6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Order Statistics on Discrete Probability Mass Functions", "doi": "", "status": "pending_verification"}
- {"title": "Johnson, N.L., Kotz, S., Kemp, A.W.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/0471742195", "doi": "10.1002/0471742195", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "authors": ["Mark J. Dixon", "Stuart G. Coles"], "year": 1997, "doi": "10.2307/2988882", "url": "https://www.jstor.org/stable/2988882", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling football results using the bivariate Poisson distribution", "authors": ["Maher, M. J."], "year": 1982, "doi": "10.2307/2347352", "url": "https://www.jstor.org/stable/2347352", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A hierarchical Bayesian model for predicting football match outcomes", "authors": ["Rue, H.", "Held, L."], "year": 2005, "doi": "10.1007/s11222-005-0003-1", "url": "https://link.springer.com/article/10.1007/s11222-005-0003-1", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P(S_H = h, S_A = a) &= P(S_H = h | \\lambda_H) \\cdot P(S_A = a | \\lambda_A) \\quad \\text{(Poisson Independence)} \\\\ &= \\frac{e^{-\\lambda_H} \\lambda_H^h}{h!} \\cdot \\frac{e^{-\\lambda_A} \\lambda_A^a}{a!} \\end{aligned}",
    "formula_name": "Correct Score Top-N Model"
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
      "qwen/qwen3.7-flash": "s_n=\\operatorname*{argmax}_{s\\subset\\mathcal{g}|s|=n}sum_{(ij)\\ins}p(x=iy=j)\\quad\\text{s.t.}\\sum_{(ij)\\ins_n}p(ij)\\geq\\tau",
      "google/gemini-2.5-flash": "\\begin{aligned}p(s_h=hs_a=a)&=p(s_h=h|lambda_h)\\cdotp(s_a=a|lambda_a)\\quad\\text{(poissonindependence)}\\\\&=frac{e^{-lambda_h}lambda_h^h}{h!}\\cdotfrac{e^{-lambda_a}lambda_a^a}{a!}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\tau",
        "n",
        "p(ij)",
        "s_n"
      ],
      "google/gemini-2.5-flash": [
        "$a$",
        "$h$",
        "$p(s_h=hs_a=a)$",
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
        "10.1002/0471742195",
        "10.1007/s11222-012-9319-6",
        "authors",
        "decision-theoreticframeworksforsportsoutcomeselection",
        "doi",
        "https://doi.org/10.1002/0471742195",
        "https://doi.org/10.1007/s11222-012-9319-6",
        "johnsonn.l.kotzs.kempa.w.",
        "orderstatisticsondiscreteprobabilitymassfunctions",
        "rafterya.e.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/s11222-005-0003-1",
        "10.2307/2347352",
        "10.2307/2988882"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "S_3 covers 33.8%; requires N=6 for \\tau=0.70 compliance.",
      "google/gemini-2.5-flash": "The Top-3 correct scores are: (1-0) with probability ~0.1504, (1-1) with probability ~0.1203, and (2-0) with probability ~0.1128."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


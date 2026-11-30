# 200 — Team Totals Engine

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned}
P(T_i > O) &= \sum_{g=O+1}^{\infty} P(T_i = g)\\ 
P(T_i < O) &= \sum_{g=0}^{O-1} P(T_i = g)\\ 
P(T_i = O) &= P(T_i = O)
\end{aligned}
$$

## Derivation

The Team Totals market focuses on the number of goals scored by a single team in a match, independent of the opponent's score. The 'engine' calculates the probabilities for a specific team to score 'Over' or 'Under' a given goal line, or exactly 'On' the line. This requires a probabilistic model for the number of goals scored by that individual team.

Let $T_i$ be the number of goals scored by team $i$ in a match. We assume a probability distribution $P(T_i = g)$ for team $i$ scoring $g$ goals. This distribution is typically derived from a Poisson or Negative Binomial model, or more complex statistical models trained on historical data, focusing on the attacking strength of team $i$ and the defensive strength of its opponent.

An 'Over/Under' line, denoted by $O$, is a numerical value (e.g., 0.5, 1.0, 1.5, 2.0) representing the threshold for the total goals. The market offers three potential outcomes for a given line $O$:

1.  **Over $O$ goals:** Team $i$ scores strictly more than $O$ goals. The probability is the sum of probabilities for all integer goal counts $g$ such that $g > O$.
2.  **Under $O$ goals:** Team $i$ scores strictly less than $O$ goals. The probability is the sum of probabilities for all integer goal counts $g$ such that $g < O$.
3.  **On $O$ goals (Push/Refund):** Team $i$ scores exactly $O$ goals. This outcome is only possible if $O$ is an integer. If $O$ is a half-integer (e.g., 1.5), then this outcome is impossible, and the market only has 'Over' and 'Under' options.

Let's formalize these probabilities:

*   **Probability of Over $O$ goals:**
    $P(T_i > O) = \sum_{g=\lfloor O \rfloor + 1}^{\infty} P(T_i = g)$
    Here, $\lfloor O \rfloor$ is the floor function, meaning the largest integer less than or equal to $O$. So, if $O=1.5$, $\lfloor O \rfloor + 1 = 2$. If $O=1.0$, $\lfloor O \rfloor + 1 = 2$.

*   **Probability of Under $O$ goals:**
    $P(T_i < O) = \sum_{g=0}^{\lceil O \rceil - 1} P(T_i = g)$
    Here, $\lceil O \rceil$ is the ceiling function, meaning the smallest integer greater than or equal to $O$. So, if $O=1.5$, $\lceil O \rceil - 1 = 1$. If $O=1.0$, $\lceil O \rceil - 1 = 0$.

*   **Probability of Exactly $O$ goals (Push):**
    $P(T_i = O) = P(T_i = O)$ if $O$ is an integer, otherwise $0$.

For half-integer lines (e.g., 1.5), the sum of $P(T_i > O)$ and $P(T_i < O)$ must equal 1, as there is no 'push' outcome. For integer lines (e.g., 1.0), the sum of $P(T_i > O)$, $P(T_i < O)$, and $P(T_i = O)$ must equal 1.

The sums are theoretically infinite but practically truncated at a reasonable maximum number of goals (e.g., 6-8 goals), as probabilities for higher scores become negligible.

## Variables

```json
[
  {
    "name": "$T_i$",
    "meaning": "Number of goals scored by team $i$",
    "unit": "goals"
  },
  {
    "name": "$g$",
    "meaning": "Specific outcome for team $i$'s goals",
    "unit": "goals"
  },
  {
    "name": "$P(T_i = g)$",
    "meaning": "Probability of team $i$ scoring $g$ goals",
    "unit": "dimensionless"
  },
  {
    "name": "$O$",
    "meaning": "Over/Under goal line for team $i$",
    "unit": "goals"
  },
  {
    "name": "$P(T_i > O)$",
    "meaning": "Probability of team $i$ scoring Over $O$ goals",
    "unit": "dimensionless"
  },
  {
    "name": "$P(T_i < O)$",
    "meaning": "Probability of team $i$ scoring Under $O$ goals",
    "unit": "dimensionless"
  },
  {
    "name": "$P(T_i = O)$",
    "meaning": "Probability of team $i$ scoring exactly $O$ goals (push)",
    "unit": "dimensionless"
  },
  {
    "name": "$\\lfloor O \\rfloor$",
    "meaning": "Floor function, largest integer less than or equal to $O$",
    "unit": "goals"
  },
  {
    "name": "$\\lceil O \\rceil$",
    "meaning": "Ceiling function, smallest integer greater than or equal to $O$",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. Obtain the probability distribution $P(T_i = g)$ for team $i$ scoring $g$ goals, for all relevant integer goal counts $g$. This typically involves fitting a statistical model (e.g., Poisson, Negative Binomial) to historical match data, considering team $i$'s attacking strength, its opponent's defensive strength, home/away advantage, and other factors.
- 2. Define the specific Team Totals line $O$ to be evaluated (e.g., 1.5 goals for Team A).
- 3. Calculate $P(T_i > O)$ by summing $P(T_i = g)$ for all integer $g$ such that $g > O$. The summation starts from $\lfloor O \rfloor + 1$ up to $G_{max}$.
- 4. Calculate $P(T_i < O)$ by summing $P(T_i = g)$ for all integer $g$ such that $g < O$. The summation starts from $0$ up to $\lceil O \rceil - 1$.
- 5. If $O$ is an integer, calculate $P(T_i = O)$ as $P(T_i = O)$. If $O$ is a half-integer, $P(T_i = O) = 0$.
- 6. Verify that the sum of the calculated probabilities equals 1. For half-integer lines, $P(T_i > O) + P(T_i < O) = 1$. For integer lines, $P(T_i > O) + P(T_i < O) + P(T_i = O) = 1$.

## Numeric examples

```json
[
  {
    "setup": "Consider Team A's goal-scoring probability distribution for a match:\n$P(T_A=0) = 0.25$\n$P(T_A=1) = 0.35$\n$P(T_A=2) = 0.20$\n$P(T_A=3) = 0.10$\n$P(T_A=4) = 0.05$\n$P(T_A \\ge 5) = 0.05$\n(Sum of probabilities = 1.00)\n\nWe want to calculate the probabilities for Team A Total Goals Over/Under 1.5.",
    "steps": "The Over/Under line is $O = 1.5$.\n\n1.  **Calculate $P(T_A > 1.5)$ (Over 1.5 goals):**\n    This means Team A scores 2 goals or more. So, $g$ must be $\\ge 2$.\n    $P(T_A > 1.5) = P(T_A=2) + P(T_A=3) + P(T_A=4) + P(T_A \\ge 5)$\n    $P(T_A > 1.5) = 0.20 + 0.10 + 0.05 + 0.05 = 0.40$\n\n2.  **Calculate $P(T_A < 1.5)$ (Under 1.5 goals):**\n    This means Team A scores 0 or 1 goal. So, $g$ must be $\\le 1$.\n    $P(T_A < 1.5) = P(T_A=0) + P(T_A=1)$\n    $P(T_A < 1.5) = 0.25 + 0.35 = 0.60$\n\n3.  **Calculate $P(T_A = 1.5)$ (Push):**\n    Since 1.5 is not an integer, $P(T_A = 1.5) = 0$.\n\nVerification: $P(T_A > 1.5) + P(T_A < 1.5) = 0.40 + 0.60 = 1.00$. This is correct for a half-integer line.",
    "expected": "$P(\\text{Team A Over 1.5 goals}) = 0.40$\n$P(\\text{Team A Under 1.5 goals}) = 0.60$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A State-Space Approach to Modelling Football Scores", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s00181-003-0163-1", "doi": "10.1007/s00181-003-0163-1", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347356", "doi": "10.2307/2347356", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2347356", "doi": "", "status": "pending_verification"}
- {"title": "Predicting football results using a bivariate Poisson model with covariates", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-9876.1997.tb00355.x", "doi": "10.1111/j.1467-9876.1997.tb00355.x", "status": "pending_verification"}
- {"title": "A Bayesian hierarchical model for forecasting football match outcomes", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H., Held, L.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11222-005-0003-8", "doi": "10.1007/s11222-005-0003-8", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned}\nP(T_i > O) &= \\sum_{g=O+1}^{\\infty} P(T_i = g)\\\\ \nP(T_i < O) &= \\sum_{g=0}^{O-1} P(T_i = g)\\\\ \nP(T_i = O) &= P(T_i = O)\n\\end{aligned}",
    "formula_name": "Team Totals Engine"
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
      "qwen/qwen3.7-flash": "p(\\text{over}g)=sum_{k=\\lfloorg\\rfloor+1}^{\\infty}p(x_t=k)\\text{withmarginalpmf:}p(x_t=k)=int_0^{\\infty}f(lambda_t|\\theta)frac{e^{-lambda_t}lambda_t^k}{k!}dlambda_t",
      "google/gemini-2.5-flash": "\\begin{aligned}p(t_i>o)&=sum_{g=o+1}^{\\infty}p(t_i=g)\\\\p(t_i<o)&=sum_{g=0}^{o-1}p(t_i=g)\\\\p(t_i=o)&=p(t_i=o)\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\theta",
        "g",
        "lambda_t",
        "x_t"
      ],
      "google/gemini-2.5-flash": [
        "$\\lceilo\\rceil$",
        "$\\lflooro\\rfloor$",
        "$g$",
        "$o$",
        "$p(t_i<o)$",
        "$p(t_i=g)$",
        "$p(t_i=o)$",
        "$p(t_i>o)$",
        "$t_i$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s00181-003-0163-1",
        "astate-spaceapproachtomodellingfootballscores",
        "authors",
        "doi",
        "https://doi.org/10.1007/s00181-003-0163-1",
        "karlisd.&ntzoufrasi.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/s11222-005-0003-8",
        "10.1111/j.1467-9876.1997.tb00355.x",
        "10.2307/2347356",
        "abayesianhierarchicalmodelforforecastingfootballmatchoutcomes",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://link.springer.com/article/10.1007/s11222-005-0003-8",
        "https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1467-9876.1997.tb00355.x",
        "https://www.jstor.org/stable/2347356",
        "maherm.j.",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "predictingfootballresultsusingabivariatepoissonmodelwithcovariates",
        "rueh.heldl.",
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
      "qwen/qwen3.7-flash": "Probability ~0.53, Fair Odds ~1.89.",
      "google/gemini-2.5-flash": "$P(\\text{Team A Over 1.5 goals}) = 0.40$\n$P(\\text{Team A Under 1.5 goals}) = 0.60$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 199 — Asian Handicap Engine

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
P(H_A \text{ win}) &= \sum_{h=0}^{\infty} \sum_{a=0}^{\infty} P(H=h, A=a) \cdot \mathbb{I}(h + H_A > a)\\ 
P(A_A \text{ win}) &= \sum_{h=0}^{\infty} \sum_{a=0}^{\infty} P(H=h, A=a) \cdot \mathbb{I}(a + A_A > h)\\ 
P(\text{push}) &= \sum_{h=0}^{\infty} \sum_{a=0}^{\infty} P(H=h, A=a) \cdot \mathbb{I}(h + H_A = a \text{ or } a + A_A = h)
\end{aligned}
$$

## Derivation

The Asian Handicap (AH) market adjusts the final score of a match by applying a virtual handicap to one or both teams. The core idea is to eliminate the draw outcome, forcing a winner. The 'engine' calculates the probabilities of the three possible outcomes (Home win, Away win, Push/Refund) given a specific handicap and a probabilistic model for the actual match scores.

Let $H$ be the number of goals scored by the Home team and $A$ be the number of goals scored by the Away team. We assume a joint probability distribution $P(H=h, A=a)$ for the final scores $(h, a)$. This distribution is typically derived from a Poisson or Negative Binomial model, or more complex statistical models trained on historical data.

An Asian Handicap is expressed as a numerical value, e.g., -0.5, -1.0, +0.75. A negative handicap (e.g., Home -0.5) means the team starts with a deficit, while a positive handicap (e.g., Away +0.5) means the team starts with an advantage. For calculation purposes, it's often simpler to express the handicap as an adjustment to one team's score. Let $H_A$ be the handicap applied to the Home team and $A_A$ be the handicap applied to the Away team. Note that for a single handicap line, $H_A$ and $A_A$ are related; for instance, if Home has a -0.5 handicap, Away effectively has a +0.5 handicap. However, it's more precise to consider the *effective* score after handicap.

Let $S_H = H + H_A$ be the effective score for the Home team after applying its handicap, and $S_A = A + A_A$ be the effective score for the Away team after applying its handicap. The outcomes are then determined by comparing these effective scores:

1.  **Home team wins the handicap:** This occurs if the Home team's effective score is strictly greater than the Away team's effective score: $S_H > S_A$. Substituting the definitions, this is $H + H_A > A + A_A$.
2.  **Away team wins the handicap:** This occurs if the Away team's effective score is strictly greater than the Home team's effective score: $S_A > S_H$. Substituting, this is $A + A_A > H + H_A$.
3.  **Push (or Refund):** This occurs if the effective scores are equal: $S_H = S_A$. Substituting, this is $H + H_A = A + A_A$.

For 'split' handicaps (e.g., -0.75), the bet is split into two parts, each with a 'half' handicap. For example, a -0.75 handicap on the Home team means half the stake is on Home -0.5 and half on Home -1.0. The probabilities for each half are calculated separately and then averaged.

Let's define the effective handicaps more precisely. If the market offers 'Home -X', then $H_A = -X$ and $A_A = 0$. If the market offers 'Away +Y', then $A_A = +Y$ and $H_A = 0$. In general, for a handicap $X$ applied to the home team, the effective scores are $H' = H + X$ and $A' = A$. The probabilities are then:

*   $P(\text{Home wins AH}) = \sum_{h=0}^{\infty} \sum_{a=0}^{\infty} P(H=h, A=a) \cdot \mathbb{I}(h + X > a)$
*   $P(\text{Away wins AH}) = \sum_{h=0}^{\infty} \sum_{a=0}^{\infty} P(H=h, A=a) \cdot \mathbb{I}(a > h + X)$
*   $P(\text{Push AH}) = \sum_{h=0}^{\infty} \sum_{a=0}^{\infty} P(H=h, A=a) \cdot \mathbb{I}(h + X = a)$

For split handicaps like $X.25$ or $X.75$, the calculation involves two adjacent integer/half-integer handicaps. For example, for a handicap of $-0.75$ on the home team, the bet is split into two parts: one at $-0.5$ and one at $-1.0$. The overall probability for the Home team winning the $-0.75$ handicap is $0.5 \cdot P(\text{Home wins AH with } -0.5) + 0.5 \cdot P(\text{Home wins AH with } -1.0)$. Similar logic applies to the Away team winning and pushes/half-pushes.

The indicator function $\mathbb{I}(\cdot)$ is 1 if the condition is true, and 0 otherwise. The sums are theoretically infinite but practically truncated at a reasonable maximum number of goals (e.g., 6-8 goals per team), as probabilities for higher scores become negligible.

## Variables

```json
[
  {
    "name": "$H$",
    "meaning": "Number of goals scored by the Home team",
    "unit": "goals"
  },
  {
    "name": "$A$",
    "meaning": "Number of goals scored by the Away team",
    "unit": "goals"
  },
  {
    "name": "$h$",
    "meaning": "Specific outcome for Home team goals",
    "unit": "goals"
  },
  {
    "name": "$a$",
    "meaning": "Specific outcome for Away team goals",
    "unit": "goals"
  },
  {
    "name": "$P(H=h, A=a)$",
    "meaning": "Joint probability of Home team scoring $h$ goals and Away team scoring $a$ goals",
    "unit": "dimensionless"
  },
  {
    "name": "$H_A$",
    "meaning": "Handicap applied to the Home team's score (can be positive or negative)",
    "unit": "goals"
  },
  {
    "name": "$A_A$",
    "meaning": "Handicap applied to the Away team's score (can be positive or negative)",
    "unit": "goals"
  },
  {
    "name": "$\\mathbb{I}(\\cdot)$",
    "meaning": "Indicator function, equals 1 if the condition is true, 0 otherwise",
    "unit": "dimensionless"
  },
  {
    "name": "$P(H_A \\text{ win})$",
    "meaning": "Probability of the Home team winning the Asian Handicap",
    "unit": "dimensionless"
  },
  {
    "name": "$P(A_A \\text{ win})$",
    "meaning": "Probability of the Away team winning the Asian Handicap",
    "unit": "dimensionless"
  },
  {
    "name": "$P(\\text{push})$",
    "meaning": "Probability of a push (refund) on the Asian Handicap",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Obtain the joint probability distribution $P(H=h, A=a)$ for all relevant scorelines $(h, a)$. This typically involves fitting a statistical model (e.g., Poisson, Skellam, bivariate Poisson, or more advanced models) to historical match data, considering team strengths, home advantage, and other factors.
- 2. Define the specific Asian Handicap line to be evaluated. This includes the handicap value (e.g., -0.5, +1.0, -0.75) and the team it applies to.
- 3. For a 'whole' or 'half' handicap (e.g., -0.5, -1.0, +1.5):
-    a. Adjust the scores: If the handicap is $X$ for the Home team, the effective Home score is $H' = H + X$ and Away score is $A' = A$.
-    b. Calculate $P(\text{Home wins AH})$ by summing $P(H=h, A=a)$ for all $(h, a)$ where $h + X > a$.
-    c. Calculate $P(\text{Away wins AH})$ by summing $P(H=h, A=a)$ for all $(h, a)$ where $a > h + X$.
-    d. Calculate $P(\text{Push AH})$ by summing $P(H=h, A=a)$ for all $(h, a)$ where $h + X = a$.
- 4. For a 'split' handicap (e.g., -0.25, -0.75, +1.25):
-    a. Decompose the split handicap into two adjacent 'half' handicaps. For example, a -0.75 Home handicap is split into -0.5 Home and -1.0 Home.
-    b. Calculate the probabilities for each of these two 'half' handicaps separately using the steps in (3).
-    c. Average the probabilities from the two 'half' handicaps to get the overall probabilities for the split handicap. For example, $P(\text{Home wins -0.75 AH}) = 0.5 \cdot P(\text{Home wins -0.5 AH}) + 0.5 \cdot P(\text{Home wins -1.0 AH})$.
- 5. Ensure that the sum of probabilities for all outcomes (Home win, Away win, Push) equals 1 (or 0.5 for each half of a split bet, summing to 1 overall).

## Numeric examples

```json
[
  {
    "setup": "Consider a match where the joint probability distribution of scores $P(H=h, A=a)$ is given by a simplified table (truncated for brevity). Assume a Home team handicap of -0.5. We need to calculate $P(\\text{Home wins AH})$ and $P(\\text{Away wins AH})$.\n\n$P(H=h, A=a)$ table:\n| H\\A | 0     | 1     | 2     |\n|-----|-------|-------|-------|\n| 0   | 0.10  | 0.15  | 0.05  |\n| 1   | 0.20  | 0.10  | 0.05  |\n| 2   | 0.05  | 0.05  | 0.05  |\n(Sum of probabilities = 0.80, assume remaining 0.20 is for higher scores, but we'll use this truncated table for illustration.)",
    "steps": "The handicap is Home -0.5. This means the Home team needs to score at least 1 goal more than the Away team for a win. The condition for Home winning the AH is $H - 0.5 > A$, or $H > A + 0.5$. Since goals are integers, this is equivalent to $H \\ge A + 1$.\n\nLet's check each scoreline $(h, a)$ from the table:\n*   $(0,0)$: $0 \\ge 0+1$ is False. (Away wins AH)\n*   $(0,1)$: $0 \\ge 1+1$ is False. (Away wins AH)\n*   $(0,2)$: $0 \\ge 2+1$ is False. (Away wins AH)\n*   $(1,0)$: $1 \\ge 0+1$ is True. (Home wins AH) -> $P(1,0) = 0.20$\n*   $(1,1)$: $1 \\ge 1+1$ is False. (Away wins AH)\n*   $(1,2)$: $1 \\ge 2+1$ is False. (Away wins AH)\n*   $(2,0)$: $2 \\ge 0+1$ is True. (Home wins AH) -> $P(2,0) = 0.05$\n*   $(2,1)$: $2 \\ge 1+1$ is True. (Home wins AH) -> $P(2,1) = 0.05$\n*   $(2,2)$: $2 \\ge 2+1$ is False. (Away wins AH)\n\nCalculate $P(\\text{Home wins AH})$:\n$P(H_A \\text{ win}) = P(1,0) + P(2,0) + P(2,1) = 0.20 + 0.05 + 0.05 = 0.30$\n\nCalculate $P(\\text{Away wins AH})$:\n$P(A_A \\text{ win}) = P(0,0) + P(0,1) + P(0,2) + P(1,1) + P(1,2) + P(2,2) = 0.10 + 0.15 + 0.05 + 0.10 + 0.05 + 0.05 = 0.50$\n\nIn this specific example, there are no 'push' outcomes for a -0.5 handicap, as $H - 0.5 = A$ (or $H = A + 0.5$) is impossible for integer goals. The sum of probabilities is $0.30 + 0.50 = 0.80$, which matches the sum of probabilities in our truncated table. If the table were complete, the sum would be 1.0.",
    "expected": "$P(\\text{Home wins AH with -0.5}) = 0.30$\n$P(\\text{Away wins AH with -0.5}) = 0.50$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Draw Probability in Elite Soccer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9884.00067", "doi": "10.1111/1467-9884.00067", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347356", "doi": "10.2307/2347356", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2347356", "doi": "", "status": "pending_verification"}
- {"title": "A Bivariate Poisson Model for Predicting Sports Outcomes", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00406", "doi": "10.1111/1467-9876.00406", "status": "pending_verification"}
- {"title": "Predicting football results using a bivariate Poisson model with covariates", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-9876.1997.tb00355.x", "doi": "10.1111/j.1467-9876.1997.tb00355.x", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned}\nP(H_A \\text{ win}) &= \\sum_{h=0}^{\\infty} \\sum_{a=0}^{\\infty} P(H=h, A=a) \\cdot \\mathbb{I}(h + H_A > a)\\\\ \nP(A_A \\text{ win}) &= \\sum_{h=0}^{\\infty} \\sum_{a=0}^{\\infty} P(H=h, A=a) \\cdot \\mathbb{I}(a + A_A > h)\\\\ \nP(\\text{push}) &= \\sum_{h=0}^{\\infty} \\sum_{a=0}^{\\infty} P(H=h, A=a) \\cdot \\mathbb{I}(h + H_A = a \\text{ or } a + A_A = h)\n\\end{aligned}",
    "formula_name": "Asian Handicap Engine"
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
      "qwen/qwen3.7-flash": "p_{\\text{ah}}(h)=sum_{i=0}^{\\infty}sum_{j=0}^{\\infty}p(x_h=ix_a=j)\\cdot\\mathbb{i}(i-j>h)\\text{forquarterhandicaps}h=k+0.25:\\quadp_{\\text{ah}}(h)=0.5\\cdotp_{\\text{ah}}(k)+0.5\\cdotp_{\\text{ah}}(k+0.5)",
      "google/gemini-2.5-flash": "\\begin{aligned}p(h_a\\text{win})&=sum_{h=0}^{\\infty}sum_{a=0}^{\\infty}p(h=ha=a)\\cdot\\mathbb{i}(h+h_a>a)\\\\p(a_a\\text{win})&=sum_{h=0}^{\\infty}sum_{a=0}^{\\infty}p(h=ha=a)\\cdot\\mathbb{i}(a+a_a>h)\\\\p(\\text{push})&=sum_{h=0}^{\\infty}sum_{a=0}^{\\infty}p(h=ha=a)\\cdot\\mathbb{i}(h+h_a=a\\text{or}a+a_a=h)\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "h",
        "p(x_h=ix_a=j)",
        "x_a",
        "x_h"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbb{i}(\\cdot)$",
        "$a$",
        "$a_a$",
        "$h$",
        "$h_a$",
        "$p(\\text{push})$",
        "$p(a_a\\text{win})$",
        "$p(h=ha=a)$",
        "$p(h_a\\text{win})$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1111/1467-9884.00067",
        "authors",
        "dixonm.j.&coless.g.",
        "doi",
        "https://doi.org/10.1111/1467-9884.00067",
        "modellingdrawprobabilityinelitesoccer",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1111/1467-9876.00406",
        "10.1111/j.1467-9876.1997.tb00355.x",
        "10.2307/2347356",
        "abivariatepoissonmodelforpredictingsportsoutcomes",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://onlinelibrary.wiley.com/doi/abs/10.1111/1467-9876.00406",
        "https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1467-9876.1997.tb00355.x",
        "https://www.jstor.org/stable/2347356",
        "karlisd.ntzoufrasi.",
        "maherm.j.",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "predictingfootballresultsusingabivariatepoissonmodelwithcovariates",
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
      "qwen/qwen3.7-flash": "Probability 0.55, Fair Odds ~1.82.",
      "google/gemini-2.5-flash": "$P(\\text{Home wins AH with -0.5}) = 0.30$\n$P(\\text{Away wins AH with -0.5}) = 0.50$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 21 — Goal Difference Distribution

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P(D=d) &= \sum_{h=0}^{\infty} P(H=h, A=h-d) \\ &= \sum_{h=\max(0, d)}^{\infty} P(H=h) P(A=h-d) \end{aligned}
$$

## Derivation

The goal difference $D$ is defined as the number of goals scored by the home team ($H$) minus the number of goals scored by the away team ($A$), i.e., $D = H - A$. To find the probability distribution of the goal difference, $P(D=d)$, we need to sum the probabilities of all possible scorelines $(h, a)$ such that $h - a = d$. This can be expressed as:\\ $P(D=d) = \sum_{h=0}^{\infty} \sum_{a=0}^{\infty} P(H=h, A=a) \cdot \mathbb{I}(h-a=d)$ \\ where $\mathbb{I}(\cdot)$ is the indicator function. \\ Substituting $a = h-d$ into the summation, we get:\\ $P(D=d) = \sum_{h=0}^{\infty} P(H=h, A=h-d)$ \\ For this sum to be meaningful, the number of away goals $a = h-d$ must be non-negative, so $h-d \ge 0$, which implies $h \ge d$. Also, $h$ must be non-negative. Therefore, the lower bound for $h$ in the summation becomes $\max(0, d)$.\\ Assuming independence between the number of goals scored by the home team and the away team, i.e., $P(H=h, A=a) = P(H=h) P(A=a)$, the expression simplifies to:\\ $P(D=d) = \sum_{h=\max(0, d)}^{\infty} P(H=h) P(A=h-d)$ \\ The distributions $P(H=h)$ and $P(A=a)$ are typically modeled using Poisson distributions or variations thereof (e.g., Negative Binomial, Skellam). If $H \sim \text{Poisson}(\lambda_H)$ and $A \sim \text{Poisson}(\lambda_A)$, then $P(H=h) = e^{-\lambda_H} \frac{\lambda_H^h}{h!}$ and $P(A=a) = e^{-\lambda_A} \frac{\lambda_A^a}{a!}$.\\ The sum is theoretically infinite, but in practice, it is truncated at a reasonable maximum number of goals, say $M$, beyond which the probabilities become negligible.

## Variables

```json
[
  {
    "name": "$D$",
    "meaning": "Goal difference (Home Goals - Away Goals)",
    "unit": "dimensionless (goals)"
  },
  {
    "name": "$d$",
    "meaning": "Specific goal difference value",
    "unit": "dimensionless (goals)"
  },
  {
    "name": "$H$",
    "meaning": "Number of goals scored by the home team",
    "unit": "dimensionless (goals)"
  },
  {
    "name": "$A$",
    "meaning": "Number of goals scored by the away team",
    "unit": "dimensionless (goals)"
  },
  {
    "name": "$h$",
    "meaning": "Specific number of goals scored by the home team",
    "unit": "dimensionless (goals)"
  },
  {
    "name": "$a$",
    "meaning": "Specific number of goals scored by the away team",
    "unit": "dimensionless (goals)"
  }
]
```

## Theoretical algorithm

- 1. Estimate the parameters for the home team's goal distribution, $P(H=h)$, and the away team's goal distribution, $P(A=a)$. This typically involves fitting a Poisson or Negative Binomial model to historical data for the teams involved.
- 2. Define the range of goal differences $d$ for which probabilities are to be calculated (e.g., from -5 to +5).
- 3. For each target goal difference $d$ in the defined range:
- 4. Initialize $P(D=d) = 0$.
- 5. Set a practical upper limit $M$ for the number of goals scored by either team (e.g., 10 goals).
- 6. Iterate $h$ from $\max(0, d)$ up to $M$.
- 7. For each $h$, calculate $a = h-d$.
- 8. If $a < 0$ or $a > M$, continue to the next $h$ (this condition is implicitly handled by $\max(0,d)$ for $h$ and the $M$ limit for $a$).
- 9. Calculate $P(H=h)$ and $P(A=a)$ using the chosen distributions and their estimated parameters.
- 10. Add the product $P(H=h) \cdot P(A=a)$ to $P(D=d)$.
- 11. After iterating through all relevant $h$, $P(D=d)$ will hold the probability for that specific goal difference.
- 12. Normalize the probabilities if the sum over all $d$ does not equal 1 due to truncation.

## Numeric examples

```json
[
  {
    "setup": "Assume a match where Home Team's expected goals $\\lambda_H = 1.5$ and Away Team's expected goals $\\lambda_A = 1.0$. Both follow Poisson distributions. We want to calculate $P(D=1)$ (home team wins by 1 goal). Truncate summation at $M=3$ goals for simplicity.",
    "steps": "We need to sum $P(H=h)P(A=h-1)$ for $h \\ge \\max(0, 1) = 1$ up to $M=3$. \\\\ $P(H=h) = e^{-1.5} \\frac{1.5^h}{h!}$, $P(A=a) = e^{-1.0} \\frac{1.0^a}{a!}$.\\\\ For $h=1$: $a=0$. $P(H=1) = e^{-1.5} \\frac{1.5^1}{1!} \\approx 0.3347$. $P(A=0) = e^{-1.0} \\frac{1.0^0}{0!} \\approx 0.3679$. Term: $0.3347 \\times 0.3679 \\approx 0.1231$. (Score 1-0)\\\\ For $h=2$: $a=1$. $P(H=2) = e^{-1.5} \\frac{1.5^2}{2!} \\approx 0.2510$. $P(A=1) = e^{-1.0} \\frac{1.0^1}{1!} \\approx 0.3679$. Term: $0.2510 \\times 0.3679 \\approx 0.0924$. (Score 2-1)\\\\ For $h=3$: $a=2$. $P(H=3) = e^{-1.5} \\frac{1.5^3}{3!} \\approx 0.1255$. $P(A=2) = e^{-1.0} \\frac{1.0^2}{2!} \\approx 0.1839$. Term: $0.1255 \\times 0.1839 \\approx 0.0231$. (Score 3-2)\\\\ Summing these terms: $0.1231 + 0.0924 + 0.0231 = 0.2386$.",
    "expected": "The probability of a goal difference of +1 (home team wins by 1 goal) is approximately $0.2386$ (or 23.86%) given the truncation."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Soccer Match Results", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00401706.1997.10484591", "doi": "10.1080/00401706.1997.10484591", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Football Results Using Bivariate Poisson Distributions", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11749-008-0118-1", "doi": "10.1007/s11749-008-0118-1", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347356", "doi": "10.2307/2347356", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2347356", "doi": "", "status": "pending_verification"}
- {"title": "A statistical model for association football scores", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "The Skellam distribution", "doi": "", "status": "pending_verification"}
- {"title": "Skellam, J. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2332502", "doi": "10.2307/2332502", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2332502", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P(D=d) &= \\sum_{h=0}^{\\infty} P(H=h, A=h-d) \\\\ &= \\sum_{h=\\max(0, d)}^{\\infty} P(H=h) P(A=h-d) \\end{aligned}",
    "formula_name": "Goal Difference Distribution"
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
      "qwen/qwen3.7-flash": "p(d=k)=e^{-(lambda_h+lambda_a)}(frac{lambda_h}{lambda_a})^{k/2}i_{|k|}(2\\sqrt{lambda_hlambda_a})\\quadk\\in\\mathbb{z}",
      "google/gemini-2.5-flash": "\\begin{aligned}p(d=d)&=sum_{h=0}^{\\infty}p(h=ha=h-d)\\\\&=sum_{h=\\max(0d)}^{\\infty}p(h=h)p(a=h-d)\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "d",
        "i_{\\nu}",
        "k",
        "lambda_a",
        "lambda_h"
      ],
      "google/gemini-2.5-flash": [
        "$a$",
        "$d$",
        "$h$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11749-008-0118-1",
        "10.1080/00401706.1997.10484591",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1007/s11749-008-0118-1",
        "https://doi.org/10.1080/00401706.1997.10484591",
        "karlisd.ntzoufrasi.",
        "modellingfootballresultsusingbivariatepoissondistributions",
        "statisticalmodelsforsoccermatchresults",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1111/1467-9876.00065",
        "10.2307/2332502",
        "10.2307/2347356",
        "astatisticalmodelforassociationfootballscores",
        "authors",
        "coless.g.",
        "dixonm.j.",
        "doi",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://www.jstor.org/stable/2332502",
        "https://www.jstor.org/stable/2347356",
        "maherm.j.",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "skellamj.g.",
        "theskellamdistribution",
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
      "qwen/qwen3.7-flash": "P(D=0) \\approx 0.167, P(D=1) \\approx 0.145",
      "google/gemini-2.5-flash": "The probability of a goal difference of +1 (home team wins by 1 goal) is approximately $0.2386$ (or 23.86%) given the truncation."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


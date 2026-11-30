# 25 — Team Goal Distribution (Poisson Model)

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P(X=k) &= \frac{\lambda^k e^{-\lambda}}{k!} \end{aligned}
$$

## Derivation

The Poisson distribution models the probability of a given number of events occurring in a fixed interval of time or space if these events occur with a known constant mean rate and independently of the time since the last event. In the context of football, goals are often considered rare, independent events occurring at a relatively constant average rate during a match. \\ \\ Let $N(t)$ be the number of goals scored by a team in a time interval $[0, t]$. We assume that $N(t)$ follows a Poisson process. The key assumptions for a Poisson process are:\\ 1. **Stationarity:** The rate of events (goals) is constant over time. The probability of an event occurring in a small interval $(t, t+\Delta t]$ depends only on $\Delta t$, not on $t$.\\ 2. **Independence:** The number of events in disjoint time intervals are independent.\\ 3. **Orderliness (or Rarity):** The probability of more than one event occurring in a very small interval $\Delta t$ is negligible, i.e., $P(N(t+\Delta t) - N(t) \ge 2) = o(\Delta t)$. The probability of exactly one event in $\Delta t$ is $\lambda \Delta t + o(\Delta t)$.\\ \\ From these assumptions, one can derive the probability mass function for the number of events $k$ in a fixed interval. Let $P_k(t)$ be the probability of $k$ events occurring in time $t$. \\ For $k=0$ events: $P_0(t+\Delta t) = P_0(t) \cdot P(\text{no event in } \Delta t) = P_0(t) (1 - \lambda \Delta t)$. \\ Rearranging and taking the limit as $\Delta t \to 0$: $\frac{dP_0(t)}{dt} = -\lambda P_0(t)$. \\ With initial condition $P_0(0)=1$, the solution is $P_0(t) = e^{-\lambda t}$. \\ \\ For $k > 0$ events: $P_k(t+\Delta t) = P_k(t) (1 - \lambda \Delta t) + P_{k-1}(t) (\lambda \Delta t)$. \\ Rearranging and taking the limit as $\Delta t \to 0$: $\frac{dP_k(t)}{dt} = -\lambda P_k(t) + \lambda P_{k-1}(t)$. \\ This is a system of differential equations. By solving this system recursively, or using generating functions, one arrives at the Poisson probability mass function for a fixed time interval (e.g., a match duration, where $t=1$ unit of match time): \\ $P(X=k) = \frac{(\lambda t)^k e^{-\lambda t}}{k!}$. \\ If we normalize the time interval to 1 (e.g., one match), then $t=1$, and the formula simplifies to the given equation, where $\lambda$ represents the average rate of goals per match for a specific team.

## Variables

```json
[
  {
    "name": "$P(X=k)$",
    "meaning": "Probability that a team scores exactly $k$ goals in a match",
    "unit": "dimensionless"
  },
  {
    "name": "$k$",
    "meaning": "Number of goals scored by the team (non-negative integer)",
    "unit": "goals"
  },
  {
    "name": "$\\lambda$",
    "meaning": "Average rate of goals scored by the team per match (also known as the intensity parameter)",
    "unit": "goals/match"
  },
  {
    "name": "$e$",
    "meaning": "Euler's number, the base of the natural logarithm",
    "unit": "dimensionless"
  },
  {
    "name": "$k!$",
    "meaning": "Factorial of $k$",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. **Estimate the team's average goal rate ($\lambda$):** Collect historical data for the specific team (e.g., goals scored in the last N matches, or goals scored in similar contexts like home/away, against teams of similar strength). Calculate the mean number of goals scored per match.
- 2. **Select the number of goals ($k$):** Determine the specific number of goals for which the probability is to be calculated (e.g., $k=0$ for no goals, $k=1$ for one goal, etc.).
- 3. **Calculate the factorial of $k$ ($k!$):** Compute $k! = k \times (k-1) \times \dots \times 1$.
- 4. **Compute the exponential term ($e^{-\lambda}$):** Calculate the value of $e$ raised to the power of negative $\lambda$.
- 5. **Compute the power term ($\lambda^k$):** Calculate $\lambda$ raised to the power of $k$.
- 6. **Combine terms:** Multiply $\lambda^k$ by $e^{-\lambda}$ and divide the result by $k!$ to obtain $P(X=k)$.

## Numeric examples

```json
[
  {
    "setup": "Consider a team that has scored 45 goals in its last 20 matches. We want to calculate the probability that this team scores exactly 2 goals in its next match.",
    "steps": "1. **Estimate $\\lambda$**: $\\lambda = \\frac{\\text{Total goals}}{\\text{Total matches}} = \\frac{45}{20} = 2.25$ goals/match.\n2. **Set $k$**: We want to find $P(X=2)$, so $k=2$.\n3. **Calculate $k!$**: $2! = 2 \\times 1 = 2$.\n4. **Compute $e^{-\\lambda}$**: $e^{-2.25} \\approx 0.105399$.\n5. **Compute $\\lambda^k$**: $(2.25)^2 = 5.0625$.\n6. **Combine terms**: $P(X=2) = \\frac{5.0625 \\times 0.105399}{2} = \\frac{0.5336199375}{2} \\approx 0.2668$.",
    "expected": "The probability of the team scoring exactly 2 goals is approximately 0.2668 or 26.68%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Matches and Residualised Ranked Attack and Defence Parameters", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D.", "doi": "", "status": "pending_verification"}
- {"title": "Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.jspi.2007.12.003", "doi": "10.1016/j.jspi.2007.12.003", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Soccer", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/0266476022000014305", "doi": "10.1080/0266476022000014305", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347356", "doi": "10.2307/2347356", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2347356", "doi": "", "status": "pending_verification"}
- {"title": "The Poisson Distribution", "doi": "", "status": "pending_verification"}
- {"title": "Haight, Frank A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9780470316531", "doi": "10.1002/9780470316531", "status": "pending_verification"}
- {"title": "Modelling football matches using the Conway-Maxwell-Poisson distribution", "doi": "", "status": "pending_verification"}
- {"title": "S. Karlis, D. Ntzoufras", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.csda.2008.02.016", "doi": "10.1016/j.csda.2008.02.016", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/science/article/pii/S016794730800057X", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P(X=k) &= \\frac{\\lambda^k e^{-\\lambda}}{k!} \\end{aligned}",
    "formula_name": "Team Goal Distribution (Poisson Model)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{let}g_h\\sim\\text{poisson}(lambda_h)\\text{and}g_a\\sim\\text{poisson}(lambda_a)\\text{beindependent.}\\\\&p(g_h=ig_a=j)=frac{e^{-lambda_h}lambda_h^i}{i!}\\cdotfrac{e^{-lambda_a}lambda_a^j}{j!}\\\\&lambda_h=\\exp(mu+\\alpha_h+\\beta_a)\\\\&lambda_a=\\exp(mu+\\alpha_a+\\beta_h)\\end{aligned}",
      "google/gemini-2.5-flash": "\\begin{aligned}p(x=k)&=frac{lambda^ke^{-lambda}}{k!}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha_i",
        "\\beta_j",
        "g_a",
        "g_h",
        "h",
        "lambda_a",
        "lambda_h",
        "mu"
      ],
      "google/gemini-2.5-flash": [
        "$e$",
        "$k!$",
        "$k$",
        "$lambda$",
        "$p(x=k)$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.jspi.2007.12.003",
        "10.1080/0266476022000014305",
        "authors",
        "doi",
        "https://doi.org/10.1016/j.jspi.2007.12.003",
        "https://doi.org/10.1080/0266476022000014305",
        "karlisd.",
        "modellingassociationfootballmatchesandresidualisedrankedattackanddefenceparameters",
        "ntzoufrasi.",
        "pollardr.",
        "statisticalmodelsforsoccer",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1002/9780470316531",
        "10.1016/j.csda.2008.02.016",
        "10.2307/2347356",
        "authors",
        "doi",
        "haightfranka.",
        "https://onlinelibrary.wiley.com/doi/book/10.1002/9780470316531",
        "https://www.jstor.org/stable/2347356",
        "https://www.sciencedirect.com/science/article/pii/s016794730800057x",
        "maherm.j.",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "modellingfootballmatchesusingtheconway-maxwell-poissondistribution",
        "s.karlisd.ntzoufras",
        "thepoissondistribution",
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
      "qwen/qwen3.7-flash": "Probability of exact score 2-1 is approximately 9.7%.",
      "google/gemini-2.5-flash": "The probability of the team scoring exactly 2 goals is approximately 0.2668 or 26.68%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


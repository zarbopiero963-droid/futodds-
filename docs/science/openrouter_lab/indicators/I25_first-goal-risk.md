# I25 — First Goal Risk

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{P}(\text{First Goal by Team A}) = \frac{\lambda_A}{\lambda_A + \lambda_B}
$$

## Derivation

The concept of 'First Goal Risk' for a specific team (say, Team A) can be framed as the probability that Team A scores the first goal in a match. This is fundamentally a problem of competing risks or, more simply, a ratio of scoring rates if we assume a Poisson process for goal scoring.

Let $N_A(t)$ be the number of goals scored by Team A by time $t$, and $N_B(t)$ be the number of goals scored by Team B by time $t$. We assume that goal scoring for each team follows an independent Poisson process with constant rates $\lambda_A$ and $\lambda_B$ respectively. This is a common assumption in sports analytics, particularly for modeling goal counts.

The probability that Team A scores its first goal in the infinitesimal interval $(t, t+dt)$ is $\lambda_A e^{-\lambda_A t} dt$. Similarly, for Team B, it is $\lambda_B e^{-\lambda_B t} dt$.

We are interested in the event that Team A scores *before* Team B. Let $T_A$ be the time until Team A scores its first goal, and $T_B$ be the time until Team B scores its first goal. Under the Poisson process assumption, $T_A \sim \text{Exp}(\lambda_A)$ and $T_B \sim \text{Exp}(\lambda_B)$. The probability density functions are $f_{T_A}(t) = \lambda_A e^{-\lambda_A t}$ for $t \ge 0$ and $f_{T_B}(t) = \lambda_B e^{-\lambda_B t}$ for $t \ge 0$.

The probability that Team A scores the first goal is $\text{P}(T_A < T_B)$. This can be calculated by integrating over all possible times $t$ when Team A could score, given that Team B scores after $t$:

$\text{P}(T_A < T_B) = \int_0^{\infty} \text{P}(T_B > t | T_A = t) f_{T_A}(t) dt$

Since $T_A$ and $T_B$ are independent, $\text{P}(T_B > t | T_A = t) = \text{P}(T_B > t)$.

$\text{P}(T_B > t) = \int_t^{\infty} \lambda_B e^{-\lambda_B u} du = [-e^{-\lambda_B u}]_t^{\infty} = 0 - (-e^{-\lambda_B t}) = e^{-\lambda_B t}$.

So, the integral becomes:

$\text{P}(T_A < T_B) = \int_0^{\infty} e^{-\lambda_B t} (\lambda_A e^{-\lambda_A t}) dt$

$\text{P}(T_A < T_B) = \lambda_A \int_0^{\infty} e^{-(\lambda_A + \lambda_B) t} dt$

This is a standard integral of an exponential function. Let $k = \lambda_A + \lambda_B$. Then:

$\text{P}(T_A < T_B) = \lambda_A \left[ -\frac{1}{k} e^{-kt} \right]_0^{\infty}$

$\text{P}(T_A < T_B) = \lambda_A \left( 0 - \left( -\frac{1}{k} e^0 \right) \right)$

$\text{P}(T_A < T_B) = \lambda_A \left( \frac{1}{k} \right) = \frac{\lambda_A}{\lambda_A + \lambda_B}$

This result shows that the probability of Team A scoring the first goal is proportional to its scoring rate relative to the sum of both teams' scoring rates. This is a fundamental result for competing exponential random variables.

## Variables

```json
[
  {
    "name": "P(First Goal by Team A)",
    "meaning": "Probability that Team A scores the first goal of the match.",
    "unit": "dimensionless (probability)"
  }
]
```

## Theoretical algorithm

- 1. Estimate the average goal scoring rate for Team A ($\lambda_A$) based on historical data, considering factors like home/away advantage, opponent strength, recent form, etc.
- 2. Estimate the average goal scoring rate for Team B ($\lambda_B$) using the same methodology as for Team A.
- 3. Ensure that $\lambda_A$ and $\lambda_B$ are expressed in consistent units (e.g., goals per 90 minutes).
- 4. Calculate the sum of the estimated scoring rates: $\text{Total Rate} = \lambda_A + \lambda_B$.
- 5. Compute the 'First Goal Risk' for Team A by dividing Team A's scoring rate by the total rate: $\text{P}(\text{First Goal by Team A}) = \frac{\lambda_A}{\lambda_A + \lambda_B}$.
- 6. The 'First Goal Risk' for Team B can be similarly calculated as $\text{P}(\text{First Goal by Team B}) = \frac{\lambda_B}{\lambda_A + \lambda_B}$, or simply $1 - \text{P}(\text{First Goal by Team A})$ if no draw (0-0) is considered as a 'first goal' scenario.

## Numeric examples

```json
[
  {
    "setup": "Consider a football match where Team A is estimated to have an average scoring rate of $\\lambda_A = 1.5$ goals per match, and Team B is estimated to have an average scoring rate of $\\lambda_B = 1.0$ goals per match.",
    "steps": "1. Identify $\\lambda_A = 1.5$ goals/match.\n2. Identify $\\lambda_B = 1.0$ goals/match.\n3. Calculate the sum of rates: $\\lambda_A + \\lambda_B = 1.5 + 1.0 = 2.5$ goals/match.\n4. Apply the formula: $\\text{P}(\\text{First Goal by Team A}) = \\frac{1.5}{2.5}$.",
    "expected": "$\\text{P}(\\text{First Goal by Team A}) = 0.6$ or 60%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling the timing of goals in football matches", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02693790701673065", "doi": "10.1080/02693790701673065", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Poisson regression model for analyzing goal times in soccer", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10985-009-9106-3", "doi": "10.1007/s10985-009-9106-3", "status": "pending_verification"}
- {"title": "Modelling football matches using bivariate Poisson distributions", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347354", "doi": "10.2307/2347354", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2347354", "doi": "", "status": "pending_verification"}
- {"title": "Predicting outcomes of football matches", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Statistical Modelling of Association Football Scores", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00402", "doi": "10.1111/1467-9876.00402", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{P}(\\text{First Goal by Team A}) = \\frac{\\lambda_A}{\\lambda_A + \\lambda_B}",
    "formula_name": "First Goal Risk"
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
      "qwen/qwen3.7-flash": "\\text{fgr}(t)=int_0^th(\\tau|\\mathbf{x})\\exp(-int_0^\\tauh(u|\\mathbf{x})du)d\\tau",
      "google/gemini-2.5-flash": "\\text{p}(\\text{firstgoalbyteama})=frac{lambda_a}{lambda_a+lambda_b}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "fgr(t)",
        "h(t|x)",
        "t",
        "x"
      ],
      "google/gemini-2.5-flash": [
        "p(firstgoalbyteama)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10985-009-9106-3",
        "10.1080/02693790701673065",
        "apoissonregressionmodelforanalyzinggoaltimesinsoccer",
        "authors",
        "doi",
        "https://doi.org/10.1007/s10985-009-9106-3",
        "https://doi.org/10.1080/02693790701673065",
        "karlisd.&ntzoufrasi.",
        "modellingthetimingofgoalsinfootballmatches",
        "pollardr.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1111/1467-9876.00065",
        "10.1111/1467-9876.00402",
        "10.2307/2347354",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "https://onlinelibrary.wiley.com/doi/abs/10.1111/1467-9876.00065",
        "https://onlinelibrary.wiley.com/doi/abs/10.1111/1467-9876.00402",
        "https://www.jstor.org/stable/2347354",
        "karlisd.ntzoufrasi.",
        "maherm.j.",
        "modellingfootballmatchesusingbivariatepoissondistributions",
        "predictingoutcomesoffootballmatches",
        "statisticalmodellingofassociationfootballscores",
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
      "qwen/qwen3.7-flash": "Approximately 30.2% chance of a first goal within the first 30 minutes.",
      "google/gemini-2.5-flash": "$\\text{P}(\\text{First Goal by Team A}) = 0.6$ or 60%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# I58 — Form Acceleration

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
a_F(t) = \frac{\Delta F(t)}{\Delta t} = \frac{F(t) - F(t-1)}{\Delta t}
$$

## Derivation

The concept of 'form acceleration' is analogous to physical acceleration, which is the rate of change of velocity. In this context, 'form' can be considered a measure of a team's recent performance or 'velocity' of success. Therefore, form acceleration is the rate of change of this form over a discrete time interval. If $F(t)$ represents the form at time $t$ and $F(t-1)$ represents the form at the previous time point (e.g., previous match or previous period), then the change in form is $\Delta F(t) = F(t) - F(t-1)$. The time interval between these two points is $\Delta t$. Thus, the acceleration of form is simply the first-order finite difference approximation of the derivative of form with respect to time: $a_F(t) = \frac{dF}{dt} \approx \frac{F(t) - F(t-1)}{\Delta t}$. For practical applications in sports, $\Delta t$ is often normalized to 1 (e.g., per match, per week), simplifying the expression to $a_F(t) = F(t) - F(t-1)$. This assumes a uniform time step between observations of form.

## Variables

```json
[
  {
    "name": "$a_F(t)$",
    "meaning": "Form Acceleration at time $t$",
    "unit": "Dimensionless (or units of form per unit time)"
  },
  {
    "name": "$F(t)$",
    "meaning": "Team's form at time $t$",
    "unit": "Dimensionless (e.g., points per game, Elo rating, weighted average of recent results)"
  },
  {
    "name": "$F(t-1)$",
    "meaning": "Team's form at the previous time point $t-1$",
    "unit": "Dimensionless"
  },
  {
    "name": "$\\Delta t$",
    "meaning": "Time interval between $t-1$ and $t$",
    "unit": "Matches, days, weeks (often normalized to 1)"
  }
]
```

## Theoretical algorithm

- 1. Define a robust 'Form' metric $F$ for a team. This metric should quantify recent performance (e.g., average points per game over the last 5 matches, or an Elo rating).
- 2. For a given team, calculate its current form $F(t)$ based on its most recent set of matches up to time $t$.
- 3. Calculate the team's previous form $F(t-1)$ based on the set of matches immediately preceding those used for $F(t)$. The time interval $\Delta t$ should correspond to the period between these two form calculations (e.g., one match, one week).
- 4. Compute the form acceleration $a_F(t)$ using the formula: $a_F(t) = \frac{F(t) - F(t-1)}{\Delta t}$. If $\Delta t$ is normalized to 1, this simplifies to $a_F(t) = F(t) - F(t-1)$.
- 5. Interpret the sign and magnitude: A positive $a_F(t)$ indicates improving form (accelerating performance), a negative value indicates deteriorating form (decelerating performance), and a value near zero suggests stable form.

## Numeric examples

```json
[
  {
    "setup": "Consider a team whose 'form' is defined as the average points per game (PPG) over the last 5 matches. A win gives 3 points, a draw 1, and a loss 0. We want to calculate form acceleration for the current match.",
    "steps": "1. Calculate $F(t)$: The team's last 5 matches resulted in (W, W, D, L, W). Total points = 3+3+1+0+3 = 10. So, $F(t) = 10/5 = 2.0$ PPG.\n2. Calculate $F(t-1)$: The 5 matches immediately preceding the current set resulted in (L, D, L, W, D). Total points = 0+1+0+3+1 = 5. So, $F(t-1) = 5/5 = 1.0$ PPG.\n3. Assume $\\Delta t = 1$ (per 5-match block).\n4. Compute $a_F(t) = F(t) - F(t-1) = 2.0 - 1.0 = 1.0$.",
    "expected": "The form acceleration is $1.0$ PPG per 5-match block. This indicates a positive acceleration, meaning the team's form has improved significantly from the previous block of 5 matches to the current one."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Football Results and Ranking Teams", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-29695-1", "doi": "10.1007/978-0-387-29695-1", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Time Series Analysis of Sports Performance Data", "doi": "", "status": "pending_verification"}
- {"title": "Karolczak, M., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/15476251.2019.1700456", "doi": "10.1080/15476251.2019.1700456", "status": "pending_verification"}
- {"title": "Modelling Football Results Using a Bivariate Poisson Distribution", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347354", "doi": "10.2307/2347354", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2347354", "doi": "", "status": "pending_verification"}
- {"title": "Predicting the outcome of football matches", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H., & Salvesen, Ø.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF02906277", "doi": "10.1007/BF02906277", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "a_F(t) = \\frac{\\Delta F(t)}{\\Delta t} = \\frac{F(t) - F(t-1)}{\\Delta t}",
    "formula_name": "Form Acceleration"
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
      "qwen/qwen3.7-flash": "\\mathcal{a}_i(t)=frac{sum_{k=0}^{k-1}w_k\\cdot\\delta^2p_i(t-k)}{\\sqrt{sum_{k=0}^{k-1}w_k^2}}\\quad\\delta^2p_i(\\tau)=p_i(\\tau)-2p_i(\\tau-1)+p_i(\\tau-2)\\quadw_k=lambda^k",
      "google/gemini-2.5-flash": "a_f(t)=frac{\\deltaf(t)}{\\deltat}=frac{f(t)-f(t-1)}{\\deltat}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\delta^2p_i(\\tau)",
        "\\mathcal{a}_i(t)",
        "k",
        "p_i(\\tau)",
        "w_k"
      ],
      "google/gemini-2.5-flash": [
        "$\\deltat$",
        "$a_f(t)$",
        "$f(t)$",
        "$f(t-1)$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-29695-1",
        "10.1080/15476251.2019.1700456",
        "authors",
        "doi",
        "https://doi.org/10.1007/978-0-387-29695-1",
        "https://doi.org/10.1080/15476251.2019.1700456",
        "karolczakm.etal.",
        "modellingfootballresultsandrankingteams",
        "pollardr.",
        "timeseriesanalysisofsportsperformancedata",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/bf02906277",
        "10.2307/2347354",
        "authors",
        "doi",
        "https://doi.org/10.1007/bf02906277",
        "https://www.jstor.org/stable/2347354",
        "maherm.j.",
        "modellingfootballresultsusingabivariatepoissondistribution",
        "predictingtheoutcomeoffootballmatches",
        "rueh.&salvesenø.",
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
      "qwen/qwen3.7-flash": "\\mathcal{A}_A \\approx 0.23 (positive acceleration, upward momentum)",
      "google/gemini-2.5-flash": "The form acceleration is $1.0$ PPG per 5-match block. This indicates a positive acceleration, meaning the team's form has improved significantly from the previous block of 5 matches to the current one."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


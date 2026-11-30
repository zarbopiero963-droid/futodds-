# I62 — Goal Timing Profile

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\lambda(t) = \sum_{i=1}^{N} w_i \cdot f_i(t)
$$

## Derivation

The Goal Timing Profile models the instantaneous rate of goal scoring, often represented as a time-varying intensity function $\lambda(t)$ within a point process framework. The fundamental idea is that the probability of a goal occurring is not constant throughout a match but varies with time, reflecting physiological factors (fatigue), tactical adjustments, psychological momentum, and game state. A common approach is to model $\lambda(t)$ as a superposition of basis functions or a piecewise constant function.

Consider a match duration $T$. We are interested in the probability of a goal occurring in a small interval $[t, t + \Delta t)$. This probability can be approximated by $\lambda(t) \Delta t$. The function $\lambda(t)$ is the hazard rate or intensity function of a non-homogeneous Poisson process, or more generally, a renewal process.

One common way to construct $\lambda(t)$ is through a weighted sum of predefined basis functions $f_i(t)$. These basis functions can represent different phases of the game (e.g., early game, late first half, early second half, late game) or specific phenomena (e.g., increased intensity after a goal, or a dip in intensity during injury time).

Let $f_i(t)$ be a normalized basis function, such that $\int_0^T f_i(t) dt = 1$. The weights $w_i$ then represent the relative contribution or average intensity associated with that basis function. For example, $f_i(t)$ could be a Gaussian kernel centered at a specific time, a rectangular pulse over a time interval, or a polynomial.

Alternatively, $\lambda(t)$ can be modeled as a piecewise constant function, where the match is divided into $K$ discrete time intervals $[t_{j-1}, t_j)$, and $\lambda(t) = \lambda_j$ for $t \in [t_{j-1}, t_j)$. This is equivalent to using rectangular pulse basis functions.

For a more sophisticated approach, one might use a kernel density estimation (KDE) approach on historical goal timing data. If $t_1, t_2, \dots, t_M$ are the observed goal times from a large dataset of matches, then $\lambda(t)$ can be estimated as:
$$ \hat{\lambda}(t) = \frac{1}{M \cdot h} \sum_{j=1}^{M} K\left(\frac{t - t_j}{h}\right) $$
where $K(\cdot)$ is a kernel function (e.g., Gaussian kernel) and $h$ is the bandwidth. This provides a non-parametric estimate of the intensity function.

The general form $\lambda(t) = \sum_{i=1}^{N} w_i \cdot f_i(t)$ allows for flexibility in capturing various temporal patterns. The weights $w_i$ are typically learned from historical data using maximum likelihood estimation for a Poisson process or other statistical methods.

## Variables

```json
[
  {
    "name": "$t$",
    "meaning": "Time elapsed from the start of the match",
    "unit": "minutes"
  },
  {
    "name": "$\\lambda(t)$",
    "meaning": "Instantaneous rate (intensity) of goal scoring at time $t$",
    "unit": "goals/minute"
  },
  {
    "name": "$N$",
    "meaning": "Number of basis functions used to model the profile",
    "unit": "dimensionless"
  },
  {
    "name": "$w_i$",
    "meaning": "Weight associated with the $i$-th basis function",
    "unit": "goals/minute"
  },
  {
    "name": "$f_i(t)$",
    "meaning": "The $i$-th basis function, representing a specific temporal pattern",
    "unit": "dimensionless (if normalized such that $\\int f_i(t) dt = 1$)"
  }
]
```

## Theoretical algorithm

- 1. **Define Match Context and Scope:** Determine the specific type of matches (e.g., league, cup, home/away) for which the profile is to be generated, as goal timing can vary.
- 2. **Collect Historical Goal Timing Data:** Gather a large dataset of past matches, recording the exact minute (or second) of every goal scored. This data should be aggregated across many matches to capture general patterns.
- 3. **Choose a Model Form for $\lambda(t)$:** Decide on the functional form for the goal timing profile. Common choices include:
-    a. **Piecewise Constant:** Divide the 90 minutes (plus injury time) into $K$ intervals (e.g., 15-minute bins) and assume a constant goal rate $\lambda_j$ for each interval $j$.
-    b. **Basis Function Expansion:** Select a set of $N$ basis functions $f_i(t)$ (e.g., Gaussian, B-splines, Fourier series) that can capture the expected temporal variations.
-    c. **Kernel Density Estimation (KDE):** Use a non-parametric approach based on observed goal times.
- 4. **Estimate Parameters:**
-    a. **For Piecewise Constant:** For each interval $j$, count the total number of goals $G_j$ and the total accumulated time $T_j$ across all matches in that interval. The estimate for $\lambda_j$ is $G_j / T_j$.
-    b. **For Basis Function Expansion:** If assuming a Poisson process, the likelihood function for observed goal times $t_1, \dots, t_M$ in a match of duration $T$ is $L = \left( \prod_{k=1}^M \lambda(t_k) \right) \exp\left( -\int_0^T \lambda(s) ds \right)$. Maximize this likelihood with respect to the weights $w_i$. This often involves numerical optimization.
-    c. **For KDE:** Choose a kernel function $K$ and a bandwidth $h$. The estimate is directly computed as $\hat{\lambda}(t) = \frac{1}{M \cdot h} \sum_{j=1}^{M} K\left(\frac{t - t_j}{h}\right)$. The bandwidth $h$ can be selected using cross-validation.
- 5. **Validate the Profile:** Assess the goodness-of-fit of the estimated $\lambda(t)$ using statistical tests (e.g., Kolmogorov-Smirnov test for inter-arrival times, visual inspection of residuals) or by comparing predicted goal counts in time intervals with observed counts on a hold-out dataset.
- 6. **Apply the Profile:** Use the derived $\lambda(t)$ to calculate the probability of goals in specific time intervals for future matches, or to simulate goal events over time.

## Numeric examples

```json
[
  {
    "setup": "Consider a simplified scenario where we want to estimate a piecewise constant goal timing profile for a 90-minute match, divided into three 30-minute intervals: [0, 30), [30, 60), and [60, 90). We have observed goal timings from 100 matches, totaling 250 goals.",
    "steps": "1. **Data Collection:** From 100 matches, we count goals in each interval:\n   - Goals in [0, 30) minutes: 70 goals\n   - Goals in [30, 60) minutes: 80 goals\n   - Goals in [60, 90) minutes: 100 goals\n\n2. **Calculate Total Time in Each Interval:** For 100 matches, each interval contributes 30 minutes of observation time.\n   - Total time for [0, 30): $100 \\text{ matches} \\times 30 \\text{ min/match} = 3000 \\text{ minutes}$\n   - Total time for [30, 60): $100 \\text{ matches} \\times 30 \\text{ min/match} = 3000 \\text{ minutes}$\n   - Total time for [60, 90): $100 \\text{ matches} \\times 30 \\text{ min/match} = 3000 \\text{ minutes}$\n\n3. **Estimate Intensity $\\lambda_j$ for each interval:**\n   - $\\lambda_1$ (for [0, 30)): $70 \\text{ goals} / 3000 \\text{ minutes} = 0.0233 \\text{ goals/minute}$\n   - $\\lambda_2$ (for [30, 60)): $80 \\text{ goals} / 3000 \\text{ minutes} = 0.0267 \\text{ goals/minute}$\n   - $\\lambda_3$ (for [60, 90)): $100 \\text{ goals} / 3000 \\text{ minutes} = 0.0333 \\text{ goals/minute}$",
    "expected": "The estimated Goal Timing Profile is a piecewise constant function:\n$\\lambda(t) = 0.0233 \\text{ goals/minute}$ for $t \\in [0, 30)$\n$\\lambda(t) = 0.0267 \\text{ goals/minute}$ for $t \\in [30, 60)$\n$\\lambda(t) = 0.0333 \\text{ goals/minute}$ for $t \\in [60, 90)$\n\nThis profile indicates that goal scoring intensity tends to increase as the match progresses, with the highest rate observed in the final 30 minutes."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling the timing of goals in football", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis D, Ntzafaras I", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10988-009-9048-1", "doi": "10.1007/s10988-009-9048-1", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Bayesian approach to modelling the timing of goals in soccer", "doi": "", "status": "pending_verification"}
- {"title": "Pollard R", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10988-008-9029-5", "doi": "10.1007/s10988-008-9029-5", "status": "pending_verification"}
- {"title": "Modelling football scores and result probabilities using time-dependent Poisson regression", "authors": "Maher, M. J.", "year": 1982, "doi": "10.2307/2347356", "url": "https://www.jstor.org/stable/2347356", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling the timing of goals in association football", "authors": "Karlis, D., & Ntzoufras, I.", "year": 2009, "doi": "10.1007/s10182-008-0088-y", "url": "https://doi.org/10.1007/s10182-008-0088-y", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A dynamic model for forecasting football matches", "authors": "Rue, H., & Held, L.", "year": 2005, "doi": "10.1111/j.1467-9876.2005.00507.x", "url": "https://doi.org/10.1111/j.1467-9876.2005.00507.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\lambda(t) = \\sum_{i=1}^{N} w_i \\cdot f_i(t)",
    "formula_name": "Goal Timing Profile"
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
      "qwen/qwen3.7-flash": "\\text{gtp}(t)=frac{lambda(t)}{lambda(t)}=frac{f(t|\\theta)}{int_0^tf(u|\\theta)du}",
      "google/gemini-2.5-flash": "lambda(t)=sum_{i=1}^{n}w_i\\cdotf_i(t)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\theta",
        "f(t|\\theta)",
        "gtp(t)",
        "lambda(t)",
        "t"
      ],
      "google/gemini-2.5-flash": [
        "$f_i(t)$",
        "$lambda(t)$",
        "$n$",
        "$t$",
        "$w_i$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10988-008-9029-5",
        "10.1007/s10988-009-9048-1",
        "abayesianapproachtomodellingthetimingofgoalsinsoccer",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/s10988-008-9029-5",
        "https://link.springer.com/article/10.1007/s10988-009-9048-1",
        "karlisdntzafarasi",
        "modellingthetimingofgoalsinfootball",
        "pollardr",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/s10182-008-0088-y",
        "10.1111/j.1467-9876.2005.00507.x",
        "10.2307/2347356"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "GTP peaks near t=0.8-0.9 (late game dominance).",
      "google/gemini-2.5-flash": "The estimated Goal Timing Profile is a piecewise constant function:\n$\\lambda(t) = 0.0233 \\text{ goals/minute}$ for $t \\in [0, 30)$\n$\\lambda(t) = 0.0267 \\text{ goals/minute}$ for $t \\in [30, 60)$\n$\\lambda(t) = 0.0333 \\text{ goals/minute}$ for $t \\in [60, 90)$\n\nThis profile indicates that goal scoring intensity tends to increase as the match progresses, with the highest rate observed in the final 30 minutes."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


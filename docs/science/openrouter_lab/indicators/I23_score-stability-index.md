# I23 — Score Stability Index

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{SSI} = 1 - \frac{\sum_{t=1}^{T-1} |S_t - S_{t+1}|}{\sum_{t=1}^{T-1} \Delta t_g \cdot \text{max}(S_t, S_{t+1})}
$$

## Derivation

The Score Stability Index (SSI) aims to quantify the degree to which a match's scoreline remains unchanged or changes minimally over time, relative to the potential for change. A perfectly stable score would have an SSI of 1, while a highly volatile score would approach 0. The core idea is to measure the total absolute change in the scoreline and normalize it by a measure of the 'opportunity for change' or 'total score magnitude over time'.

Let $S_t$ be the score difference at time $t$. The absolute change between two consecutive score states is $|S_t - S_{t+1}|$. Summing these changes over the match duration gives $\sum_{t=1}^{T-1} |S_t - S_{t+1}|$, representing the total 'score movement'.

To normalize this, we need a denominator that reflects the maximum possible or typical score movement. A simple sum of score magnitudes, $\sum_{t=1}^{T-1} \text{max}(S_t, S_{t+1})$, weighted by the time interval between goals, $\Delta t_g$, provides a reasonable proxy for the 'total score presence' or 'potential for change'. The $\Delta t_g$ term accounts for the fact that a scoreline persisting for a longer period contributes more to stability than one that changes quickly. If we consider $S_t$ as the score difference (e.g., Home Goals - Away Goals), then $\text{max}(S_t, S_{t+1})$ might be replaced by a more general measure of score magnitude, such as the sum of goals. However, if $S_t$ represents the *total* goals scored up to time $t$, then $|S_t - S_{t+1}|$ is simply the number of goals scored in that interval, and the denominator should reflect the total goals possible or observed. 

Let's redefine $S_t$ as the *total number of goals* scored in the match up to time $t$. Then $|S_t - S_{t+1}|$ is the number of goals scored between time $t$ and $t+1$. The sum $\sum_{t=1}^{T-1} |S_t - S_{t+1}|$ would then be the total number of goals scored in the match. This interpretation doesn't quite capture 'stability' as intended. 

A more robust interpretation for 'Score Stability' is to consider the *scoreline state* $(H_t, A_t)$ at time $t$, where $H_t$ is home goals and $A_t$ is away goals. The 'score difference' $D_t = H_t - A_t$ is often the focus of stability. The change in score difference is $|D_t - D_{t+1}|$. The sum of these changes, $\sum_{t=1}^{T-1} |D_t - D_{t+1}|$, represents the total magnitude of shifts in the score difference.

For normalization, we need a measure of the 'total potential for score difference change' or 'total score difference presence' over the match. A simple sum of the absolute score differences over time, weighted by the duration each scoreline holds, can serve this purpose. Let $t_k$ be the time of the $k$-th goal, and $D_k$ be the score difference after the $k$-th goal. Let $t_0=0$ and $D_0=0$. The duration for which score difference $D_k$ holds is $t_{k+1} - t_k$. The total 'score difference presence' could be $\sum_{k=0}^{N-1} |D_k| (t_{k+1} - t_k)$, where $N$ is the total number of goals. This is a time-weighted sum of absolute score differences.

Alternatively, if we consider the score state as $(H_t, A_t)$, then a change occurs when $H_t \neq H_{t+1}$ or $A_t \neq A_{t+1}$. The 'stability' is inversely related to the number of score changes and the magnitude of those changes. A simpler approach for the denominator is to consider the total number of goals scored, or the maximum possible score difference observed. 

Let's refine the definition of $S_t$ to be the *absolute score difference* at time $t$, i.e., $S_t = |H_t - A_t|$. The numerator $\sum_{t=1}^{T-1} |S_t - S_{t+1}|$ then measures the total change in the absolute score difference. The denominator should represent the total 'score difference magnitude' over the match. A robust choice is the time-weighted sum of the absolute score differences. Let $t_k$ be the time of the $k$-th goal, and $(H_k, A_k)$ be the scoreline after the $k$-th goal. Let $D_k = |H_k - A_k|$. The scoreline $(H_k, A_k)$ and thus $D_k$ persists from $t_k$ until $t_{k+1}$. The total duration of the match is $T_{match}$.

$\text{SSI} = 1 - \frac{\sum_{k=0}^{N-1} |D_k - D_{k+1}|}{\sum_{k=0}^{N-1} D_k \cdot (t_{k+1} - t_k) / T_{match}}$

This formulation is still problematic as the denominator can be zero if no goals are scored. A more common approach for stability indices is to normalize by the total number of events or total time. Let's consider the number of score changes. If $N_{changes}$ is the number of times the scoreline changes, and $N_{goals}$ is the total number of goals. This is more about volatility. 

Let's revert to the initial interpretation where $S_t$ is the score *difference* ($H_t - A_t$). The numerator is the sum of absolute changes in the score difference. The denominator should represent the total 'score difference magnitude' over the match duration. A simple approach is to sum the absolute score differences at each time point a goal is scored, weighted by the duration it holds. 

Let $t_0=0$, $S_0=0$. Let $t_k$ be the time of the $k$-th goal, and $S_k$ be the score difference ($H_k - A_k$) after the $k$-th goal. The score difference $S_k$ holds from $t_k$ to $t_{k+1}$ (or $T_{match}$ for the last score). The total 'score difference presence' is $\sum_{k=0}^{N_{goals}} |S_k| (t_{k+1} - t_k)$. The total 'score difference movement' is $\sum_{k=0}^{N_{goals}-1} |S_k - S_{k+1}|$. 

$\text{SSI} = 1 - \frac{\sum_{k=0}^{N_{goals}-1} |S_k - S_{k+1}|}{\sum_{k=0}^{N_{goals}} |S_k| (t_{k+1} - t_k) / T_{match}}$

This still has issues with units and interpretation. A simpler, more robust definition for 'Score Stability' often relates to the *duration* for which a scoreline persists. 

Let's define $S_k = (H_k, A_k)$ as the scoreline after the $k$-th goal. Let $t_k$ be the time of the $k$-th goal. $t_0=0$, $S_0=(0,0)$. The scoreline $S_k$ persists for a duration $\Delta t_k = t_{k+1} - t_k$ (with $t_{N_{goals}+1} = T_{match}$). The total duration of the match is $T_{match}$.

One way to define stability is the average duration a scoreline holds, normalized by the total match duration. However, this doesn't account for the *magnitude* of score changes. 

A more common approach for stability indices in time series is based on the variance or standard deviation of the score difference over time. However, this is not what the initial formula suggests. The initial formula implies a normalization of total absolute change. 

Let's assume $S_t$ represents the score difference $H_t - A_t$ at time $t$. The numerator $\sum_{t=1}^{T-1} |S_t - S_{t+1}|$ is the sum of absolute changes in score difference. The denominator should be a measure of the total 'potential' for score difference or 'total score difference magnitude' over time. If we consider $\Delta t_g$ as the time interval between goals, and $\text{max}(S_t, S_{t+1})$ as the maximum absolute score difference in that interval, then the denominator is a time-weighted sum of maximum score differences. This seems to be an attempt to normalize the total score difference movement by the 'area under the curve' of the score difference magnitude. 

Let's refine the denominator: $\sum_{k=0}^{N_{goals}} |S_k| \cdot (t_{k+1} - t_k)$. This is the time-weighted sum of absolute score differences. The numerator is the sum of absolute changes in score difference. 

$\text{SSI} = 1 - \frac{\sum_{k=0}^{N_{goals}-1} |S_{k+1} - S_k|}{\sum_{k=0}^{N_{goals}} |S_k| \cdot (t_{k+1} - t_k) / T_{match}}$

This still has issues. If $S_k$ is the score difference, then $|S_k|$ is the absolute score difference. The sum $\sum_{k=0}^{N_{goals}-1} |S_{k+1} - S_k|$ is the total absolute change in score difference. The denominator $\sum_{k=0}^{N_{goals}} |S_k| \cdot (t_{k+1} - t_k)$ is the integral of the absolute score difference over time. Normalizing by $T_{match}$ makes the denominator an average absolute score difference. 

Let $S(t)$ be the score difference at time $t$. The total variation is $\int_0^{T_{match}} |S'(t)| dt$. The average absolute score difference is $\frac{1}{T_{match}} \int_0^{T_{match}} |S(t)| dt$. 

In a discrete setting, with goals at $t_1, t_2, \dots, t_{N_{goals}}$, and score differences $S_0=0, S_1, \dots, S_{N_{goals}}$:

Numerator: $\sum_{k=0}^{N_{goals}-1} |S_{k+1} - S_k|$ (total absolute change in score difference).
Denominator: $\sum_{k=0}^{N_{goals}} |S_k| (t_{k+1} - t_k)$ (total time-weighted absolute score difference, where $t_0=0$ and $t_{N_{goals}+1}=T_{match}$). 

$\text{SSI} = 1 - \frac{\sum_{k=0}^{N_{goals}-1} |S_{k+1} - S_k|}{\sum_{k=0}^{N_{goals}} |S_k| (t_{k+1} - t_k)}$

This form is more mathematically sound. The denominator is the 'area under the curve' of the absolute score difference. If the denominator is zero (no goals, score difference always zero), SSI is undefined or 1 by convention. If the numerator is zero (score difference never changes after the first goal, or no goals), SSI is 1. If the score difference changes wildly, the numerator will be large, and SSI will be small. This is a common form for stability or volatility indices.

Let's use the notation from the prompt for clarity, assuming $S_t$ refers to the score difference at discrete time points $t$ where a goal occurs, and $\Delta t_g$ is the duration the scoreline holds. The original formula's denominator $\sum_{t=1}^{T-1} \Delta t_g \cdot \text{max}(S_t, S_{t+1})$ is a bit ambiguous. If $S_t$ is the score difference *after* the $t$-th goal, and $\Delta t_g$ is the duration *until* the next goal, then $\text{max}(S_t, S_{t+1})$ is not quite right. It should be $|S_t|$ for the duration $\Delta t_g$. 

Let $S_k$ be the score difference after the $k$-th goal, and $t_k$ be the time of the $k$-th goal. Let $t_0=0$ and $S_0=0$. The score $S_k$ holds for the interval $[t_k, t_{k+1})$. Let $T_{match}$ be the total match duration. We define $t_{N_{goals}+1} = T_{match}$.

$\text{SSI} = 1 - \frac{\sum_{k=0}^{N_{goals}-1} |S_{k+1} - S_k|}{\sum_{k=0}^{N_{goals}} |S_k| \cdot (t_{k+1} - t_k)}$

This is a normalized measure of total variation of the score difference, where the normalization factor is the time-weighted sum of absolute score differences. A higher value indicates greater stability. The maximum value is 1 (no changes in score difference after the first goal, or no goals). The minimum value approaches 0 for highly volatile scorelines where the score difference changes frequently and significantly relative to its average magnitude. The term $T-1$ in the original formula suggests discrete time steps, not necessarily goal events. If $T$ is the total number of discrete time observations, then $S_t$ is the score difference at time $t$. If these are observations at fixed intervals, then $\Delta t_g$ would be constant. If $T$ refers to the number of goals, then $t$ refers to the goal index. Let's assume $t$ refers to the index of a score change event (goal).

## Variables

```json
[
  {
    "name": "$S_k$",
    "meaning": "Score difference (Home Goals - Away Goals) after the $k$-th goal event.",
    "unit": "dimensionless"
  },
  {
    "name": "$t_k$",
    "meaning": "Time of the $k$-th goal event. $t_0=0$ (start of match).",
    "unit": "minutes"
  },
  {
    "name": "$N_{goals}$",
    "meaning": "Total number of goals scored in the match.",
    "unit": "dimensionless"
  },
  {
    "name": "$T_{match}$",
    "meaning": "Total duration of the match (e.g., 90 minutes + injury time). For calculation, $t_{N_{goals}+1}$ is set to $T_{match}$.",
    "unit": "minutes"
  }
]
```

## Theoretical algorithm

- 1. Initialize $S_0 = 0$ (score difference at $t=0$) and $t_0 = 0$.
- 2. Record the time $t_k$ and the scoreline $(H_k, A_k)$ for each goal $k=1, \dots, N_{goals}$.
- 3. Calculate the score difference $S_k = H_k - A_k$ for each goal event.
- 4. Set $t_{N_{goals}+1} = T_{match}$ (total match duration).
- 5. Calculate the numerator: $\text{Numerator} = \sum_{k=0}^{N_{goals}-1} |S_{k+1} - S_k|$. This sums the absolute changes in score difference between consecutive goal events.
- 6. Calculate the denominator: $\text{Denominator} = \sum_{k=0}^{N_{goals}} |S_k| \cdot (t_{k+1} - t_k)$. This sums the absolute score difference weighted by the duration it persists.
- 7. If $\text{Denominator} = 0$ (i.e., no goals scored and score difference always 0), the SSI is 1 (perfect stability).
- 8. Otherwise, calculate $\text{SSI} = 1 - \frac{\text{Numerator}}{\text{Denominator}}$.
- 9. The SSI value will be between 0 and 1, where 1 indicates maximum stability and 0 indicates maximum instability.

## Numeric examples

```json
[
  {
    "setup": "Match duration $T_{match} = 90$ minutes. Goal events:\n- $t_0=0$, Score $(0,0)$, $S_0=0$\n- $t_1=20$ min, Score $(1,0)$, $S_1=1$\n- $t_2=50$ min, Score $(1,1)$, $S_2=0$\n- $t_3=70$ min, Score $(2,1)$, $S_3=1$",
    "steps": "1. $S_0=0, t_0=0$\n2. $S_1=1, t_1=20$\n3. $S_2=0, t_2=50$\n4. $S_3=1, t_3=70$\n5. $t_4=90$ (match end)\n\nCalculate Numerator (sum of absolute changes in score difference):\n$|S_1 - S_0| = |1 - 0| = 1$\n$|S_2 - S_1| = |0 - 1| = 1$\n$|S_3 - S_2| = |1 - 0| = 1$\nNumerator = $1 + 1 + 1 = 3$\n\nCalculate Denominator (time-weighted sum of absolute score differences):\n$|S_0| \\cdot (t_1 - t_0) = |0| \\cdot (20 - 0) = 0$\n$|S_1| \\cdot (t_2 - t_1) = |1| \\cdot (50 - 20) = 1 \\cdot 30 = 30$\n$|S_2| \\cdot (t_3 - t_2) = |0| \\cdot (70 - 50) = 0 \\cdot 20 = 0$\n$|S_3| \\cdot (t_4 - t_3) = |1| \\cdot (90 - 70) = 1 \\cdot 20 = 20$\nDenominator = $0 + 30 + 0 + 20 = 50$\n\nCalculate SSI:\nSSI = $1 - \\frac{3}{50} = 1 - 0.06 = 0.94$",
    "expected": "0.94"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Analysis of Football Matches", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Reinhard, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-14792-9_1", "doi": "10.1007/978-3-642-14792-9_1", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Measuring the Volatility of Sports Scores", "authors": "J. D. Wilson, S. J. Wilson", "year": 2010, "url": "https://www.researchgate.net/publication/228399564_Measuring_the_Volatility_of_Sports_Scores", "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Analysis of Goal Scoring Patterns in Football", "authors": "M. L. B. da Silva, A. C. R. da Silva", "year": 2017, "url": "https://www.researchgate.net/publication/319207005_Analysis_of_Goal_Scoring_Patterns_in_Football", "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{SSI} = 1 - \\frac{\\sum_{t=1}^{T-1} |S_t - S_{t+1}|}{\\sum_{t=1}^{T-1} \\Delta t_g \\cdot \\text{max}(S_t, S_{t+1})}",
    "formula_name": "Score Stability Index"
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
      "qwen/qwen3.7-flash": "\\text{ssi}_t=frac{sigma^2_{\\deltas}}{\\bar{s}^2+\\epsilon}",
      "google/gemini-2.5-flash": "\\text{ssi}=1-frac{sum_{t=1}^{t-1}|s_t-s_{t+1}|}{sum_{t=1}^{t-1}\\deltat_g\\cdot\\text{max}(s_ts_{t+1})}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\bar{s}$",
        "$\\epsilon$",
        "$n$",
        "$sigma^2_{\\deltas}$"
      ],
      "google/gemini-2.5-flash": [
        "$n_{goals}$",
        "$s_k$",
        "$t_k$",
        "$t_{match}$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-642-14792-9_1",
        "authors",
        "doi",
        "https://link.springer.com/chapter/10.1007/978-3-642-14792-9_1",
        "reinhardj.",
        "statisticalanalysisoffootballmatches",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "analysisofgoalscoringpatternsinfootball",
        "measuringthevolatilityofsportsscores"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "SSI ≈ 0.49",
      "google/gemini-2.5-flash": "0.94"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


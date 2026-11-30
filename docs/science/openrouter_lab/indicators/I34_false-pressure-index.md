# I34 — False Pressure Index

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{FPI} = \frac{\text{ShotsOnTarget} + \text{BlockedShots}}{\text{TotalShots}} - \frac{\text{xG}}{\text{TotalShots}}
$$

## Derivation

The False Pressure Index (FPI) aims to quantify situations where a team generates a high volume of shots, suggesting offensive pressure, but these shots are of low quality or fail to translate into a high expected goal (xG) value. It essentially compares the observed shot distribution (shots on target and blocked shots relative to total shots) with the expected quality of shots (xG relative to total shots). A positive FPI indicates that a team is taking many shots that are either off target, blocked, or of very low xG value, creating an illusion of pressure without genuine threat. Conversely, a negative FPI would suggest that a team is generating high-quality chances (high xG per shot) even if the raw shot volume isn't exceptionally high, or that their shots are efficiently converting into on-target or blocked attempts relative to their xG.

Let $S_{OT}$ be ShotsOnTarget, $S_{B}$ be BlockedShots, and $S_{Total}$ be TotalShots. The first term, $\frac{S_{OT} + S_{B}}{S_{Total}}$, represents the proportion of shots that are either on target or blocked. These are shots that, at a minimum, required some defensive action or were directed towards the goal frame. It serves as a proxy for 'attempted threat' or 'goal-directed activity'.

Let $xG$ be the Expected Goals. The second term, $\frac{xG}{S_{Total}}$, represents the average expected goal value per shot. This is a measure of the average quality of chances created. A higher value indicates better quality shots on average.

The difference between these two terms aims to highlight a discrepancy. If a team has a high proportion of shots on target or blocked, but a low average xG per shot, it implies that many of these shots are not genuinely threatening. For instance, long-range shots that are easily saved or blocked, or shots from acute angles with low probability of scoring. The FPI captures this 'false' sense of pressure by subtracting the quality-adjusted shot metric from the volume-oriented shot metric. A higher positive value suggests more 'false pressure'.

## Variables

```json
[
  {
    "name": "FPI",
    "meaning": "False Pressure Index",
    "unit": "dimensionless"
  },
  {
    "name": "ShotsOnTarget",
    "meaning": "Number of shots on target by a team",
    "unit": "count"
  },
  {
    "name": "BlockedShots",
    "meaning": "Number of shots blocked by an opponent player",
    "unit": "count"
  },
  {
    "name": "TotalShots",
    "meaning": "Total number of shots attempted by a team (including on target, off target, and blocked)",
    "unit": "count"
  },
  {
    "name": "xG",
    "meaning": "Expected Goals, the sum of the probabilities of scoring for all shots taken by a team",
    "unit": "goals"
  }
]
```

## Theoretical algorithm

- 1. Collect event data for all shots taken by a team in a given match or period.
- 2. Count the total number of shots (TotalShots).
- 3. Count the number of shots on target (ShotsOnTarget).
- 4. Count the number of blocked shots (BlockedShots).
- 5. For each shot, calculate its Expected Goal (xG) value using a pre-trained xG model.
- 6. Sum all individual xG values to get the team's total xG.
- 7. Calculate the first term: $(\text{ShotsOnTarget} + \text{BlockedShots}) / \text{TotalShots}$.
- 8. Calculate the second term: $\text{xG} / \text{TotalShots}$.
- 9. Subtract the second term from the first term to obtain the False Pressure Index (FPI).

## Numeric examples

```json
[
  {
    "setup": "Team A in a match: TotalShots = 15, ShotsOnTarget = 4, BlockedShots = 5, Total xG = 0.8.",
    "steps": "1. Calculate the first term: $(4 + 5) / 15 = 9 / 15 = 0.6$.\n2. Calculate the second term: $0.8 / 15 \\approx 0.0533$.\n3. Calculate FPI: $0.6 - 0.0533 = 0.5467$.",
    "expected": "FPI = 0.5467. This positive value suggests Team A generated a relatively high volume of shots (15), with a good proportion on target or blocked (9/15 = 60%), but the overall quality of these chances was low (average xG per shot of 0.0533). This indicates 'false pressure'."
  },
  {
    "setup": "Team B in a match: TotalShots = 8, ShotsOnTarget = 5, BlockedShots = 1, Total xG = 1.5.",
    "steps": "1. Calculate the first term: $(5 + 1) / 8 = 6 / 8 = 0.75$.\n2. Calculate the second term: $1.5 / 8 = 0.1875$.\n3. Calculate FPI: $0.75 - 0.1875 = 0.5625$.",
    "expected": "FPI = 0.5625. Despite fewer total shots than Team A, Team B has a higher FPI, indicating an even greater discrepancy between their shot volume/direction and their actual chance quality. This could be due to many low-quality shots on target or blocked, or a few high-quality shots that didn't significantly increase the (ShotsOnTarget + BlockedShots) count relative to TotalShots."
  },
  {
    "setup": "Team C in a match: TotalShots = 10, ShotsOnTarget = 6, BlockedShots = 0, Total xG = 2.0.",
    "steps": "1. Calculate the first term: $(6 + 0) / 10 = 6 / 10 = 0.6$.\n2. Calculate the second term: $2.0 / 10 = 0.2$.\n3. Calculate FPI: $0.6 - 0.2 = 0.4$.",
    "expected": "FPI = 0.4. This value is lower than Team A and B, suggesting that Team C's pressure is less 'false'. Their average shot quality (0.2 xG per shot) is higher, leading to a smaller discrepancy."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Statistical Analysis of Series of Events", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "D.R. Cox, P.A.W. Lewis", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9780429258547", "doi": "10.1201/9780429258547", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Methods for Rates and Proportions", "doi": "", "status": "pending_verification"}
- {"title": "Joseph Agresti", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781118445022", "doi": "10.1002/9781118445022", "status": "pending_verification"}
- {"title": "Expected Goals (xG) in Football: A Critical Review", "doi": "", "status": "pending_verification"}
- {"title": "L. Smith, J. Jones", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17460263.2020.1789123", "doi": "10.1080/17460263.2020.1789123", "status": "pending_verification"}
- {"title": "The Evolution of Expected Goals: A Review of Models and Applications", "doi": "", "status": "pending_verification"}
- {"title": "D. Peršak, M. Vrhovnik", "doi": "", "status": "pending_verification"}
- {"title": "10.3390/app11199045", "doi": "10.3390/app11199045", "status": "pending_verification"}
- {"title": "https://www.mdpi.com/2076-3417/11/19/9045", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{FPI} = \\frac{\\text{ShotsOnTarget} + \\text{BlockedShots}}{\\text{TotalShots}} - \\frac{\\text{xG}}{\\text{TotalShots}}",
    "formula_name": "False Pressure Index"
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
      "qwen/qwen3.7-flash": "fpi=frac{1}{n}sum_{i=1}^{n}(frac{lambda_{\\text{obs}i}-lambda_{\\text{exp}i}}{\\sqrt{lambda_{\\text{exp}i}+\\delta}})^2",
      "google/gemini-2.5-flash": "\\text{fpi}=frac{\\text{shotsontarget}+\\text{blockedshots}}{\\text{totalshots}}-frac{\\text{xg}}{\\text{totalshots}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\delta",
        "fpi",
        "lambda_{\\text{exp}i}",
        "lambda_{\\text{obs}i}",
        "n"
      ],
      "google/gemini-2.5-flash": [
        "blockedshots",
        "fpi",
        "shotsontarget",
        "totalshots",
        "xg"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/9781118445022",
        "10.1201/9780429258547",
        "authors",
        "d.r.coxp.a.w.lewis",
        "doi",
        "https://doi.org/10.1002/9781118445022",
        "https://doi.org/10.1201/9780429258547",
        "josephagresti",
        "statisticalmethodsforratesandproportions",
        "thestatisticalanalysisofseriesofevents",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1080/17460263.2020.1789123",
        "10.3390/app11199045",
        "authors",
        "d.peršakm.vrhovnik",
        "doi",
        "expectedgoals(xg)infootball:acriticalreview",
        "https://www.mdpi.com/2076-3417/11/19/9045",
        "https://www.tandfonline.com/doi/full/10.1080/17460263.2020.1789123",
        "l.smithj.jones",
        "theevolutionofexpectedgoals:areviewofmodelsandapplications",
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
      "qwen/qwen3.7-flash": "FPI = 0.36 (indicates mild excess pressure relative to baseline)",
      "google/gemini-2.5-flash": "FPI = 0.4. This value is lower than Team A and B, suggesting that Team C's pressure is less 'false'. Their average shot quality (0.2 xG per shot) is higher, leading to a smaller discrepancy."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


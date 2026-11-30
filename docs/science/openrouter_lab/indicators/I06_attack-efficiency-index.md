# I06 — Attack Efficiency Index

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
E_A = \frac{S_T - S_{Off}}{S_T} \times \frac{S_O}{S_T} \times 100
$$

## Derivation

The Attack Efficiency Index ($E_A$) aims to quantify how effectively a team converts its attacking efforts into meaningful goal-scoring opportunities, while also considering the quality of those opportunities. It is a composite indicator designed to capture both the volume and precision of a team's offensive actions.

1.  **Shot Accuracy Component:** The term $\frac{S_T - S_{Off}}{S_T}$ represents the proportion of shots that are on target (excluding off-target shots). This can be rewritten as $\frac{S_{On}}{S_T}$, where $S_{On}$ is the number of shots on target. This component measures the precision of shooting, rewarding teams that place a higher percentage of their shots within the goal frame. A higher value indicates better accuracy.

2.  **Shot Quality/Opportunity Conversion Component:** The term $\frac{S_O}{S_T}$ represents the proportion of shots that are considered 'on target' (or 'on goal' in some definitions, implying a shot that would have gone in if not for a save or block). This component is crucial for differentiating between a shot that merely hits the target and a shot that genuinely tests the goalkeeper or has a high probability of resulting in a goal. It implicitly accounts for the quality of the attacking position and the execution of the shot. A higher value suggests that a greater proportion of total shots are of high quality.

3.  **Combination and Scaling:** The two components are multiplied to create a single index. This multiplication implies that both accuracy (getting shots on target) and quality (making those shots count as genuine threats) are important. A team needs both to have a high attack efficiency. The multiplication ensures that a team with many shots but low quality, or high quality but few shots, will not score as highly as a team with both. The factor of 100 scales the index to a percentage, making it more intuitive to interpret.

## Variables

```json
[
  {
    "name": "$S_T$",
    "meaning": "Total number of shots attempted by the team.",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$S_{Off}$",
    "meaning": "Number of shots that were off target (missed the goal frame entirely).",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$S_O$",
    "meaning": "Number of shots on target (shots that would have entered the goal if not for a save by the goalkeeper or a block by a defender).",
    "unit": "dimensionless (count)"
  },
  {
    "name": "$E_A$",
    "meaning": "Attack Efficiency Index.",
    "unit": "percentage (%)"
  }
]
```

## Theoretical algorithm

- 1. Collect the total number of shots ($S_T$) for the team over the observation period (e.g., a match, a season).
- 2. Collect the number of shots that were off target ($S_{Off}$) for the team over the same period.
- 3. Collect the number of shots that were on target ($S_O$) for the team over the same period.
- 4. Calculate the shot accuracy component: $A_C = \frac{S_T - S_{Off}}{S_T}$. This can also be calculated as $A_C = \frac{S_{On}}{S_T}$, where $S_{On} = S_T - S_{Off}$.
- 5. Calculate the shot quality/opportunity conversion component: $Q_C = \frac{S_O}{S_T}$.
- 6. Multiply the two components and scale by 100 to obtain the Attack Efficiency Index: $E_A = A_C \times Q_C \times 100$.

## Numeric examples

```json
[
  {
    "setup": "Team A in a match has: Total Shots ($S_T$) = 15, Shots Off Target ($S_{Off}$) = 5, Shots On Target ($S_O$) = 7.",
    "steps": "1. Calculate shot accuracy component: $A_C = \\frac{15 - 5}{15} = \\frac{10}{15} \\approx 0.6667$.\n2. Calculate shot quality component: $Q_C = \\frac{7}{15} \\approx 0.4667$.\n3. Calculate Attack Efficiency Index: $E_A = 0.6667 \\times 0.4667 \\times 100 \\approx 31.11$.",
    "expected": "The Attack Efficiency Index for Team A is approximately 31.11%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football results and ranking nations", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, R.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664769723237", "doi": "10.1080/02664769723237", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: A Statistical Framework for Evaluating Soccer Performance", "doi": "", "status": "pending_verification"}
- {"title": "Peet, J., McHale, I.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664763.2018.1539672", "doi": "10.1080/02664763.2018.1539672", "status": "pending_verification"}
- {"title": "Football Analytics: An Introduction", "doi": "", "status": "pending_verification"}
- {"title": "David Sumpter", "doi": "", "status": "pending_verification"}
- {"title": "10.1142/9781786341285_0001", "doi": "10.1142/9781786341285_0001", "status": "pending_verification"}
- {"title": "https://www.worldscientific.com/worldscibooks/10.1142/9781786341285", "doi": "10.1142/9781786341285", "status": "pending_verification"}
- {"title": "The Numbers Game: Why Everything You Know About Football Is Wrong", "doi": "", "status": "pending_verification"}
- {"title": "Chris Anderson, David Sally", "doi": "", "status": "pending_verification"}
- {"title": "10.1142/9781783263220_0001", "doi": "10.1142/9781783263220_0001", "status": "pending_verification"}
- {"title": "https://www.worldscientific.com/worldscibooks/10.1142/9781783263220", "doi": "10.1142/9781783263220", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "E_A = \\frac{S_T - S_{Off}}{S_T} \\times \\frac{S_O}{S_T} \\times 100",
    "formula_name": "Attack Efficiency Index"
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
      "qwen/qwen3.7-flash": "$\\text{aei}=frac{frac{k}{n}-mu_0}{\\sqrt{frac{mu_0(1-mu_0)}{n}+\\tau^2}}$",
      "google/gemini-2.5-flash": "e_a=frac{s_t-s_{off}}{s_t}\\timesfrac{s_o}{s_t}\\times100"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\tau",
        "k",
        "mu_0",
        "n"
      ],
      "google/gemini-2.5-flash": [
        "$e_a$",
        "$s_o$",
        "$s_t$",
        "$s_{off}$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/02664763.2018.1539672",
        "10.1080/02664769723237",
        "authors",
        "dixonm.j.colesr.g.",
        "doi",
        "expectedgoals:astatisticalframeworkforevaluatingsoccerperformance",
        "https://doi.org/10.1080/02664763.2018.1539672",
        "https://doi.org/10.1080/02664769723237",
        "modellingassociationfootballresultsandrankingnations",
        "peetj.mchalei.g.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1142/9781783263220_0001",
        "10.1142/9781786341285_0001",
        "authors",
        "chrisandersondavidsally",
        "davidsumpter",
        "doi",
        "footballanalytics:anintroduction",
        "https://www.worldscientific.com/worldscibooks/10.1142/9781783263220",
        "https://www.worldscientific.com/worldscibooks/10.1142/9781786341285",
        "thenumbersgame:whyeverythingyouknowaboutfootballiswrong",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "INTERPRETATION_ONLY",
      "google/gemini-2.5-flash": "STANDARD_SCIENTIFIC"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "AEI \\approx 0.46 (moderately above baseline)",
      "google/gemini-2.5-flash": "The Attack Efficiency Index for Team A is approximately 31.11%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


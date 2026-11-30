# 221 — Synthetic Odds Generator

- Family: `MATH_CALCULATION`
- Category: Analisi matematica delle quote
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P_i &= \frac{1}{O_i} \\ P'_i &= \frac{P_i}{\sum_{j=1}^N P_j} \\ O'_i &= \frac{1}{P'_i} \end{aligned}
$$

## Derivation

The concept of 'synthetic odds' typically refers to the process of normalizing or adjusting raw odds to remove the bookmaker's margin (also known as overround or vigorish) or to combine probabilities from different sources. The fundamental principle is to convert odds into implied probabilities, normalize these probabilities so they sum to 1 (representing a fair market), and then convert these normalized probabilities back into 'fair' or 'synthetic' odds.

1.  **Conversion to Implied Probabilities:** A given odd $O_i$ for outcome $i$ implies a probability $P_i = \frac{1}{O_i}$. This is based on the definition of odds as the reciprocal of probability in a fair market. If the odds are presented in decimal format, this conversion is direct.

2.  **Calculation of Overround:** The sum of these implied probabilities, $\sum_{j=1}^N P_j = \sum_{j=1}^N \frac{1}{O_j}$, will typically be greater than 1. This excess is the bookmaker's margin. For example, if $\sum P_j = 1.05$, the overround is 5%.

3.  **Normalization of Probabilities:** To derive 'synthetic' or 'fair' probabilities, we normalize the implied probabilities by dividing each by the sum of all implied probabilities. This ensures that the new set of probabilities, $P'_i$, sums exactly to 1:
    $P'_i = \frac{P_i}{\sum_{j=1}^N P_j}$.
    This step effectively distributes the overround proportionally across all outcomes, assuming the bookmaker's margin is applied uniformly.

4.  **Conversion back to Synthetic Odds:** Finally, these normalized probabilities $P'_i$ are converted back into synthetic odds $O'_i$ using the reciprocal relationship:
    $O'_i = \frac{1}{P'_i}$.
    These $O'_i$ represent the odds that would be offered in a perfectly fair market (zero margin) based on the relative probabilities implied by the original odds.

## Variables

```json
[
  {
    "name": "$O_i$",
    "meaning": "Original decimal odds for outcome $i$",
    "unit": "dimensionless"
  },
  {
    "name": "$P_i$",
    "meaning": "Implied probability for outcome $i$ derived from original odds",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$N$",
    "meaning": "Total number of possible outcomes in the event",
    "unit": "dimensionless"
  },
  {
    "name": "$P'_i$",
    "meaning": "Normalized (synthetic) probability for outcome $i$",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$O'_i$",
    "meaning": "Synthetic (fair) decimal odds for outcome $i$",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. For each outcome $i$ in the event, convert the given decimal odds $O_i$ into an implied probability $P_i = 1/O_i$.
- 2. Calculate the sum of all implied probabilities: $\sum_{j=1}^N P_j$. This sum will typically be greater than 1, representing the bookmaker's overround.
- 3. For each outcome $i$, normalize its implied probability by dividing it by the sum of all implied probabilities: $P'_i = P_i / (\sum_{j=1}^N P_j)$.
- 4. For each outcome $i$, convert the normalized probability $P'_i$ back into synthetic decimal odds: $O'_i = 1/P'_i$.

## Numeric examples

```json
[
  {
    "setup": "Consider a football match with three outcomes: Home Win (1), Draw (X), Away Win (2). The decimal odds are: $O_1 = 2.00$, $O_X = 3.50$, $O_2 = 4.00$.",
    "steps": "1. Convert to implied probabilities:\n   $P_1 = 1/2.00 = 0.500$\n   $P_X = 1/3.50 \\approx 0.2857$\n   $P_2 = 1/4.00 = 0.250$\n2. Calculate the sum of implied probabilities (overround):\n   $\\sum P_j = 0.500 + 0.2857 + 0.250 = 1.0357$\n3. Normalize probabilities:\n   $P'_1 = 0.500 / 1.0357 \\approx 0.4827$\n   $P'_X = 0.2857 / 1.0357 \\approx 0.2758$\n   $P'_2 = 0.250 / 1.0357 \\approx 0.2414$\n   (Check: $0.4827 + 0.2758 + 0.2414 = 0.9999 \\approx 1.00$ due to rounding)\n4. Convert back to synthetic odds:\n   $O'_1 = 1/0.4827 \\approx 2.0717$\n   $O'_X = 1/0.2758 \\approx 3.6251$\n   $O'_2 = 1/0.2414 \\approx 4.1425$",
    "expected": "Synthetic Odds: Home Win $\\approx 2.07$, Draw $\\approx 3.63$, Away Win $\\approx 4.14$. The sum of the reciprocals of these synthetic odds will be exactly 1."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Matches and Optimal Investment Strategies", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D.", "doi": "", "status": "pending_verification"}
- {"title": "Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11009-008-9113-2", "doi": "10.1007/s11009-008-9113-2", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The Mathematics of Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "Constantin, J.", "doi": "", "status": "pending_verification"}
- {"title": "N/A (often found in specialized literature or online resources)", "doi": "", "status": "pending_verification"}
- {"title": "https://www.researchgate.net/publication/319523910_The_Mathematics_of_Sports_Betting", "doi": "", "status": "pending_verification"}
- {"title": "Modelling and Forecasting Sports Results", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H., & Held, L.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/b137248", "doi": "10.1007/b137248", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P_i &= \\frac{1}{O_i} \\\\ P'_i &= \\frac{P_i}{\\sum_{j=1}^N P_j} \\\\ O'_i &= \\frac{1}{P'_i} \\end{aligned}",
    "formula_name": "Synthetic Odds Generator"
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
      "qwen/qwen3.7-flash": "\\hat{o}_i=frac{1}{\\pi_i}\\cdotfrac{1}{1-sum_{j=1}^{k}\\pi_j+\\epsilon}",
      "google/gemini-2.5-flash": "\\begin{aligned}p_i&=frac{1}{o_i}\\\\p'_i&=frac{p_i}{sum_{j=1}^np_j}\\\\o'_i&=frac{1}{p'_i}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\epsilon$",
        "$\\hat{o}_i$",
        "$\\pi_i$",
        "$s$"
      ],
      "google/gemini-2.5-flash": [
        "$n$",
        "$o'_i$",
        "$o_i$",
        "$p'_i$",
        "$p_i$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11009-008-9113-2",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/s11009-008-9113-2",
        "karlisd.",
        "modellingassociationfootballmatchesandoptimalinvestmentstrategies",
        "ntzoufrasi.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/b137248",
        "authors",
        "constantinj.",
        "doi",
        "https://link.springer.com/book/10.1007/b137248",
        "https://www.researchgate.net/publication/319523910_the_mathematics_of_sports_betting",
        "modellingandforecastingsportsresults",
        "n/a(oftenfoundinspecializedliteratureoronlineresources)",
        "rueh.&heldl.",
        "themathematicsofsportsbetting",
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
      "qwen/qwen3.7-flash": "Synthetic Odds: [2.20, 3.67, 5.50]",
      "google/gemini-2.5-flash": "Synthetic Odds: Home Win $\\approx 2.07$, Draw $\\approx 3.63$, Away Win $\\approx 4.14$. The sum of the reciprocals of these synthetic odds will be exactly 1."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


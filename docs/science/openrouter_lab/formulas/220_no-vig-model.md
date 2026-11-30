# 220 — No-Vig Model

- Family: `MATH_CALCULATION`
- Category: Analisi matematica delle quote
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
P'_{i} = \frac{1/O_i}{\sum_{j=1}^{N} (1/O_j)}
$$

## Derivation

The 'No-Vig Model', also known as 'removing the overround' or 'normalizing implied probabilities', aims to convert observed market odds (which include the bookmaker's margin, or 'vig') into a set of probabilities that sum to 1.0, representing the market's collective assessment of true probabilities without the bookmaker's profit margin. \\ \\ Let $O_i$ be the observed decimal odds for outcome $i$ in a market with $N$ possible outcomes. \\ The implied probability of outcome $i$ from the observed odds is $P_{implied,i} = 1/O_i$. \\ \\ Due to the bookmaker's margin, the sum of these implied probabilities will always be greater than 1: \\ $\sum_{j=1}^{N} P_{implied,j} = \sum_{j=1}^{N} (1/O_j) = V$, where $V > 1$. \\ $V$ is often referred to as the 'overround' or 'vig percentage' (when expressed as $V-1$). \\ \\ To remove the vig and obtain a set of 'fair' or 'no-vig' probabilities $P'_i$ that sum to 1, we normalize these implied probabilities. This is done by dividing each implied probability by the sum of all implied probabilities (the overround $V$). \\ \\ $P'_{i} = \frac{P_{implied,i}}{\sum_{j=1}^{N} P_{implied,j}}$ \\ \\ Substituting $P_{implied,i} = 1/O_i$: \\ $P'_{i} = \frac{1/O_i}{\sum_{j=1}^{N} (1/O_j)}$ \\ \\ These $P'_i$ values represent the market's consensus probabilities, adjusted to remove the bookmaker's profit margin. Once these no-vig probabilities are obtained, they can be converted into fair odds using the 'Fair Odds Engine' formula: $O'_{fair,i} = 1/P'_i$. \\ \\ This method assumes that the bookmaker's margin is applied proportionally across all outcomes, or at least that the relative probabilities implied by the market odds are correct, even if the absolute probabilities are inflated by the vig.

## Variables

```json
[
  {
    "name": "$P'_i$",
    "meaning": "No-vig (fair) probability of event $i$",
    "unit": "dimensionless (probability, $0 \\le P'_i \\le 1$)"
  },
  {
    "name": "$O_i$",
    "meaning": "Observed decimal odds for event $i$ (including bookmaker's margin)",
    "unit": "dimensionless (decimal odds)"
  },
  {
    "name": "$N$",
    "meaning": "Total number of possible outcomes in the market",
    "unit": "dimensionless (integer)"
  }
]
```

## Theoretical algorithm

- 1. Collect the observed decimal odds $O_i$ for all $N$ outcomes in a specific market (e.g., Home, Draw, Away for a football match).
- 2. For each outcome $i$, calculate its implied probability $P_{implied,i} = 1/O_i$.
- 3. Calculate the sum of all implied probabilities, which represents the total overround (vig): $V = \sum_{j=1}^{N} P_{implied,j}$.
- 4. For each outcome $i$, calculate the no-vig probability $P'_i$ by normalizing the implied probability: $P'_{i} = P_{implied,i} / V = (1/O_i) / (\sum_{j=1}^{N} (1/O_j))$.

## Numeric examples

```json
[
  {
    "setup": "Consider a football match with observed decimal odds from a bookmaker: Home Win ($O_H$) = 2.00, Draw ($O_D$) = 3.50, Away Win ($O_A$) = 4.00.",
    "steps": "1. Calculate implied probabilities: \\\\ $P_{implied,H} = 1/2.00 = 0.500$ \\\\ $P_{implied,D} = 1/3.50 \\approx 0.286$ \\\\ $P_{implied,A} = 1/4.00 = 0.250$ \\\\ \\\\ 2. Calculate the total overround (vig): \\\\ $V = P_{implied,H} + P_{implied,D} + P_{implied,A} = 0.500 + 0.286 + 0.250 = 1.036$ \\\\ (This means the bookmaker has a 3.6% margin). \\\\ \\\\ 3. Calculate no-vig probabilities: \\\\ $P'_{H} = P_{implied,H} / V = 0.500 / 1.036 \\approx 0.4826$ \\\\ $P'_{D} = P_{implied,D} / V = 0.286 / 1.036 \\approx 0.2761$ \\\\ $P'_{A} = P_{implied,A} / V = 0.250 / 1.036 \\approx 0.2413$",
    "expected": "No-vig probabilities: \\\\ Home Win: $P'_{H} \\approx 0.4826$ \\\\ Draw: $P'_{D} \\approx 0.2761$ \\\\ Away Win: $P'_{A} \\approx 0.2413$ \\\\ (Check: $0.4826 + 0.2761 + 0.2413 = 1.0000$)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Fixed-Odds Betting: The Mathematics of Sport", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Joseph Buchdahl", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.amazon.com/Fixed-Odds-Betting-Mathematics-Sport-Joseph-Buchdahl/dp/190678300X", "doi": "", "status": "pending_verification"}
- {"title": "Modelling the Bookmakers' Odds", "doi": "", "status": "pending_verification"}
- {"title": "Anthony C. Constantinou, Nick Fenton, Martin Neil", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10994-012-5312-y", "doi": "10.1007/s10994-012-5312-y", "status": "pending_verification"}
- {"title": "Estimating the true probabilities behind sports betting odds: a comparison of methods", "doi": "", "status": "pending_verification"}
- {"title": "Leighton Vaughan Williams, David Paton", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/13504851.2018.1437171", "doi": "10.1080/13504851.2018.1437171", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "P'_{i} = \\frac{1/O_i}{\\sum_{j=1}^{N} (1/O_j)}",
    "formula_name": "No-Vig Model"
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
      "qwen/qwen3.7-flash": "$$\\pi_i=frac{1/o_i}{sum_{j=1}^{n}1/o_j}=frac{p_i^{\\text{imp}}}{\\omega}\\quad\\omega=sum_{j=1}^{n}frac{1}{o_j}$$",
      "google/gemini-2.5-flash": "p'_{i}=frac{1/o_i}{sum_{j=1}^{n}(1/o_j)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\omega",
        "\\pi_i",
        "o_i",
        "p_i^{imp}"
      ],
      "google/gemini-2.5-flash": [
        "$n$",
        "$o_i$",
        "$p'_i$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "google/gemini-2.5-flash": [
        "10.1007/s10994-012-5312-y",
        "10.1080/13504851.2018.1437171",
        "anthonyc.constantinounickfentonmartinneil",
        "authors",
        "doi",
        "estimatingthetrueprobabilitiesbehindsportsbettingodds:acomparisonofmethods",
        "fixed-oddsbetting:themathematicsofsport",
        "https://link.springer.com/article/10.1007/s10994-012-5312-y",
        "https://www.amazon.com/fixed-odds-betting-mathematics-sport-joseph-buchdahl/dp/190678300x",
        "https://www.tandfonline.com/doi/abs/10.1080/13504851.2018.1437171",
        "josephbuchdahl",
        "leightonvaughanwilliamsdavidpaton",
        "modellingthebookmakers'odds",
        "title",
        "url",
        "year"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


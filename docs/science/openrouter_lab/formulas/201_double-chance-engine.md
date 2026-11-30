# 201 — Double Chance Engine

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P(DC_{1X}) &= P(H) + P(D) \\ P(DC_{X2}) &= P(D) + P(A) \\ P(DC_{12}) &= P(H) + P(A) \end{aligned}
$$

## Derivation

The Double Chance market offers a bet on two of the three possible outcomes of a football match: Home Win (H), Draw (D), or Away Win (A). These outcomes are mutually exclusive and collectively exhaustive. The probability of a Double Chance outcome is simply the sum of the probabilities of the individual outcomes it covers, due to the additive property of probabilities for disjoint events.\\ For $DC_{1X}$ (Home Win or Draw), the event occurs if either the Home team wins OR the match is a draw. Since these are disjoint events, the probability is $P(H \cup D) = P(H) + P(D)$.\\ For $DC_{X2}$ (Draw or Away Win), the event occurs if either the match is a draw OR the Away team wins. Since these are disjoint events, the probability is $P(D \cup A) = P(D) + P(A)$.\\ For $DC_{12}$ (Home Win or Away Win), the event occurs if either the Home team wins OR the Away team wins. Since these are disjoint events, the probability is $P(H \cup A) = P(H) + P(A)$.\\ This can also be expressed using the complement rule: $P(DC_{12}) = 1 - P(D)$.

## Variables

```json
[
  {
    "name": "$P(DC_{1X})$",
    "meaning": "Probability of Double Chance: Home Win or Draw",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(DC_{X2})$",
    "meaning": "Probability of Double Chance: Draw or Away Win",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(DC_{12})$",
    "meaning": "Probability of Double Chance: Home Win or Away Win",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(H)$",
    "meaning": "Probability of Home Win",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(D)$",
    "meaning": "Probability of Draw",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(A)$",
    "meaning": "Probability of Away Win",
    "unit": "dimensionless (probability)"
  }
]
```

## Theoretical algorithm

- 1. Obtain the estimated probabilities for the three fundamental match outcomes: Home Win ($P(H)$), Draw ($P(D)$), and Away Win ($P(A)$).
- 2. Verify that these probabilities are non-negative and sum to 1 (or very close to 1, accounting for potential rounding errors). If they do not sum to 1, a normalization step might be required, or the input probabilities are inconsistent.
- 3. Calculate the probability for Double Chance 'Home Win or Draw' ($DC_{1X}$) by summing $P(H)$ and $P(D)$.
- 4. Calculate the probability for Double Chance 'Draw or Away Win' ($DC_{X2}$) by summing $P(D)$ and $P(A)$.
- 5. Calculate the probability for Double Chance 'Home Win or Away Win' ($DC_{12}$) by summing $P(H)$ and $P(A)$, or equivalently, by subtracting $P(D)$ from 1.

## Numeric examples

```json
[
  {
    "setup": "Assume the following estimated probabilities for a football match: $P(H) = 0.45$, $P(D) = 0.30$, $P(A) = 0.25$.",
    "steps": "1. Verify sum: $0.45 + 0.30 + 0.25 = 1.00$. The probabilities are consistent.\n2. Calculate $P(DC_{1X}) = P(H) + P(D) = 0.45 + 0.30 = 0.75$.\n3. Calculate $P(DC_{X2}) = P(D) + P(A) = 0.30 + 0.25 = 0.55$.\n4. Calculate $P(DC_{12}) = P(H) + P(A) = 0.45 + 0.25 = 0.70$. Alternatively, $P(DC_{12}) = 1 - P(D) = 1 - 0.30 = 0.70$.",
    "expected": "The probabilities for the Double Chance markets are: $P(DC_{1X}) = 0.75$, $P(DC_{X2}) = 0.55$, $P(DC_{12}) = 0.70$."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Soccer Match Results", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-78581-4", "doi": "10.1007/978-0-387-78581-4", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Probability: Theory and Examples", "doi": "", "status": "pending_verification"}
- {"title": "Durrett, Rick", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/9781108651012", "doi": "10.1017/9781108651012", "status": "pending_verification"}
- {"title": "https://www.cambridge.org/core/books/probability/9781108651012", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, Mark J. and Coles, Stuart G.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2988882", "doi": "10.2307/2988882", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2988882", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P(DC_{1X}) &= P(H) + P(D) \\\\ P(DC_{X2}) &= P(D) + P(A) \\\\ P(DC_{12}) &= P(H) + P(A) \\end{aligned}",
    "formula_name": "Double Chance Engine"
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
      "qwen/qwen3.7-flash": "p(\\text{dc}_{ij})=p(o_i)+p(o_j)\\text{where}o_io_j\\in\\{hda\\}i\\neqj",
      "google/gemini-2.5-flash": "\\begin{aligned}p(dc_{1x})&=p(h)+p(d)\\\\p(dc_{x2})&=p(d)+p(a)\\\\p(dc_{12})&=p(h)+p(a)\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "o_i",
        "p(o_i)"
      ],
      "google/gemini-2.5-flash": [
        "$p(a)$",
        "$p(d)$",
        "$p(dc_{12})$",
        "$p(dc_{1x})$",
        "$p(dc_{x2})$",
        "$p(h)$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-78581-4",
        "authors",
        "doi",
        "https://doi.org/10.1007/978-0-387-78581-4",
        "pollardr.",
        "statisticalmodelsforsoccermatchresults",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1017/9781108651012",
        "10.2307/2988882",
        "authors",
        "dixonmarkj.andcolesstuartg.",
        "doi",
        "durrettrick",
        "https://www.cambridge.org/core/books/probability/9781108651012",
        "https://www.jstor.org/stable/2988882",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "probability:theoryandexamples",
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
      "qwen/qwen3.7-flash": "Probability 0.70, Fair Odds ~1.43.",
      "google/gemini-2.5-flash": "The probabilities for the Double Chance markets are: $P(DC_{1X}) = 0.75$, $P(DC_{X2}) = 0.55$, $P(DC_{12}) = 0.70$."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


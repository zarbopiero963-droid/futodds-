# 202 — Draw No Bet Engine

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P(DNB_{1}) &= \frac{P(H)}{1 - P(D)} \quad \text{if } P(D) < 1 \\ P(DNB_{2}) &= \frac{P(A)}{1 - P(D)} \quad \text{if } P(D) < 1 \end{aligned}
$$

## Derivation

The Draw No Bet (DNB) market effectively removes the Draw outcome from consideration. If the match ends in a draw, the stake is returned (the bet is void). This means that for the bet to be settled as a win, either the Home team must win (for $DNB_1$) or the Away team must win (for $DNB_2$).\\ To calculate the probability of a Home Win in a DNB context ($P(DNB_1)$), we are interested in the probability of a Home Win *given that the match is not a Draw*. This is a conditional probability. Let $E_H$ be the event of a Home Win, $E_A$ be the event of an Away Win, and $E_D$ be the event of a Draw. The event 'not a Draw' is $E_D^c$.\\ We want to find $P(E_H | E_D^c)$. By the definition of conditional probability:\\ $P(E_H | E_D^c) = \frac{P(E_H \cap E_D^c)}{P(E_D^c)}$\\ Since a Home Win ($E_H$) implies that the match is not a Draw (i.e., $E_H \subseteq E_D^c$), the intersection $E_H \cap E_D^c$ is simply $E_H$. Therefore, $P(E_H \cap E_D^c) = P(E_H)$.\\ The probability of 'not a Draw' is $P(E_D^c) = 1 - P(E_D)$.\\ Substituting these into the conditional probability formula gives:\\ $P(DNB_1) = P(E_H | E_D^c) = \frac{P(E_H)}{1 - P(E_D)}$\\ Similarly, for an Away Win in a DNB context ($P(DNB_2)$), we want to find $P(E_A | E_D^c)$. Since an Away Win ($E_A$) implies that the match is not a Draw (i.e., $E_A \subseteq E_D^c$), the intersection $E_A \cap E_D^c$ is simply $E_A$. Therefore, $P(E_A \cap E_D^c) = P(E_A)$.\\ $P(DNB_2) = P(E_A | E_D^c) = \frac{P(E_A)}{1 - P(E_D)}$\\ These probabilities represent the renormalized probabilities of Home or Away win, conditional on the draw outcome being excluded.

## Variables

```json
[
  {
    "name": "$P(DNB_{1})$",
    "meaning": "Probability of Draw No Bet: Home Win (bet void if Draw)",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$P(DNB_{2})$",
    "meaning": "Probability of Draw No Bet: Away Win (bet void if Draw)",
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
- 2. Verify that these probabilities are non-negative and sum to 1 (or very close to 1). If they do not sum to 1, a normalization step might be required, or the input probabilities are inconsistent.
- 3. Calculate the probability of the match *not* being a Draw: $P(\text{not Draw}) = 1 - P(D)$.
- 4. Check if $P(\text{not Draw})$ is zero. If it is, the DNB probabilities are undefined (division by zero). This implies $P(D)=1$, meaning a draw is certain.
- 5. Calculate the probability for Draw No Bet 'Home Win' ($DNB_1$) by dividing $P(H)$ by $P(\text{not Draw})$.
- 6. Calculate the probability for Draw No Bet 'Away Win' ($DNB_2$) by dividing $P(A)$ by $P(\text{not Draw})$.

## Numeric examples

```json
[
  {
    "setup": "Assume the following estimated probabilities for a football match: $P(H) = 0.45$, $P(D) = 0.30$, $P(A) = 0.25$.",
    "steps": "1. Verify sum: $0.45 + 0.30 + 0.25 = 1.00$. The probabilities are consistent.\n2. Calculate $P(\\text{not Draw}) = 1 - P(D) = 1 - 0.30 = 0.70$.\n3. Calculate $P(DNB_1) = \\frac{P(H)}{1 - P(D)} = \\frac{0.45}{0.70} \\approx 0.642857$.\n4. Calculate $P(DNB_2) = \\frac{P(A)}{1 - P(D)} = \\frac{0.25}{0.70} \\approx 0.357143$.\n5. Verify that $P(DNB_1) + P(DNB_2) = 0.642857 + 0.357143 = 1.000000$. This confirms the renormalization.",
    "expected": "The probabilities for the Draw No Bet markets are: $P(DNB_1) \\approx 0.6429$ and $P(DNB_2) \\approx 0.3571$."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Mathematics of Gambling", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Cameron, D.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://books.google.com/books?id=ZqYzAAAAMAAJ", "doi": "", "status": "pending_verification"}
- {"title": "A First Course in Probability", "doi": "", "status": "pending_verification"}
- {"title": "Ross, Sheldon M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4614-8558-4", "doi": "10.1007/978-1-4614-8558-4", "status": "pending_verification"}
- {"title": "Statistical Modelling of Association Football Scores", "doi": "", "status": "pending_verification"}
- {"title": "Maher, Michael J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347356", "doi": "10.2307/2347356", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2347356", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P(DNB_{1}) &= \\frac{P(H)}{1 - P(D)} \\quad \\text{if } P(D) < 1 \\\\ P(DNB_{2}) &= \\frac{P(A)}{1 - P(D)} \\quad \\text{if } P(D) < 1 \\end{aligned}",
    "formula_name": "Draw No Bet Engine"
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
      "qwen/qwen3.7-flash": "p_{\\text{dnb}}(h)=frac{p(h)}{p(h)+p(a)}p_{\\text{dnb}}(a)=frac{p(a)}{p(h)+p(a)}\\text{constraint:}p_{\\text{dnb}}(h)+p_{\\text{dnb}}(a)=1",
      "google/gemini-2.5-flash": "\\begin{aligned}p(dnb_{1})&=frac{p(h)}{1-p(d)}\\quad\\text{if}p(d)<1\\\\p(dnb_{2})&=frac{p(a)}{1-p(d)}\\quad\\text{if}p(d)<1\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "p(a)",
        "p(h)",
        "p_{dnb}"
      ],
      "google/gemini-2.5-flash": [
        "$p(a)$",
        "$p(d)$",
        "$p(dnb_{1})$",
        "$p(dnb_{2})$",
        "$p(h)$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "authors",
        "camerond.",
        "doi",
        "https://books.google.com/books?id=zqyzaaaamaaj",
        "themathematicsofgambling",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-1-4614-8558-4",
        "10.2307/2347356",
        "afirstcourseinprobability",
        "authors",
        "doi",
        "https://link.springer.com/book/10.1007/978-1-4614-8558-4",
        "https://www.jstor.org/stable/2347356",
        "mahermichaelj.",
        "rosssheldonm.",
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
      "qwen/qwen3.7-flash": "DNB Home Prob 0.571, Fair Odds ~1.75.",
      "google/gemini-2.5-flash": "The probabilities for the Draw No Bet markets are: $P(DNB_1) \\approx 0.6429$ and $P(DNB_2) \\approx 0.3571$."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


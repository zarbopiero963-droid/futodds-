# 216 — P(Home Win dato espulsione ospite)

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\( P(H | E_A) = \frac{P(E_A | H) P(H)}{P(E_A)} \)
$$

## Derivation

The probability of a Home Win given an Away Team Red Card (expulsion) is a conditional probability problem, fundamentally addressed by Bayes' Theorem. Let \( H \) denote the event of a Home Win, and \( E_A \) denote the event of an Away Team Red Card. We are interested in \( P(H | E_A) \). Bayes' Theorem states:

\( P(H | E_A) = \frac{P(E_A | H) P(H)}{P(E_A)} \)

To expand the denominator \( P(E_A) \), we can use the law of total probability, considering the possible outcomes of the match (Home Win, Draw, Away Win):

\( P(E_A) = P(E_A | H) P(H) + P(E_A | D) P(D) + P(E_A | A) P(A) \)

where \( D \) is the event of a Draw and \( A \) is the event of an Away Win. Substituting this into the Bayes' Theorem equation yields:

\( P(H | E_A) = \frac{P(E_A | H) P(H)}{P(E_A | H) P(H) + P(E_A | D) P(D) + P(E_A | A) P(A)} \)

This formulation requires estimating the prior probabilities of match outcomes \( P(H), P(D), P(A) \) and the likelihoods of an away red card given each outcome \( P(E_A | H), P(E_A | D), P(E_A | A) \). These likelihoods reflect how the occurrence of a red card might be correlated with the eventual match outcome, or vice-versa, how the match state (e.g., home team leading, away team struggling) might influence the probability of a red card.

## Variables

```json
[
  {
    "name": "\\( P(H | E_A) \\)",
    "meaning": "Probability of a Home Win given an Away Team Red Card",
    "unit": "dimensionless"
  },
  {
    "name": "\\( P(E_A | H) \\)",
    "meaning": "Probability of an Away Team Red Card given a Home Win",
    "unit": "dimensionless"
  },
  {
    "name": "\\( P(H) \\)",
    "meaning": "Prior probability of a Home Win (before considering red card)",
    "unit": "dimensionless"
  },
  {
    "name": "\\( P(E_A) \\)",
    "meaning": "Overall probability of an Away Team Red Card",
    "unit": "dimensionless"
  },
  {
    "name": "\\( P(D) \\)",
    "meaning": "Prior probability of a Draw",
    "unit": "dimensionless"
  },
  {
    "name": "\\( P(A) \\)",
    "meaning": "Prior probability of an Away Win",
    "unit": "dimensionless"
  },
  {
    "name": "\\( P(E_A | D) \\)",
    "meaning": "Probability of an Away Team Red Card given a Draw",
    "unit": "dimensionless"
  },
  {
    "name": "\\( P(E_A | A) \\)",
    "meaning": "Probability of an Away Team Red Card given an Away Win",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Obtain pre-match probabilities for Home Win, Draw, and Away Win (\( P(H), P(D), P(A) \)). These can be derived from market odds (e.g., by inverse of odds, adjusted for margin) or statistical models.
- 2. Collect historical data on matches where an away team received a red card. For each such match, record the final outcome (Home Win, Draw, Away Win).
- 3. Estimate the conditional probabilities \( P(E_A | H) \), \( P(E_A | D) \), and \( P(E_A | A) \). This involves calculating the proportion of matches with an away red card that ended in a Home Win, Draw, or Away Win, respectively, out of all matches that ended in that specific outcome and had an away red card.
- 4. Calculate the overall probability of an Away Team Red Card, \( P(E_A) \), using the law of total probability: \( P(E_A) = P(E_A | H) P(H) + P(E_A | D) P(D) + P(E_A | A) P(A) \).
- 5. Apply Bayes' Theorem to compute \( P(H | E_A) = \frac{P(E_A | H) P(H)}{P(E_A)} \).

## Numeric examples

```json
[
  {
    "setup": "Assume pre-match probabilities are: \\( P(H) = 0.50 \\), \\( P(D) = 0.25 \\), \\( P(A) = 0.25 \\). From historical data, we estimate the conditional probabilities of an away red card given the outcome:\n\\( P(E_A | H) = 0.08 \\) (8% of home wins involved an away red card)\n\\( P(E_A | D) = 0.04 \\) (4% of draws involved an away red card)\n\\( P(E_A | A) = 0.02 \\) (2% of away wins involved an away red card)",
    "steps": "1. Calculate \\( P(E_A) \\) using the law of total probability:\n   \\( P(E_A) = P(E_A | H) P(H) + P(E_A | D) P(D) + P(E_A | A) P(A) \\)\n   \\( P(E_A) = (0.08 \\times 0.50) + (0.04 \\times 0.25) + (0.02 \\times 0.25) \\)\n   \\( P(E_A) = 0.040 + 0.010 + 0.005 = 0.055 \\)\n\n2. Apply Bayes' Theorem to find \\( P(H | E_A) \\):\n   \\( P(H | E_A) = \\frac{P(E_A | H) P(H)}{P(E_A)} \\)\n   \\( P(H | E_A) = \\frac{0.08 \\times 0.50}{0.055} \\)\n   \\( P(H | E_A) = \\frac{0.040}{0.055} \\)",
    "expected": "\\( P(H | E_A) \\approx 0.727 \\) (or 72.7%). This indicates that an away red card significantly increases the probability of a home win from 50% to approximately 72.7%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Analysis of Football Matches: The Impact of Red Cards", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R., & Reep, C.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/026404197367898", "doi": "10.1080/026404197367898", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b16018", "doi": "10.1201/b16018", "status": "pending_verification"}
- {"title": "Modelling association football scores and results", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347356", "doi": "10.2307/2347356", "status": "pending_verification"}
- {"title": "The effect of red cards on match outcomes in football", "doi": "", "status": "pending_verification"}
- {"title": "Szymanski, S.", "doi": "", "status": "pending_verification"}
- {"title": "https://www.researchgate.net/publication/237581177_The_effect_of_red_cards_on_match_outcomes_in_football", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\( P(H | E_A) = \\frac{P(E_A | H) P(H)}{P(E_A)} \\)",
    "formula_name": "P(Home Win dato espulsione ospite)"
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
      "qwen/qwen3.7-flash": "p(h|r_{a})=frac{p(r_{a}|h)\\cdotp(h)}{p(r_{a})}",
      "google/gemini-2.5-flash": "\\(p(h|e_a)=frac{p(e_a|h)p(h)}{p(e_a)}\\)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "p(h)",
        "p(h|r_a)",
        "p(r_a)",
        "p(r_a|h)"
      ],
      "google/gemini-2.5-flash": [
        "\\(p(a)\\)",
        "\\(p(d)\\)",
        "\\(p(e_a)\\)",
        "\\(p(e_a|a)\\)",
        "\\(p(e_a|d)\\)",
        "\\(p(e_a|h)\\)",
        "\\(p(h)\\)",
        "\\(p(h|e_a)\\)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/026404197367898",
        "authors",
        "doi",
        "https://doi.org/10.1080/026404197367898",
        "pollardr.&reepc.",
        "statisticalanalysisoffootballmatches:theimpactofredcards",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1201/b16018",
        "10.2307/2347356",
        "authors",
        "bayesiandataanalysis",
        "doi",
        "gelmana.carlinj.b.sternh.s.dunsond.b.vehtaria.&rubind.b.",
        "https://www.researchgate.net/publication/237581177_the_effect_of_red_cards_on_match_outcomes_in_football",
        "maherm.j.",
        "modellingassociationfootballscoresandresults",
        "szymanskis.",
        "theeffectofredcardsonmatchoutcomesinfootball",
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
      "qwen/qwen3.7-flash": "P(H | R_A) ≈ 0.678",
      "google/gemini-2.5-flash": "\\( P(H | E_A) \\approx 0.727 \\) (or 72.7%). This indicates that an away red card significantly increases the probability of a home win from 50% to approximately 72.7%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


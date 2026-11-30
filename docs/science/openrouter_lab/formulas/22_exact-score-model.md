# 22 — Exact Score Model

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
P(H=h, A=a) = P(H=h) \cdot P(A=a)
$$

## Derivation

The exact score model, in its simplest and most common form, assumes that the number of goals scored by the home team ($H$) and the number of goals scored by the away team ($A$) are independent random variables. Under this assumption, the joint probability of a specific scoreline $(h, a)$ is simply the product of the marginal probabilities of each team scoring their respective number of goals:\\ $P(H=h, A=a) = P(H=h) \cdot P(A=a)$ \\ The marginal distributions $P(H=h)$ and $P(A=a)$ are typically modeled using discrete probability distributions suitable for count data, such as the Poisson distribution. If $H \sim \text{Poisson}(\lambda_H)$ and $A \sim \text{Poisson}(\lambda_A)$, then:\\ $P(H=h) = e^{-\lambda_H} \frac{\lambda_H^h}{h!}$ \\ $P(A=a) = e^{-\lambda_A} \frac{\lambda_A^a}{a!}$ \\ Substituting these into the joint probability formula yields:\\ $P(H=h, A=a) = \left( e^{-\lambda_H} \frac{\lambda_H^h}{h!} \right) \cdot \left( e^{-\lambda_A} \frac{\lambda_A^a}{a!} \right)$ \\ This can be rewritten as:\\ $P(H=h, A=a) = e^{-(\lambda_H + \lambda_A)} \frac{\lambda_H^h \lambda_A^a}{h! a!}$ \\ This model is often referred to as the Independent Poisson Model for football scores. More sophisticated models relax the independence assumption or use different marginal distributions.

## Variables

```json
[
  {
    "name": "$H$",
    "meaning": "Number of goals scored by the home team",
    "unit": "dimensionless (goals)"
  },
  {
    "name": "$A$",
    "meaning": "Number of goals scored by the away team",
    "unit": "dimensionless (goals)"
  },
  {
    "name": "$h$",
    "meaning": "Specific number of goals scored by the home team",
    "unit": "dimensionless (goals)"
  },
  {
    "name": "$a$",
    "meaning": "Specific number of goals scored by the away team",
    "unit": "dimensionless (goals)"
  }
]
```

## Theoretical algorithm

- 1. Gather historical match data for the teams involved, or for the league/competition, to estimate team-specific attacking and defensive strengths.
- 2. Estimate the expected number of goals for the home team, $\lambda_H$. This often involves a model that considers the home team's attack strength, the away team's defense strength, and a home-advantage factor. For example, $\lambda_H = \text{attack}_{home} \times \text{defense}_{away} \times \text{home\_advantage}$.
- 3. Estimate the expected number of goals for the away team, $\lambda_A$. Similarly, $\lambda_A = \text{attack}_{away} \times \text{defense}_{home}$.
- 4. For each possible scoreline $(h, a)$ up to a reasonable maximum (e.g., $h, a \in [0, 5]$):
- 5. Calculate the probability of the home team scoring $h$ goals using the Poisson PMF: $P(H=h) = e^{-\lambda_H} \frac{\lambda_H^h}{h!}$.
- 6. Calculate the probability of the away team scoring $a$ goals using the Poisson PMF: $P(A=a) = e^{-\lambda_A} \frac{\lambda_A^a}{a!}$.
- 7. Multiply these two probabilities to get the probability of the exact score $(h, a)$: $P(H=h, A=a) = P(H=h) \cdot P(A=a)$.
- 8. Store these probabilities in a matrix or table representing all possible exact scores.
- 9. (Optional) Normalize the probabilities if the sum over all considered scores does not equal 1 due to truncation.

## Numeric examples

```json
[
  {
    "setup": "Consider a match where the estimated expected goals are $\\lambda_H = 1.8$ for the home team and $\\lambda_A = 0.9$ for the away team. We want to calculate the probability of an exact score of 2-1 (Home 2, Away 1).",
    "steps": "1. Calculate $P(H=2)$ using Poisson PMF with $\\lambda_H = 1.8$:\\\\ $P(H=2) = e^{-1.8} \\frac{1.8^2}{2!} \\approx 0.1653 \\times \\frac{3.24}{2} = 0.1653 \\times 1.62 = 0.267786$. \\\\ 2. Calculate $P(A=1)$ using Poisson PMF with $\\lambda_A = 0.9$:\\\\ $P(A=1) = e^{-0.9} \\frac{0.9^1}{1!} \\approx 0.4066 \\times 0.9 = 0.36594$. \\\\ 3. Multiply these probabilities to get $P(H=2, A=1)$:\\\\ $P(H=2, A=1) = P(H=2) \\times P(A=1) \\approx 0.267786 \\times 0.36594 \\approx 0.0980$.",
    "expected": "The probability of an exact score of 2-1 is approximately $0.0980$ (or 9.80%)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Two-Dimensional Poisson Distribution for Football Scores", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M.J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/03079268209408697", "doi": "10.1080/03079268209408697", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Hierarchical Modelling of Football Results", "doi": "", "status": "pending_verification"}
- {"title": "Steele, J., Burton, A., Nielsen, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11222-012-9319-6", "doi": "10.1007/s11222-012-9319-6", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2347356", "doi": "10.2307/2347356", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2347356", "doi": "", "status": "pending_verification"}
- {"title": "A statistical model for association football scores", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Modelling football results using the Skellam distribution", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D.", "doi": "", "status": "pending_verification"}
- {"title": "Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s101820300152", "doi": "10.1007/s101820300152", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "P(H=h, A=a) = P(H=h) \\cdot P(A=a)",
    "formula_name": "Exact Score Model"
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
      "qwen/qwen3.7-flash": "p(x=iy=j)=frac{e^{-lambda_h}lambda_h^i}{i!}\\cdotfrac{e^{-lambda_a}lambda_a^j}{j!}\\quadij\\in\\{012...\\}",
      "google/gemini-2.5-flash": "p(h=ha=a)=p(h=h)\\cdotp(a=a)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "ij",
        "lambda_hlambda_a",
        "x",
        "y"
      ],
      "google/gemini-2.5-flash": [
        "$a$",
        "$h$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11222-012-9319-6",
        "10.1080/03079268209408697",
        "atwo-dimensionalpoissondistributionforfootballscores",
        "authors",
        "bayesianhierarchicalmodellingoffootballresults",
        "doi",
        "https://doi.org/10.1007/s11222-012-9319-6",
        "https://doi.org/10.1080/03079268209408697",
        "maherm.j.",
        "steelej.burtona.nielsenj.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/s101820300152",
        "10.1111/1467-9876.00065",
        "10.2307/2347356",
        "astatisticalmodelforassociationfootballscores",
        "authors",
        "coless.g.",
        "dixonm.j.",
        "doi",
        "https://doi.org/10.1007/s101820300152",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://www.jstor.org/stable/2347356",
        "karlisd.",
        "maherm.j.",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "modellingfootballresultsusingtheskellamdistribution",
        "ntzoufrasi.",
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
      "qwen/qwen3.7-flash": "P(1-0) \\approx 0.123, P(2-1) \\approx 0.092",
      "google/gemini-2.5-flash": "The probability of an exact score of 2-1 is approximately $0.0980$ (or 9.80%)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


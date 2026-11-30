# 191 — Tail Dependence Model

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\( \lambda_U = \lim_{q \to 1^-} P(U_2 > q | U_1 > q) = \lim_{q \to 1^-} \frac{1 - 2q + C(q,q)}{1-q} \) \n\( \lambda_L = \lim_{q \to 0^+} P(U_2 \le q | U_1 \le q) = \lim_{q \to 0^+} \frac{C(q,q)}{q} \)
$$

## Derivation

Tail dependence measures the probability of one variable being extreme given that another variable is also extreme. It is a crucial concept in risk management and extreme value theory. \n\n**Upper Tail Dependence (\( \lambda_U \)):** \nWe are interested in the probability that \( U_2 > q \) given \( U_1 > q \) as \( q \) approaches 1. \n\( P(U_2 > q | U_1 > q) = \frac{P(U_1 > q, U_2 > q)}{P(U_1 > q)} \) \nUsing the relationship between joint survival function and copula: \n\( P(U_1 > q, U_2 > q) = 1 - P(U_1 \le q) - P(U_2 \le q) + P(U_1 \le q, U_2 \le q) \) \nSince \( U_1, U_2 \) are uniform margins, \( P(U_1 \le q) = q \) and \( P(U_2 \le q) = q \). \nAnd by Sklar's Theorem, \( P(U_1 \le q, U_2 \le q) = C(q,q) \). \nSo, \( P(U_1 > q, U_2 > q) = 1 - q - q + C(q,q) = 1 - 2q + C(q,q) \). \nAlso, \( P(U_1 > q) = 1 - P(U_1 \le q) = 1 - q \). \nTherefore, \( \lambda_U = \lim_{q \to 1^-} \frac{1 - 2q + C(q,q)}{1-q} \). \n\n**Lower Tail Dependence (\( \lambda_L \)):** \nWe are interested in the probability that \( U_2 \le q \) given \( U_1 \le q \) as \( q \) approaches 0. \n\( P(U_2 \le q | U_1 \le q) = \frac{P(U_1 \le q, U_2 \le q)}{P(U_1 \le q)} \) \nUsing Sklar's Theorem, \( P(U_1 \le q, U_2 \le q) = C(q,q) \). \nAnd \( P(U_1 \le q) = q \). \nTherefore, \( \lambda_L = \lim_{q \to 0^+} \frac{C(q,q)}{q} \). \n\nThese definitions quantify the asymptotic dependence in the extreme regions of the joint distribution, providing a more nuanced understanding than standard correlation measures.

## Variables

```json
[
  {
    "name": "\\( U_1, U_2 \\)",
    "meaning": "Uniformly distributed random variables on \\( [0,1] \\), representing the transformed marginal CDFs of two original variables \\( X_1, X_2 \\)",
    "unit": "Dimensionless (probability)"
  },
  {
    "name": "\\( q \\)",
    "meaning": "Quantile level, approaching 1 for upper tail, and 0 for lower tail",
    "unit": "Dimensionless (probability)"
  },
  {
    "name": "\\( C(u_1, u_2) \\)",
    "meaning": "Bivariate copula function, representing the joint CDF of \\( U_1 \\) and \\( U_2 \\)",
    "unit": "Dimensionless (probability)"
  },
  {
    "name": "\\( \\lambda_U \\)",
    "meaning": "Coefficient of upper tail dependence",
    "unit": "Dimensionless (probability, \\( \\lambda_U \\in [0,1] \\))"
  },
  {
    "name": "\\( \\lambda_L \\)",
    "meaning": "Coefficient of lower tail dependence",
    "unit": "Dimensionless (probability, \\( \\lambda_L \\in [0,1] \\))"
  }
]
```

## Theoretical algorithm

- 1. **Select a Copula Family:** Choose a copula family (e.g., Gumbel, Clayton, Student's t) that is capable of modeling tail dependence.
- 2. **Estimate Copula Parameters:** Fit the chosen copula to the observed data (transformed to uniform margins) to estimate its parameters (e.g., using MLE or IFM).
- 3. **Substitute Copula into Tail Dependence Formula:** Substitute the estimated copula function \( C(q,q) \) into the appropriate tail dependence formula (upper or lower).
- 4. **Evaluate the Limit:** Analytically or numerically evaluate the limit as \( q \to 1^- \) for upper tail dependence or \( q \to 0^+ \) for lower tail dependence. For many standard copulas, these limits have closed-form expressions.
- 5. **Interpret the Result:** A value of \( \lambda \) close to 1 indicates strong tail dependence, while a value close to 0 indicates weak or no tail dependence.

## Numeric examples

```json
[
  {
    "setup": "Consider a Gumbel copula with parameter \\( \\theta = 2 \\). We want to calculate its upper tail dependence \\( \\lambda_U \\). The Gumbel copula is given by \\( C(u_1, u_2; \\theta) = \\exp\\left( -\\left( (-\\log u_1)^\\theta + (-\\log u_2)^\\theta \\right)^{1/\\theta} \\right) \\).",
    "steps": "1. For the Gumbel copula, \\( C(q,q; \\theta) = \\exp\\left( -\\left( (-\\log q)^\\theta + (-\\log q)^\\theta \\right)^{1/\\theta} \\right) \\) \\n   \\( = \\exp\\left( -\\left( 2(-\\log q)^\\theta \\right)^{1/\\theta} \\right) \\) \\n   \\( = \\exp\\left( -2^{1/\\theta} (-\\log q) \\right) \\) \\n   \\( = q^{2^{1/\\theta}} \\) \\n2. Substitute this into the upper tail dependence formula: \\n   \\( \\lambda_U = \\lim_{q \\to 1^-} \\frac{1 - 2q + q^{2^{1/\\theta}}}{1-q} \\) \\n3. This limit is of the form \\( \\frac{0}{0} \\) as \\( q \\to 1 \\), so L'Hôpital's Rule can be applied: \\n   \\( \\lambda_U = \\lim_{q \\to 1^-} \\frac{\\frac{d}{dq}(1 - 2q + q^{2^{1/\\theta}})}{\\frac{d}{dq}(1-q)} \\) \\n   \\( = \\lim_{q \\to 1^-} \\frac{-2 + 2^{1/\\theta} q^{2^{1/\\theta}-1}}{-1} \\) \\n   \\( = \\frac{-2 + 2^{1/\\theta} (1)^{2^{1/\\theta}-1}}{-1} \\) \\n   \\( = \\frac{-2 + 2^{1/\\theta}}{-1} = 2 - 2^{1/\\theta} \\) \\n4. For \\( \\theta = 2 \\): \\n   \\( \\lambda_U = 2 - 2^{1/2} = 2 - \\sqrt{2} \\approx 2 - 1.4142 = 0.5858 \\)",
    "expected": "The upper tail dependence for a Gumbel copula with \\( \\theta = 2 \\) is \\( 2 - \\sqrt{2} \\approx 0.5858 \\). This indicates moderate upper tail dependence."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Extremal Events for Insurance and Finance", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Embrechts, P., Klüppelberg, C., & Mikosch, T.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-59433-7", "doi": "10.1007/978-3-642-59433-7", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "An Introduction to Copulas", "doi": "", "status": "pending_verification"}
- {"title": "Roger B. Nelsen", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/0-387-28678-0", "doi": "10.1007/0-387-28678-0", "status": "pending_verification"}
- {"title": "Modelling dependence with copulas", "doi": "", "status": "pending_verification"}
- {"title": "Harry Joe", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9781482253072", "doi": "10.1201/9781482253072", "status": "pending_verification"}
- {"title": "Extreme Value Theory: An Introduction", "doi": "", "status": "pending_verification"}
- {"title": "Stuart Coles", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4471-3675-0", "doi": "10.1007/978-1-4471-3675-0", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\( \\lambda_U = \\lim_{q \\to 1^-} P(U_2 > q | U_1 > q) = \\lim_{q \\to 1^-} \\frac{1 - 2q + C(q,q)}{1-q} \\) \\n\\( \\lambda_L = \\lim_{q \\to 0^+} P(U_2 \\le q | U_1 \\le q) = \\lim_{q \\to 0^+} \\frac{C(q,q)}{q} \\)",
    "formula_name": "Tail Dependence Model"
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
      "qwen/qwen3.7-flash": "lambda_u=\\lim_{q\\uparrow1}p(v>f_v^{-1}(q)\\midu>q)=\\lim_{t\\downarrow0}frac{1-2t-c(1-t1-t)}{t}",
      "google/gemini-2.5-flash": "\\(lambda_u=\\lim_{q\\to1^-}p(u_2>q|u_1>q)=\\lim_{q\\to1^-}frac{1-2q+c(qq)}{1-q}\\)\\n\\(lambda_l=\\lim_{q\\to0^+}p(u_2\\leq|u_1\\leq)=\\lim_{q\\to0^+}frac{c(qq)}{q}\\)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "c",
        "lambda_l",
        "lambda_u"
      ],
      "google/gemini-2.5-flash": [
        "\\(c(u_1u_2)\\)",
        "\\(lambda_l\\)",
        "\\(lambda_u\\)",
        "\\(q\\)",
        "\\(u_1u_2\\)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-642-59433-7",
        "authors",
        "doi",
        "embrechtsp.klüppelbergc.&mikoscht.",
        "https://link.springer.com/book/10.1007/978-3-642-59433-7",
        "modellingextremaleventsforinsuranceandfinance",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/0-387-28678-0",
        "10.1007/978-1-4471-3675-0",
        "10.1201/9781482253072",
        "anintroductiontocopulas",
        "authors",
        "doi",
        "extremevaluetheory:anintroduction",
        "harryjoe",
        "https://doi.org/10.1007/0-387-28678-0",
        "https://doi.org/10.1007/978-1-4471-3675-0",
        "https://doi.org/10.1201/9781482253072",
        "modellingdependencewithcopulas",
        "rogerb.nelsen",
        "stuartcoles",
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
      "qwen/qwen3.7-flash": "$\\lambda_U \\approx 0.7401$.",
      "google/gemini-2.5-flash": "The upper tail dependence for a Gumbel copula with \\( \\theta = 2 \\) is \\( 2 - \\sqrt{2} \\approx 0.5858 \\). This indicates moderate upper tail dependence."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


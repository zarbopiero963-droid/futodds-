# OP11 — Implied Correlation Coefficient

- Family: `SCIENTIFIC_COMPONENT`
- Category: Odds Pricing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\rho_{A,B} = \frac{p_{AB} - p_A p_B}{\sqrt{p_A(1-p_A)p_B(1-p_B)}}
$$

## Derivation

1.~\text{Define binary indicators: } X_A = \mathbb{I}(A), X_B = \mathbb{I}(B)\\2.~\text{Covariance: } \text{Cov}(X_A,X_B) = E[X_A X_B] - E[X_A]E[X_B] = p_{AB} - p_A p_B\\3.~\text{Variance: } \text{Var}(X_A) = p_A(1-p_A)\\4.~\text{Correlation: } \rho_{A,B} = \frac{\text{Cov}(X_A,X_B)}{\sqrt{\text{Var}(X_A)\text{Var}(X_B)}}

## Variables

```json
[
  {
    "name": "p_A",
    "meaning": "Probability of event A",
    "unit": "dimensionless"
  },
  {
    "name": "p_B",
    "meaning": "Probability of event B",
    "unit": "dimensionless"
  },
  {
    "name": "p_{AB}",
    "meaning": "Joint probability of A and B",
    "unit": "dimensionless"
  },
  {
    "name": "\\rho_{A,B}",
    "meaning": "Implied correlation coefficient",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Obtain odds for: Event A (o_A), Event B (o_B), Joint event (o_{AB})
- 2. Compute raw probabilities: p_A = 1/o_A, p_B = 1/o_B, p_{AB} = 1/o_{AB}
- 3. Apply multiplicative overround correction: p'_i = p_i / (1 + \epsilon_i)
- 4. Verify probability bounds: max(0, p_A + p_B - 1) ≤ p_{AB} ≤ min(p_A, p_B)
- 5. Calculate covariance: cov = p'_{AB} - p'_A p'_B
- 6. Compute standard deviations: σ_A = √[p'_A(1-p'_A)], σ_B = √[p'_B(1-p'_B)]
- 7. Derive correlation: ρ = cov / (σ_A σ_B)

## Numeric examples

```json
[
  {
    "setup": "Team A goals >0.5: o_A=1.50 → p_A=0.6667\\nTeam B goals >0.5: o_B=1.80 → p_B=0.5556\\nBoth teams to score: o_{AB}=2.00 → p_{AB}=0.5000\\nOverrounds: ε_A=0.05, ε_B=0.06, ε_{AB}=0.10",
    "steps": "1. Correct probs: p'_A=0.6667/1.05≈0.6349\\n2. p'_B=0.5556/1.06≈0.5242\\n3. p'_{AB}=0.5000/1.10≈0.4545\\n4. cov=0.4545 - (0.6349)(0.5242)≈0.4545-0.3327=0.1218\\n5. σ_A=√[0.6349(1-0.6349)]≈0.4817\\n6. σ_B=√[0.5242(1-0.5242)]≈0.4995\\n7. ρ=0.1218/(0.4817×0.4995)≈0.1218/0.2406≈0.5062",
    "expected": "Implied correlation ρ≈0.51"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Credit Derivatives Pricing Models", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Tavendale, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9780470316806", "doi": "10.1002/9780470316806", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Multivariate Models and Dependence Dynamics", "doi": "", "status": "pending_verification"}
- {"title": "Embrechts, P., McNeil, A., Straumann, D.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0304-4076(02)00132-8", "doi": "10.1016/S0304-4076(02)00132-8", "status": "pending_verification"}
- {"title": "Copulas: A Review and Recent Developments", "doi": "", "status": "pending_verification"}
- {"title": "R. J. Serfling, A. Rodriguez-Poo", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-540-70950-7_1", "doi": "10.1007/978-3-540-70950-7_1", "status": "pending_verification"}
- {"title": "An Introduction to Copulas", "doi": "", "status": "pending_verification"}
- {"title": "Roger B. Nelsen", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4757-3076-2", "doi": "10.1007/978-1-4757-3076-2", "status": "pending_verification"}
- {"title": "On the relation between copulas and correlation", "doi": "", "status": "pending_verification"}
- {"title": "P. Embrechts, A. McNeil, D. Straumann", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-662-05260-3_3", "doi": "10.1007/978-3-662-05260-3_3", "status": "pending_verification"}
- {"title": "Modelling the dependence in the joint distribution of goals in football", "doi": "", "status": "pending_verification"}
- {"title": "McHale, Ian; Scarf, Philip", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664763.2010.547631", "doi": "10.1080/02664763.2010.547631", "status": "pending_verification"}
- {"title": "The predictive power of betting odds", "doi": "", "status": "pending_verification"}
- {"title": "Forrest, David; Goddard, John; Simmons, Robert", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-6419.2005.00380.x", "doi": "10.1111/j.1467-6419.2005.00380.x", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "Given two binary event outcomes A,B with market implied probabilities p_A,p_B and market price for joint event (A \\cap B) as p_{AB}^{\\text{market}}, infer implied Pearson correlation \\rho_{\\text{imp}} via a Gaussian copula approximation: \\\\\\\\ p_{AB}^{\\text{model}}(\\rho)=\\Phi_2\\big(\\Phi^{-1}(p_A),\\Phi^{-1}(p_B);\\rho\\big), \\\\\\\\ \\hat{\\rho}_{\\text{imp}}=\\operatorname{argmin}_{\\rho\\in(-1,1)}\\;\\big|\\Phi_2(\\Phi^{-1}(p_A),\\Phi^{-1}(p_B);\\rho)-p_{AB}^{\\text{market}}\\big|,",
    "formula_name": "Market‑Implied Correlation via Implied Copula and Gaussian Approximation"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\rho_{A,B} = \\frac{p_{AB} - p_A p_B}{\\sqrt{p_A(1-p_A)p_B(1-p_B)}}",
    "formula_name": "Implied Correlation Coefficient"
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
      "qwen/qwen3.7-flash": "\\rho_{\\text{imp}}=\\phi^{-1}(frac{p_{\\text{joint}}}{\\sqrt{p_ap_b}})\\cdotfrac{sigma_asigma_b}{\\sqrt{(1-p_a)(1-p_b)}}",
      "openai/gpt-5-mini": "giventwobinaryeventoutcomesabwithmarketimpliedprobabilitiesp_ap_bandmarketpriceforjointevent(a\\capb)asp_{ab}^{\\text{market}}inferimpliedpearsoncorrelation\\rho_{\\text{imp}}viaagaussiancopulaapproximation:\\\\\\\\p_{ab}^{\\text{model}}(\\rho)=\\phi_2\\big(\\phi^{-1}(p_a)\\phi^{-1}(p_b)\\rho\\big)\\\\\\\\\\hat{\\rho}_{\\text{imp}}=\\operatorname{argmin}_{\\rho\\in(-11)}\\\\big|\\phi_2(\\phi^{-1}(p_a)\\phi^{-1}(p_b)\\rho)-p_{ab}^{\\text{market}}\\big|",
      "deepseek/deepseek-r1-0528": "\\rho_{ab}=frac{p_{ab}-p_ap_b}{\\sqrt{p_a(1-p_a)p_b(1-p_b)}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\phi^{-1}$",
        "$\\rho_{\\text{imp}}$",
        "$p_ap_b$",
        "$p_{\\text{joint}}$"
      ],
      "openai/gpt-5-mini": [
        "\\phi^{-1}",
        "\\phi_2(\\cdot\\rho)",
        "\\rho",
        "\\rho_{\\text{pearsonimp}}",
        "p_ap_b",
        "p_{ab}^{\\text{market}}"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\rho_{ab}",
        "p_a",
        "p_b",
        "p_{ab}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/9780470316806",
        "10.1016/s0304-4076(02)00132-8",
        "authors",
        "creditderivativespricingmodels",
        "doi",
        "embrechtsp.mcneila.straumannd.",
        "https://doi.org/10.1002/9780470316806",
        "https://doi.org/10.1016/s0304-4076(02)00132-8",
        "multivariatemodelsanddependencedynamics",
        "tavendalej.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4757-3076-2",
        "10.1007/978-3-540-70950-7_1",
        "10.1007/978-3-662-05260-3_3",
        "anintroductiontocopulas",
        "authors",
        "copulas:areviewandrecentdevelopments",
        "doi",
        "https://doi.org/10.1007/978-1-4757-3076-2",
        "https://doi.org/10.1007/978-3-540-70950-7_1",
        "https://doi.org/10.1007/978-3-662-05260-3_3",
        "ontherelationbetweencopulasandcorrelation",
        "p.embrechtsa.mcneild.straumann",
        "r.j.serflinga.rodriguez-poo",
        "rogerb.nelsen",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1080/02664763.2010.547631",
        "10.1111/j.1467-6419.2005.00380.x",
        "authors",
        "doi",
        "forrestdavidgoddardjohnsimmonsrobert",
        "https://doi.org/10.1080/02664763.2010.547631",
        "https://doi.org/10.1111/j.1467-6419.2005.00380.x",
        "mchaleianscarfphilip",
        "modellingthedependenceinthejointdistributionofgoalsinfootball",
        "thepredictivepowerofbettingodds",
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
      "qwen/qwen3.7-flash": "-0.204",
      "openai/gpt-5-mini": "Gaussian copula parameter about 0.40; implied Pearson correlation between binary indicators ≈0.327.",
      "deepseek/deepseek-r1-0528": "Implied correlation ρ≈0.51"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


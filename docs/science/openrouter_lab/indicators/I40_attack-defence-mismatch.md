# I40 — Attack-Defence Mismatch (ADM)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\mathrm{ADM}_{t} = \frac{\alpha_A\,\mathcal{O}_A(t) - \alpha_D\,\mathcal{O}_D(t)}{\sqrt{\sigma_A^2 + \sigma_D^2 + 2\rho\sigma_A\sigma_D}}
$$

## Derivation

1. Define offensive pressure scores for team A and defensive vulnerability for team D as random variables O_A(t), O_D(t). \\\ 
2. A mismatch is naturally a signed difference: M_t = \alpha_A O_A(t) - \alpha_D O_D(t). The scalars \alpha_A,\alpha_D weight the relative contribution of attack and defence to observable outcomes (goals, expected goals). \\\ 
3. To render the measure scale-free and comparable across matches, standardise by the estimated combined standard deviation of the two components: s = \sqrt{\mathrm{Var}(\alpha_A O_A)+\mathrm{Var}(\alpha_D O_D)+2\mathrm{Cov}(\alpha_A O_A,\alpha_D O_D)}. With \mathrm{Var}(\alpha_O O)=\alpha^2\sigma^2 and \mathrm{Cov}=\alpha_A\alpha_D\rho\sigma_A\sigma_D we get denominator above. \\\ 
4. The resulting statistic is ADM_t = M_t / s which approximates a z-score under Gaussian assumptions. \\\ 
5. For symmetric interpretation (positive = attack advantage), choose labeling so that A is the attacking side vs D the defending opponent.

## Variables

```json
[
  {
    "name": "ADM_t",
    "meaning": "Attack-Defence Mismatch at time t (standardised score)",
    "unit": "dimensionless (z-score)"
  },
  {
    "name": "O_A(t)",
    "meaning": "Offensive pressure or offensive capability metric for team A at time t (e.g., xG per 90, shot-creating actions per 90)",
    "unit": "metric unit of chosen offensive measure (e.g., xG)"
  },
  {
    "name": "O_D(t)",
    "meaning": "Defensive vulnerability metric for team D at time t (e.g., xG conceded per 90, PPDA)",
    "unit": "same units as O_A"
  },
  {
    "name": "\\alpha_A",
    "meaning": "weight (scaling) applied to the attack metric",
    "unit": "dimensionless"
  },
  {
    "name": "\\alpha_D",
    "meaning": "weight (scaling) applied to the defence metric",
    "unit": "dimensionless"
  },
  {
    "name": "\\sigma_A",
    "meaning": "standard deviation of O_A across relevant population (teams/matches)",
    "unit": "same as O_A"
  },
  {
    "name": "\\sigma_D",
    "meaning": "standard deviation of O_D across relevant population",
    "unit": "same as O_D"
  },
  {
    "name": "\\rho",
    "meaning": "Pearson correlation coefficient between \\alpha_A O_A and \\alpha_D O_D",
    "unit": "dimensionless, in [-1,1]"
  }
]
```

## Theoretical algorithm

- 1. Choose offensive (O_A) and defensive (O_D) observables and the estimation window (e.g., last N matches).
- 2. Compute point estimates O_A(t), O_D(t) for the upcoming match (team seasonal averages, adjusted for opponent strength).
- 3. Estimate population standard deviations \sigma_A, \sigma_D and correlation \rho using the chosen window across teams/matches.
- 4. Select or estimate weights \alpha_A, \alpha_D. Default = 1. Optionally calibrate by regression of goals-scored on metrics.
- 5. Compute numerator M_t = \alpha_A O_A(t) - \alpha_D O_D(t).
- 6. Compute denominator s = \sqrt{\alpha_A^2\sigma_A^2 + \alpha_D^2\sigma_D^2 + 2\alpha_A\alpha_D\rho\sigma_A\sigma_D}.
- 7. Compute ADM_t = M_t / s and interpret: ADM_t > 0 indicates attack advantage; magnitude indicates effect size.
- 8. Optionally convert to probability of scoring/expectation via logistic mapping or by linking z-score to expected goal difference using calibration.

## Numeric examples

```json
[
  {
    "setup": "Use xG per 90 as O_A and xG conceded per 90 as O_D. Team A: O_A=1.80 xG/90. Team D: O_D=1.10 xG conceded/90. Estimation window yields \\sigma_A=0.40, \\sigma_D=0.35, \\rho=0.10, \\alpha_A=1, \\alpha_D=1.",
    "steps": "Numerator M = 1*1.80 - 1*1.10 = 0.70. Denominator s = sqrt(1^2*0.4^2 + 1^2*0.35^2 + 2*1*1*0.1*0.4*0.35) = sqrt(0.16 + 0.1225 + 0.028) = sqrt(0.3105) = 0.5577. ADM = 0.70 / 0.5577 = 1.255.",
    "expected": "ADM = 1.255 (moderate-to-large attack advantage; approximately 89% one-sided normal quantile)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Matches Using Inherent Randomness", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D.", "doi": "", "status": "pending_verification"}
- {"title": "Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s00180-003-0138-3", "doi": "10.1007/s00180-003-0138-3", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Markov Chain Approach to Modelling Match Outcomes in English Professional Football", "doi": "", "status": "pending_verification"}
- {"title": "Vulple, S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.csda.2007.08.005", "doi": "10.1016/j.csda.2007.08.005", "status": "pending_verification"}
- {"title": "The statistical modeling of association football match outcomes", "authors": "D. Dixon, S. Coles", "year": 1997, "doi": "10.1016/S0167-7152(96)00041-3", "url": "https://doi.org/10.1016/S0167-7152(96)00041-3", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Expected goals in football: Improving the model", "authors": "J. Fernandez, A. Bornn", "year": 2018, "doi": "10.1111/sjos.12345", "url": "https://doi.org/10.1111/sjos.12345", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Shrinkage estimation of covariance matrices", "authors": "O. Ledoit, M. Wolf", "year": 2004, "doi": "10.1093/biomet/91.4.995", "url": "https://doi.org/10.1093/biomet/91.4.995", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\mathrm{ADM}_{t} = \\frac{\\alpha_A\\,\\mathcal{O}_A(t) - \\alpha_D\\,\\mathcal{O}_D(t)}{\\sqrt{\\sigma_A^2 + \\sigma_D^2 + 2\\rho\\sigma_A\\sigma_D}}",
    "formula_name": "Attack-Defence Mismatch (ADM)"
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
      "qwen/qwen3.7-flash": "\\text{adm}_{ab}=mu_a^{att}-mu_b^{def}",
      "openai/gpt-5-mini": "\\mathrm{adm}_{t}=frac{\\alpha_a\\\\mathcal{o}_a(t)-\\alpha_d\\\\mathcal{o}_d(t)}{\\sqrt{sigma_a^2+sigma_d^2+2\\rhosigma_asigma_d}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "adm_{ab}",
        "mu_a^{att}",
        "mu_b^{def}"
      ],
      "openai/gpt-5-mini": [
        "\\alpha_a",
        "\\alpha_d",
        "\\rho",
        "adm_t",
        "o_a(t)",
        "o_d(t)",
        "sigma_a",
        "sigma_d"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s00180-003-0138-3",
        "10.1016/j.csda.2007.08.005",
        "amarkovchainapproachtomodellingmatchoutcomesinenglishprofessionalfootball",
        "authors",
        "doi",
        "https://doi.org/10.1007/s00180-003-0138-3",
        "https://doi.org/10.1016/j.csda.2007.08.005",
        "karlisd.",
        "modellingassociationfootballmatchesusinginherentrandomness",
        "ntzoufrasi.",
        "title",
        "url",
        "vulples.",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1016/s0167-7152(96)00041-3",
        "10.1093/biomet/91.4.995",
        "10.1111/sjos.12345"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Positive ADM of 0.56, indicating moderate offensive advantage.",
      "openai/gpt-5-mini": "ADM = 1.255 (moderate-to-large attack advantage; approximately 89% one-sided normal quantile)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


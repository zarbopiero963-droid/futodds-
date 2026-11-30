# SD05 — Sobol' Variance-Based Sensitivity Analysis

- Family: `SCIENTIFIC_COMPONENT`
- Category: Scientific Discovery
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
S_i = \frac{\text{Var}_{x_i}(\mathbb{E}_{\mathbf{x}_{\sim i}}[f(\mathbf{x})|x_i])}{\text{Var}(f(\mathbf{x}))}, \quad S_{T_i} = \frac{\mathbb{E}_{\mathbf{x}_{\sim i}}[\text{Var}_{x_i}(f(\mathbf{x})|\mathbf{x}_{\sim i})]}{\text{Var}(f(\mathbf{x}))}
$$

## Derivation

From functional ANOVA decomposition: \[ f(\mathbf{x}) = f_0 + \sum_i f_i(x_i) + \sum_{i<j}f_{ij}(x_i,x_j) + \cdots \] Variance decomposition: \[ \text{Var}(f) = \sum_i V_i + \sum_{i<j} V_{ij} + \cdots \] where \[ V_i = \text{Var}_{x_i}(\mathbb{E}_{\mathbf{x}_{\sim i}}[f| x_i]) \]. First-order index \[ S_i = V_i / \text{Var}(f) \] and total-effect index \[ S_{T_i} = (V_i + \sum_{j\neq i}V_{ij} + \cdots)/\text{Var}(f) \].

## Variables

```json
[
  {
    "name": "\\mathbf{x}",
    "meaning": "Input vector",
    "unit": "Model-specific (e.g., dimensionless)"
  },
  {
    "name": "f(\\mathbf{x})",
    "meaning": "Model output",
    "unit": "Output-specific (e.g., pressure, velocity)"
  },
  {
    "name": "x_i",
    "meaning": "i-th input variable",
    "unit": "Variable-specific"
  }
]
```

## Theoretical algorithm

- 1. Generate sample matrices A and B (N × d) from input distributions
- 2. Construct matrix C_i: all columns from A except i-th column from B
- 3. Evaluate model outputs f(A), f(B), f(C_i) for all matrices
- 4. Compute total variance: \[ \hat{V} = \frac{1}{N}\sum f(A)^2 - \left(\frac{1}{N}\sum f(A)\right)^2 \]
- 5. Estimate first-order index: \[ \hat{S}_i = \frac{\frac{1}{N}\sum f(A) \odot f(C_i) - f_0^2}{\hat{V}} \] where \[ f_0 = \frac{1}{N}\sum f(A) \]
- 6. Estimate total-effect index: \[ \hat{S}_{T_i} = 1 - \frac{\frac{1}{N}\sum f(B) \odot f(D_i) - f_0^2}{\hat{V}} \] where D_i has i-th column from A, others from B

## Numeric examples

```json
[
  {
    "setup": "Ishigami function: \\[ f(x_1,x_2,x_3) = \\sin(x_1) + 7\\sin^2(x_2) + 0.1x_3^4\\sin(x_1) \\] with \\[ x_i \\sim \\mathcal{U}(-\\pi,\\pi) \\]",
    "steps": "1. Generate A,B (N=10,000); 2. Compute f(A), f(B), f(C_1) for x_1; 3. \\[ \\hat{V} \\approx 13.84 \\]; 4. \\[ \\frac{1}{N}\\sum f(A)f(C_1) \\approx 10.42 \\]; 5. \\[ \\hat{S}_1 = (10.42 - 0.31^2)/13.84 \\approx 0.75 \\]",
    "expected": "S_1 ≈ 0.44 (analytical), S_T1 ≈ 0.56; Monte Carlo estimates converge with large N"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Sensitivity Analysis in Practice: A Guide to Assessing Scientific Models", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Saltelli, A., Chan, K., & Scott, E.M.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781118032967", "doi": "10.1002/9781118032967", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Global Sensitivity Analysis: The Primer", "authors": "A. Saltelli, S. Tarantola, F. Campolongo, M. Ratto", "year": 2004, "doi": "10.1002/0470870998", "url": "https://doi.org/10.1002/0470870998", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Variance-based sensitivity indices for model output", "authors": "I. M. Sobol'", "year": 1993, "doi": "10.1016/0167-7152(93)90110-T", "url": "https://doi.org/10.1016/0167-7152(93)90110-T", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "An efficient algorithm for computing global sensitivity indices", "authors": "A. Saltelli", "year": 2002, "doi": "10.1016/S0378-4754(01)00502-9", "url": "https://doi.org/10.1016/S0378-4754(01)00502-9", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Shapley effects for global sensitivity analysis: theory and computation", "authors": "O. Song, A. Iooss, A.-L. Da Veiga", "year": 2016, "doi": "10.1007/s00186-016-0547-1", "url": "https://doi.org/10.1007/s00186-016-0547-1", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Global sensitivity indices for nonlinear mathematical models and their Monte Carlo estimates", "doi": "", "status": "pending_verification"}
- {"title": "Sobol', I.M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1023/A:1012293209691", "doi": "10.1023/A:1012293209691", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "f(\\mathbf{x}) = f(x_1,\\dots,x_d), \\; V = \\mathrm{Var}[f(\\mathbf{X})], \\\\\\ S_i = \\frac{V_i}{V}, \\quad V_i = \\mathrm{Var}_{X_i}\\big(\\mathbb{E}[f(\\mathbf{X})\\mid X_i]\\big), \\\\\\ S_{i_1\\dots i_k} = \\frac{V_{i_1\\dots i_k}}{V}, \\; V_{i_1\\dots i_k}=\\mathrm{Var}_{X_{i_1},\\dots,X_{i_k}}\\big(\\mathbb{E}[f(\\mathbf{X})\\mid X_{i_1},\\dots,X_{i_k}]\\big).",
    "formula_name": "Sensitivity Analysis Engine (Global Variance-based Sensitivity: Sobol Indices with Uncertainty Propagation)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "S_i = \\frac{\\text{Var}_{x_i}(\\mathbb{E}_{\\mathbf{x}_{\\sim i}}[f(\\mathbf{x})|x_i])}{\\text{Var}(f(\\mathbf{x}))}, \\quad S_{T_i} = \\frac{\\mathbb{E}_{\\mathbf{x}_{\\sim i}}[\\text{Var}_{x_i}(f(\\mathbf{x})|\\mathbf{x}_{\\sim i})]}{\\text{Var}(f(\\mathbf{x}))}",
    "formula_name": "Sobol' Variance-Based Sensitivity Analysis"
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
      "qwen/qwen3.7-flash": "\\mathcal{s}_{x_i}=frac{\\partialf(\\mathbf{x})}{\\partialx_i}\\bigg|_{\\mathbf{x}=\\mathbf{x}_0}",
      "openai/gpt-5-mini": "f(\\mathbf{x})=f(x_1\\dotsx_d)\\v=\\mathrm{var}[f(\\mathbf{x})]\\\\\\s_i=frac{v_i}{v}\\quadv_i=\\mathrm{var}_{x_i}\\big(\\mathbb{e}[f(\\mathbf{x})\\midx_i]\\big)\\\\\\s_{i_1\\dotsi_k}=frac{v_{i_1\\dotsi_k}}{v}\\v_{i_1\\dotsi_k}=\\mathrm{var}_{x_{i_1}\\dotsx_{i_k}}\\big(\\mathbb{e}[f(\\mathbf{x})\\midx_{i_1}\\dotsx_{i_k}]\\big).",
      "deepseek/deepseek-r1-0528": "s_i=frac{\\text{var}_{x_i}(\\mathbb{e}_{\\mathbf{x}_{\\simi}}[f(\\mathbf{x})|x_i])}{\\text{var}(f(\\mathbf{x}))}\\quads_{t_i}=frac{\\mathbb{e}_{\\mathbf{x}_{\\simi}}[\\text{var}_{x_i}(f(\\mathbf{x})|\\mathbf{x}_{\\simi})]}{\\text{var}(f(\\mathbf{x}))}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "e_{x_i}",
        "f(x)",
        "s_{x_i}",
        "x_i"
      ],
      "openai/gpt-5-mini": [
        "\\mathbf{x}",
        "\\mathbf{x}=(x_1\\dotsx_d)",
        "f",
        "n",
        "s_i",
        "s_{t_i}",
        "v"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\mathbf{x}",
        "f(\\mathbf{x})",
        "x_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/9781118032967",
        "authors",
        "doi",
        "https://doi.org/10.1002/9781118032967",
        "saltellia.chank.&scotte.m.",
        "sensitivityanalysisinpractice:aguidetoassessingscientificmodels",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/0470870998",
        "10.1007/s00186-016-0547-1",
        "10.1016/0167-7152(93)90110-t",
        "10.1016/s0378-4754(01)00502-9"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1023/a:1012293209691",
        "authors",
        "doi",
        "globalsensitivityindicesfornonlinearmathematicalmodelsandtheirmontecarloestimates",
        "https://doi.org/10.1023/a:1012293209691",
        "sobol'i.m.",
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
      "qwen/qwen3.7-flash": "Raw Sensitivity = 100 currency/unit_price. Elasticity = 1.0 (unitary elasticity).",
      "openai/gpt-5-mini": "Estimates near analytical: S_1≈0.31, S_2≈0.44, S_3≈0.0, S_{T1}≈0.5576 (includes interaction with x3).",
      "deepseek/deepseek-r1-0528": "S_1 ≈ 0.44 (analytical), S_T1 ≈ 0.56; Monte Carlo estimates converge with large N"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


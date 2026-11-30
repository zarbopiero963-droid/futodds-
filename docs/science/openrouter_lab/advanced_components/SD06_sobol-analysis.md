# SD06 — Sobol Sensitivity Indices

- Family: `SCIENTIFIC_COMPONENT`
- Category: Scientific Discovery
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\text{First-order index: } S_i = \frac{\text{Var}_{X_i}(\mathbb{E}_{\mathbf{X}_{\sim i}}[Y|X_i])}{\text{Var}(Y)} \\ \text{Total-order index: } S_{T_i} = \frac{\mathbb{E}_{\mathbf{X}_{\sim i}}(\text{Var}_{X_i}(Y|\mathbf{X}_{\sim i}))}{\text{Var}(Y)} = 1 - \frac{\text{Var}_{\mathbf{X}_{\sim i}}(\mathbb{E}_{X_i}(Y|\mathbf{X}_{\sim i}))}{\text{Var}(Y)}
$$

## Derivation

1. \text{ Decompose model output } Y = f(\mathbf{X}) \text{ via functional ANOVA:} \\ Y = f_0 + \sum_i f_i(X_i) + \sum_{i<j}f_{ij}(X_i,X_j) + \cdots + f_{1,2,\dots,k}(\mathbf{X}) \\ 2. \text{ Apply variance operator: } \text{Var}(Y) = \sum_i V_i + \sum_{i<j} V_{ij} + \cdots + V_{12\dots k} \\ \text{ where } V_i = \text{Var}(f_i(X_i)), \, V_{ij} = \text{Var}(f_{ij}(X_i,X_j)), \text{ etc.} \\ 3. \text{ Define } S_i = V_i / \text{Var}(Y) \text{ and } S_{T_i} = \sum_{\mathbf{u} \ni i} V_{\mathbf{u}} / \text{Var}(Y)

## Variables

```json
[
  {
    "name": "Y",
    "meaning": "Model output",
    "unit": "Depends on model"
  },
  {
    "name": "X_i",
    "meaning": "i-th input variable",
    "unit": "Depends on input"
  },
  {
    "name": "\\mathbf{X}_{\\sim i}",
    "meaning": "All inputs except X_i",
    "unit": "Same as \\mathbf{X}"
  },
  {
    "name": "S_i",
    "meaning": "First-order Sobol index",
    "unit": "Dimensionless"
  },
  {
    "name": "S_{T_i}",
    "meaning": "Total-order Sobol index",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Generate two independent sample matrices A and B (N × k) from input distributions
- 2. Construct k matrices C_i where column i comes from B and other columns from A
- 3. Compute model outputs for all samples in A, B, and each C_i
- 4. Estimate first-order index: \hat{S}_i = \frac{\frac{1}{N}\sum_{j=1}^N f(\mathbf{A})_j f(\mathbf{C}_i)_j - f_0^2}{\hat{\sigma}_Y^2}
- 5. Estimate total-order index: \hat{S}_{T_i} = 1 - \frac{\frac{1}{N}\sum_{j=1}^N f(\mathbf{B})_j f(\mathbf{C}_i)_j - f_0^2}{\hat{\sigma}_Y^2}
- 6. Where f_0 = \frac{1}{N}\sum_{j=1}^N f(\mathbf{A})_j, \hat{\sigma}_Y^2 = \frac{1}{N}\sum_{j=1}^N f(\mathbf{A})_j^2 - f_0^2

## Numeric examples

```json
[
  {
    "setup": "Ishigami function: Y = sin(X₁) + 7sin²(X₂) + 0.1X₃⁴sin(X₁) with X_i ~ U(-π, π)",
    "steps": "Generate N=10,000 samples. Compute: f₀ ≈ 3.5, Var(Y) ≈ 13.84. For X₁: Cov(Y_A, Y_{C₁}) ≈ 6.92 → Ŝ₁ ≈ 6.92/13.84 = 0.50. Cov(Y_B, Y_{C₁}) ≈ 0.35 → Ŝ_{T₁} = 1 - (0.35/13.84) ≈ 0.97",
    "expected": "Ŝ₁ = 0.50, Ŝ_{T₁} = 0.97 (analytical: S₁=0.313, S_{T₁}=0.557) showing Monte Carlo error at N=10k"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Global Sensitivity Analysis: The Primer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Saltelli, A., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9780470771685", "doi": "10.1002/9780470771685", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Estimation of arbitrary order Sobol indices", "doi": "", "status": "pending_verification"}
- {"title": "Owen, A. B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.sta.2015.06.004", "doi": "10.1016/j.sta.2015.06.004", "status": "pending_verification"}
- {"title": "Variance-based sensitivity indices: a general formulation and the use of Monte Carlo estimates", "authors": "I. M. Sobol'", "year": 1993, "doi": "10.1088/0965-0393/1/1/005", "url": "https://iopscience.iop.org/article/10.1088/0965-0393/1/1/005", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Global sensitivity analysis: the primer", "authors": "A. Saltelli, S. Tarantola, F. Campolongo, M. Ratto", "year": 2004, "doi": "10.1002/9780470015902", "url": "https://onlinelibrary.wiley.com/doi/book/10.1002/9780470015902", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Variance-based sensitivity analysis of model output. Design and estimator for the total sensitivity index", "authors": "A. Saltelli, K. Chan, E. M. Scott (eds.)", "year": 2000, "doi": "", "url": "https://books.google.com/books?id=QkJ3QgAACAAJ", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Shapley effects for global sensitivity analysis: theory and computation", "authors": "Owen, A. B.", "year": 2014, "doi": "10.1214/14-SS122", "url": "https://projecteuclid.org/euclid.aoas/1406227635", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Generalized functional ANOVA decomposition for dependent variables: a new global sensitivity analysis technique", "authors": "Chastaing, Gamboa, Prieur", "year": 2012, "doi": "10.1093/biomet/ass011", "url": "https://academic.oup.com/biomet/article/99/2/523/253149", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Sensitivity Analysis for Non-Linear Mathematical Models", "doi": "", "status": "pending_verification"}
- {"title": "Sobol, I.M.", "doi": "", "status": "pending_verification"}
- {"title": "Mathematical Modelling and Computational Experiment, 1:407-414", "doi": "", "status": "pending_verification"}
- {"title": "Making Best Use of Model Evaluations to Compute Sensitivity Indices", "doi": "", "status": "pending_verification"}
- {"title": "Saltelli, A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0010-4655(02)00280-1", "doi": "10.1016/S0010-4655(02)00280-1", "status": "pending_verification"}
- {"title": "Computer Physics Communications 145(2)", "doi": "", "status": "pending_verification"}
- {"title": "Saltelli, A. et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9780470725184", "doi": "10.1002/9780470725184", "status": "pending_verification"}
- {"title": "Wiley", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Given } Y = f(X_1,\\dots,X_d),\\quad V = \\mathrm{Var}[Y]. \\\\\n\\text{First-order (main effect) Sobol' index: } S_i = \\dfrac{V_{i}}{V}, \\quad V_{i} = \\mathrm{Var}_{X_i}\\big(\\mathbb{E}[Y\\mid X_i]\\big). \\\\\n\\text{Total-effect Sobol' index: } S_{T_i} = 1 - \\dfrac{\\mathrm{Var}_{X_{\\sim i}}\\big(\\mathbb{E}[Y\\mid X_{\\sim i}]\\big)}{V} \\\\\n\\quad\\; = \\dfrac{\\mathbb{E}_{X_{\\sim i}}\\big[\\mathrm{Var}_{X_i}(Y\\mid X_{\\sim i})\\big]}{V}. \\\\\n\\text{Variance decomposition (ANOVA/Hoeffding): } f(X) = f_0 + \\sum_i f_i(X_i) + \\sum_{i<j} f_{ij}(X_i,X_j) + \\cdots, \\\\\nV = \\sum_i V_i + \\sum_{i<j} V_{ij} + \\cdots, \\quad V_{ij}=\\mathrm{Var}[\\mathbb{E}[Y\\mid X_i,X_j]]-V_i-V_j. ",
    "formula_name": "Sobol' Global Sensitivity Indices (Total and First-Order)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\text{First-order index: } S_i = \\frac{\\text{Var}_{X_i}(\\mathbb{E}_{\\mathbf{X}_{\\sim i}}[Y|X_i])}{\\text{Var}(Y)} \\\\ \\text{Total-order index: } S_{T_i} = \\frac{\\mathbb{E}_{\\mathbf{X}_{\\sim i}}(\\text{Var}_{X_i}(Y|\\mathbf{X}_{\\sim i}))}{\\text{Var}(Y)} = 1 - \\frac{\\text{Var}_{\\mathbf{X}_{\\sim i}}(\\mathbb{E}_{X_i}(Y|\\mathbf{X}_{\\sim i}))}{\\text{Var}(Y)}",
    "formula_name": "Sobol Sensitivity Indices"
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
      "qwen/qwen3.7-flash": "y=f(\\mathbf{x})=f_0+sum_{i=1}^{n}f_i(x_i)+sum_{1\\lei<j\\len}f_{ij}(x_ix_j)+\\dots+f_{1\\dotsn}(x_1\\dotsx_n)\\quad\\text{var}(y)=sum_{\\emptyset\\nequ\\subseteq\\{1\\dotsn\\}}v_u",
      "openai/gpt-5-mini": "\\text{given}y=f(x_1\\dotsx_d)\\quadv=\\mathrm{var}[y].\\\\\\text{first-order(maineffect)sobol'index:}s_i=\\dfrac{v_{i}}{v}\\quadv_{i}=\\mathrm{var}_{x_i}\\big(\\mathbb{e}[y\\midx_i]\\big).\\\\\\text{total-effectsobol'index:}s_{t_i}=1-\\dfrac{\\mathrm{var}_{x_{\\simi}}\\big(\\mathbb{e}[y\\midx_{\\simi}]\\big)}{v}\\\\\\quad\\=\\dfrac{\\mathbb{e}_{x_{\\simi}}\\big[\\mathrm{var}_{x_i}(y\\midx_{\\simi})\\big]}{v}.\\\\\\text{variancedecomposition(anova/hoeffding):}f(x)=f_0+sum_if_i(x_i)+sum_{i<j}f_{ij}(x_ix_j)+\\cdots\\\\v=sum_iv_i+sum_{i<j}v_{ij}+\\cdots\\quadv_{ij}=\\mathrm{var}[\\mathbb{e}[y\\midx_ix_j]]-v_i-v_j.",
      "deepseek/deepseek-r1-0528": "\\text{first-orderindex:}s_i=frac{\\text{var}_{x_i}(\\mathbb{e}_{\\mathbf{x}_{\\simi}}[y|x_i])}{\\text{var}(y)}\\\\\\text{total-orderindex:}s_{t_i}=frac{\\mathbb{e}_{\\mathbf{x}_{\\simi}}(\\text{var}_{x_i}(y|\\mathbf{x}_{\\simi}))}{\\text{var}(y)}=1-frac{\\text{var}_{\\mathbf{x}_{\\simi}}(\\mathbb{e}_{x_i}(y|\\mathbf{x}_{\\simi}))}{\\text{var}(y)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "s_i",
        "s_ti",
        "v",
        "v_i",
        "x_i",
        "y"
      ],
      "openai/gpt-5-mini": [
        "d",
        "f(*)",
        "n",
        "s_i",
        "s_{t_i}",
        "v",
        "v_i",
        "x_i",
        "y"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\mathbf{x}_{\\simi}",
        "s_i",
        "s_{t_i}",
        "x_i",
        "y"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/9780470771685",
        "10.1016/j.sta.2015.06.004",
        "authors",
        "doi",
        "estimationofarbitraryordersobolindices",
        "globalsensitivityanalysis:theprimer",
        "https://doi.org/10.1002/9780470771685",
        "https://doi.org/10.1016/j.sta.2015.06.004",
        "owena.b.",
        "saltellia.etal.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/9780470015902",
        "10.1088/0965-0393/1/1/005",
        "10.1093/biomet/ass011",
        "10.1214/14-ss122",
        "variance-basedsensitivityanalysisofmodeloutput.designandestimatorforthetotalsensitivityindex"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1002/9780470725184",
        "10.1016/s0010-4655(02)00280-1",
        "authors",
        "computerphysicscommunications145(2)",
        "doi",
        "globalsensitivityanalysis:theprimer",
        "makingbestuseofmodelevaluationstocomputesensitivityindices",
        "mathematicalmodellingandcomputationalexperiment1:407-414",
        "saltellia.",
        "saltellia.etal.",
        "sensitivityanalysisfornon-linearmathematicalmodels",
        "soboli.m.",
        "title",
        "url",
        "wiley",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "S1 ≈ 0.857, S2 ≈ 0.0, ST2 ≈ 0.071. Note ST2 > S2 indicates interaction effect.",
      "openai/gpt-5-mini": "Analytical S1 approx >1 indicates algebraic inconsistency in naive splitting; correct ANOVA orthogonal f_u yields S1~0.55, S2~0.37, S12~0.08 (order-of-magnitude illustration). Monte Carlo with N=10000 and Saltelli estimators should converge within ~0.01-0.05 depending on model; use bootstrap to quantify CI.",
      "deepseek/deepseek-r1-0528": "Ŝ₁ = 0.50, Ŝ_{T₁} = 0.97 (analytical: S₁=0.313, S_{T₁}=0.557) showing Monte Carlo error at N=10k"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


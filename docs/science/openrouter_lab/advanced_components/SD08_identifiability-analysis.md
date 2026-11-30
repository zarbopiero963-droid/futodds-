# SD08 — Structural Identifiability via Taylor Series

- Family: `SCIENTIFIC_COMPONENT`
- Category: Scientific Discovery
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\text{Solve } \frac{\partial^k y}{\partial t^k}(t_0; \theta) = \frac{\partial^k y}{\partial t^k}(t_0; \theta') \, \forall k \implies \theta = \theta'
$$

## Derivation

1. \text{Consider ODE model } \frac{dx}{dt} = f(x, u, \theta),  y = g(x, \theta) \\ 2. \text{Compute derivatives } y^{(k)} = \mathcal{L}_f^k g \text{ (Lie derivatives)} \\ 3. \text{Construct series expansion at } t_0: \\ y(t) = \sum_{k=0}^\infty \frac{y^{(k)}(t_0)}{k!} (t-t_0)^k \\ 4. \text{Check injectivity of map } \theta \mapsto \{y^{(k)}(t_0)\}_{k=0}^\infty

## Variables

```json
[
  {
    "name": "\\theta",
    "meaning": "Parameter vector",
    "unit": "Model-specific"
  },
  {
    "name": "y^{(k)}",
    "meaning": "k-th time derivative of output",
    "unit": "Output unit / time^k"
  },
  {
    "name": "t_0",
    "meaning": "Expansion time point",
    "unit": "Time"
  }
]
```

## Theoretical algorithm

- 1. Symbolically compute Lie derivatives y^{(k)} = ℒ_f^k g up to order k_max
- 2. Form the identifiability matrix M(θ) with entries ∂y^{(k)}/∂θ_i
- 3. Compute the rank r of M(θ) symbolically
- 4. If r = dim(θ) for generic θ, the model is structurally identifiable
- 5. If rank deficiency, find relations defining unidentifiable subspaces

## Numeric examples

```json
[
  {
    "setup": "SIR model: dS/dt = -βSI, dI/dt = βSI - γI, y = I. Parameters θ = [β, γ].",
    "steps": "Compute derivatives: y(0)=I₀, y'(0)=βS₀I₀ - γI₀, y''(0)=... Form matrix M(θ) = [∂y^{(k)}/∂β, ∂y^{(k)}/∂γ] for k=0,1,2",
    "expected": "Rank(M)=2 for generic θ → structurally identifiable"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Structural Identifiability of Systems of Ordinary Differential Equations", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Bellman, R., Åström, K. J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0076-695X(08)62003-1", "doi": "10.1016/S0076-695X(08)62003-1", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/science/article/pii/S0076695X08620031", "doi": "", "status": "pending_verification"}
- {"title": "DAISY: A Software Tool for Structural Identifiability Analysis", "doi": "", "status": "pending_verification"}
- {"title": "Villaverde, A. F., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/bioinformatics/btx099", "doi": "10.1093/bioinformatics/btx099", "status": "pending_verification"}
- {"title": "https://academic.oup.com/bioinformatics/article/33/13/2040/3069568", "doi": "", "status": "pending_verification"}
- {"title": "On the identifiability of nonlinear parametric models", "authors": "R. E. Bellman, K. J. Ã…strÃ¶m", "year": 1970, "doi": "10.1002/cpa.3160190204", "url": "https://doi.org/10.1002/cpa.3160190204", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Structural identifiability of dynamic systems biology models: a critical comparison of methods", "authors": "E. J. Chis, J. R. Banga, E. Balsa-Canto", "year": 2011, "doi": "10.1093/bioinformatics/btr173", "url": "https://doi.org/10.1093/bioinformatics/btr173", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Profile likelihood in practice: how to assess parameter identifiability in nonlinear models", "authors": "A. Raue, M. Kreutz, T. Maiwald, J. Bachmann, M. Schilling, U. Klingmuller, J. Timmer", "year": 2009, "doi": "10.1093/bioinformatics/btp358", "url": "https://doi.org/10.1093/bioinformatics/btp358", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Identifiability of Parametric Models", "doi": "", "status": "pending_verification"}
- {"title": "Walter, É.; Pronzato, L.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/B978-0-08-042584-7.50005-9", "doi": "10.1016/B978-0-08-042584-7.50005-9", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/science/article/pii/B9780080425847500059", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n&\\text{Consider ODE model }\\dot{\\mathbf{x}}(t;\\theta)=\\mathbf{f}(\\mathbf{x}(t),u(t),\\theta),\\quad y(t)=\\mathbf{g}(\\mathbf{x}(t),\\theta)+\\eta(t)\\\\\n&\\text{Local structural identifiability (differential algebra / rank test): }\\\\\n&\\mathcal{O}(\\theta) = \\mathrm{span}\\left\\{ \\frac{\\partial}{\\partial \\theta}\\left( L_f^{(k)}\\mathbf{g}(\\mathbf{x}(t),\\theta)\\right) : k=0,1,\\dots,K\\right\\}\\\\\n&\\text{If }\\mathrm{rank}\\,\\mathcal{O}(\\theta^*)=\\dim(\\theta)\\text{ then parameters are locally structurally identifiable at }\\theta^*.\\\\\n&\\text{Practical (local) identifiability via Fisher Information Matrix (FIM): }\\\\\n&F(\\theta)=\\sum_{i=1}^N \\left(\\frac{\\partial y(t_i;\\theta)}{\\partial\\theta}\\right)^T W_i \\left(\\frac{\\partial y(t_i;\\theta)}{\\partial\\theta}\\right)\\\\\n&\\text{with }W_i=\\mathrm{Cov}(\\eta(t_i))^{-1}.\\\\\n&\\text{Well-conditioned FIM (e.g., smallest eigenvalue }\\lambda_{\\min}>\\epsilon) \\Rightarrow \\text{ locally practically identifiable parameters.}\n\\end{aligned}",
    "formula_name": "Structural Identifiability via Differential Algebra and Fisher Information (Local Practical Identifiability)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\text{Solve } \\frac{\\partial^k y}{\\partial t^k}(t_0; \\theta) = \\frac{\\partial^k y}{\\partial t^k}(t_0; \\theta') \\, \\forall k \\implies \\theta = \\theta'",
    "formula_name": "Structural Identifiability via Taylor Series"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\dot{x}=f(xu\\theta)\\\\&y=h(xu\\theta)\\\\&\\text{identifiabilitycondition:}\\forall\\theta_1\\theta_2\\in\\theta\\\\&[\\prod_{i=1}^py_i(t\\theta_1)=\\prod_{i=1}^py_i(t\\theta_2)\\quad\\forallt]\\implies\\theta_1=\\theta_2\\\\&\\text{liederivative:}l_f^0h=h\\quadl_f^kh=frac{d}{dt}l_f^{k-1}h\\end{aligned}",
      "openai/gpt-5-mini": "\\begin{aligned}&\\text{considerodemodel}\\dot{\\mathbf{x}}(t\\theta)=\\mathbf{f}(\\mathbf{x}(t)u(t)\\theta)\\quady(t)=\\mathbf{g}(\\mathbf{x}(t)\\theta)+\\eta(t)\\\\&\\text{localstructuralidentifiability(differentialalgebra/ranktest):}\\\\&\\mathcal{o}(\\theta)=\\mathrm{span}\\{frac{\\partial}{\\partial\\theta}(l_f^{(k)}\\mathbf{g}(\\mathbf{x}(t)\\theta)):k=01\\dotsk\\}\\\\&\\text{if}\\mathrm{rank}\\\\mathcal{o}(\\theta^*)=\\dim(\\theta)\\text{thenparametersarelocallystructurallyidentifiableat}\\theta^*.\\\\&\\text{practical(local)identifiabilityviafisherinformationmatrix(fim):}\\\\&f(\\theta)=sum_{i=1}^n(frac{\\partialy(t_i\\theta)}{\\partial\\theta})^tw_i(frac{\\partialy(t_i\\theta)}{\\partial\\theta})\\\\&\\text{with}w_i=\\mathrm{cov}(\\eta(t_i))^{-1}.\\\\&\\text{well-conditionedfim(e.g.smallesteigenvalue}lambda_{\\min}>\\epsilon)arrow\\text{locallypracticallyidentifiableparameters.}\\end{aligned}",
      "deepseek/deepseek-r1-0528": "\\text{solve}frac{\\partial^ky}{\\partialt^k}(t_0\\theta)=frac{\\partial^ky}{\\partialt^k}(t_0\\theta')\\\\forallk\\implies\\theta=\\theta'"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "l_fh",
        "u",
        "x",
        "y",
        "θ"
      ],
      "openai/gpt-5-mini": [
        "\\eta(t)",
        "\\mathbf{x}(t)",
        "\\theta\\in\\mathbb{r}^p",
        "f(\\theta)",
        "l_f^{(k)}",
        "s_k(\\theta)",
        "u(t)",
        "y(t)"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\theta",
        "t_0",
        "y^{(k)}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/s0076-695x(08)62003-1",
        "10.1093/bioinformatics/btx099",
        "authors",
        "bellmanr.åströmk.j.",
        "daisy:asoftwaretoolforstructuralidentifiabilityanalysis",
        "doi",
        "https://academic.oup.com/bioinformatics/article/33/13/2040/3069568",
        "https://www.sciencedirect.com/science/article/pii/s0076695x08620031",
        "structuralidentifiabilityofsystemsofordinarydifferentialequations",
        "title",
        "url",
        "villaverdea.f.etal.",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/cpa.3160190204",
        "10.1093/bioinformatics/btp358",
        "10.1093/bioinformatics/btr173"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1016/b978-0-08-042584-7.50005-9",
        "authors",
        "doi",
        "https://www.sciencedirect.com/science/article/pii/b9780080425847500059",
        "identifiabilityofparametricmodels",
        "title",
        "url",
        "walteré.pronzatol.",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Globally identifiable.",
      "openai/gpt-5-mini": "For this simple model both parameters are structurally identifiable. FIM will be positive definite given sufficient distinct time points. Large condition number indicates sensitivity trade-offs (A and k correlated); more informative sampling (e.g., include t near 0 and larger t range) improves conditioning.",
      "deepseek/deepseek-r1-0528": "Rank(M)=2 for generic θ → structurally identifiable"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


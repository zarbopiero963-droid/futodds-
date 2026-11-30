# SD09 — Adversarial Robustness Metric

- Family: `SCIENTIFIC_COMPONENT`
- Category: Scientific Discovery
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
R(\theta) = \mathbb{E}_{\mathbf{x} \sim \mathcal{D}} \left[ \min_{\delta \in \Delta} L(f_\theta(\mathbf{x} + \delta), y) \right] \quad \text{where} \quad \Delta = \{ \delta : \|\delta\|_p \leq \epsilon \}
$$

## Derivation

1. \text{Define model } f_\theta \text{ with parameters } \theta\\2. \text{Specify perturbation set } \Delta \text{ under } L_p\text{-norm constraint}\\3. \text{Formulate worst-case loss for input } \mathbf{x} \text{ as } \min_\delta L(f_\theta(\mathbf{x} + \delta), y)\\4. \text{Compute expectation over data distribution } \mathcal{D} \text{ to obtain robustness metric}

## Variables

```json
[
  {
    "name": "\\theta",
    "meaning": "Model parameters",
    "unit": "Dimensionless"
  },
  {
    "name": "\\mathbf{x}",
    "meaning": "Input feature vector",
    "unit": "Dimensionless (normalized)"
  },
  {
    "name": "y",
    "meaning": "True label",
    "unit": "Categorical"
  },
  {
    "name": "\\delta",
    "meaning": "Adversarial perturbation",
    "unit": "Same as \\mathbf{x}"
  },
  {
    "name": "\\epsilon",
    "meaning": "Perturbation budget",
    "unit": "Norm-specific (e.g., 0.05 for L_\\infty)"
  }
]
```

## Theoretical algorithm

- 1. Sample batch from data distribution \mathcal{D}
- 2. For each sample \mathbf{x}, compute adversarial example \mathbf{x} + \delta^* via Projected Gradient Descent (PGD)
- 3. Evaluate loss L(f_\theta(\mathbf{x} + \delta^*), y)
- 4. Average losses over batch to estimate R(\theta)

## Numeric examples

```json
[
  {
    "setup": "Binary classifier f_\\theta, \\epsilon=0.1, p=\\infty, L = \\text{0-1 loss}",
    "steps": "Clean accuracy=95\\%. After PGD attack (40 iterations, step=0.01), accuracy drops to 70\\%",
    "expected": "R(\\theta) = 0.30 (1 - 0.70)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Robust Statistics: The Approach Based on Influence Functions", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Peter J. Huber, Elvezio M. Ronchetti", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9780470434631", "doi": "10.1002/9780470434631", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Influence Functions and Their Role in Robustness Evaluation", "doi": "", "status": "pending_verification"}
- {"title": "Pratik Chaudhari, Anna Choromanska", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/3327144.3327238", "doi": "10.5555/3327144.3327238", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1806.00413", "doi": "", "status": "pending_verification"}
- {"title": "Distributionally Robust Logistic Regression", "authors": "D. Bertsimas, A. Gupta, N. Kallus", "year": 2018, "doi": "10.1287/opre.2018.1773", "url": "https://doi.org/10.1287/opre.2018.1773", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Wasserstein distributionally robust optimization: Theory and applications in machine learning", "authors": "Z. Gao, A. Shapiro (survey elements); see Gao & Kleywegt", "year": 2016, "doi": "10.1287/opre.2016.1525", "url": "https://doi.org/10.1287/opre.2016.1525", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A distributionally robust perspective on supervised learning", "authors": "Y. Namkoong, J. Duchi", "year": 2016, "doi": "10.1145/3045390.3045403", "url": "https://doi.org/10.1145/3045390.3045403", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Lectures on Optimal Transport", "authors": "C. Villani", "year": 2009, "doi": "10.1007/978-3-540-71050-9", "url": "https://doi.org/10.1007/978-3-540-71050-9", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Towards Deep Learning Models Resistant to Adversarial Attacks", "doi": "", "status": "pending_verification"}
- {"title": "Madry, A. et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.1706.06083", "doi": "10.48550/arXiv.1706.06083", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1706.06083", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle R_{\\mathrm{DRO}}(\\theta;\\varepsilon,\\rho) \\;=\\; \\sup_{Q:\\; W_p(Q,P_0)\\le\\rho } \\mathbb{E}_{(x,y)\\sim Q}\\big[\\ell(\\theta; x,y)\\big] \\;=\\; \\sup_{Q:\\; W_p(Q,P_0)\\le\\rho } \\int \\ell(\\theta;x,y)\\, dQ(x,y),",
    "formula_name": "Robustness Laboratory: Distributionally Robust Risk Functional (Wasserstein DRO)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "R(\\theta) = \\mathbb{E}_{\\mathbf{x} \\sim \\mathcal{D}} \\left[ \\min_{\\delta \\in \\Delta} L(f_\\theta(\\mathbf{x} + \\delta), y) \\right] \\quad \\text{where} \\quad \\Delta = \\{ \\delta : \\|\\delta\\|_p \\leq \\epsilon \\}",
    "formula_name": "Adversarial Robustness Metric"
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
      "qwen/qwen3.7-flash": "\\mathcal{r}(\\theta\\epsilon)=\\sup_{p'\\in\\mathcal{b}_\\epsilon(p)}\\mathbb{e}_{p'}[l(\\thetaz)]\\approxl(\\thetap)+\\epsilon\\cdot\\sup_{z}|\\psi(z\\theta)|",
      "openai/gpt-5-mini": "\\displaystyler_{\\mathrm{dro}}(\\theta\\varepsilon\\rho)\\=\\\\sup_{q:\\w_p(qp_0)\\le\\rho}\\mathbb{e}_{(xy)\\simq}\\big[\\ell(\\thetaxy)\\big]\\=\\\\sup_{q:\\w_p(qp_0)\\le\\rho}int\\ell(\\thetaxy)\\dq(xy)",
      "deepseek/deepseek-r1-0528": "r(\\theta)=\\mathbb{e}_{\\mathbf{x}\\sim\\mathcal{d}}[\\min_{\\delta\\in\\delta}l(f_\\theta(\\mathbf{x}+\\delta)y)]\\quad\\text{where}\\quad\\delta=\\{\\delta:\\|\\delta\\|_p\\leq\\epsilon\\}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\epsilon",
        "\\psi",
        "\\theta",
        "l",
        "z"
      ],
      "openai/gpt-5-mini": [
        "\\ell(\\thetaxy)",
        "\\rho",
        "\\theta",
        "\\varepsilon",
        "d((xy)(x'y'))",
        "p",
        "p_0",
        "q",
        "w_p(qp_0)"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\delta",
        "\\epsilon",
        "\\mathbf{x}",
        "\\theta",
        "y"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/9780470434631",
        "10.5555/3327144.3327238",
        "authors",
        "doi",
        "https://arxiv.org/abs/1806.00413",
        "https://doi.org/10.1002/9780470434631",
        "influencefunctionsandtheirroleinrobustnessevaluation",
        "peterj.huberelveziom.ronchetti",
        "pratikchaudhariannachoromanska",
        "robuststatistics:theapproachbasedoninfluencefunctions",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-540-71050-9",
        "10.1145/3045390.3045403",
        "10.1287/opre.2016.1525",
        "10.1287/opre.2018.1773"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.48550/arxiv.1706.06083",
        "authors",
        "doi",
        "https://arxiv.org/abs/1706.06083",
        "madrya.etal.",
        "title",
        "towardsdeeplearningmodelsresistanttoadversarialattacks",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "A single outlier can shift the coefficient vector by $O(\\epsilon/n)$ if not robustly weighted.",
      "openai/gpt-5-mini": "With numeric values: d=1, x=1.0, y=3.0, \\theta=2.0, so residual r = 3-2*1 =1. Let \\|\\theta\\|^2=4. Choose \\lambda=5 (>4) and \\rho^2 = 0.1. Then inner sup per point yields (1)^2 + 4*1^2/(5-4)=1+4=5. Penalized objective: \\lambda \\rho^2 + E_{P_0}[inner]= 5*0.1 + 5 = 0.5 +5 = 5.5. The DRO risk at this \\theta is 5.5 per-sample expected value; compare to nominal risk 1. This numeric shows amplification due to robustness.",
      "deepseek/deepseek-r1-0528": "R(\\theta) = 0.30 (1 - 0.70)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


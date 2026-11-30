# AI05 — Mixture of Experts Conditional Probability

- Family: `SCIENTIFIC_COMPONENT`
- Category: Advanced Artificial Intelligence
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
p(y | \mathbf{x}) = \sum_{k=1}^K g_k(\mathbf{x}) p_k(y | \mathbf{x}, \boldsymbol{\theta}_k)
$$

## Derivation

1. Define gating network: $\mathbf{g}(\mathbf{x}) = \text{softmax}(\mathbf{W}_g \mathbf{x} + \mathbf{b}_g)$ \\ 2. Expert models: $p_k(y|\mathbf{x}, \boldsymbol{\theta}_k)$ (e.g., neural networks) \\ 3. Marginalize over expert selection: $p(y|\mathbf{x}) = \sum_{k=1}^K g_k(\mathbf{x}) p_k(y|\mathbf{x}, \boldsymbol{\theta}_k)$

## Variables

```json
[
  {
    "name": "$g_k(\\mathbf{x})$",
    "meaning": "Gating network output for expert $k$",
    "unit": "Probability (dimensionless)"
  },
  {
    "name": "$p_k(y|\\mathbf{x})$",
    "meaning": "Probability from expert $k$",
    "unit": "Per target unit"
  },
  {
    "name": "$\\boldsymbol{\\theta}_k$",
    "meaning": "Parameters of expert $k$",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Initialize $K$ expert networks and gating network
- 2. For input $\mathbf{x}$, compute gating scores: $h_k = \mathbf{w}_k^T \mathbf{x} + b_k$
- 3. Compute gates: $g_k(\mathbf{x}) = \frac{e^{h_k / T}}{\sum_{j=1}^K e^{h_j / T}}$
- 4. Route $\mathbf{x}$ to top-$m$ experts ($m=1$ or $2$ typically)
- 5. Compute weighted output: $\mathbf{y} = \sum_{k \in \text{top-}m} g_k(\mathbf{x}) f_k(\mathbf{x}; \boldsymbol{\theta}_k)$
- 6. Optimize via EM or gradient descent with load balancing loss

## Numeric examples

```json
[
  {
    "setup": "$K=3$ experts, $\\mathbf{x}=[1.2, -0.5]$, gating weights $\\mathbf{W}_g = [[0.4, -0.1], [0.2, 0.3], [-0.3, 0.2]]$",
    "steps": "Compute $\\mathbf{h} = \\mathbf{x} \\mathbf{W}_g^T = [0.53, -0.09, -0.64]$. With $T=0.5$, $\\mathbf{g} = \\text{softmax}([1.06, -0.18, -1.28]) \\approx [0.78, 0.18, 0.04]$. Route to top-1 expert (k=1).",
    "expected": "Output = $f_1(\\mathbf{x}; \\boldsymbol{\\theta}_1)$ with weight 0.78"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Shazeer, N., Mirhoseini, A., Sidor, P., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.1701.06538", "doi": "10.48550/arXiv.1701.06538", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1701.06538", "doi": "", "status": "pending_verification"}
- {"title": "Mixtures of Experts with Corrected Mixture of Experts", "doi": "", "status": "pending_verification"}
- {"title": "Jacobs, R.A., Jordan, M.I., Nowlan, S.J., Hinton, G.E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1162/neco.1991.3.4.473", "doi": "10.1162/neco.1991.3.4.473", "status": "pending_verification"}
- {"title": "https://direct.mit.edu/neco/article-abstract/3/4/473/5488/Mixtures-of-Experts-with-Corrected-Mixture-of", "doi": "", "status": "pending_verification"}
- {"title": "Adaptive Mixtures of Local Experts", "doi": "", "status": "pending_verification"}
- {"title": "Jacobs et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1162/neco.1991.3.1.79", "doi": "10.1162/neco.1991.3.1.79", "status": "pending_verification"}
- {"title": "Shazeer et al.", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} p(y | \\mathbf{x}, \\mathbf{\\Theta}) &= \\sum_{k=1}^K g_k(\\mathbf{x}, \\mathbf{v}) p(y | \\mathbf{x}, \\mathbf{w}_k) \\\\ g_k(\\mathbf{x}, \\mathbf{v}) &= \\frac{\\exp(\\mathbf{v}_k^T \\mathbf{x})}{\\sum_{j=1}^K \\exp(\\mathbf{v}_j^T \\mathbf{x})} \\end{aligned}",
    "formula_name": "Mixture of Experts"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "p(y | \\mathbf{x}) = \\sum_{k=1}^K g_k(\\mathbf{x}) p_k(y | \\mathbf{x}, \\boldsymbol{\\theta}_k)",
    "formula_name": "Mixture of Experts Conditional Probability"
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
      "qwen/qwen3.7-flash": "\\mathcal{l}_{\\text{moe}}(\\theta)=sum_{i=1}^{n}sum_{k=1}^{k}g_k(x_i\\phi)\\cdot\\ell(f_k(x_i\\theta_k)y_i)+lambda\\cdot\\omega(\\theta)",
      "google/gemini-2.5-flash": "\\begin{aligned}p(y|\\mathbf{x}\\mathbf{\\theta})&=sum_{k=1}^kg_k(\\mathbf{x}\\mathbf{v})p(y|\\mathbf{x}\\mathbf{w}_k)\\\\g_k(\\mathbf{x}\\mathbf{v})&=frac{\\exp(\\mathbf{v}_k^t\\mathbf{x})}{sum_{j=1}^k\\exp(\\mathbf{v}_j^t\\mathbf{x})}\\end{aligned}",
      "deepseek/deepseek-r1-0528": "p(y|\\mathbf{x})=sum_{k=1}^kg_k(\\mathbf{x})p_k(y|\\mathbf{x}\\boldsymbol{\\theta}_k)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "f_k(x)",
        "g_k(x)",
        "k",
        "n",
        "x",
        "y"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbf{\\theta}$",
        "$\\mathbf{v}$",
        "$\\mathbf{v}_k$",
        "$\\mathbf{w}_k$",
        "$\\mathbf{x}$",
        "$f_k(\\mathbf{x}\\mathbf{w}_k)$",
        "$g_k(\\mathbf{x}\\mathbf{v})$",
        "$h_{nk}$",
        "$k$",
        "$p(y|\\mathbf{x}\\mathbf{\\theta})$",
        "$p(y|\\mathbf{x}\\mathbf{w}_k)$",
        "$sigma_k^2$",
        "$y$"
      ],
      "deepseek/deepseek-r1-0528": [
        "$\\boldsymbol{\\theta}_k$",
        "$g_k(\\mathbf{x})$",
        "$p_k(y|\\mathbf{x})$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1162/neco.1991.3.4.473",
        "10.48550/arxiv.1701.06538",
        "authors",
        "doi",
        "https://arxiv.org/abs/1701.06538",
        "https://direct.mit.edu/neco/article-abstract/3/4/473/5488/mixtures-of-experts-with-corrected-mixture-of",
        "jacobsr.a.jordanm.i.nowlans.j.hintong.e.",
        "mixturesofexpertswithcorrectedmixtureofexperts",
        "outrageouslylargeneuralnetworks:thesparsely-gatedmixture-of-expertslayer",
        "shazeern.mirhoseinia.sidorp.etal.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [],
      "deepseek/deepseek-r1-0528": [
        "10.1162/neco.1991.3.1.79",
        "10.48550/arxiv.1701.06538",
        "adaptivemixturesoflocalexperts",
        "authors",
        "doi",
        "https://arxiv.org/abs/1701.06538",
        "https://doi.org/10.1162/neco.1991.3.1.79",
        "jacobsetal.",
        "outrageouslylargeneuralnetworks:thesparsely-gatedmixture-of-expertslayer",
        "shazeeretal.",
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
      "qwen/qwen3.7-flash": "Prediction 2.67, Loss 5.57",
      "deepseek/deepseek-r1-0528": "Output = $f_1(\\mathbf{x}; \\boldsymbol{\\theta}_1)$ with weight 0.78"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# AI09 — Domain Adaptation with Fine-Tuning Regularization

- Family: `SCIENTIFIC_COMPONENT`
- Category: Advanced Artificial Intelligence
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
\mathcal{L}(\theta) = \mathcal{L}_{\text{target}}(\theta; \mathcal{D}_{\text{target}}) + \lambda \| \theta - \theta_{\text{source}} \|^2_2
$$

## Derivation

1. Start with pre-trained parameters $\theta_{\text{source}}$ from source domain.\n2. Assume Gaussian prior: $\theta \sim \mathcal{N}(\theta_{\text{source}}, \sigma^2 I)$.\n3. Apply MAP estimation: $\arg\max_\theta \log P(\mathcal{D}_{\text{target}}|\theta) + \log P(\theta)$.\n4. Gaussian prior yields $\log P(\theta) \propto -\frac{1}{2\sigma^2}\|\theta - \theta_{\text{source}}\|^2_2$.\n5. Set $\lambda = \frac{1}{2\sigma^2}$ to obtain regularized loss.

## Variables

```json
[
  {
    "name": "\\theta",
    "meaning": "Model parameters to optimize",
    "unit": "Dimensionless (vector)"
  },
  {
    "name": "\\theta_{\\text{source}}",
    "meaning": "Pre-trained parameters from source domain",
    "unit": "Dimensionless (vector)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Survey on Transfer Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pan, S. J.", "doi": "", "status": "pending_verification"}
- {"title": "Yang, Q.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TKDE.2009.191", "doi": "10.1109/TKDE.2009.191", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/5278826", "doi": "", "status": "pending_verification"}
- {"title": "Sinno Jialin Pan, Qiang Yang", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TDEI.2009.5293458", "doi": "10.1109/TDEI.2009.5293458", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/5293458", "doi": "", "status": "pending_verification"}
- {"title": "How transferable are features in deep neural networks?", "doi": "", "status": "pending_verification"}
- {"title": "Jason Yosinski, Jeff Clune, Yoshua Bengio, Hod Lipson", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.1411.1792", "doi": "10.48550/arXiv.1411.1792", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1411.1792", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\mathcal{L}_{target}(\\theta) = \\sum_{(x_i, y_i) \\in \\mathcal{D}_{target}} \\ell(f(x_i; \\theta), y_i) + \\lambda R(\\theta)",
    "formula_name": "Transfer Learning"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\mathcal{L}(\\theta) = \\mathcal{L}_{\\text{target}}(\\theta; \\mathcal{D}_{\\text{target}}) + \\lambda \\| \\theta - \\theta_{\\text{source}} \\|^2_2",
    "formula_name": "Domain Adaptation with Fine-Tuning Regularization"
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
      "qwen/qwen3.7-flash": "\\mathcal{l}_{target}(\\theta)=frac{1}{n_t}sum_{i=1}^{n_t}\\ell(f_\\theta(x_i^t)y_i^t)+lambda\\omega(\\theta\\theta_s)",
      "google/gemini-2.5-flash": "\\mathcal{l}_{target}(\\theta)=sum_{(x_iy_i)\\in\\mathcal{d}_{target}}\\ell(f(x_i\\theta)y_i)+lambdar(\\theta)",
      "deepseek/deepseek-r1-0528": "\\mathcal{l}(\\theta)=\\mathcal{l}_{\\text{target}}(\\theta\\mathcal{d}_{\\text{target}})+lambda\\|\\theta-\\theta_{\\text{source}}\\|^2_2"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\ell",
        "\\theta",
        "\\theta_s",
        "lambda",
        "n_t",
        "x_i^ty_i^t"
      ],
      "google/gemini-2.5-flash": [
        "$\\ell(\\cdot\\cdot)$",
        "$\\mathcal{d}_{target}$",
        "$\\theta$",
        "$f(x_i\\theta)$",
        "$r(\\theta)$",
        "$x_i$",
        "$y_i$"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\theta",
        "\\theta_{\\text{source}}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1109/tkde.2009.191",
        "asurveyontransferlearning",
        "authors",
        "doi",
        "https://ieeexplore.ieee.org/document/5278826",
        "pans.j.",
        "title",
        "url",
        "yangq.",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1109/tdei.2009.5293458",
        "10.48550/arxiv.1411.1792",
        "asurveyontransferlearning",
        "authors",
        "doi",
        "howtransferablearefeaturesindeepneuralnetworks?",
        "https://arxiv.org/abs/1411.1792",
        "https://ieeexplore.ieee.org/document/5293458",
        "jasonyosinskijeffcluneyoshuabengiohodlipson",
        "sinnojialinpanqiangyang",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": []
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Convergence to a local minimum closer to $\\theta_S$ than random initialization, improving accuracy over training from scratch.",
      "google/gemini-2.5-flash": "After fine-tuning, the model achieves high accuracy (e.g., 85-90%) on classifying football player positions, significantly outperforming a model trained from scratch on only 1000 images, due to the transfer of robust visual features learned from ImageNet."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


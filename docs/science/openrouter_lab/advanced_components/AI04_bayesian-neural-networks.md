# AI04 — Bayesian Neural Network Posterior Predictive Distribution

- Family: `SCIENTIFIC_COMPONENT`
- Category: Advanced Artificial Intelligence
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
p(y^* | \mathbf{x}^*, \mathcal{D}) = \int p(y^* | \mathbf{x}^*, \mathbf{w}) p(\mathbf{w} | \mathcal{D})  d\mathbf{w}
$$

## Derivation

1. Apply Bayes' theorem: $p(\mathbf{w} | \mathcal{D}) = \frac{p(\mathcal{D} | \mathbf{w}) p(\mathbf{w})}{p(\mathcal{D})}$ \\ 2. Marginalize over weights: $p(y^* | \mathbf{x}^*, \mathcal{D}) = \mathbb{E}_{p(\mathbf{w}|\mathcal{D})}[p(y^*|\mathbf{x}^*,\mathbf{w})]$ \\ 3. For variational inference, approximate $p(\mathbf{w}|\mathcal{D})$ with $q_\theta(\mathbf{w})$ minimizing $\text{KL}(q_\theta(\mathbf{w}) \| p(\mathbf{w}|\mathcal{D}))$

## Variables

```json
[
  {
    "name": "$\\mathbf{w}$",
    "meaning": "Network weight parameters",
    "unit": "Dimensionless"
  },
  {
    "name": "$\\mathcal{D}$",
    "meaning": "Training dataset $\\{(\\mathbf{x}_i, y_i)\\}_{i=1}^N$",
    "unit": "Data points"
  },
  {
    "name": "$\\mathbf{x}^*$",
    "meaning": "New input vector",
    "unit": "Feature units"
  },
  {
    "name": "$y^*$",
    "meaning": "Predicted output",
    "unit": "Target units"
  }
]
```

## Theoretical algorithm

- 1. Define neural network architecture $f(\mathbf{x}; \mathbf{w})$
- 2. Specify prior $p(\mathbf{w})$ and variational approximation $q_\theta(\mathbf{w})$
- 3. Optimize ELBO: $\mathcal{L}(\theta) = \mathbb{E}_{q_\theta(\mathbf{w})}[\log p(\mathcal{D}|\mathbf{w})] - \text{KL}(q_\theta(\mathbf{w}) \| p(\mathbf{w}))$
- 4. Approximate predictive distribution via Monte Carlo: $p(y^*|\mathbf{x}^*, \mathcal{D}) \approx \frac{1}{S} \sum_{s=1}^S p(y^* | \mathbf{x}^*, \mathbf{w}^{(s)})$ where $\mathbf{w}^{(s)} \sim q_\theta(\mathbf{w})$

## Numeric examples

```json
[
  {
    "setup": "Binary classification: 2D input, 1 hidden layer (10 units), Gaussian prior $\\mathcal{N}(0, 0.5)$, sigmoid output",
    "steps": "Sample 5 weights $\\mathbf{w}^{(s)} \\sim q_\\theta(\\mathbf{w})$. For test point $\\mathbf{x}^* = [0.3, -0.2]$, compute $\\hat{p} = \\frac{1}{5} \\sum_{s=1}^5 \\sigma(f(\\mathbf{x}^*; \\mathbf{w}^{(s)}))$",
    "expected": "$\\hat{p} = 0.72$ with 90% credible interval [0.68, 0.76]"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Dropout as a Bayesian Approximation: Representing Model Uncertainty in Deep Learning", "authors": "Yarin Gal, Zoubin Ghahramani", "year": 2016, "doi": "10.48550/arXiv.1506.02142", "url": "https://arxiv.org/abs/1506.02142", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bayesian Learning via Stochastic Gradient Langevin Dynamics", "authors": "Maxwell T. Welling, Geoffrey E. Hinton", "year": 2011, "doi": "10.48550/arXiv.1102.4607", "url": "https://arxiv.org/abs/1102.4607", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bayesian Learning for Neural Networks", "authors": "Radford M. Neal", "year": 1996, "doi": "10.1007/978-1-4612-0743-2", "url": "https://doi.org/10.1007/978-1-4612-0743-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Weight Uncertainty in Neural Networks", "authors": "Charles Blundell, Julien Cornebise, Koray Kavukcuoglu, Daan Wierstra", "year": 2015, "doi": "10.48550/arXiv.1505.05424", "url": "https://arxiv.org/abs/1505.05424", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Weight Uncertainty in Neural Networks", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Blundell et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1505.05424", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} p(\\mathbf{w} | \\mathcal{D}) &= \\frac{p(\\mathcal{D} | \\mathbf{w}) p(\\mathbf{w})}{p(\\mathcal{D})} \\\\ p(\\mathcal{D} | \\mathbf{w}) &= \\prod_{n=1}^N p(y_n | \\mathbf{x}_n, \\mathbf{w}) \\\\ p(y^* | \\mathbf{x}^*, \\mathcal{D}) &= \\int p(y^* | \\mathbf{x}^*, \\mathbf{w}) p(\\mathbf{w} | \\mathcal{D}) d\\mathbf{w} \\end{aligned}",
    "formula_name": "Bayesian Neural Networks"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "p(y^* | \\mathbf{x}^*, \\mathcal{D}) = \\int p(y^* | \\mathbf{x}^*, \\mathbf{w}) p(\\mathbf{w} | \\mathcal{D})  d\\mathbf{w}",
    "formula_name": "Bayesian Neural Network Posterior Predictive Distribution"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{posteriorapproximation:}q(w)=\\prod_{j}\\mathcal{n}(w_j|mu_jsigma_j^2)\\\\&\\text{evidencelowerbound(elbo):}\\mathcal{l}(\\theta)=\\mathbb{e}_{q(w)}[\\logp(y|xw)]-\\beta\\cdot\\text{kl}(q(w)||p(w))\\\\&\\text{predictiondistribution:}p(y_*|x_*xy)\\approxintp(y_*|x_*w)q(w)dw\\approxfrac{1}{s}sum_{s=1}^sp(y_*|x_*w_s)\\quadw_s\\simq(w)\\end{aligned}",
      "google/gemini-2.5-flash": "\\begin{aligned}p(\\mathbf{w}|\\mathcal{d})&=frac{p(\\mathcal{d}|\\mathbf{w})p(\\mathbf{w})}{p(\\mathcal{d})}\\\\p(\\mathcal{d}|\\mathbf{w})&=\\prod_{n=1}^np(y_n|\\mathbf{x}_n\\mathbf{w})\\\\p(y^*|\\mathbf{x}^*\\mathcal{d})&=intp(y^*|\\mathbf{x}^*\\mathbf{w})p(\\mathbf{w}|\\mathcal{d})d\\mathbf{w}\\end{aligned}",
      "deepseek/deepseek-r1-0528": "p(y^*|\\mathbf{x}^*\\mathcal{d})=intp(y^*|\\mathbf{x}^*\\mathbf{w})p(\\mathbf{w}|\\mathcal{d})d\\mathbf{w}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "kl",
        "musigma",
        "p(w)",
        "p(y|xw)",
        "q(w)",
        "s",
        "w"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbf{x}^*$",
        "$\\mathbf{x}_n$",
        "$f(\\mathbf{x}_n\\mathbf{w})$",
        "$n$",
        "$p(\\mathbf{w})$",
        "$p(\\mathbf{w}|\\mathcal{d})$",
        "$p(\\mathcal{d})$",
        "$p(\\mathcal{d}|\\mathbf{w})$",
        "$sigma^2$",
        "$y^*$",
        "$y_n$"
      ],
      "deepseek/deepseek-r1-0528": [
        "$\\mathbf{w}$",
        "$\\mathbf{x}^*$",
        "$\\mathcal{d}$",
        "$y^*$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.48550/arxiv.1102.4607",
        "10.48550/arxiv.1506.02142"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-1-4612-0743-2",
        "10.48550/arxiv.1505.05424",
        "10.48550/arxiv.1506.02142"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.48550/arxiv.1505.05424",
        "authors",
        "blundelletal.",
        "doi",
        "https://arxiv.org/abs/1505.05424",
        "title",
        "url",
        "weightuncertaintyinneuralnetworks",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Predictive mean near 1.35, with variance reflecting both noise and parameter uncertainty.",
      "google/gemini-2.5-flash": "For $x^*=0.5$, the true value is $\\sin(\\pi) = 0$. A well-trained BNN should predict a mean close to 0. For instance, the predictive mean might be $0.015$. The predictive standard deviation might be $0.15$, indicating a 95% credible interval of approximately $[-0.285, 0.315]$. This interval would be wider in regions with sparse data (epistemic uncertainty) and would always include the aleatoric noise $\\sigma=0.1$.",
      "deepseek/deepseek-r1-0528": "$\\hat{p} = 0.72$ with 90% credible interval [0.68, 0.76]"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


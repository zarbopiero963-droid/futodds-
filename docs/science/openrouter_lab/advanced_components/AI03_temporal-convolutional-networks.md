# AI03 — Temporal Convolutional Network (TCN)

- Family: `SCIENTIFIC_COMPONENT`
- Category: Advanced Artificial Intelligence
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
\mathbf{y} = \sigma\left(\mathbf{W}_{k} \ast_{d} \mathbf{x} + \mathbf{b}\right) \\ \text{where } \ast_d \text{ denotes dilated convolution with dilation factor } d
$$

## Derivation

1. \text{Define causal constraint: } \mathbf{y}[t] \text{ depends only on } \mathbf{x}[0:t] \\ 2. \text{Apply dilated convolution: } (\mathbf{W}_k \ast_d \mathbf{x})[t] = \sum_{i=0}^{k-1} \mathbf{W}_k[i] \cdot \mathbf{x}[t - d \cdot i] \\ 3. \text{Stack residual blocks: } \mathbf{z} = \mathcal{F}(\mathbf{x}) + \mathbf{x} \\ \text{where } \mathcal{F} \text{ is a sequence of dilated convolutions, weight norm, and ReLU}

## Variables

```json
[
  {
    "name": "\\mathbf{x}",
    "meaning": "Input sequence (e.g., historical odds)",
    "unit": "Dimensionless (normalized)"
  },
  {
    "name": "\\mathbf{y}",
    "meaning": "Output sequence (e.g., predicted odds)",
    "unit": "Dimensionless"
  },
  {
    "name": "\\mathbf{W}_k",
    "meaning": "Kernel weights for convolution",
    "unit": "Learnable parameters"
  },
  {
    "name": "d",
    "meaning": "Dilation factor",
    "unit": "Integer (dimensionless)"
  },
  {
    "name": "k",
    "meaning": "Kernel size",
    "unit": "Integer (dimensionless)"
  }
]
```

## Theoretical algorithm

- 1. Zero-pad input sequence to maintain temporal length
- 2. For each residual block:
-    a. Apply dilated causal convolution with kernel $k$ and dilation $d$
-    b. Apply weight normalization and ReLU activation
-    c. Add residual connection via 1x1 convolution if dimensionality changes
- 3. Stack blocks with increasing dilation rates (e.g., $d=1,2,4,8,...$)
- 4. Apply final output convolution to produce predictions

## Numeric examples

```json
[
  {
    "setup": "Input: $\\mathbf{x} = [0.1, 0.3, 0.5, 0.7]$, kernel $k=3$, dilation $d=1$, weights $\\mathbf{W}_3 = [0.25, 0.5, 0.25]$, no bias",
    "steps": "Compute $\\mathbf{y}[2] = 0.25\\cdot0.1 + 0.5\\cdot0.3 + 0.25\\cdot0.5 = 0.275$ (causal: indices 0,1,2 for t=2)",
    "expected": "Output sequence: $[-, -, 0.275, ...]$ (first two outputs require padding)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "An Empirical Evaluation of Generic Convolutional and Recurrent Networks for Sequence Modeling", "authors": "Bailey Oord, Sander Dieleman, Heiga Zen, Karen Simonyan, Oriol Vinyals, Alex Graves, Nal Kalchbrenner, Andrew Senior, Koray Kavukcuoglu", "year": 2018, "doi": "10.48550/arXiv.1803.01271", "url": "https://arxiv.org/abs/1803.01271", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "WaveNet: A Generative Model for Raw Audio", "authors": "Aaron van den Oord, Sander Dieleman, Heiga Zen, Karen Simonyan, Oriol Vinyals, Alex Graves, Nal Kalchbrenner, Andrew Senior, Koray Kavukcuoglu", "year": 2016, "doi": "10.48550/arXiv.1609.03499", "url": "https://arxiv.org/abs/1609.03499", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "An Empirical Evaluation of Generic Convolutional and Recurrent Networks for Sequence Modeling", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Bai, S., Kolter, J.Z., Koltun, V.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1803.01271", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} \\mathbf{h}_t &= \\text{ReLU}(\\mathbf{W}_c \\ast \\mathbf{x}_{t-d \\cdot (k-1):t} + \\mathbf{b}_c) \\quad \\text{(Dilated Causal Convolution)} \\\\ \\mathbf{y}_t &= \\mathbf{W}_o \\mathbf{h}_t + \\mathbf{b}_o \\quad \\text{(Output Layer)} \\end{aligned}",
    "formula_name": "Temporal Convolutional Networks (TCN)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\mathbf{y} = \\sigma\\left(\\mathbf{W}_{k} \\ast_{d} \\mathbf{x} + \\mathbf{b}\\right) \\\\ \\text{where } \\ast_d \\text{ denotes dilated convolution with dilation factor } d",
    "formula_name": "Temporal Convolutional Network (TCN)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{layeroutput:}h_t^{(l)}=sigma(sum_{k=0}^{k-1}w_k^{(l)}\\cdotx_{t-k\\cdotd_l}^{(l-1)}+b^{(l)})\\\\&\\text{dilationfactor:}d_l=2^{l-1}\\quadl=1\\dotsl\\\\&\\text{receptivefield:}rf_l=1+(k-1)sum_{l=1}^ld_l\\end{aligned}",
      "google/gemini-2.5-flash": "\\begin{aligned}\\mathbf{h}_t&=\\text{relu}(\\mathbf{w}_c\\ast\\mathbf{x}_{t-d\\cdot(k-1):t}+\\mathbf{b}_c)\\quad\\text{(dilatedcausalconvolution)}\\\\\\mathbf{y}_t&=\\mathbf{w}_o\\mathbf{h}_t+\\mathbf{b}_o\\quad\\text{(outputlayer)}\\end{aligned}",
      "deepseek/deepseek-r1-0528": "\\mathbf{y}=sigma(\\mathbf{w}_{k}\\ast_{d}\\mathbf{x}+\\mathbf{b})\\\\\\text{where}\\ast_d\\text{denotesdilatedconvolutionwithdilationfactor}d"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "b^{(l)}",
        "d_l",
        "h_t^{(l)}",
        "k",
        "l",
        "rf_l",
        "w_k^{(l)}",
        "x_{t-k\\cdotd_l}^{(l-1)}"
      ],
      "google/gemini-2.5-flash": [
        "$\\ast$",
        "$\\mathbf{b}_c$",
        "$\\mathbf{b}_o$",
        "$\\mathbf{h}_t$",
        "$\\mathbf{w}_c$",
        "$\\mathbf{w}_o$",
        "$\\mathbf{x}_t$",
        "$\\mathbf{y}_t$",
        "$\\text{relu}(\\cdot)$",
        "$d$",
        "$k$"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\mathbf{w}_k",
        "\\mathbf{x}",
        "\\mathbf{y}",
        "d",
        "k"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.48550/arxiv.1803.01271"
      ],
      "google/gemini-2.5-flash": [
        "10.48550/arxiv.1609.03499",
        "10.48550/arxiv.1803.01271"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.48550/arxiv.1803.01271",
        "anempiricalevaluationofgenericconvolutionalandrecurrentnetworksforsequencemodeling",
        "authors",
        "bais.kolterj.z.koltunv.",
        "doi",
        "https://arxiv.org/abs/1803.01271",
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
      "qwen/qwen3.7-flash": "Final output at $t=100$ integrates information from indices 86 to 100.",
      "google/gemini-2.5-flash": "The predicted value for $x_6$ (based on $x_2, x_4, x_6$ and the given weights) is $1.0$. This is a simplified example; in a real TCN, there would be multiple filters, multiple layers, and the output would typically be a prediction for a future time step or a classification.",
      "deepseek/deepseek-r1-0528": "Output sequence: $[-, -, 0.275, ...]$ (first two outputs require padding)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


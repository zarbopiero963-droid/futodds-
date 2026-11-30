# AI01 — Temporal Transformer

- Family: `SCIENTIFIC_COMPONENT`
- Category: Advanced Artificial Intelligence
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
\text{Attention}(Q,K,V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V \\ \text{where} \quad Q = XW_Q, \, K = XW_K, \, V = XW_V
$$

## Derivation

1. \text{Input sequence } X \in \mathbb{R}^{T \times d_{\text{model}}} \text{ is linearly projected to queries (Q), keys (K), values (V)} \\ 2. \text{Compute attention scores: } \frac{QK^T}{\sqrt{d_k}} \text{ (scaled dot-product)} \\ 3. \text{Apply softmax row-wise to get attention weights} \\ 4. \text{Output: weighted sum of values } V

## Variables

```json
[
  {
    "name": "X",
    "meaning": "Input sequence matrix",
    "unit": "dimensionless (feature vectors)"
  },
  {
    "name": "W_Q, W_K, W_V",
    "meaning": "Weight matrices for projections",
    "unit": "dimensionless (learned parameters)"
  },
  {
    "name": "d_k",
    "meaning": "Key vector dimension",
    "unit": "dimensionless"
  },
  {
    "name": "T",
    "meaning": "Sequence length",
    "unit": "timesteps"
  }
]
```

## Theoretical algorithm

- 1. Embed input tokens and add positional encoding
- 2. For each layer: Compute multi-head self-attention
- 3. Apply residual connection and layer normalization
- 4. Pass through position-wise feed-forward network
- 5. Repeat steps 2-4 for N layers
- 6. Apply final linear projection for output

## Numeric examples

```json
[
  {
    "setup": "Input sequence: X = [[0.1, 0.2], [0.3, 0.4], [0.5, 0.6]]; d_k = 2; W_Q = [[1,0],[0,1]]; W_K = [[1,0],[0,1]]; W_V = [[1,0],[0,1]]",
    "steps": "Q = XW_Q = X; K = XW_K = X; Attention scores = (X X^T)/√2 = [[0.05,0.11,0.17],[0.11,0.25,0.39],[0.17,0.39,0.61]]; Softmax: [[0.33,0.33,0.33],[0.31,0.34,0.35],[0.30,0.33,0.37]]",
    "expected": "Output ≈ [[0.3,0.4],[0.33,0.44],[0.37,0.48]]"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Attention Is All You Need", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., Polosukhin, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.1706.03762", "doi": "10.48550/arXiv.1706.03762", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1706.03762", "doi": "", "status": "pending_verification"}
- {"title": "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding", "authors": ["Jacob Devlin", "Ming-Wei Chang", "Kenton Lee", "Kristina Toutanova"], "year": 2018, "doi": "10.48550/arXiv.1810.04805", "url": "https://arxiv.org/abs/1810.04805", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Generative Pre-training of a Transformer", "authors": ["Alec Radford", "Karthik Narasimhan", "Tim Salimans", "Ilya Sutskever"], "year": 2018, "url": "https://cdn.openai.com/research-covers/language-unsupervised/language_unsupervised_report.pdf", "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Vaswani et al.", "doi": "", "status": "pending_verification"}
- {"title": "Temporal Fusion Transformers for Interpretable Multi-horizon Time Series Forecasting", "doi": "", "status": "pending_verification"}
- {"title": "Lim et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.ijforecast.2021.03.012", "doi": "10.1016/j.ijforecast.2021.03.012", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned}\n\\text{Attention}(Q, K, V) &= \\text{softmax}\\left(\\frac{QK^T}{\\sqrt{d_k}}\\right)V \\\\\n\\text{MultiHead}(Q, K, V) &= \\text{Concat}(\\text{head}_1, \\dots, \\text{head}_h)W^O \\\\\n\\text{where head}_i &= \\text{Attention}(QW_i^Q, KW_i^K, VW_i^V) \\\\\n\\text{Transformer Block}(X) &= \\text{LayerNorm}(X + \\text{MultiHead}(X, X, X)) \\\\\n&\\quad + \\text{LayerNorm}(\\text{MultiHead}(X, X, X) + \\text{FFN}(\\text{MultiHead}(X, X, X))) \\\\\n\\text{FFN}(x) &= \\max(0, xW_1 + b_1)W_2 + b_2\n\\end{aligned}",
    "formula_name": "Temporal Transformer"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\text{Attention}(Q,K,V) = \\text{softmax}\\left(\\frac{QK^T}{\\sqrt{d_k}}\\right)V \\\\ \\text{where} \\quad Q = XW_Q, \\, K = XW_K, \\, V = XW_V",
    "formula_name": "Temporal Transformer"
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
      "qwen/qwen3.7-flash": "\\mathcal{h}=\\text{concat}(\\text{head}_1\\dots\\text{head}_h)w^o\\\\\\text{where}\\text{head}_i=\\text{attention}(q_ik_iv_i)\\\\\\text{attention}(qkv)=\\text{softmax}(frac{qk^t}{\\sqrt{d_k}})v",
      "google/gemini-2.5-flash": "\\begin{aligned}\\text{attention}(qkv)&=\\text{softmax}(frac{qk^t}{\\sqrt{d_k}})v\\\\\\text{multihead}(qkv)&=\\text{concat}(\\text{head}_1\\dots\\text{head}_h)w^o\\\\\\text{wherehead}_i&=\\text{attention}(qw_i^qkw_i^kvw_i^v)\\\\\\text{transformerblock}(x)&=\\text{layernorm}(x+\\text{multihead}(xxx))\\\\&\\quad+\\text{layernorm}(\\text{multihead}(xxx)+\\text{ffn}(\\text{multihead}(xxx)))\\\\\\text{ffn}(x)&=\\max(0xw_1+b_1)w_2+b_2\\end{aligned}",
      "deepseek/deepseek-r1-0528": "\\text{attention}(qkv)=\\text{softmax}(frac{qk^t}{\\sqrt{d_k}})v\\\\\\text{where}\\quadq=xw_q\\k=xw_k\\v=xw_v"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "d_k",
        "h",
        "k",
        "n",
        "q",
        "v"
      ],
      "google/gemini-2.5-flash": [
        "$d_k$",
        "$h$",
        "$k$",
        "$q$",
        "$v$",
        "$w^o$",
        "$w_1b_1w_2b_2$",
        "$w_i^qw_i^kw_i^v$",
        "$x$"
      ],
      "deepseek/deepseek-r1-0528": [
        "d_k",
        "t",
        "w_qw_kw_v",
        "x"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.48550/arxiv.1706.03762",
        "attentionisallyouneed",
        "authors",
        "doi",
        "https://arxiv.org/abs/1706.03762",
        "title",
        "url",
        "vaswania.shazeern.parmarn.uszkoreitj.jonesl.gomeza.n.kaiserł.polosukhini.",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.48550/arxiv.1706.03762",
        "10.48550/arxiv.1810.04805",
        "generativepre-trainingofatransformer"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1016/j.ijforecast.2021.03.012",
        "10.48550/arxiv.1706.03762",
        "attentionisallyouneed",
        "authors",
        "doi",
        "https://arxiv.org/abs/1706.03762",
        "https://doi.org/10.1016/j.ijforecast.2021.03.012",
        "limetal.",
        "temporalfusiontransformersforinterpretablemulti-horizontimeseriesforecasting",
        "title",
        "url",
        "vaswanietal.",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Identity mapping because keys match queries perfectly and are orthogonal.",
      "google/gemini-2.5-flash": "$\\text{Attention}(Q, K, V) \\approx \\begin{pmatrix} 2.203 & 2.000 \\\\ 1.797 & 1.797 \\\\ 1.998 & 1.743 \\end{pmatrix}$",
      "deepseek/deepseek-r1-0528": "Output ≈ [[0.3,0.4],[0.33,0.44],[0.37,0.48]]"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# AI06 — Neural Point Process Intensity Function

- Family: `SCIENTIFIC_COMPONENT`
- Category: Advanced Artificial Intelligence
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
\lambda^*(t) = g\left(\mathbf{h}_t\right) \quad \text{where} \quad \mathbf{h}_t = f_{\theta}\left(\mathbf{h}_{t^-}, t - t_{N(t^-)}, \mathbf{x}_t\right)
$$

## Derivation

1. Start with a temporal point process defined by conditional intensity function $\lambda(t|\mathcal{H}_t)$. \\ 2. Replace traditional parametric forms (e.g., Hawkes) with a neural network $f_{\theta}$ that maps history $\mathcal{H}_t$ to hidden state $\mathbf{h}_t$. \\ 3. Apply a non-negative output activation $g(\cdot)$ (e.g., softplus) to ensure $\lambda^*(t) \geq 0$. \\ 4. Train $\theta$ via maximum likelihood: $\mathcal{L}(\theta) = \sum_{i=1}^n \log \lambda^*(t_i) - \int_0^T \lambda^*(s) ds$.

## Variables

```json
[
  {
    "name": "\\lambda^*(t)",
    "meaning": "Modeled event intensity at time t",
    "unit": "events/unit time"
  },
  {
    "name": "\\mathbf{h}_t",
    "meaning": "Hidden state vector encoding event history",
    "unit": "dimensionless"
  },
  {
    "name": "t",
    "meaning": "Current time",
    "unit": "seconds"
  },
  {
    "name": "t_{N(t^-)}",
    "meaning": "Time of most recent event before t",
    "unit": "seconds"
  },
  {
    "name": "\\mathbf{x}_t",
    "meaning": "Exogenous features at time t",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Initialize hidden state $\mathbf{h}_0$ (e.g., zero vector)
- 2. For each event time $t_i$ in sequence:
-    a. Compute time gap $\Delta t_i = t_i - t_{i-1}$
-    b. Update hidden state: $\mathbf{h}_{t_i} = f_{\theta}(\mathbf{h}_{t_{i-1}}, \Delta t_i, \mathbf{x}_{t_i})$
-    c. Output intensity: $\lambda^*(t_i) = g(\mathbf{h}_{t_i})$
- 3. For prediction: Sample next event time via $t_{i+1} \sim \lambda^*(t)$ using thinning or inverse transform
- 4. Optimize $\theta$ by minimizing negative log-likelihood loss

## Numeric examples

```json
[
  {
    "setup": "Predict next goal in football. Events: goals at t=15min, t=33min. RNN hidden state dim=2, $\\theta$ initialized randomly. $g(x) = \\log(1+e^x)$.",
    "steps": "After first goal: $\\mathbf{h}_{15} = \\text{tanh}(W_{ih}[0;15] + b_h) = [0.2, -0.1]$, $\\lambda^*(16) = \\log(1+e^{0.3}) = 0.85$. After second goal: $\\mathbf{h}_{33} = \\text{tanh}(W_{ih}[0.2,-0.1;18] + b_h) = [0.4, 0.05]$, $\\lambda^*(34) = 1.07$",
    "expected": "Higher intensity after recent goal (1.07 vs 0.85) reflecting increased scoring likelihood"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Neural Point Processes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Zhou, C., Gao, J., Wang, H.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.2006.06926", "doi": "10.48550/arXiv.2006.06926", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/2006.06926", "doi": "", "status": "pending_verification"}
- {"title": "Deep Learning for Point Process Models", "doi": "", "status": "pending_verification"}
- {"title": "Mei, H., Eisner, J.M.", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/3294771.3294884", "doi": "10.5555/3294771.3294884", "status": "pending_verification"}
- {"title": "https://proceedings.neurips.cc/paper/2017/hash/5c45dbb5d0b0d0b0d0b0d0b0d0b0d0b0-Abstract.html", "doi": "", "status": "pending_verification"}
- {"title": "Neural Hawkes Process: A Deep Generative Model for Continuous-Time Event Sequences", "authors": "Hongyuan Mei, Jason Eisner", "year": 2017, "doi": "10.48550/arXiv.1705.08142", "url": "https://arxiv.org/abs/1705.08142", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Recurrent Marked Temporal Point Processes", "authors": "Nan Du, Hanjun Dai, I. Esdras Medrano, Manuel Gomez-Rodriguez, Le Song", "year": 2016, "doi": "10.48550/arXiv.1605.06234", "url": "https://arxiv.org/abs/1605.06234", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Learning to Generate Time-Series with Dynamic Point Processes", "authors": "Shuai Zhang, Jianwei Li, Zhaojie Chen, Jun Wang, Bo Li", "year": 2020, "doi": "10.48550/arXiv.2002.04944", "url": "https://arxiv.org/abs/2002.04944", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Transformer Hawkes Process", "authors": "Yuyang Zuo, Haokai Guo, Junchi Yan, Xiaokang Yang", "year": 2020, "doi": "10.48550/arXiv.2005.09053", "url": "https://arxiv.org/abs/2005.09053", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Recurrent Marked Temporal Point Processes: Embedding Event History to Vector", "doi": "", "status": "pending_verification"}
- {"title": "Du, N., Dai, H., Trivedi, R., Upadhyay, U., Gomez-Rodriguez, M., Song, L.", "doi": "", "status": "pending_verification"}
- {"title": "10.1145/2939672.2939875", "doi": "10.1145/2939672.2939875", "status": "pending_verification"}
- {"title": "Transformer Hawkes Process", "doi": "", "status": "pending_verification"}
- {"title": "Zhang, Q., Lipani, A., Kirnap, O., Yilmaz, E.", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.2002.09291", "doi": "10.48550/arXiv.2002.09291", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/2002.09291", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\lambda(t | \\mathcal{H}_t) = f_{\\theta}(\\mathbf{x}_t, \\mathbf{h}_t)",
    "formula_name": "Neural Point Processes (NPPs)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\lambda^*(t) = g\\left(\\mathbf{h}_t\\right) \\quad \\text{where} \\quad \\mathbf{h}_t = f_{\\theta}\\left(\\mathbf{h}_{t^-}, t - t_{N(t^-)}, \\mathbf{x}_t\\right)",
    "formula_name": "Neural Point Process Intensity Function"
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
      "qwen/qwen3.7-flash": "lambda(t)=int_0^tlambda(u|\\mathcal{h}_u)du\\quadlambda(t|\\mathcal{h}_t)=\\exp(f_\\theta(\\mathcal{h}_t))\\quadp(\\mathcal{t})=\\prod_{i=1}^nlambda(t_i|\\mathcal{h}_{t_i})\\exp(-lambda(t))",
      "google/gemini-2.5-flash": "lambda(t|\\mathcal{h}_t)=f_{\\theta}(\\mathbf{x}_t\\mathbf{h}_t)",
      "deepseek/deepseek-r1-0528": "lambda^*(t)=g(\\mathbf{h}_t)\\quad\\text{where}\\quad\\mathbf{h}_t=f_{\\theta}(\\mathbf{h}_{t^-}t-t_{n(t^-)}\\mathbf{x}_t)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "h_t",
        "lambda(t)",
        "n",
        "t",
        "theta"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbf{h}_t$",
        "$\\mathbf{x}_t$",
        "$\\mathcal{h}_t$",
        "$f_{\\theta}(\\cdot)$",
        "$lambda(t|\\mathcal{h}_t)$",
        "$n$",
        "$t$",
        "$t_i$"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\mathbf{h}_t",
        "\\mathbf{x}_t",
        "lambda^*(t)",
        "t",
        "t_{n(t^-)}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.48550/arxiv.2006.06926",
        "10.5555/3294771.3294884",
        "authors",
        "deeplearningforpointprocessmodels",
        "doi",
        "https://arxiv.org/abs/2006.06926",
        "https://proceedings.neurips.cc/paper/2017/hash/5c45dbb5d0b0d0b0d0b0d0b0d0b0d0b0-abstract.html",
        "meih.eisnerj.m.",
        "neuralpointprocesses",
        "title",
        "url",
        "year",
        "zhouc.gaoj.wangh."
      ],
      "google/gemini-2.5-flash": [
        "10.48550/arxiv.1605.06234",
        "10.48550/arxiv.1705.08142",
        "10.48550/arxiv.2002.04944",
        "10.48550/arxiv.2005.09053"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1145/2939672.2939875",
        "10.48550/arxiv.2002.09291",
        "authors",
        "doi",
        "dun.daih.trivedir.upadhyayu.gomez-rodriguezm.songl.",
        "https://arxiv.org/abs/2002.09291",
        "https://doi.org/10.1145/2939672.2939875",
        "recurrentmarkedtemporalpointprocesses:embeddingeventhistorytovector",
        "title",
        "transformerhawkesprocess",
        "url",
        "year",
        "zhangq.lipania.kirnapo.yilmaze."
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Log-likelihood contribution -1.57",
      "google/gemini-2.5-flash": "The log-likelihood for this sequence with the given parameters is approximately $-6.3564$. In a real NPP, the parameters $w_0, w_1$ would be part of a larger neural network and learned through gradient descent to maximize this likelihood.",
      "deepseek/deepseek-r1-0528": "Higher intensity after recent goal (1.07 vs 0.85) reflecting increased scoring likelihood"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


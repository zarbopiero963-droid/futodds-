# 126 — Graph Neural Network (Message-Passing Neural Network — MPNN) for Match-Player-Referee Heterogeneous Graphs

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{MPNN update: }\\
\begin{aligned}
m_v^{(t+1)} &= \sum_{u\in\mathcal{N}(v)} M_{\phi}\big(h_v^{(t)}, h_u^{(t)}, e_{uv}\big) \\
h_v^{(t+1)} &= U_{\psi}\big(h_v^{(t)}, m_v^{(t+1)}\big)
\end{aligned}
\\
\text{Readout for graph-level prediction } y_G:\\
\hat{y}_G = R_{\rho}\Big( \{ h_v^{(T)} : v\in V\} \Big) = \sigma\Big( W_{r} \; \text{POOL}\big(\{h_v^{(T)}\}\big) + b_r\Big)

$$

## Derivation

We present a derivation from first principles for supervised learning on heterogeneous sports graphs (matches, players, referees, venues).\\
1) Represent the competition as a graph G=(V,E) with typed nodes and typed edges. Each node v has initial features x_v. We embed these to initial hidden states h_v^{(0)}=\Phi_{init}(x_v). \\
2) Message passing follows the universal approximation result for permutation-equivariant functions on sets (Zaheer et al., 2017) and the graph convolution framework (Gilmer et al., 2017): let messages from neighbor u->v be functions M_{\phi} of sender state, receiver state and edge attributes e_{uv}. Summation over neighbors yields a permutation-invariant aggregate m_v. \\
3) The update U_{\psi} composes prior state and incoming aggregate; for stability use a gated recurrent update (GRU) or residual MLP. Iterating T times spreads information across T-hop neighborhoods.\\
4) A graph-level readout R_{\rho} (sum/mean/attention pooling followed by MLP) yields predictions for match outcomes, scheduling impact, or referee bias.\\
Formal justification: for any target function f defined on labeled graphs that is continuous w.r.t. node permutation, there exists parameterizations \phi,\psi,\rho such that the MPNN approximates f arbitrarily well given sufficient capacity and number of message steps T equal at least to graph diameter for complete information flow. This follows from expressivity analyses (Xu et al., 2018) mapping MPNNs to Weisfeiler-Lehman tests.

## Variables

```json
[
  {
    "name": "G=(V,E)",
    "meaning": "graph of entities (nodes) and relations (edges)",
    "unit": "graph"
  },
  {
    "name": "v,u",
    "meaning": "nodes (players, matches, referees, venues)",
    "unit": "entity"
  },
  {
    "name": "\\mathcal{N}(v)",
    "meaning": "set of neighbors of node v",
    "unit": "set"
  },
  {
    "name": "x_v",
    "meaning": "input features of node v (e.g., player stats, match metadata)",
    "unit": "various (numeric vectors)"
  },
  {
    "name": "h_v^{(t)}",
    "meaning": "hidden state vector of node v at layer t",
    "unit": "R^{d}"
  },
  {
    "name": "e_{uv}",
    "meaning": "edge features for edge (u,v) (e.g., role, time difference)",
    "unit": "various"
  },
  {
    "name": "M_{\\phi}(•)",
    "meaning": "message function parameterized by \\phi (MLP)",
    "unit": "R^{d}\\to R^{d_m}"
  },
  {
    "name": "m_v^{(t)}",
    "meaning": "aggregated incoming message for v at step t",
    "unit": "R^{d_m}"
  },
  {
    "name": "U_{\\psi}(•)",
    "meaning": "update function parameterized by \\psi (MLP/GRU)",
    "unit": "R^{d+d_m}\\to R^{d}"
  },
  {
    "name": "R_{\\rho}(•)",
    "meaning": "readout function parameterized by \\rho",
    "unit": "prediction space"
  },
  {
    "name": "T",
    "meaning": "number of message-passing iterations (depth)",
    "unit": "integer"
  },
  {
    "name": "\\hat{y}_G",
    "meaning": "predicted target (e.g., match outcome probability)",
    "unit": "depends on task"
  }
]
```

## Theoretical algorithm

- 1. Construct heterogeneous graph G=(V,E) with node types {player, match, referee, venue} and typed edges (plays_in, officiates, teammate_of, competed_against).
- 2. Define raw input features x_v for every node and edge features e_{uv}. Normalize continuous features and one-hot/embedding for categorical features.
- 3. Initialize node hidden states: h_v^{(0)} = \Phi_{init}(x_v) using a linear layer or type-specific embedding.
- 4. For t = 0 to T-1: (a) For each directed edge (u,v) compute message m_{u\to v}^{(t)} = M_{\phi}(h_u^{(t)}, h_v^{(t)}, e_{uv}); (b) Aggregate incoming messages m_v^{(t+1)} = \text{AGG}_{u\in\mathcal{N}(v)} m_{u\to v}^{(t)} (sum/mean/attention); (c) Update h_v^{(t+1)} = U_{\psi}(h_v^{(t)}, m_v^{(t+1)}).
- 5. After T steps, compute readout: z_G = \text{POOL}(\{h_v^{(T)}\}_{v\in V}) followed by MLP R_{\rho} to produce \hat{y}_G.
- 6. Train by minimizing appropriate loss (cross-entropy for classification, MSE for regression) with respect to parameters \phi,\psi,\rho using stochastic optimization.
- 7. For interpretability, compute attention weights or gradient-based attributions on nodes/edges.

## Numeric examples

```json
[
  {
    "setup": "Small heterogeneous graph with 1 match node M, 22 player nodes P_i (11 per team), 1 referee R. Hidden dimension d=16, T=2, aggregator=sum. Initial embeddings h^{(0)}_v are 16-d vectors. Define M_{\\phi} as an MLP mapping R^{32+e}\\to R^{16}, U_{\\psi} as GRU cell mapping (h,m) to h'.",
    "steps": "1) Compute for each player P_i messages from match node and teammates: m_{P_i}^{(1)} = sum_{u in neighbors} M_{\\phi}(h_u^{(0)}, h_{P_i}^{(0)}, e_{u,P_i}). Suppose each M_{\\phi} returns vectors with Euclidean norm ~0.5; with 3 neighbors, aggregated m has norm ~1.5. 2) Update h_{P_i}^{(1)} = GRU(h_{P_i}^{(0)}, m_{P_i}^{(1)}). 3) Repeat for t=1 to 2. 4) Pool node features via sum across all nodes to z_G. 5) Readout MLP maps z_G to class logits and softmax yields predicted win/draw/loss probabilities.",
    "expected": "A calibrated softmax vector e.g. [0.62, 0.10, 0.28] if model parameters favor home-team advantage encoded in node features."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Semi-Supervised Classification with Graph Convolutional Networks", "authors": "Kipf, T. N., & Welling, M.", "year": 2017, "doi": "10.48550/arXiv.1609.02907", "url": "https://arxiv.org/abs/1609.02907", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Graph Attention Networks", "authors": "Veličković, P., et al.", "year": 2018, "doi": "10.48550/arXiv.1710.10903", "url": "https://arxiv.org/abs/1710.10903", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Comprehensive Survey on Graph Neural Networks", "authors": "Zhou, J., et al.", "year": 2020, "doi": "10.1109/TNNLS.2020.2978411", "url": "https://ieeexplore.ieee.org/document/9129678", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Neural Message Passing for Quantum Chemistry", "authors": "Justin Gilmer, Samuel S. Schoenholz, Patrick F. Riley, Oriol Vinyals, George E. Dahl", "year": 2017, "doi": "10.48550/arXiv.1704.01212", "url": "https://arxiv.org/abs/1704.01212", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "How Powerful are Graph Neural Networks?", "authors": "Keyulu Xu, Weihua Hu, Jure Leskovec, Stefanie Jegelka", "year": 2018, "doi": "10.48550/arXiv.1810.00826", "url": "https://arxiv.org/abs/1810.00826", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modeling Relational Data with Graph Convolutional Networks", "authors": "Michael Schlichtkrull et al.", "year": 2018, "doi": "10.48550/arXiv.1703.06103", "url": "https://arxiv.org/abs/1703.06103", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{MPNN update: }\\\\\n\\begin{aligned}\nm_v^{(t+1)} &= \\sum_{u\\in\\mathcal{N}(v)} M_{\\phi}\\big(h_v^{(t)}, h_u^{(t)}, e_{uv}\\big) \\\\\nh_v^{(t+1)} &= U_{\\psi}\\big(h_v^{(t)}, m_v^{(t+1)}\\big)\n\\end{aligned}\n\\\\\n\\text{Readout for graph-level prediction } y_G:\\\\\n\\hat{y}_G = R_{\\rho}\\Big( \\{ h_v^{(T)} : v\\in V\\} \\Big) = \\sigma\\Big( W_{r} \\; \\text{POOL}\\big(\\{h_v^{(T)}\\}\\big) + b_r\\Big)\n",
    "formula_name": "Graph Neural Network (Message-Passing Neural Network — MPNN) for Match-Player-Referee Heterogeneous Graphs"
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
      "qwen/qwen3.7-flash": "h_v^{(t+1)}=sigma(w^{(t)}\\cdot\\text{agg}_{u\\in\\mathcal{n}(v)}(\\phi_e(h_u^{(t)}h_v^{(t)}e_{uv}))+b^{(t)})",
      "openai/gpt-5-mini": "\\text{mpnnupdate:}\\\\\\begin{aligned}m_v^{(t+1)}&=sum_{u\\in\\mathcal{n}(v)}m_{\\phi}\\big(h_v^{(t)}h_u^{(t)}e_{uv}\\big)\\\\h_v^{(t+1)}&=u_{\\psi}\\big(h_v^{(t)}m_v^{(t+1)}\\big)\\end{aligned}\\\\\\text{readoutforgraph-levelprediction}y_g:\\\\\\hat{y}_g=r_{\\rho}\\big(\\{h_v^{(t)}:v\\inv\\}\\big)=sigma\\big(w_{r}\\\\text{pool}\\big(\\{h_v^{(t)}\\}\\big)+b_r\\big)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathcal{n}(v)",
        "e_{uv}",
        "h_v^{(t)}",
        "sigma",
        "w^{(t)}b^{(t)}"
      ],
      "openai/gpt-5-mini": [
        "\\hat{y}_g",
        "\\mathcal{n}(v)",
        "e_{uv}",
        "g=(ve)",
        "h_v^{(t)}",
        "m_v^{(t)}",
        "m_{\\phi}(•)",
        "r_{\\rho}(•)",
        "t",
        "u_{\\psi}(•)",
        "vu",
        "x_v"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1109/tnnls.2020.2978411",
        "10.48550/arxiv.1609.02907",
        "10.48550/arxiv.1710.10903"
      ],
      "openai/gpt-5-mini": [
        "10.48550/arxiv.1609.02907",
        "10.48550/arxiv.1703.06103",
        "10.48550/arxiv.1704.01212",
        "10.48550/arxiv.1710.10903",
        "10.48550/arxiv.1810.00826"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Without degree normalization or residual connections, all nodes collapse to zero vector after 1 layer. Adding symmetric normalization D^{-1/2}AD^{-1/2} preserves signal: m_1 = (h_2+h_3)/sqrt(2) ≈ [-0.707,-0.707], h_1'=[0,0] still collapses, demonstrating necessity of architectural safeguards.",
      "openai/gpt-5-mini": "A calibrated softmax vector e.g. [0.62, 0.10, 0.28] if model parameters favor home-team advantage encoded in node features."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


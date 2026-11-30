# AI02 — LSTM Networks

- Family: `SCIENTIFIC_COMPONENT`
- Category: Advanced Artificial Intelligence
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
\begin{aligned} f_t &= \sigma(W_f \cdot [h_{t-1}, x_t] + b_f) \\ i_t &= \sigma(W_i \cdot [h_{t-1}, x_t] + b_i) \\ \tilde{C}_t &= \tanh(W_C \cdot [h_{t-1}, x_t] + b_C) \\ C_t &= f_t \odot C_{t-1} + i_t \odot \tilde{C}_t \\ o_t &= \sigma(W_o \cdot [h_{t-1}, x_t] + b_o) \\ h_t &= o_t \odot \tanh(C_t) \end{aligned}
$$

## Derivation

1. \text{Input } x_t \text{ and previous hidden state } h_{t-1} \text{ are concatenated} \\ 2. \text{Compute forget gate } f_t \text{ to control memory retention} \\ 3. \text{Compute input gate } i_t \text{ and candidate memory } \tilde{C}_t \\ 4. \text{Update cell state: } C_t = f_t \odot C_{t-1} + i_t \odot \tilde{C}_t \\ 5. \text{Compute output gate } o_t \text{ to filter cell state} \\ 6. \text{Output hidden state: } h_t = o_t \odot \tanh(C_t)

## Variables

```json
[
  {
    "name": "x_t",
    "meaning": "Input vector at timestep t",
    "unit": "dimensionless"
  },
  {
    "name": "h_t",
    "meaning": "Hidden state vector",
    "unit": "dimensionless"
  },
  {
    "name": "C_t",
    "meaning": "Cell state vector",
    "unit": "dimensionless"
  },
  {
    "name": "f_t, i_t, o_t",
    "meaning": "Gate activation vectors",
    "unit": "dimensionless (sigmoid outputs)"
  }
]
```

## Theoretical algorithm

- 1. Initialize hidden state h_0 and cell state C_0
- 2. For each timestep t:
-    a. Concatenate h_{t-1} and x_t
-    b. Compute all gates (f_t, i_t, o_t) and candidate cell state
-    c. Update cell state C_t
-    d. Compute new hidden state h_t
- 3. Repeat for all timesteps in sequence
- 4. Use final h_t for prediction

## Numeric examples

```json
[
  {
    "setup": "x_t = [0.5]; h_{t-1} = [0.2]; C_{t-1} = [0.3]; W_f=W_i=W_o=W_C=[0.8]; b_f=b_i=b_o=b_C=0.1",
    "steps": "f_t = σ(0.8*[0.2,0.5] + 0.1) ≈ σ(0.66) ≈ 0.66; i_t ≈ 0.66; ÑC_t = tanh(0.66) ≈ 0.58; C_t = 0.66*0.3 + 0.66*0.58 ≈ 0.58; o_t ≈ 0.66; h_t = 0.66*tanh(0.58) ≈ 0.33",
    "expected": "h_t ≈ [0.33]"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Long Short-Term Memory", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hochreiter, S., Schmidhuber, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1162/neco.1997.9.8.1735", "doi": "10.1162/neco.1997.9.8.1735", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Learning to forget: Continual prediction with LSTM", "authors": ["Felix A. Gers", "Jürgen Schmidhuber", "Fred Cummins"], "year": 2000, "doi": "10.1162/089976600300015015", "url": "https://www.mitpressjournals.org/doi/abs/10.1162/089976600300015015", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Empirical Evaluation of Gated Recurrent Neural Networks on Sequence Modeling", "authors": ["Junyoung Chung", "Çağlar Gülçehre", "KyungHyun Cho", "Yoshua Bengio"], "year": 2014, "doi": "10.48550/arXiv.1412.3555", "url": "https://arxiv.org/abs/1412.3555", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Hochreiter & Schmidhuber", "doi": "", "status": "pending_verification"}
- {"title": "Learning to Forget: Continual Prediction with LSTM", "doi": "", "status": "pending_verification"}
- {"title": "Gers et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1049/cp:19991218", "doi": "10.1049/cp:19991218", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned}\nf_t &= \\sigma(W_f \\cdot [h_{t-1}, x_t] + b_f) \\quad \\text{(Forget Gate)} \\\\\ni_t &= \\sigma(W_i \\cdot [h_{t-1}, x_t] + b_i) \\quad \\text{(Input Gate)} \\\\\n\\tilde{C}_t &= \\tanh(W_C \\cdot [h_{t-1}, x_t] + b_C) \\quad \\text{(Candidate Cell State)} \\\\\nC_t &= f_t \\odot C_{t-1} + i_t \\odot \\tilde{C}_t \\quad \\text{(Cell State Update)} \\\\\no_t &= \\sigma(W_o \\cdot [h_{t-1}, x_t] + b_o) \\quad \\text{(Output Gate)} \\\\\nh_t &= o_t \\odot \\tanh(C_t) \\quad \\text{(Hidden State Update)}\n\\end{aligned}",
    "formula_name": "LSTM Networks"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\begin{aligned} f_t &= \\sigma(W_f \\cdot [h_{t-1}, x_t] + b_f) \\\\ i_t &= \\sigma(W_i \\cdot [h_{t-1}, x_t] + b_i) \\\\ \\tilde{C}_t &= \\tanh(W_C \\cdot [h_{t-1}, x_t] + b_C) \\\\ C_t &= f_t \\odot C_{t-1} + i_t \\odot \\tilde{C}_t \\\\ o_t &= \\sigma(W_o \\cdot [h_{t-1}, x_t] + b_o) \\\\ h_t &= o_t \\odot \\tanh(C_t) \\end{aligned}",
    "formula_name": "LSTM Networks"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}f_t&=sigma(w_f\\cdot[h_{t-1}x_t]+b_f)\\\\i_t&=sigma(w_i\\cdot[h_{t-1}x_t]+b_i)\\\\\\tilde{c}_t&=\\tanh(w_c\\cdot[h_{t-1}x_t]+b_c)\\\\c_t&=f_t*c_{t-1}+i_t*\\tilde{c}_t\\\\o_t&=sigma(w_o\\cdot[h_{t-1}x_t]+b_o)\\\\h_t&=o_t*\\tanh(c_t)\\end{aligned}",
      "google/gemini-2.5-flash": "\\begin{aligned}f_t&=sigma(w_f\\cdot[h_{t-1}x_t]+b_f)\\quad\\text{(forgetgate)}\\\\i_t&=sigma(w_i\\cdot[h_{t-1}x_t]+b_i)\\quad\\text{(inputgate)}\\\\\\tilde{c}_t&=\\tanh(w_c\\cdot[h_{t-1}x_t]+b_c)\\quad\\text{(candidatecellstate)}\\\\c_t&=f_t\\odotc_{t-1}+i_t\\odot\\tilde{c}_t\\quad\\text{(cellstateupdate)}\\\\o_t&=sigma(w_o\\cdot[h_{t-1}x_t]+b_o)\\quad\\text{(outputgate)}\\\\h_t&=o_t\\odot\\tanh(c_t)\\quad\\text{(hiddenstateupdate)}\\end{aligned}",
      "deepseek/deepseek-r1-0528": "\\begin{aligned}f_t&=sigma(w_f\\cdot[h_{t-1}x_t]+b_f)\\\\i_t&=sigma(w_i\\cdot[h_{t-1}x_t]+b_i)\\\\\\tilde{c}_t&=\\tanh(w_c\\cdot[h_{t-1}x_t]+b_c)\\\\c_t&=f_t\\odotc_{t-1}+i_t\\odot\\tilde{c}_t\\\\o_t&=sigma(w_o\\cdot[h_{t-1}x_t]+b_o)\\\\h_t&=o_t\\odot\\tanh(c_t)\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "c_t",
        "f_t",
        "h_t",
        "i_t",
        "o_t",
        "w_*b_*",
        "x_t"
      ],
      "google/gemini-2.5-flash": [
        "$[h_{t-1}x_t]$",
        "$\\odot$",
        "$\\tanh$",
        "$\\tilde{c}_t$",
        "$b_fb_ib_cb_o$",
        "$c_t$",
        "$f_t$",
        "$h_t$",
        "$i_t$",
        "$o_t$",
        "$sigma$",
        "$w_fw_iw_cw_o$",
        "$x_t$"
      ],
      "deepseek/deepseek-r1-0528": [
        "c_t",
        "f_ti_to_t",
        "h_t",
        "x_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1162/neco.1997.9.8.1735",
        "authors",
        "doi",
        "hochreiters.schmidhuberj.",
        "https://doi.org/10.1162/neco.1997.9.8.1735",
        "longshort-termmemory",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1162/089976600300015015",
        "10.1162/neco.1997.9.8.1735",
        "10.48550/arxiv.1412.3555"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1049/cp:19991218",
        "10.1162/neco.1997.9.8.1735",
        "authors",
        "doi",
        "gersetal.",
        "hochreiter&schmidhuber",
        "https://doi.org/10.1049/cp:19991218",
        "https://doi.org/10.1162/neco.1997.9.8.1735",
        "learningtoforget:continualpredictionwithlstm",
        "longshort-termmemory",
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
      "qwen/qwen3.7-flash": "Cell state halves due to forget gate; hidden state reflects attenuated cell state.",
      "google/gemini-2.5-flash": "The new cell state $C_t \\approx 0.652$ and new hidden state $h_t \\approx 0.423$.",
      "deepseek/deepseek-r1-0528": "h_t ≈ [0.33]"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


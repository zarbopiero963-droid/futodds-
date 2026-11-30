# 125 — Network Synergy Model

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{No documentary original formula has been identified for this slot. A candidate interpretation (INTERPRETATION_ONLY) is a weighted network: } G=(V,E,W),\; W_{ij}=S_{ij}\text{ on edges above threshold }\tau, \quad C_i=\frac{\sum_{j,k} W_{ij}W_{ik}W_{jk}}{\sum_{j\neq k} W_{ij}W_{ik}}.
$$

## Derivation

\text{If nodes are players and edges carry pairwise synergy from slot 124, a weighted graph is built by thresholding. The clustering-type coefficient } C_i \text{ (Onnela et al. generalisation of local clustering) measures triangle intensity around node } i. \text{ This is a documented graph-theoretic construct; its use as a 'synergy' index is interpretive.}

## Variables

```json
[
  {
    "name": "V",
    "meaning": "Set of players (nodes)",
    "unit": "count"
  },
  {
    "name": "W_{ij}",
    "meaning": "Edge weight from pairwise synergy",
    "unit": "dimensionless"
  },
  {
    "name": "tau",
    "meaning": "Threshold for retaining edges",
    "unit": "dimensionless"
  },
  {
    "name": "C_i",
    "meaning": "Weighted local clustering coefficient of node i",
    "unit": "dimensionless in [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Obtain the pairwise matrix S from slot 124.
- 2. Threshold to form weighted edges W_{ij}.
- 3. Compute weighted local clustering C_i for each node.
- 4. Aggregate network statistics (mean, variance) over nodes.

## Numeric examples

```json
[
  {
    "setup": "Triangle of weights W_12=W_13=W_23=0.6",
    "steps": "C_1 = (2*0.6^3)/(0.6*0.6*2) ... evaluated over ordered pairs j!=k gives C_1 = 0.6",
    "expected": "C_1 = 0.6 (illustrative)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Quantifying Soccer Players’ Contributions Using Network Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Huggins, L. H., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1088/1367-2630/aa7c2f", "doi": "10.1088/1367-2630/aa7c2f", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Intensity and coherence of motifs in weighted complex networks", "doi": "", "status": "pending_verification"}
- {"title": "Onnela, Saramäki, Kertész, Kaski, Kaski, Barabási", "doi": "", "status": "pending_verification"}
- {"title": "10.1103/PhysRevE.71.065103", "doi": "10.1103/PhysRevE.71.065103", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{No documentary original formula has been identified for this slot. A candidate interpretation (INTERPRETATION_ONLY) is a weighted network: } G=(V,E,W),\\; W_{ij}=S_{ij}\\text{ on edges above threshold }\\tau, \\quad C_i=\\frac{\\sum_{j,k} W_{ij}W_{ik}W_{jk}}{\\sum_{j\\neq k} W_{ij}W_{ik}}.",
    "formula_name": "Network Synergy Model"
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
      "qwen/qwen3.7-flash": "\\mathcal{s}_{ij}=frac{e[\\text{success}_{ij}]}{e[\\text{attempt}_{ij}]}\\cdot\\exp(-lambda\\cdotd_{ij})\\cdot\\phi(k_ik_j)",
      "anthropic/claude-haiku-5.5": "\\text{nodocumentaryoriginalformulahasbeenidentifiedforthisslot.acandidateinterpretation(interpretation_only)isaweightednetwork:}g=(vew)\\w_{ij}=s_{ij}\\text{onedgesabovethreshold}\\tau\\quadc_i=frac{sum_{jk}w_{ij}w_{ik}w_{jk}}{sum_{j\\neqk}w_{ij}w_{ik}}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "d_ij",
        "e[attempt_ij]",
        "e[success_ij]",
        "k_ik_j",
        "s_ij"
      ],
      "anthropic/claude-haiku-5.5": [
        "c_i",
        "tau",
        "v",
        "w_{ij}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1088/1367-2630/aa7c2f",
        "authors",
        "doi",
        "https://iopscience.iop.org/article/10.1088/1367-2630/aa7c2f",
        "hugginsl.h.etal.",
        "quantifyingsoccerplayers’contributionsusingnetworkanalysis",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1103/physreve.71.065103",
        "authors",
        "doi",
        "https://doi.org/10.1103/physreve.71.065103",
        "intensityandcoherenceofmotifsinweightedcomplexnetworks",
        "onnelasaramäkikertészkaskikaskibarabási",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "STANDARD_SCIENTIFIC",
      "anthropic/claude-haiku-5.5": "STILL_UNRESOLVED"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "0.44",
      "anthropic/claude-haiku-5.5": "C_1 = 0.6 (illustrative)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


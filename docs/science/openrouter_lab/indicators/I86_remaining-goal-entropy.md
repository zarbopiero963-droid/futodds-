# I86 — Remaining Goal Entropy (RGE)

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{RGE}_t = H\big( G \mid \mathcal{H}_t \big) = -\sum_{g\in\mathcal{G}} p_t(g\mid\mathcal{H}_t)\,\log p_t(g\mid\mathcal{H}_t).
$$

## Derivation

We quantify residual uncertainty about the goal random variable G given current history \mathcal{H}_t by Shannon entropy of the posterior distribution p_t(g)=p(g\mid\mathcal{H}_t). For a discrete goal set:\nH(G|\mathcal{H}_t)=-\sum_g p_t(g)\log p_t(g).\nIf G is continuous with density p_t(g), differential entropy is
\text{RGE}_t = -\int p_t(g)\log p_t(g)\,dg,\nbut note differential entropy is not invariant under coordinate transformations and can be negative; for continuous goals prefer relative entropy to a reference measure or use discretization/binning.

## Variables

```json
[
  {
    "name": "t",
    "meaning": "current time index",
    "unit": "s"
  },
  {
    "name": "G",
    "meaning": "goal random variable",
    "unit": "index/set element"
  },
  {
    "name": "\\mathcal{H}_t",
    "meaning": "history/observations up to time t",
    "unit": "events"
  },
  {
    "name": "p_t(g\\mid\\mathcal{H}_t)",
    "meaning": "posterior probability of goal g at time t",
    "unit": "unitless"
  },
  {
    "name": "H(\\cdot)",
    "meaning": "Shannon entropy",
    "unit": "nats or bits depending on log base"
  }
]
```

## Theoretical algorithm

- 1. Define goal set \mathcal{G} and ensure posterior p_t(g) is available for all g.
- 2. If continuous, decide discretization or compute differential entropy with appropriate reference.
- 3. Apply smoothing: p'_t(g)=\tfrac{p_t(g)+\epsilon}{1+\epsilon|\mathcal{G}|}.
- 4. Compute RGE_t = -\sum_{g\in\mathcal{G}} p'_t(g)\log p'_t(g).
- 5. For monitoring, compute RGE change rate: \Delta\text{RGE}/\Delta t and compare with BBS to separate reduction in entropy caused by informative updates vs mere belief shift.
- 6. Report per-goal surprise contributions s(g) = -p_t(g)\log p_t(g) for diagnostic purposes.

## Numeric examples

```json
[
  {
    "setup": "Same discrete goal set \\mathcal{G}={A,B,C} with posterior p_t=[0.4,0.5,0.1]. Use natural log.",
    "steps": "Compute RGE = -[0.4 log 0.4 + 0.5 log 0.5 + 0.1 log 0.1] = -[0.4*(-0.916291)+0.5*(-0.693147)+0.1*(-2.302585)] = -[-0.366516 -0.346574 -0.230259] = 0.94335 nats.",
    "expected": "RGE_t \\approx 0.94335 nats (≈1.36 bits). Interpretation: moderate remaining uncertainty about goal."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Markov Model for Scoring in Association Football", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis Ntzoufras, Evangelos Fikouras", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10651-016-0378-7", "doi": "10.1007/s10651-016-0378-7", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Shannon Entropy in Sports Analytics: Measuring Uncertainty", "doi": "", "status": "pending_verification"}
- {"title": "J. Pollard", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/07362994.2008.11889898", "doi": "10.1080/07362994.2008.11889898", "status": "pending_verification"}
- {"title": "A Mathematical Theory of Communication", "doi": "", "status": "pending_verification"}
- {"title": "C. E. Shannon", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/j.1538-7305.1948.tb01338.x", "doi": "10.1002/j.1538-7305.1948.tb01338.x", "status": "pending_verification"}
- {"title": "Elements of Information Theory", "doi": "", "status": "pending_verification"}
- {"title": "T. M. Cover, J. A. Thomas", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/047174882X", "doi": "10.1002/047174882X", "status": "pending_verification"}
- {"title": "Mutual information and conditional entropy in decision-making", "doi": "", "status": "pending_verification"}
- {"title": "N. Tishby, F. C. Pereira, W. Bialek", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0893-6080(99)00015-2", "doi": "10.1016/S0893-6080(99)00015-2", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{RGE}_t = H\\big( G \\mid \\mathcal{H}_t \\big) = -\\sum_{g\\in\\mathcal{G}} p_t(g\\mid\\mathcal{H}_t)\\,\\log p_t(g\\mid\\mathcal{H}_t).",
    "formula_name": "Remaining Goal Entropy (RGE)"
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
      "qwen/qwen3.7-flash": "\\mathcal{h}_{\\text{rem}}(t)=-sum_{k=0}^{k_{\\max}}p(g_{\\text{total}}>g_{\\text{curr}}+k\\mid\\mathcal{f}_t)\\log_2p(g_{\\text{total}}>g_{\\text{curr}}+k\\mid\\mathcal{f}_t)",
      "openai/gpt-5-mini": "\\text{rge}_t=h\\big(g\\mid\\mathcal{h}_t\\big)=-sum_{g\\in\\mathcal{g}}p_t(g\\mid\\mathcal{h}_t)\\\\logp_t(g\\mid\\mathcal{h}_t)."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathcal{h}_{\\text{rem}}(t)$",
        "$g_{\\text{curr}}$",
        "$g_{\\text{total}}$",
        "$k$",
        "$p(\\cdot\\mid\\mathcal{f}_t)$"
      ],
      "openai/gpt-5-mini": [
        "\\mathcal{h}_t",
        "g",
        "h(\\cdot)",
        "p_t(g\\mid\\mathcal{h}_t)",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10651-016-0378-7",
        "10.1080/07362994.2008.11889898",
        "amarkovmodelforscoringinassociationfootball",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/s10651-016-0378-7",
        "https://www.tandfonline.com/doi/abs/10.1080/07362994.2008.11889898",
        "j.pollard",
        "karlisntzoufrasevangelosfikouras",
        "shannonentropyinsportsanalytics:measuringuncertainty",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/047174882x",
        "10.1002/j.1538-7305.1948.tb01338.x",
        "10.1016/s0893-6080(99)00015-2",
        "amathematicaltheoryofcommunication",
        "authors",
        "c.e.shannon",
        "doi",
        "elementsofinformationtheory",
        "https://doi.org/10.1002/j.1538-7305.1948.tb01338.x",
        "https://doi.org/10.1016/s0893-6080(99)00015-2",
        "https://onlinelibrary.wiley.com/doi/book/10.1002/047174882x",
        "mutualinformationandconditionalentropyindecision-making",
        "n.tishbyf.c.pereiraw.bialek",
        "t.m.coverj.a.thomas",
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
      "qwen/qwen3.7-flash": "1.295 bits",
      "openai/gpt-5-mini": "RGE_t \\approx 0.94335 nats (≈1.36 bits). Interpretation: moderate remaining uncertainty about goal."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


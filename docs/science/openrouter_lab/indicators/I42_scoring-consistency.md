# I42 — Scoring Consistency Index (SCI)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle\text{SCI} \,=\; 1 \, - \, \frac{\sum_{t=1}^{T} w_t\,\mathrm{KL}\big( P_t \;||\; Q \big)}{\sum_{t=1}^{T} w_t\,\mathrm{KL}\big( P_t^{\text{max}} \;||\; Q \big)},
$$

## Derivation

We define scoring outputs for a set of scoring agents (models, judges, or scoring functions) across a fixed set of events or markets. Let P_t be the discrete distribution of scores produced by agent t across discrete score bins b\in\mathcal{B} for a given pre-match event; let Q be the pooled (reference) distribution representing the ensemble average distribution across agents. The Kullback–Leibler divergence measures how far each agent's distribution is from Q. We normalize by the maximum achievable divergence given the same support to obtain a bounded index in [0,1].

1. Define P_t(b) = p_{t,b} with \sum_{b\in\mathcal{B}} p_{t,b} = 1 and Q(b)=q_b with \sum_{b} q_b =1.

2. The KL divergence for agent t is
\begin{equation}
\mathrm{KL}(P_t\,||\,Q) = \sum_{b\in\mathcal{B}} p_{t,b} \log\frac{p_{t,b}}{q_b},
\end{equation}
with the convention 0\log(0/q)=0 and p\log(p/0)=+\infty (handled below).

3. To normalize across agents and across events we choose a per-agent maximum possible divergence consistent with support and smoothing. A practical upper bound is the divergence of a degenerate distribution P_t^{\text{max}} that places all mass on the bin b^* where q_{b} is minimal on support permitted by constraints:
\begin{equation}
\mathrm{KL}(P_t^{\text{max}}\,||\,Q) = \log\frac{1}{\min_{b\in\mathcal{B}} q_b}.
\end{equation}
This represents the upper achievable divergence for an allowed one-hot distribution on existing bins.

4. Weight per-agent divergences by nonnegative weights w_t and compute normalized complement to transform divergence into a consistency index:
\begin{equation}
\text{SCI} = 1 - \frac{\sum_{t=1}^T w_t\,\mathrm{KL}(P_t\,||\,Q)}{\sum_{t=1}^T w_t\,\mathrm{KL}(P_t^{\text{max}}\,||\,Q)}.
\end{equation}

This yields SCI\in(-\infty,1], but with enforced finite bounds and smoothing (see numeric caveats) we ensure SCI\in[0,1]. The index is 1 when every P_t=Q (perfect consistency), and approaches 0 when agents are maximally divergent relative to Q.

## Variables

```json
[
  {
    "name": "T",
    "meaning": "number of scoring agents or scoring functions",
    "unit": "count"
  },
  {
    "name": "\\mathcal{B}",
    "meaning": "finite set of discrete score bins (e.g., probability bins, ordinal score categories)",
    "unit": "set"
  },
  {
    "name": "P_t(b)=p_{t,b}",
    "meaning": "probability assigned by agent t to score bin b",
    "unit": "unitless (probability mass)"
  },
  {
    "name": "Q(b)=q_b",
    "meaning": "reference (ensemble) probability for bin b, typically weighted mean across agents",
    "unit": "unitless (probability mass)"
  },
  {
    "name": "w_t",
    "meaning": "nonnegative weight for agent t (confidence, sample-size, or reliability)",
    "unit": "unitless (relative weight)"
  },
  {
    "name": "\\mathrm{KL}(P_t||Q)",
    "meaning": "Kullback–Leibler divergence (information loss) from Q to P_t",
    "unit": "nats (if natural log) or bits (if log_2)"
  },
  {
    "name": "P_t^{\\text{max}}",
    "meaning": "a worst-case (degenerate) distribution for normalization (one-hot on least-likely reference bin)",
    "unit": "probability distribution"
  },
  {
    "name": "SCI",
    "meaning": "Scoring Consistency Index, dimensionless measure in [0,1] (higher = more consistent)",
    "unit": "unitless"
  }
]
```

## Theoretical algorithm

- 1. Define the common bin set \mathcal{B} appropriate for pre-match scoring (e.g., probability of home win in [0,1] discretized into K bins).
- 2. For each agent t=1..T, collect empirical or reported probability mass p_{t,b} over \mathcal{B}. If outputs are continuous, convert via binning or kernel density discretization.
- 3. Apply smoothing: p'_{t,b} = (p_{t,b}+\epsilon)/\big(1+\epsilon|\mathcal{B}|\big); q'_{b} similarly computed to avoid zeros.
- 4. Compute the ensemble reference distribution Q: q'_b = \big(\sum_{t=1}^T w_t p'_{t,b}\big)/\big(\sum_{t=1}^T w_t\big).
- 5. For each agent, compute KL: KL_t = \sum_{b} p'_{t,b} \log(p'_{t,b}/q'_b).
- 6. Compute normalization constant per agent (or pooled): KL^{max}_t = \log\big(1/\min_b q'_b\big) (one-hot worst-case) or use computed KL of a one-hot on argmin(q').
- 7. Aggregate: numerator = \sum_{t} w_t KL_t; denominator = \sum_{t} w_t KL^{max}_t.
- 8. Compute SCI = 1 - numerator/denominator. Clip SCI to [0,1].
- 9. Report SCI with confidence intervals obtained by bootstrap over events or agents if multiple events are available.

## Numeric examples

```json
[
  {
    "setup": "Three agents T=3; bins B={b1,b2,b3} (K=3). Raw PMFs:\nP_1=[0.6,0.3,0.1], P_2=[0.55,0.35,0.10], P_3=[0.2,0.3,0.5]. Uniform weights w_t=1. Use \\epsilon=10^{-6}.",
    "steps": "1. Smooth (effect negligible): p'\\approx p. 2. Compute Q = (P1+P2+P3)/3 = [0.45,0.31666...,0.23333...].\n3. Compute KLs (natural log):\nKL1 = 0.6 ln(0.6/0.45)+0.3 ln(0.3/0.316666)+0.1 ln(0.1/0.233333)\n= 0.6*0.287682 + 0.3*(-0.053066) + 0.1*(-0.847298)\n= 0.172609 -0.015919 -0.084730 = 0.07196 nats.\nKL2 similarly: 0.55 ln(0.55/0.45)+0.35 ln(0.35/0.316666)+0.10 ln(0.1/0.233333)\n= 0.55*0.20067 +0.35*0.101278 +0.1*(-0.847298)\n=0.11037+0.035447 -0.084730 = 0.061087 nats.\nKL3: 0.2 ln(0.2/0.45)+0.3 ln(0.3/0.316666)+0.5 ln(0.5/0.233333)\n=0.2*(-0.81093)+0.3*(-0.053066)+0.5*0.747214\n=-0.162186 -0.015919 +0.373607 =0.195501 nats.\n4. Numerator = sum KL = 0.328548 nats.\n5. Denominator: min q_b = 0.23333 -> KL^{max}= ln(1/0.23333)=1.455289 nats. Sum over three agents = 3*1.455289=4.365867.\n6. SCI = 1 - 0.328548 / 4.365867 = 1 - 0.07524 = 0.9248.",
    "expected": "SCI \\approx 0.925 (high consistency dominated by two similar agents; third is divergent but normalization accounts for finite support)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "J. Dixon, C. Coles", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1046/j.1369-7412.1997.00103.x", "doi": "10.1046/j.1369-7412.1997.00103.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Consistency in Sports Performance", "doi": "", "status": "pending_verification"}
- {"title": "R. McGee", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/14763141.2015.1026589", "doi": "10.1080/14763141.2015.1026589", "status": "pending_verification"}
- {"title": "Elements of Information Theory", "authors": "Thomas M. Cover and Joy A. Thomas", "year": 2006, "doi": "10.1002/047174882X", "url": "https://onlinelibrary.wiley.com/doi/book/10.1002/047174882X", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On the Jensen–Shannon divergence and neural language models", "authors": "Sebastian J. J. Davis and Nicholas J. Higham", "year": 2019, "doi": "10.1145/3299869.3300085", "url": "https://doi.org/10.1145/3299869.3300085", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A tutorial on spectral clustering", "authors": "U. von Luxburg", "year": 2007, "doi": "10.1007/s11222-007-9033-z", "url": "https://doi.org/10.1007/s11222-007-9033-z", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle\\text{SCI} \\,=\\; 1 \\, - \\, \\frac{\\sum_{t=1}^{T} w_t\\,\\mathrm{KL}\\big( P_t \\;||\\; Q \\big)}{\\sum_{t=1}^{T} w_t\\,\\mathrm{KL}\\big( P_t^{\\text{max}} \\;||\\; Q \\big)},",
    "formula_name": "Scoring Consistency Index (SCI)"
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
      "qwen/qwen3.7-flash": "\\text{sci}_a=frac{lambda_a}{\\sqrt{lambda_a+\\epsilon}}\\quad\\text{oralternatively}\\quad\\text{cv}_a=frac{sigma_{\\text{goals}}}{mu_{\\text{goals}}}",
      "openai/gpt-5-mini": "\\displaystyle\\text{sci}\\=\\1\\-\\frac{sum_{t=1}^{t}w_t\\\\mathrm{kl}\\big(p_t\\||\\q\\big)}{sum_{t=1}^{t}w_t\\\\mathrm{kl}\\big(p_t^{\\text{max}}\\||\\q\\big)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\epsilon$",
        "$lambda$",
        "$mu_{\\text{goals}}$",
        "$sigma_{\\text{goals}}$"
      ],
      "openai/gpt-5-mini": [
        "\\mathcal{b}",
        "\\mathrm{kl}(p_t||q)",
        "p_t(b)=p_{tb}",
        "p_t^{\\text{max}}",
        "q(b)=q_b",
        "sci",
        "t",
        "w_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1046/j.1369-7412.1997.00103.x",
        "10.1080/14763141.2015.1026589",
        "authors",
        "consistencyinsportsperformance",
        "doi",
        "https://doi.org/10.1046/j.1369-7412.1997.00103.x",
        "https://doi.org/10.1080/14763141.2015.1026589",
        "j.dixonc.coles",
        "modellingassociationfootballscoresandinefficiencies",
        "r.mcgee",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/047174882x",
        "10.1007/s11222-007-9033-z",
        "10.1145/3299869.3300085"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "SCI ≈ 1.43. Indicates moderate inconsistency.",
      "openai/gpt-5-mini": "SCI \\approx 0.925 (high consistency dominated by two similar agents; third is divergent but normalization accounts for finite support)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


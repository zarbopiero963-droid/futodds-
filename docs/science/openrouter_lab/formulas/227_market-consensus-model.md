# 227 — Market Consensus Model (theoretical formulation via logarithmic opinion pooling and overround-adjusted weighted consensus)

- Family: `MATH_CALCULATION`
- Category: Analisi matematica delle quote
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{Books } b=1,\dots,B \text{ with weights } w_b\ge0,\ \sum_b w_b=1;\ \text{fair probabilities } \hat p_{i,b} \text{ from margin removal.}\\ \text{Linear pool: } \bar p_i^{\text{lin}}=\sum_{b=1}^{B} w_b\,\hat p_{i,b}.\\ \text{Logarithmic pool (normalised): } \bar p_i^{\log}=\frac{\prod_b \hat p_{i,b}^{\,w_b}}{\sum_{j}\prod_b \hat p_{j,b}^{\,w_b}}.\\ \text{Consensus disagreement: } D=\frac{1}{k}\sum_{i=1}^{k}\sum_{b=1}^{B} w_b\,\bigl(\hat p_{i,b}-\bar p_i\bigr)^2.
$$

## Derivation

1. Each book provides a fair distribution \hat p_{\cdot,b} on the k-outcome simplex after margin removal (Slot 226 step 3).
2. A linear opinion pool is the mixture of the B distributions with weights w_b; it preserves \sum_i \bar p_i=1 automatically.
3. The logarithmic pool multiplies component probabilities with exponents w_b and renormalises; it is externally Bayesian (Genest & Zidek 1986) and sharpens the consensus where books agree.
4. Weights may be set by inverse variance, by historical log-loss scores, or by volume. Choosing w_b proportional to exp(-\lambda \cdot \text{log-loss}_b) yields an exponentially weighted pool.
5. Disagreement D is the weighted within-outcome variance of the fair probabilities, a natural measure of market uncertainty complementary to the CV of Slot 226.

## Variables

```json
[
  {
    "name": "w_b",
    "meaning": "weight of bookmaker b in the pool",
    "unit": "dimensionless, sum to 1"
  },
  {
    "name": "\\hat p_{i,b}",
    "meaning": "margin-free probability of outcome i from book b",
    "unit": "probability"
  },
  {
    "name": "\\bar p_i",
    "meaning": "consensus probability for outcome i",
    "unit": "probability"
  },
  {
    "name": "D",
    "meaning": "weighted average squared disagreement",
    "unit": "probability squared"
  },
  {
    "name": "k",
    "meaning": "number of outcomes",
    "unit": "count"
  },
  {
    "name": "\\lambda",
    "meaning": "sensitivity of weights to historical loss",
    "unit": "per unit log-loss"
  }
]
```

## Theoretical algorithm

- 1. Obtain margin-free fair probabilities \hat p_{i,b} for every book.
- 2. Assign weights w_b via uniform, inverse-variance, or exponential log-loss rule; normalise to sum 1.
- 3. Compute \bar p_i^{\text{lin}} or \bar p_i^{\log} for each outcome.
- 4. Compute disagreement D as the weighted squared deviation from the pooled consensus.
- 5. Report \bar p_i together with D as the consensus benchmark for Slot 226's q_i.

## Numeric examples

```json
[
  {
    "setup": "Two books, outcome probabilities (0.50,0.30,0.20) and (0.46,0.32,0.22); equal weights w=(0.5,0.5).",
    "steps": "Linear pool: \\bar p=(0.48,0.31,0.21). Disagreement for outcome 1: 0.5(0.50−0.48)^2+0.5(0.46−0.48)^2=0.0004; total D over outcomes ≈ 0.0002.",
    "expected": "Consensus (0.48,0.31,0.21), low dispersion D≈0.0002, indicating strong agreement between the two books."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Prediction Markets: Theory and Practice", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Wolfers, J.", "doi": "", "status": "pending_verification"}
- {"title": "Zitzewitz, E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1257/0002828042002758", "doi": "10.1257/0002828042002758", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Combining Probability Distributions: A Critique and an Annotated Bibliography", "doi": "", "status": "pending_verification"}
- {"title": "Genest, C.; Zidek, J. V.", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/ss/1177013825", "doi": "10.1214/ss/1177013825", "status": "pending_verification"}
- {"title": "Efficiency of Betting Markets", "doi": "", "status": "pending_verification"}
- {"title": "Vaughan Williams, L. (ed.)", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Model Averaging: A Tutorial", "doi": "", "status": "pending_verification"}
- {"title": "Hoeting, J. A.; Madigan, D.; Raftery, A. E.; Volinsky, C. T.", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/ss/1009212519", "doi": "10.1214/ss/1009212519", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Books } b=1,\\dots,B \\text{ with weights } w_b\\ge0,\\ \\sum_b w_b=1;\\ \\text{fair probabilities } \\hat p_{i,b} \\text{ from margin removal.}\\\\ \\text{Linear pool: } \\bar p_i^{\\text{lin}}=\\sum_{b=1}^{B} w_b\\,\\hat p_{i,b}.\\\\ \\text{Logarithmic pool (normalised): } \\bar p_i^{\\log}=\\frac{\\prod_b \\hat p_{i,b}^{\\,w_b}}{\\sum_{j}\\prod_b \\hat p_{j,b}^{\\,w_b}}.\\\\ \\text{Consensus disagreement: } D=\\frac{1}{k}\\sum_{i=1}^{k}\\sum_{b=1}^{B} w_b\\,\\bigl(\\hat p_{i,b}-\\bar p_i\\bigr)^2.",
    "formula_name": "Market Consensus Model (theoretical formulation via logarithmic opinion pooling and overround-adjusted weighted consensus)"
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
      "qwen/qwen3.7-flash": "p_i^{\\text{consensus}}=frac{sum_{j=1}^{n}w_j\\cdot(frac{1}{o_{ij}})}{sum_{k=1}^{m}sum_{j=1}^{n}w_j\\cdot(frac{1}{o_{kj}})}",
      "anthropic/claude-haiku-5.5": "\\text{books}b=1\\dotsb\\text{withweights}w_b\\ge0\\sum_bw_b=1\\\\text{fairprobabilities}\\hatp_{ib}\\text{frommarginremoval.}\\\\\\text{linearpool:}\\barp_i^{\\text{lin}}=sum_{b=1}^{b}w_b\\\\hatp_{ib}.\\\\\\text{logarithmicpool(normalised):}\\barp_i^{\\log}=frac{\\prod_b\\hatp_{ib}^{\\w_b}}{sum_{j}\\prod_b\\hatp_{jb}^{\\w_b}}.\\\\\\text{consensusdisagreement:}d=frac{1}{k}sum_{i=1}^{k}sum_{b=1}^{b}w_b\\\\bigl(\\hatp_{ib}-\\barp_i\\bigr)^2."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "m",
        "n",
        "o_{ij}",
        "p_i^{\\text{consensus}}",
        "w_j"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\barp_i",
        "\\hatp_{ib}",
        "d",
        "k",
        "lambda",
        "w_b"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1257/0002828042002758",
        "authors",
        "doi",
        "https://www.aeaweb.org/articles?id=10.1257/0002828042002758",
        "predictionmarkets:theoryandpractice",
        "title",
        "url",
        "wolfersj.",
        "year",
        "zitzewitze."
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1214/ss/1009212519",
        "10.1214/ss/1177013825",
        "authors",
        "bayesianmodelaveraging:atutorial",
        "combiningprobabilitydistributions:acritiqueandanannotatedbibliography",
        "doi",
        "efficiencyofbettingmarkets",
        "genestc.zidekj.v.",
        "hoetingj.a.madigand.rafterya.e.volinskyc.t.",
        "https://doi.org/10.1214/ss/1009212519",
        "https://doi.org/10.1214/ss/1177013825",
        "title",
        "url",
        "vaughanwilliamsl.(ed.)",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Consensus Probabilities: [0.580, 0.420]",
      "anthropic/claude-haiku-5.5": "Consensus (0.48,0.31,0.21), low dispersion D≈0.0002, indicating strong agreement between the two books."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# QR03 — Kullback-Leibler Divergence for Implied Probability Discrepancy

- Family: `SCIENTIFIC_COMPONENT`
- Category: Quantitative Research
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
D_{KL}(P \parallel Q) = \sum_{i=1}^{n} P(o_i) \ln \left( \frac{P(o_i)}{Q(o_i)} \right)
$$

## Derivation

Derived from Shannon entropy: \\ 1. \text{Shannon entropy: } H(P) = -\sum P(o_i) \ln P(o_i) \\ 2. \text{Cross-entropy: } H(P,Q) = -\sum P(o_i) \ln Q(o_i) \\ 3. \text{KL divergence: } D_{KL}(P \parallel Q) = H(P,Q) - H(P) \\ \text{Quantifies information loss when } Q \text{ approximates true distribution } P.

## Variables

```json
[
  {
    "name": "P(o_i)",
    "meaning": "Reference probability of outcome i",
    "unit": "dimensionless"
  },
  {
    "name": "Q(o_i)",
    "meaning": "Implied probability from bookmaker odds for outcome i",
    "unit": "dimensionless"
  },
  {
    "name": "n",
    "meaning": "Number of mutually exclusive outcomes",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Collect decimal odds {d_i} from k bookmakers for n outcomes
- 2. Compute implied probabilities: q_i^j = 1 / d_i^j for bookmaker j
- 3. Adjust for overround: Q^j(o_i) = q_i^j / \sum_{i=1}^n q_i^j
- 4. Establish reference P(o_i) via model consensus or market average
- 5. Compute D_{KL}(P \parallel Q^j) for each bookmaker j
- 6. Identify arbitrage candidates where D_{KL} > threshold γ

## Numeric examples

```json
[
  {
    "setup": "Tennis match: P(win) = 0.65, P(loss) = 0.35. Bookmaker odds: Win @1.72, Loss @2.25",
    "steps": "Q(win) = 1/1.72 ≈ 0.5814, Q(loss) = 1/2.25 ≈ 0.4444 → Normalized: Q(win) = 0.5814/(0.5814+0.4444) ≈ 0.567, Q(loss) ≈ 0.433 → D_{KL} = 0.65*ln(0.65/0.567) + 0.35*ln(0.35/0.433) ≈ 0.65*(-0.136) + 0.35*(-0.212) ≈ 0.0167 nats",
    "expected": "0.0167 nats (indicates pricing discrepancy)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Mathematical Theory of Communication", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Shannon, C. E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/j.1538-7305.1948.tb01338.x", "doi": "10.1002/j.1538-7305.1948.tb01338.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/1056402", "doi": "", "status": "pending_verification"}
- {"title": "Deep Learning", "doi": "", "status": "pending_verification"}
- {"title": "Goodfellow, I., Bengio, Y., & Courville, A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-94748-4", "doi": "10.1007/978-3-319-94748-4", "status": "pending_verification"}
- {"title": "https://www.deeplearningbook.org/", "doi": "", "status": "pending_verification"}
- {"title": "Claude E. Shannon", "doi": "", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/6773024", "doi": "", "status": "pending_verification"}
- {"title": "Elements of Information Theory", "doi": "", "status": "pending_verification"}
- {"title": "Thomas M. Cover, Joy A. Thomas", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/047174882X", "doi": "10.1002/047174882X", "status": "pending_verification"}
- {"title": "Cover, T.M., Thomas, J.A.", "doi": "", "status": "pending_verification"}
- {"title": "On Information and Sufficiency", "doi": "", "status": "pending_verification"}
- {"title": "Kullback, S., Leibler, R.A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/aoms/1177729694", "doi": "10.1214/aoms/1177729694", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned}\nH(X) &= -\\sum_{x \\in \\mathcal{X}} P(x) \\log_b P(x) \\quad \\text{(Shannon Entropy)}\nI(X;Y) &= \\sum_{x \\in \\mathcal{X}} \\sum_{y \\in \\mathcal{Y}} P(x,y) \\log_b \\left( \\frac{P(x,y)}{P(x)P(y)} \\right) \\quad \\text{(Mutual Information)}\n\\end{aligned}",
    "formula_name": "Information Theory Engine (Shannon Entropy and Mutual Information)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "D_{KL}(P \\parallel Q) = \\sum_{i=1}^{n} P(o_i) \\ln \\left( \\frac{P(o_i)}{Q(o_i)} \\right)",
    "formula_name": "Kullback-Leibler Divergence for Implied Probability Discrepancy"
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
      "qwen/qwen3.7-flash": "\\mathcal{h}(pq)=-sum_{i=1}^{c}p(i)\\log(q(i))",
      "google/gemini-2.5-flash": "\\begin{aligned}h(x)&=-sum_{x\\in\\mathcal{x}}p(x)\\log_bp(x)\\quad\\text{(shannonentropy)}i(xy)&=sum_{x\\in\\mathcal{x}}sum_{y\\in\\mathcal{y}}p(xy)\\log_b(frac{p(xy)}{p(x)p(y)})\\quad\\text{(mutualinformation)}\\end{aligned}",
      "deepseek/deepseek-r1-0528": "d_{kl}(p\\parallelq)=sum_{i=1}^{n}p(o_i)\\ln(frac{p(o_i)}{q(o_i)})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$c$",
        "$p(i)$",
        "$q(i)$",
        "$y$"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathcal{x}$",
        "$\\mathcal{y}$",
        "$h(x)$",
        "$i(xy)$",
        "$p(x)$",
        "$p(xy)$"
      ],
      "deepseek/deepseek-r1-0528": [
        "n",
        "p(o_i)",
        "q(o_i)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/j.1538-7305.1948.tb01338.x",
        "10.1007/978-3-319-94748-4",
        "amathematicaltheoryofcommunication",
        "authors",
        "deeplearning",
        "doi",
        "goodfellowi.bengioy.&courvillea.",
        "https://ieeexplore.ieee.org/document/1056402",
        "https://www.deeplearningbook.org/",
        "shannonc.e.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1002/047174882x",
        "10.1002/j.1538-7305.1948.tb01338.x",
        "amathematicaltheoryofcommunication",
        "authors",
        "claudee.shannon",
        "doi",
        "elementsofinformationtheory",
        "https://ieeexplore.ieee.org/document/6773024",
        "https://onlinelibrary.wiley.com/doi/book/10.1002/047174882x",
        "thomasm.coverjoya.thomas",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1002/047174882x",
        "10.1214/aoms/1177729694",
        "authors",
        "covert.m.thomasj.a.",
        "doi",
        "elementsofinformationtheory",
        "https://doi.org/10.1002/047174882x",
        "https://doi.org/10.1214/aoms/1177729694",
        "kullbacks.leiblerr.a.",
        "oninformationandsufficiency",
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
      "qwen/qwen3.7-flash": "Loss value of approximately 0.223 nats.",
      "google/gemini-2.5-flash": "The mutual information $I(X;Y) = 0.2947$ bits. This means that knowing Player A's injury status reduces the uncertainty about the match outcome by approximately 0.2947 bits. Since $H(X)=1.4408$ bits, this represents a significant reduction in uncertainty, indicating a strong relationship between Player A's status and the match outcome.",
      "deepseek/deepseek-r1-0528": "0.0167 nats (indicates pricing discrepancy)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


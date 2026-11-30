# 326 — Probability-to-Fair-Odds Transform

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{For a mutually exclusive, exhaustive outcome set } \{1,\dots,K\} \text{ with model probabilities } p_k,\ \sum_k p_k = 1,\ p_k>0: \quad O_k^{\text{fair}} = \frac{1}{p_k}, \qquad \text{and with overround-free normalisation } \hat p_k = \frac{p_k}{\sum_j p_j}.\\ \text{Implied margin-free decimal odds: } O_k = \frac{1}{\hat p_k}. \\ \text{Logit-to-odds (binary): } O_1 = \frac{1}{p},\quad O_2 = \frac{1}{1-p}. \\ \text{Power (Shin-type) de-vigging: } p_k = o_k^{-1}\Big/\sum_j o_j^{-1} \text{ (proportional);}\quad \text{Shin: solve } \sum_k \big(\sqrt{z^2+4(1-z)\,\pi_k^{\,2}/o_k}\,-\,z\big)/(2(1-z))=1 \text{ for } z.
$$

## Derivation

Start from the definition of fair odds as the reciprocal of the probability of an event (expected-value neutrality: stake S, payout O S with prob p gives E[P&L]=pOS - S = 0 \Rightarrow O=1/p). For a complete partition, \sum_k p_k=1 must hold; a model output vector that does not sum to 1 is first projected onto the simplex by normalisation \hat p_k=p_k/\sum_j p_j, which is the unique scale-equivariant choice preserving ratios p_k/p_l. The overround of a bookmaker book with quoted decimal odds o_k is \Omega=\sum_k 1/o_k - 1; proportional de-vigging sets \hat p_k=(1/o_k)/(1+\Omega), recovering fair odds O_k=(1+\Omega)o_k. Shin's model assumes a fraction z of insider money, giving the closed form above; it corrects the favourite-longshot bias that proportional scaling does not.

## Variables

```json
[
  {
    "name": "p_k",
    "meaning": "model/raw probability of outcome k",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "\\hat p_k",
    "meaning": "normalised probability on the simplex",
    "unit": "dimensionless"
  },
  {
    "name": "O_k^{fair}",
    "meaning": "fair decimal odds for outcome k",
    "unit": "decimal multiplier (≥1)"
  },
  {
    "name": "o_k",
    "meaning": "quoted bookmaker decimal odds",
    "unit": "decimal multiplier"
  },
  {
    "name": "\\Omega",
    "meaning": "overround (bookmaker margin)",
    "unit": "dimensionless"
  },
  {
    "name": "z",
    "meaning": "Shin insider-trading parameter",
    "unit": "dimensionless in [0,1)"
  }
]
```

## Theoretical algorithm

- 1. Verify p_k in (0,1) and collect the vector p.
- 2. Compute S=\sum_k p_k; if |S-1| exceeds tolerance, normalise to \hat p_k=p_k/S.
- 3. For each k, compute O_k^{fair}=1/\hat p_k.
- 4. If converting quoted odds, compute \Omega=\sum_k 1/o_k-1 and apply proportional or Shin de-vigging.
- 5. Round outputs and verify \sum_k 1/O_k^{fair}=1 within numerical tolerance.

## Numeric examples

```json
[
  {
    "setup": "Three-way outcome with model probabilities p=(0.50, 0.30, 0.25), sum S=1.05 (overround-like excess).",
    "steps": "\\hat p=(0.4762, 0.2857, 0.2381); O^{fair}=(1/0.4762, 1/0.2857, 1/0.2381)=(2.100, 3.500, 4.200).",
    "expected": "Fair odds (2.10, 3.50, 4.20); check \\sum 1/O=1.000."
  },
  {
    "setup": "Quoted odds o=(2.00, 3.60, 4.00), so \\sum 1/o=0.5+0.2778+0.25=1.0278, \\Omega=0.0278.",
    "steps": "Proportional: \\hat p_k=(1/o_k)/1.0278 gives (0.4865, 0.2703, 0.2432); O^{fair}=(2.056, 3.700, 4.111).",
    "expected": "De-vigged fair odds approximately (2.06, 3.70, 4.11)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Mathematics of Gambling", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Griffiths, D.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/S0269964819000123", "doi": "10.1017/S0269964819000123", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Fixed odds betting and the favourite-longshot bias", "doi": "", "status": "pending_verification"}
- {"title": "Shin, H.S.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2234398", "doi": "10.2307/2234398", "status": "pending_verification"}
- {"title": "Measuring the impact of market efficiency on odds", "doi": "", "status": "pending_verification"}
- {"title": "Cain, M., Law, D., Peel, D.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9485.00149", "doi": "10.1111/1467-9485.00149", "status": "pending_verification"}
- {"title": "Prediction Markets", "doi": "", "status": "pending_verification"}
- {"title": "Wolfers, J., Zitzewitz, E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1257/0895330042162430", "doi": "10.1257/0895330042162430", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{For a mutually exclusive, exhaustive outcome set } \\{1,\\dots,K\\} \\text{ with model probabilities } p_k,\\ \\sum_k p_k = 1,\\ p_k>0: \\quad O_k^{\\text{fair}} = \\frac{1}{p_k}, \\qquad \\text{and with overround-free normalisation } \\hat p_k = \\frac{p_k}{\\sum_j p_j}.\\\\ \\text{Implied margin-free decimal odds: } O_k = \\frac{1}{\\hat p_k}. \\\\ \\text{Logit-to-odds (binary): } O_1 = \\frac{1}{p},\\quad O_2 = \\frac{1}{1-p}. \\\\ \\text{Power (Shin-type) de-vigging: } p_k = o_k^{-1}\\Big/\\sum_j o_j^{-1} \\text{ (proportional);}\\quad \\text{Shin: solve } \\sum_k \\big(\\sqrt{z^2+4(1-z)\\,\\pi_k^{\\,2}/o_k}\\,-\\,z\\big)/(2(1-z))=1 \\text{ for } z.",
    "formula_name": "Probability-to-Fair-Odds Transform"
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
      "qwen/qwen3.7-flash": "o_i^{fair}=frac{1}{p_i}\\quad\\text{where}p_i=frac{1}{o_i^{market}}\\cdotfrac{1}{z}",
      "anthropic/claude-haiku-5.5": "\\text{foramutuallyexclusiveexhaustiveoutcomeset}\\{1\\dotsk\\}\\text{withmodelprobabilities}p_k\\sum_kp_k=1\\p_k>0:\\quado_k^{\\text{fair}}=frac{1}{p_k}\\qquad\\text{andwithoverround-freenormalisation}\\hatp_k=frac{p_k}{sum_jp_j}.\\\\\\text{impliedmargin-freedecimalodds:}o_k=frac{1}{\\hatp_k}.\\\\\\text{logit-to-odds(binary):}o_1=frac{1}{p}\\quado_2=frac{1}{1-p}.\\\\\\text{power(shin-type)de-vigging:}p_k=o_k^{-1}\\big/sum_jo_j^{-1}\\text{(proportional)}\\quad\\text{shin:solve}sum_k\\big(\\sqrt{z^2+4(1-z)\\\\pi_k^{\\2}/o_k}\\-\\z\\big)/(2(1-z))=1\\text{for}z."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$o_i^{fair}$",
        "$o_i^{market}$",
        "$p_i$",
        "$z$"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\hatp_k",
        "\\omega",
        "o_k",
        "o_k^{fair}",
        "p_k",
        "z"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1017/s0269964819000123",
        "authors",
        "doi",
        "griffithsd.",
        "https://doi.org/10.1017/s0269964819000123",
        "themathematicsofgambling",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9485.00149",
        "10.1257/0895330042162430",
        "10.2307/2234398",
        "authors",
        "cainm.lawd.peeld.",
        "doi",
        "fixedoddsbettingandthefavourite-longshotbias",
        "https://doi.org/10.1111/1467-9485.00149",
        "https://doi.org/10.1257/0895330042162430",
        "https://doi.org/10.2307/2234398",
        "measuringtheimpactofmarketefficiencyonodds",
        "predictionmarkets",
        "shinh.s.",
        "title",
        "url",
        "wolfersj.zitzewitze.",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Fair Odds: Home ~2.62, Draw ~3.34, Away ~3.15",
      "anthropic/claude-haiku-5.5": "De-vigged fair odds approximately (2.06, 3.70, 4.11)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


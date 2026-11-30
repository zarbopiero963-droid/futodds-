# I94 — Order Book Instability (theoretical construction)

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
OBI_t = \frac{\sum_{i=1}^{n} (\Delta B_{i,t} - \Delta A_{i,t})}{\sum_{i=1}^{n} (B_{i,t} + A_{i,t})}, \quad \Phi_t = \sum_{j} \left| OBI_{t} - OBI_{t-j} \right| \cdot \frac{1}{J}
$$

## Derivation

Let B_{i,t}, A_{i,t} be bid and ask size at level i. The order book imbalance OBI_t in [-1,1] measures signed depth pressure. Instability is taken as the mean absolute change of OBI over a short horizon J, a first-difference energy measure. Because |OBI| <= 1 by construction, Phi_t is bounded in [0, 2]. Under a random-walk approximation of OBI with variance sigma^2 per step, E[Phi_t] approaches sigma * sqrt(2/pi) for large J, giving a scaling interpretation.

## Variables

```json
[
  {
    "name": "B_{i,t}, A_{i,t}",
    "meaning": "bid and ask resting size at depth level i at time t",
    "unit": "shares or contracts"
  },
  {
    "name": "n",
    "meaning": "number of depth levels used",
    "unit": "dimensionless integer"
  },
  {
    "name": "OBI_t",
    "meaning": "signed order book imbalance",
    "unit": "dimensionless in [-1,1]"
  },
  {
    "name": "Phi_t",
    "meaning": "instability measure",
    "unit": "dimensionless in [0,2]"
  },
  {
    "name": "J",
    "meaning": "lag horizon for instability averaging",
    "unit": "number of snapshots"
  }
]
```

## Theoretical algorithm

- 1. Collect bid and ask sizes at levels 1..n for each snapshot.
- 2. Compute OBI_t from the signed normalized depth difference.
- 3. Compute absolute successive changes over lag J.
- 4. Average to obtain Phi_t.
- 5. Interpret higher Phi_t as greater short-horizon instability.

## Numeric examples

```json
[
  {
    "setup": "n=1 level; bid size B=600, ask size A=400 at t; at t-1, B=500, A=500; J=1.",
    "steps": "OBI_t = (600-400)/(600+400) = 0.2; OBI_{t-1} = 0; Phi_t = |0.2-0|/1 = 0.2.",
    "expected": "Phi_t = 0.2, a modest instability reading."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A stochastic model of order book dynamics", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Cont, R., Stoikov, S.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.jedc.2011.06.006", "doi": "10.1016/j.jedc.2011.06.006", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Order book dynamics and price formation", "doi": "", "status": "pending_verification"}
- {"title": "Guéant, O., Lehalle, C. A., Fernandez-Tapia, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1137/120870184", "doi": "10.1137/120870184", "status": "pending_verification"}
- {"title": "The Price Impact of Order Book Events", "doi": "", "status": "pending_verification"}
- {"title": "Cont, R., Kukanov, A., Stoikov, S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/jjfinec/nbt003", "doi": "10.1093/jjfinec/nbt003", "status": "pending_verification"}
- {"title": "Order Book Imbalance and the Short-Term Predictability of Prices", "doi": "", "status": "pending_verification"}
- {"title": "Cartea, A., Donnelly, R., Jaimungal, S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1137/140990425", "doi": "10.1137/140990425", "status": "pending_verification"}
- {"title": "Stock Price Movements Using Limit Order Book Data", "doi": "", "status": "pending_verification"}
- {"title": "Gould, M.D., Bonart, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/14697688.2015.1032546", "doi": "10.1080/14697688.2015.1032546", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "OBI_t = \\frac{\\sum_{i=1}^{n} (\\Delta B_{i,t} - \\Delta A_{i,t})}{\\sum_{i=1}^{n} (B_{i,t} + A_{i,t})}, \\quad \\Phi_t = \\sum_{j} \\left| OBI_{t} - OBI_{t-j} \\right| \\cdot \\frac{1}{J}",
    "formula_name": "Order Book Instability (theoretical construction)"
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
      "qwen/qwen3.7-flash": "obi_t=frac{1}{\\tau}sum_{j=t-\\tau}^{t-1}(frac{\\deltaq_j}{sigma_q})^2+lambda\\cdoth_t",
      "anthropic/claude-haiku-5.5": "obi_t=frac{sum_{i=1}^{n}(\\deltab_{it}-\\deltaa_{it})}{sum_{i=1}^{n}(b_{it}+a_{it})}\\quad\\phi_t=sum_{j}|obi_{t}-obi_{t-j}|\\cdotfrac{1}{j}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\deltaq_j",
        "\\tau",
        "h_t",
        "lambda",
        "obi_t",
        "q_t",
        "sigma_q"
      ],
      "anthropic/claude-haiku-5.5": [
        "b_{it}a_{it}",
        "j",
        "n",
        "obi_t",
        "phi_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.jedc.2011.06.006",
        "10.1137/120870184",
        "astochasticmodeloforderbookdynamics",
        "authors",
        "contr.stoikovs.",
        "doi",
        "guéanto.lehallec.a.fernandez-tapiaj.",
        "https://doi.org/10.1016/j.jedc.2011.06.006",
        "https://doi.org/10.1137/120870184",
        "orderbookdynamicsandpriceformation",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1080/14697688.2015.1032546",
        "10.1093/jjfinec/nbt003",
        "10.1137/140990425",
        "authors",
        "carteaa.donnellyr.jaimungals.",
        "contr.kukanova.stoikovs.",
        "doi",
        "gouldm.d.bonartj.",
        "https://doi.org/10.1080/14697688.2015.1032546",
        "https://doi.org/10.1093/jjfinec/nbt003",
        "https://doi.org/10.1137/140990425",
        "orderbookimbalanceandtheshort-termpredictabilityofprices",
        "stockpricemovementsusinglimitorderbookdata",
        "thepriceimpactoforderbookevents",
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
      "qwen/qwen3.7-flash": "OBI_t = 2.2. Moderate instability; suggests active cancellation and reversal behavior.",
      "anthropic/claude-haiku-5.5": "Phi_t = 0.2, a modest instability reading."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


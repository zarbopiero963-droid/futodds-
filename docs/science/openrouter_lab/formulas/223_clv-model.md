# 223 — CLV Model

- Family: `MATH_CALCULATION`
- Category: Analisi matematica delle quote
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
CLV = \sum_{t=0}^{T-1} (R_t - C_t) \cdot (1 + d)^{-t} \cdot P(L_t)
$$

## Derivation

The Customer Lifetime Value (CLV) model, in its most general form, represents the net present value of all future profits generated from a customer over their entire relationship with a business. The derivation begins by considering the profit generated in a single period $t$, which is the revenue $R_t$ minus the cost $C_t$. This profit needs to be discounted back to the present value using a discount rate $d$, reflecting the time value of money. The term $(1 + d)^{-t}$ achieves this for period $t$. However, a customer might churn (cease to be a customer) at any point. Therefore, the profit from each future period must be weighted by the probability that the customer is still active in that period, denoted as $P(L_t)$, where $L_t$ signifies the event that the customer is 'alive' (active) at time $t$. The total CLV is then the sum of these discounted, probability-weighted profits over the customer's expected lifetime $T$. If $T$ is infinite, the sum becomes an infinite series, often simplified under steady-state assumptions for revenue, cost, and churn probability.

A common simplification, particularly for subscription-based models or when assuming constant margins and churn rates, is the 'simplified CLV' or 'perpetual CLV' formula:

$CLV = \frac{M \cdot P}{1 - P + d}$

where $M$ is the average profit margin per period, $P$ is the retention rate (probability of a customer remaining active from one period to the next), and $d$ is the discount rate. This simplified form assumes that $R_t - C_t = M$ for all $t$, and $P(L_t) = P^t$. The sum of a geometric series $\sum_{t=0}^{\infty} M \cdot P^t \cdot (1+d)^{-t}$ converges to $M \cdot \frac{1}{1 - \frac{P}{1+d}} = M \cdot \frac{1+d}{1+d-P}$. If we consider the profit from the *next* period onwards, the formula often appears as $M \cdot \frac{P}{1-P+d}$ or $M \cdot \frac{P}{1-(P/(1+d))}$. The form $M \cdot \frac{P}{1-P+d}$ is particularly prevalent when the discount rate $d$ is applied to the *effective* churn rate $(1-P)$.

## Variables

```json
[
  {
    "name": "$CLV$",
    "meaning": "Customer Lifetime Value",
    "unit": "Currency Unit (e.g., EUR)"
  },
  {
    "name": "$R_t$",
    "meaning": "Revenue generated from the customer in period $t$",
    "unit": "Currency Unit"
  },
  {
    "name": "$C_t$",
    "meaning": "Cost incurred to serve the customer in period $t$",
    "unit": "Currency Unit"
  },
  {
    "name": "$d$",
    "meaning": "Discount rate per period",
    "unit": "Dimensionless (e.g., %/period)"
  },
  {
    "name": "$t$",
    "meaning": "Time period index",
    "unit": "Dimensionless (e.g., months, quarters, years)"
  },
  {
    "name": "$T$",
    "meaning": "Total number of periods in the customer's expected lifetime or prediction horizon",
    "unit": "Dimensionless"
  },
  {
    "name": "$P(L_t)$",
    "meaning": "Probability that the customer is still 'alive' (active) at the beginning of period $t$",
    "unit": "Dimensionless (probability)"
  },
  {
    "name": "$M$",
    "meaning": "Average profit margin per customer per period (in simplified models)",
    "unit": "Currency Unit"
  },
  {
    "name": "$P$",
    "meaning": "Retention rate (probability of a customer remaining active from one period to the next) (in simplified models)",
    "unit": "Dimensionless (probability)"
  }
]
```

## Theoretical algorithm

- 1. Define the prediction horizon $T$ (e.g., 3 years, 5 years, or infinite for steady-state).
- 2. Determine the appropriate discount rate $d$ per period (e.g., annual rate converted to monthly if periods are months).
- 3. For each period $t$ from $0$ to $T-1$ (or $1$ to $T$ depending on convention):
-    a. Estimate the expected revenue $R_t$ from the customer in period $t$.
-    b. Estimate the expected cost $C_t$ to serve the customer in period $t$.
-    c. Calculate the expected profit for period $t$: $Profit_t = R_t - C_t$.
-    d. Estimate the probability $P(L_t)$ that the customer is still active at the beginning of period $t$. This often involves a churn model or historical retention rates.
-    e. Calculate the discounted, probability-weighted profit for period $t$: $DP_t = Profit_t \cdot (1 + d)^{-t} \cdot P(L_t)$.
- 4. Sum the discounted, probability-weighted profits over all periods: $CLV = \sum_{t=0}^{T-1} DP_t$.
- 5. (For simplified models): Calculate average profit margin $M$ and retention rate $P$ per period. Apply the simplified formula $CLV = \frac{M \cdot P}{1 - P + d}$.

## Numeric examples

```json
[
  {
    "setup": "Consider a customer with an expected profit margin of €10 per month, a monthly retention rate of 95% (0.95), and a monthly discount rate of 0.5% (0.005). We want to calculate the CLV using the simplified perpetual model.",
    "steps": "Given:\n$M = €10$\n$P = 0.95$\n$d = 0.005$\n\nUsing the simplified formula: $CLV = \\frac{M \\cdot P}{1 - P + d}$\n\nSubstitute the values:\n$CLV = \\frac{10 \\cdot 0.95}{1 - 0.95 + 0.005}$\n$CLV = \\frac{9.5}{0.05 + 0.005}$\n$CLV = \\frac{9.5}{0.055}$",
    "expected": "$CLV \\approx €172.73$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Mathematics of Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Ziemba, W.T.", "doi": "", "status": "pending_verification"}
- {"title": "Hausch, D.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-60111-9", "doi": "10.1007/978-3-642-60111-9", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Customer Lifetime Value: An Introduction", "doi": "", "status": "pending_verification"}
- {"title": "Peter Fader, Bruce Hardie", "doi": "", "status": "pending_verification"}
- {"title": "10.1509/jmkg.71.1.139", "doi": "10.1509/jmkg.71.1.139", "status": "pending_verification"}
- {"title": "Customer-Base Analysis: A Review and Outlook", "doi": "", "status": "pending_verification"}
- {"title": "Peter S. Fader, Bruce G. S. Hardie, Ka Lok Lee", "doi": "", "status": "pending_verification"}
- {"title": "10.1287/mksc.1050.0121", "doi": "10.1287/mksc.1050.0121", "status": "pending_verification"}
- {"title": "The Customer Lifetime Value Equation", "doi": "", "status": "pending_verification"}
- {"title": "Dwight G. Stephen", "doi": "", "status": "pending_verification"}
- {"title": "https://www.researchgate.net/publication/237375267_The_Customer_Lifetime_Value_Equation", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "CLV = \\sum_{t=0}^{T-1} (R_t - C_t) \\cdot (1 + d)^{-t} \\cdot P(L_t)",
    "formula_name": "CLV Model"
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
      "qwen/qwen3.7-flash": "\\text{clv}_t=frac{o_{\\text{market}t}}{o_{\\text{initial}t}}-1",
      "google/gemini-2.5-flash": "clv=sum_{t=0}^{t-1}(r_t-c_t)\\cdot(1+d)^{-t}\\cdotp(l_t)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "clv_t",
        "o_{\\text{initial}t}",
        "o_{\\text{market}t}"
      ],
      "google/gemini-2.5-flash": [
        "$c_t$",
        "$clv$",
        "$d$",
        "$m$",
        "$p$",
        "$p(l_t)$",
        "$r_t$",
        "$t$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-642-60111-9",
        "authors",
        "doi",
        "hauschd.",
        "https://link.springer.com/book/10.1007/978-3-642-60111-9",
        "themathematicsofsportsbetting",
        "title",
        "url",
        "year",
        "ziembaw.t."
      ],
      "google/gemini-2.5-flash": [
        "10.1287/mksc.1050.0121",
        "10.1509/jmkg.71.1.139",
        "authors",
        "customer-baseanalysis:areviewandoutlook",
        "customerlifetimevalue:anintroduction",
        "doi",
        "dwightg.stephen",
        "https://doi.org/10.1287/mksc.1050.0121",
        "https://doi.org/10.1509/jmkg.71.1.139",
        "https://www.researchgate.net/publication/237375267_the_customer_lifetime_value_equation",
        "peterfaderbrucehardie",
        "peters.faderbruceg.s.hardiekaloklee",
        "thecustomerlifetimevalueequation",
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
      "qwen/qwen3.7-flash": "CLV = +0.10 (or +10%), indicating a positive value shift.",
      "google/gemini-2.5-flash": "$CLV \\approx €172.73$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


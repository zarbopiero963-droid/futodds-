# 295 — Yield

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
Y = \frac{\sum_{i=1}^{n} (x_i \cdot b_i - x_i)}{\sum_{i=1}^{n} x_i} \times 100\% = \frac{P}{S} \times 100\%
$$

## Derivation

Let $x_i$ denote the stake placed on bet $i$, and $b_i$ the decimal odds offered. The net profit for bet $i$ is $\pi_i = x_i(b_i - 1)$ if won, and $\pi_i = -x_i$ if lost. Aggregating over $n$ settled bets yields total net profit $P = \sum_{i=1}^n \pi_i$. Yield normalizes $P$ by total capital deployed $S = \sum_{i=1}^n x_i$, producing a scale-invariant measure of return per unit risked. Under the law of large numbers, as $n \to \infty$, $Y$ converges to the true expected edge minus the bookmaker's hold, assuming stationarity and independent identically distributed (i.i.d.) outcomes.

## Variables

```json
[
  {
    "name": "Y",
    "meaning": "Yield metric",
    "unit": "%"
  },
  {
    "name": "P",
    "meaning": "Cumulative net profit",
    "unit": "currency"
  },
  {
    "name": "S",
    "meaning": "Total staked capital",
    "unit": "currency"
  },
  {
    "name": "x_i",
    "meaning": "Stake amount for bet i",
    "unit": "currency"
  },
  {
    "name": "b_i",
    "meaning": "Decimal odds for bet i",
    "unit": "dimensionless"
  },
  {
    "name": "n",
    "meaning": "Total number of settled bets",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Compile a complete ledger of settled bets with timestamps, stakes, odds, and outcomes.
- 2. Compute net profit $\pi_i$ for each bet: $\pi_i = x_i(b_i - 1)$ if outcome = win, else $\pi_i = -x_i$.
- 3. Aggregate total net profit $P = \sum_{i=1}^n \pi_i$ and total stake $S = \sum_{i=1}^n x_i$.
- 4. Calculate yield $Y = (P/S) \times 100\%$.
- 5. Estimate standard error $SE_Y = \sqrt{\frac{\hat{\sigma}_\pi^2}{S^2}}$ where $\hat{\sigma}_\pi^2$ is sample variance of $\pi_i$.
- 6. Report $Y$ with confidence interval $Y \pm z_{\alpha/2} SE_Y$.

## Numeric examples

```json
[
  {
    "setup": "100 settled bets, total stake S = €1000, 45 wins at avg odds 2.00, 55 losses.",
    "steps": "Wins: 45 × €10 avg stake = €450. Net win profit = 45 × (€10×2.00 - €10) = €450. Losses: 55 × €10 = €550. Total P = €450 - €550 = -€100. Y = (-100/1000)×100% = -10%.",
    "expected": "-10.00%"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Alpha Trading in the Soccer Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Avellaneda, M., Lee, J. H.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/14697688.2011.570350", "doi": "10.1080/14697688.2011.570350", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Utility Model of Bettors' Preferences for Wagering", "doi": "", "status": "pending_verification"}
- {"title": "Golec, J., Thomas, L.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF01210962", "doi": "10.1007/BF01210962", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


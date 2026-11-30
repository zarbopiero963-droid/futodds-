# 296 — Profit Factor

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
PF = \frac{\sum_{i \in \mathcal{W}} w_i}{\sum_{j \in \mathcal{L}} |l_j|}
$$

## Derivation

Let $\mathcal{W}$ and $\mathcal{L}$ partition the set of settled bets into winning and losing subsets based on outcome. Define $w_i = x_i(b_i - 1)$ for $i \in \mathcal{W}$ and $l_j = -x_j$ for $j \in \mathcal{L}$. PF measures the ratio of gross gains to gross losses, providing a dimensionless indicator of payoff asymmetry. Unlike mean-based metrics, PF is robust to extreme positive outliers because losses are aggregated absolutely. In portfolio theory, PF relates to the Sortino-like downside focus, though it lacks volatility normalization. As $n \to \infty$, PF converges to $\frac{p \cdot \mu_W}{(1-p) \cdot \mu_L}$ where $p$ is win probability and $\mu_W, \mu_L$ are conditional mean payoffs.

## Variables

```json
[
  {
    "name": "PF",
    "meaning": "Profit Factor ratio",
    "unit": "dimensionless"
  },
  {
    "name": "w_i",
    "meaning": "Net profit per winning bet",
    "unit": "currency"
  },
  {
    "name": "l_j",
    "meaning": "Net loss per losing bet",
    "unit": "currency"
  },
  {
    "name": "\\mathcal{W}",
    "meaning": "Index set of winning bets",
    "unit": "set"
  },
  {
    "name": "\\mathcal{L}",
    "meaning": "Index set of losing bets",
    "unit": "set"
  }
]
```

## Theoretical algorithm

- 1. Filter settled bets to exclude voids, refunds, and partial cashouts.
- 2. Partition bets into $\mathcal{W}$ (net profit > 0) and $\mathcal{L}$ (net profit < 0).
- 3. Compute numerator $N = \sum_{i \in \mathcal{W}} w_i$.
- 4. Compute denominator $D = \sum_{j \in \mathcal{L}} |l_j|$.
- 5. Evaluate $PF = N/D$. If $D=0$, assign $PF = +\infty$ (all-win regime).
- 6. Apply logarithmic transformation $\log(PF)$ for symmetric scaling if required by downstream models.

## Numeric examples

```json
[
  {
    "setup": "30 settled bets: 12 wins totaling €1500 gross profit, 18 losses totaling €900 gross loss.",
    "steps": "N = €1500, D = €900. PF = 1500 / 900 = 1.666... Log-PF ≈ 0.511.",
    "expected": "1.67"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Evolution of Technical Analysis: Evidence from the Futures Markets", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Lo, A. W., Hasanhodzic, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-60764-719-7", "doi": "10.1007/978-1-60764-719-7", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Alpha Trading in the Soccer Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Avellaneda, M., Lee, J. H.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/14697688.2011.570350", "doi": "10.1080/14697688.2011.570350", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


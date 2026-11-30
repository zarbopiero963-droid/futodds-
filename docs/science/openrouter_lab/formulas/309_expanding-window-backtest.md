# 309 — Expanding Window Backtest

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\mathcal{L}_{EW}(\theta) = \frac{1}{T-T_0} \sum_{t=T_0+1}^{T} \ell\left( y_t, \hat{y}_t(\theta_t) \right) \quad \text{s.t.} \quad \theta_t = \arg\min_{\theta} \sum_{i=1}^{t-1} \ell\left( y_i, f(x_i; \theta) \right)
$$

## Derivation

The Expanding Window approach uses all available historical data up to time $t-1$ to train the model for prediction at time $t$. As $t$ increases, the training set grows monotonically. This method maximizes data efficiency under the assumption that the underlying data-generating process is stationary or that older data remains relevant. It contrasts with Rolling Windows by retaining long-term memory, making it robust to low-frequency signals but vulnerable to structural breaks.

## Variables

```json
[
  {
    "name": "$\\mathcal{L}_{EW}$",
    "meaning": "Aggregate expanding backtest loss metric",
    "unit": "dimensionless"
  },
  {
    "name": "$T$",
    "meaning": "Total length of the time series",
    "unit": "time steps"
  },
  {
    "name": "$T_0$",
    "meaning": "Minimum initial training set size (warm-up period)",
    "unit": "time steps"
  },
  {
    "name": "$\\theta_t$",
    "meaning": "Parameters estimated using history $1 \\dots t-1$",
    "unit": "model-specific"
  },
  {
    "name": "$\\ell(\\cdot)$",
    "meaning": "Loss function",
    "unit": "loss units"
  }
]
```

## Theoretical algorithm

- 1. Set minimum training size $T_0$.
- 2. Initialize empty prediction list.
- 3. For $t$ from $T_0 + 1$ to $T$: Use all data $D_{train} = \{(x_i, y_i)\}_{i=1}^{t-1}$.
- 4. Fit model $M$ on $D_{train}$ to get $\theta_t$.
- 5. Predict $\hat{y}_t = M(x_t; \theta_t)$.
- 6. Calculate loss $\ell_t = \ell(y_t, \hat{y}_t)$.
- 7. Accumulate losses and compute final aggregate metric.

## Numeric examples

```json
[
  {
    "setup": "Basketball game outcomes. $T_0=50$. Total games $T=500$.",
    "steps": "At $t=51$, train on 50 games. At $t=100$, train on 99 games. At $t=500$, train on 499 games. Losses accumulate.",
    "expected": "If league rules changed mid-season, early high losses may dominate unless weighted."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Forecasting: Principles and Practice", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hyndman, R. J., & Athanasopoulos, G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-030-47301-6", "doi": "10.1007/978-3-030-47301-6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://otexts.com/fpp3/", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Learning with Sparsity", "doi": "", "status": "pending_verification"}
- {"title": "Hastie, T., Tibshirani, R., & Wainwright, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4939-2079-0", "doi": "10.1007/978-1-4939-2079-0", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


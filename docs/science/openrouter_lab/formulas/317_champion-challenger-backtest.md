# 317 — Champion/Challenger Backtest

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
d_t = L_C(y_t, \hat{y}_{C,t}) - L_H(y_t, \hat{y}_{H,t}), \quad \bar{d} = \frac{1}{n}\sum_{t=1}^n d_t, \quad \hat{\sigma}^2_d = \frac{1}{n}\left[\hat{\gamma}_0 + 2\sum_{k=1}^{m} w_k \hat{\gamma}_k\right], \quad Z = \frac{\bar{d}}{\sqrt{\hat{\sigma}^2_d / n}}
$$

## Derivation

Let $L_H$ and $L_C$ denote loss functions for the champion (H) and challenger (C) models at time $t$. Under the null hypothesis $H_0: E[d_t] = 0$, the expected performance difference is zero. The sample mean $\bar{d}$ converges to $E[d_t]$ by the ergodic theorem. However, financial/sports losses exhibit serial correlation, violating i.i.d. assumptions for the classical t-test. We apply Newey-West heteroskedasticity-and-autocorrelation-consistent (HAC) variance estimation: $\hat{\gamma}_k = \frac{1}{n}\sum_{t=k+1}^n (d_t - \bar{d})(d_{t-k} - \bar{d})$. The lag truncation parameter $m$ controls bias-variance tradeoff (typically $m \approx 4(n/100)^{2/9}$). By the central limit theorem for mixing processes, $\sqrt{n}(\bar{d} - E[d]) \xrightarrow{d} \mathcal{N}(0, \hat{\sigma}^2_d)$, yielding the standardized statistic $Z$. Rejection of $H_0$ at level $\alpha$ implies statistically significant outperformance.

## Variables

```json
[
  {
    "name": "L_C, L_H",
    "meaning": "Loss values for challenger and champion",
    "unit": "dimensionless (depends on loss type)"
  },
  {
    "name": "d_t",
    "meaning": "Pairwise loss difference at time t",
    "unit": "same as loss"
  },
  {
    "name": "n",
    "meaning": "Backtest sample size",
    "unit": "count"
  },
  {
    "name": "\\hat{\\gamma}_k",
    "meaning": "Estimated autocovariance at lag k",
    "unit": "loss^2"
  },
  {
    "name": "m",
    "meaning": "HAC lag truncation",
    "unit": "count"
  },
  {
    "name": "w_k",
    "meaning": "Bartlett kernel weights",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Align champion and challenger predictions with ground truth over identical timestamps.
- 2. Compute loss sequence $L_{H,t}$ and $L_{C,t}$ for each aligned record.
- 3. Calculate pairwise differences $d_t = L_{C,t} - L_{H,t}$.
- 4. Estimate autocovariances $\hat{\gamma}_k$ for $k=0,\dots,m$ using Bartlett weights $w_k = 1 - k/(m+1)$.
- 5. Compute HAC variance $\hat{\sigma}^2_d$ and standard error $SE = \sqrt{\hat{\sigma}^2_d/n}$.
- 6. Calculate test statistic $Z = \bar{d}/SE$ and obtain p-value from $\mathcal{N}(0,1)$.
- 7. Reject $H_0$ if $p < \alpha$, indicating challenger significantly differs in expected loss.

## Numeric examples

```json
[
  {
    "setup": "n=5 days. Losses: H=[0.2,0.3,0.25,0.35,0.28], C=[0.18,0.32,0.22,0.30,0.26]. Log-loss used.",
    "steps": "d=[-0.02,0.02,-0.03,-0.05,-0.02]. \\bar{d}=-0.02. \\hat{\\gamma}_0=0.00048, \\hat{\\gamma}_1=0.00012. m=1. \\hat{\\sigma}^2_d=0.00048+2(0.5)(0.00012)=0.0006. SE=sqrt(0.0006/5)=0.01095. Z=-0.02/0.01095=-1.826. p=0.0678.",
    "expected": "At alpha=0.05, fail to reject H0. Challenger does not show statistically significant improvement despite lower mean loss."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Testing Forecast Accuracy", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Diebold, F.X., Mariano, R.S.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/07350015.1995.10524599", "doi": "10.1080/07350015.1995.10524599", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.nber.org/papers/w5148", "doi": "", "status": "pending_verification"}
- {"title": "Comparing Predictive Accuracy", "doi": "", "status": "pending_verification"}
- {"title": "West, K.D.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/0304-4076(96)01791-9", "doi": "10.1016/0304-4076(96)01791-9", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/science/article/pii/0304407696017919", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


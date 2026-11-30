# 281 — Brier Score

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
BS = \frac{1}{N} \sum_{i=1}^{N} (f_i - o_i)^2
$$

## Derivation

The Brier Score arises as the unique strictly proper scoring rule for binary events under quadratic loss. Let $X \sim \text{Bernoulli}(p)$ denote the latent truth, and let $f \in [0,1]$ be the reported probability. The expected loss is $\mathbb{E}_p[(f-X)^2] = p(1-f)^2 + (1-p)f^2 = p^2 - 2pf + f^2 + p - 2p + 1 = (f-p)^2 + p(1-p)$. Minimizing with respect to $f$ yields $f=p$, proving strict propriety. The score decomposes via the Murphy decomposition: $BS = \text{Reliability} - \text{Resolution} + \text{Uncertainty}$, where Reliability measures calibration bias, Resolution quantifies separation of conditional frequencies from the base rate, and Uncertainty equals $p(1-p)$, the inherent variance of the event.

## Variables

```json
[
  {
    "name": "f_i",
    "meaning": "Predicted probability of the event occurring for trial i",
    "unit": "dimensionless [0,1]"
  },
  {
    "name": "o_i",
    "meaning": "Observed binary outcome for trial i (1 if occurred, 0 otherwise)",
    "unit": "dimensionless {0,1}"
  },
  {
    "name": "N",
    "meaning": "Total number of independent forecast-outcome pairs",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Collect paired observations $(f_i, o_i)$ for $i=1 \dots N$.
- 2. Verify $f_i \in [0,1]$ and $o_i \in \{0,1\}$.
- 3. Compute squared deviation $d_i = (f_i - o_i)^2$ for each trial.
- 4. Aggregate via arithmetic mean $BS = \frac{1}{N}\sum d_i$.
- 5. Optionally decompose into reliability/resolution components using binned calibration curves.

## Numeric examples

```json
[
  {
    "setup": "N=3, forecasts f=[0.7, 0.4, 0.9], outcomes o=[1, 0, 1]",
    "steps": "d_1=(0.7-1)^2=0.09; d_2=(0.4-0)^2=0.16; d_3=(0.9-1)^2=0.01. Sum=0.26. BS=0.26/3=0.0867.",
    "expected": "BS ≈ 0.0867 (lower indicates better calibration)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Probability Score: A New Measure of Forecast Accuracy", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Brier, G.W.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/aoms/1177729811", "doi": "10.1214/aoms/1177729811", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/euclid.aoms/1177729811", "doi": "", "status": "pending_verification"}
- {"title": "Strictly Proper Scoring Rules, Prediction, and Estimation", "doi": "", "status": "pending_verification"}
- {"title": "Gneiting, T., Raftery, A.E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/016214506000001437", "doi": "10.1198/016214506000001437", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


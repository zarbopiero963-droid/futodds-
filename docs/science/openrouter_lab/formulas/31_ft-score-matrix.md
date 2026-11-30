# 31 — FT Score Matrix

- Family: `MATH_CALCULATION`
- Category: Primo tempo, secondo tempo e timing
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
$$\mathbf{M}_{ij} = P(X=i, Y=j) = \frac{e^{-\lambda_H}\lambda_H^i}{i!} \cdot \frac{e^{-\lambda_A}\lambda_A^j}{j!}, \quad i,j \in \{0,1,2,\dots\}$$
$$

## Derivation

$$\text{Step 1: Define marginal goal processes.}\\ X \sim \text{Poisson}(\lambda_H), \quad Y \sim \text{Poisson}(\lambda_A).\\ \text{Step 2: Assume conditional independence of home/away scoring streams.}\\ P(X=i, Y=j) = P(X=i)P(Y=j).\\ \text{Step 3: Substitute Poisson PMFs.}\\ P(X=i) = \frac{e^{-\lambda_H}\lambda_H^i}{i!}, \quad P(Y=j) = \frac{e^{-\lambda_A}\lambda_A^j}{j!}.\\ \text{Step 4: Formulate joint matrix.}\\ \mathbf{M}_{ij} = \frac{e^{-(\lambda_H+\lambda_A)}\lambda_H^i \lambda_A^j}{i! j!}.\\ \text{Step 5: Generalize to correlated case via Bivariate Poisson.}\\ \lambda_H' = \lambda_H - \theta, \quad \lambda_A' = \lambda_A - \theta, \quad \lambda_{common} = \theta.\\ \mathbf{M}_{ij}^{BV} = \sum_{k=0}^{\min(i,j)} \frac{e^{-\lambda_H'}(\lambda_H')^i}{i!} \frac{e^{-\lambda_A'}(\lambda_A')^j}{j!} \frac{e^{-\theta}\theta^k}{k!}.$$

## Variables

```json
[
  {
    "name": "X",
    "meaning": "Home team total goals",
    "unit": "dimensionless count"
  },
  {
    "name": "Y",
    "meaning": "Away team total goals",
    "unit": "dimensionless count"
  },
  {
    "name": "\\lambda_H",
    "meaning": "Expected home goals per match",
    "unit": "goals/match"
  },
  {
    "name": "\\lambda_A",
    "meaning": "Expected away goals per match",
    "unit": "goals/match"
  },
  {
    "name": "\\theta",
    "meaning": "Common shock/correlation parameter",
    "unit": "goals/match"
  }
]
```

## Theoretical algorithm

- 1. Estimate \lambda_H and \lambda_A using team attack/defense strength indices calibrated on historical xG or actual goals.
- 2. Select independence or bivariate extension based on residual correlation diagnostics.
- 3. Compute marginal PMFs for i,j \in \{0,...,K\}.
- 4. Construct joint matrix \mathbf{M} via element-wise multiplication or convolution sum.
- 5. Normalize if empirical calibration requires mass redistribution to rare outcomes.
- 6. Validate against held-out match results using log-loss or Brier score.

## Numeric examples

```json
[
  {
    "setup": "Match with \\lambda_H = 1.8, \\lambda_A = 1.2. Compute P(1,0) and P(1,1).",
    "steps": "P(1,0) = (e^{-1.8}1.8^1/1!) * (e^{-1.2}1.2^0/0!) = 0.2231 * 0.3012 = 0.0672. P(1,1) = (0.2231) * (e^{-1.2}1.2^1/1!) = 0.2231 * 0.3614 = 0.0806.",
    "expected": "P(1,0) \\approx 0.067, P(1,1) \\approx 0.081"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Modelling association football matches and resolving unhappiness with the Poisson distribution", "authors": "Dixon, M. J., & Coles, S. G.", "year": 1997, "doi": "10.1080/02664769722315", "url": "https://www.tandfonline.com/doi/abs/10.1080/0266476972", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 291 — Sharpness

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
$$S = \operatorname{Var}(p) = \frac{1}{N}\sum_{i=1}^{N} p_i^2 - \left(\frac{1}{N}\sum_{i=1}^{N} p_i\right)^2$$
$$

## Derivation

$$\begin{aligned}
&\text{Let } p_i \in [0,1] \text{ denote the predicted probability for event } i.\\
&\text{Sharpness quantifies the dispersion of predictive distributions away from the climatological mean.}\\
&\text{By definition of population variance: } \operatorname{Var}(p) = E[p^2] - (E[p])^2.\\
&\text{Empirical estimator: } S_N = \frac{1}{N}\sum_{i=1}^N p_i^2 - \bar{p}^2, \quad \bar{p} = \frac{1}{N}\sum_{i=1}^N p_i.\\
&\text{In the Brier score decomposition (Gneiting & Raftery, 2007):}\\
&BS = \underbrace{\frac{1}{N}\sum_{i=1}^N (p_i - y_i)^2}_{\text{Brier}} = \underbrace{\frac{1}{N}\sum_{i=1}^N (p_i - \bar{y})^2}_{\text{Uncertainty}} - \underbrace{\frac{1}{N}\sum_{i=1}^N (p_i - \bar{p})^2}_{\text{Resolution}} + \underbrace{\frac{1}{N}\sum_{i=1}^N (p_i - \bar{y})^2}_{\text{Relativity}}.\\
&\text{Resolution is directly proportional to sharpness. Maximizing } S \text{ reduces uncertainty explained by the model.}
\end{aligned}$$

## Variables

```json
[
  {
    "name": "p_i",
    "meaning": "Predicted probability for observation i",
    "unit": "dimensionless"
  },
  {
    "name": "N",
    "meaning": "Sample size of forecasts",
    "unit": "count"
  },
  {
    "name": "\\bar{p}",
    "meaning": "Mean predicted probability across sample",
    "unit": "dimensionless"
  },
  {
    "name": "S",
    "meaning": "Sharpness score (variance of forecasts)",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Collect historical predicted probabilities $p_1, \dots, p_N$ for the target event.
- 2. Compute the empirical mean $\bar{p} = \frac{1}{N}\sum p_i$.
- 3. Calculate the second moment $M_2 = \frac{1}{N}\sum p_i^2$.
- 4. Evaluate sharpness as $S = M_2 - \bar{p}^2$.
- 5. If comparing across datasets with different base rates, normalize by $\bar{p}(1-\bar{p})$ to obtain relative sharpness.

## Numeric examples

```json
[
  {
    "setup": "N=5 forecasts: p=[0.6, 0.7, 0.8, 0.5, 0.9]",
    "steps": "Compute $\\bar{p} = 3.5/5 = 0.7$. Compute $M_2 = (0.36+0.49+0.64+0.25+0.81)/5 = 2.55/5 = 0.51$. Then $S = 0.51 - 0.7^2 = 0.51 - 0.49 = 0.02$.",
    "expected": "S = 0.02"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Strictly Proper Scoring Rules, Prediction, and Estimation", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Gneiting, T., & Raftery, A. E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/016214506000001437", "doi": "10.1198/016214506000001437", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


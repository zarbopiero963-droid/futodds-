# 273 — Uncertainty Engine

- Family: `MATH_CALCULATION`
- Category: Incertezza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `INTERPRETATION_ONLY`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\mathcal{U}[\hat{\theta}] = \operatorname{Cal}\!\left( \frac{1}{S}\sum_{s=1}^{S} \delta_{\hat{\theta}_s} \right) \longrightarrow Q_{\alpha}(x)
$$

## Derivation

1. Let $\hat{\theta}$ be a deterministic point estimator derived from a base model $f_\phi$.\n2. Introduce stochastic perturbations $\omega_s$ (e.g., dropout masks, bootstrap resamples, weight noise) to generate $S$ realizations $\hat{\theta}_s = f_{\phi+\omega_s}(x)$.\n3. Form the empirical predictive measure $\hat{P}_S = \frac{1}{S}\sum_{s=1}^S \delta_{\hat{\theta}_s}$.\n4. Apply a calibration operator $\operatorname{Cal}: \mathcal{M}_1(\Theta) \to \mathcal{M}_1(\Theta)$ that enforces marginal coverage $P(Y \in Q_\alpha(X)) \geq 1-\alpha$ via isotonic regression or conformal splitting.\n5. The resulting calibrated distribution $Q_\alpha(x)$ constitutes the engine's output, separating aleatoric ($\operatorname{Var}_{\text{noise}}$) and epistemic ($\operatorname{Var}_{\text{model}}$) components through variance decomposition:\n   $\operatorname{Var}_{\text{total}} = \mathbb{E}_{\text{epi}}[\operatorname{Var}_{\text{ale}}] + \operatorname{Var}_{\text{epi}}[\mathbb{E}_{\text{ale}}]$.

## Variables

```json
[
  {
    "name": "$\\hat{\\theta}$",
    "meaning": "Base point estimate",
    "unit": "Matches target variable"
  },
  {
    "name": "$S$",
    "meaning": "Number of stochastic realizations",
    "unit": "dimensionless count"
  },
  {
    "name": "$\\delta_{\\hat{\\theta}_s}$",
    "meaning": "Dirac measure at realization $s$",
    "unit": "probability mass"
  },
  {
    "name": "$Q_\\alpha(x)$",
    "meaning": "Calibrated predictive distribution at input $x$",
    "unit": "probability density/mass"
  },
  {
    "name": "$\\alpha$",
    "meaning": "Significance level for coverage",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Train base predictor $f_\phi$ on dataset $\mathcal{D}_{\text{train}}$.
- 2. Partition remaining data into calibration set $\mathcal{D}_{\text{cal}}$.
- 3. For each $x \in \mathcal{D}_{\text{cal}}$, generate $S$ forward passes with stochastic masking/resampling to obtain $\{\hat{y}_s\}_{s=1}^S$.
- 4. Compute residuals $r_i = |y_i - \hat{y}_{\text{base}}(x_i)|$ on $\mathcal{D}_{\text{cal}}$.
- 5. Determine conformal quantile $\hat{q} = \lceil (1-\alpha)(1+1)/|\mathcal{D}_{\text{cal}}| \rceil$-th order statistic of $\{r_i\}$.
- 6. Construct prediction sets $Q_\alpha(x) = \{y : |y - \hat{y}_{\text{base}}(x)| \leq \hat{q}\}$ or calibrated density bands.
- 7. Output $Q_\alpha(x)$ as the engine's uncertainty representation.

## Numeric examples

```json
[
  {
    "setup": "Linear regression with heteroscedastic noise. Calibration set size $N_{\\text{cal}}=200$, $\\alpha=0.05$, $S=100$ MC samples per point.",
    "steps": "Compute base predictions $\\hat{y}_i$. Calculate absolute residuals $r_i$. Sort $r_i$. Select rank $k = \\lceil 0.95 \\times 201 \\rceil = 191$. Suppose $r_{(191)} = 2.34$. Set band width $W=2.34$. For new $x$, predict $\\hat{y}=10.0$. Engine outputs $[7.66, 12.34]$ with calibrated coverage.",
    "expected": "Prediction interval $[7.66, 12.34]$ achieving empirical coverage $\\geq 95\\%$ on exchangeable test data."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Probabilistic Forecasts Using Conformal Prediction", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Romano, Y., Sesia, M., & Candes, E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TIT.2020.2979905", "doi": "10.1109/TIT.2020.2979905", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/9004687", "doi": "", "status": "pending_verification"}
- {"title": "Dropout as a Bayesian Approximation: Representing Model Uncertainty in Deep Learning", "doi": "", "status": "pending_verification"}
- {"title": "Gal, Y., & Ghahramani, Z.", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.1506.02142", "doi": "10.48550/arXiv.1506.02142", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1506.02142", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


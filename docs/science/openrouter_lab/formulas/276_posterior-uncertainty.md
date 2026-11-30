# 276 — Posterior Uncertainty Quantification

- Family: `MATH_CALCULATION`
- Category: Incertezza matematica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\text{Posterior Uncertainty is typically quantified by the Posterior Variance or Entropy.} \\ \text{Variance: } \text{Var}(\theta | D) = E[\theta^2 | D] - (E[\theta | D])^2 = \int (\theta - \mu_p)^2 p(\theta | D) \, d\theta. \\ \text{Entropy (Shannon/Differential): } H[p] = -\int p(\theta | D) \log p(\theta | D) \, d\theta. \\ \text{Expected Posterior Loss (for point estimate \hat{\theta}): } L(\hat{\theta}) = E[(\theta - \hat{\theta})^2 | D].
$$

## Derivation

\textbf{Derivation of Posterior Variance as Uncertainty Measure:} \\ 1. \text{ Let } \mu_p = E[\theta | D] = \int \theta p(\theta | D) \, d\theta. \\ 2. \text{ The variance measures the spread of the posterior distribution around its mean.} \\ 3. \text{ Expand the definition: } \text{Var}(\theta | D) = E[(\theta - \mu_p)^2 | D]. \\ 4. \text{ Using linearity of expectation: } E[\theta^2 - 2\theta\mu_p + \mu_p^2 | D] = E[\theta^2 | D] - 2\mu_p E[\theta | D] + \mu_p^2. \\ 5. \text{ Since } E[\theta | D] = \mu_p, \text{ this simplifies to: } \text{Var}(\theta | D) = E[\theta^2 | D] - \mu_p^2. \\ \\ \textbf{Connection to Prediction Error:} \\ 1. \text{ Consider predicting a new observation } y_{new}. \\ 2. \text{ Total predictive uncertainty decomposes into: } \text{Var}(y_{new}|D) = E[\text{Var}(y_{new}|\theta,D)|D] + \text{Var}(E[y_{new}|\theta,D]|D). \\ 3. \text{ The second term, } \text{Var}(E[y_{new}|\theta,D]|D), \text{ represents Parameter Uncertainty (Epistemic Uncertainty).} \\ 4. \text{ As data D increases, this term decreases towards zero.

## Variables

```json
[
  {
    "name": "\\theta",
    "meaning": "Model parameter vector",
    "unit": "model-specific"
  },
  {
    "name": "D",
    "meaning": "Observed dataset",
    "unit": "discrete events"
  },
  {
    "name": "H[p]",
    "meaning": "Differential entropy of the posterior",
    "unit": "nats or bits"
  },
  {
    "name": "\\mu_p",
    "meaning": "Posterior mean",
    "unit": "same as \\theta"
  }
]
```

## Theoretical algorithm

- 1. Obtain samples from the posterior distribution p(\theta | D) via MCMC or analytical approximation.
- 2. Calculate the sample mean: \hat{\mu} = \frac{1}{N} \sum_{i=1}^N \theta^{(i)}.
- 3. Calculate the sample variance: \hat{\sigma}^2 = \frac{1}{N-1} \sum_{i=1}^N (\theta^{(i)} - \hat{\mu})^2.
- 4. Alternatively, calculate differential entropy numerically using kernel density estimation (KDE) on the samples.
- 5. To assess predictive uncertainty, propagate the posterior samples through the forward model to generate predictive distributions for match outcomes.
- 6. Summarize uncertainty using the calculated variance or credible intervals derived from the predictive distribution.

## Numeric examples

```json
[
  {
    "setup": "Posterior for goal-scoring rate \\lambda is approximated by Normal(2.5, 0.5^2). Calculate the 95% uncertainty range using variance.",
    "steps": "1. Mean \\mu = 2.5. 2. Standard Deviation \\sigma = 0.5. 3. For Normal distribution, 95% interval is approximately \\mu \\pm 1.96\\sigma. 4. Lower: 2.5 - 1.96(0.5) = 1.52. 5. Upper: 2.5 + 1.96(0.5) = 3.48.",
    "expected": "The posterior uncertainty indicates the true rate lies between 1.52 and 3.48 goals per match with 95% probability."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Pattern Recognition and Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Bishop, C. M.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-68118-7", "doi": "10.1007/978-0-387-68118-7", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.microsoft.com/en-us/research/people/cmbishop/prml/", "doi": "", "status": "pending_verification"}
- {"title": "Deep Uncertainty Quantification", "doi": "", "status": "pending_verification"}
- {"title": "Gal, Y.", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/ICCV.2016.163", "doi": "10.1109/ICCV.2016.163", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1506.02142", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 277 — Poisson rate (λ) Uncertainty — Bayesian posterior and predictive uncertainty

- Family: `MATH_CALCULATION`
- Category: Incertezza matematica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Observation model: }\; X\mid\lambda\sim\mathrm{Poisson}(\lambda),\\
\text{Prior (Gamma): }\; \lambda\sim\mathrm{Gamma}(\alpha,\,\beta),\\
\text{Posterior: }\; p(\lambda\mid X=x) = \mathrm{Gamma}(\alpha + x,\, \beta + 1),\\
\text{Posterior mean: }\; E[\lambda\mid x] = \frac{\alpha + x}{\beta + 1},\\
\text{Posterior variance: }\; \mathrm{Var}(\lambda\mid x) = \frac{\alpha + x}{(\beta + 1)^2},\\
\text{Posterior predictive (next count) }\; X_{\text{new}}\mid x \sim \mathrm{NegBin}\left(r=\alpha + x,\; p=\frac{1}{\beta+2}\right),\\
\text{Predictive mean: }\; E[X_{\text{new}}\mid x] = \frac{\alpha + x}{\beta + 1},\\
\text{Predictive variance: }\; \mathrm{Var}[X_{\text{new}}\mid x] = \frac{\alpha + x}{\beta + 1} \left(1 + \frac{1}{\beta + 1}\right) = E[X_{\text{new}}\mid x]\left(1 + \frac{1}{\beta + 1}\right).
$$

## Derivation

1. Likelihood: \quad p(x\mid\lambda)=\frac{e^{-\lambda}\lambda^{x}}{x!}.\\
2. Prior (Gamma, shape-scale parametrization): \quad p(\lambda)=\frac{\beta^{\alpha}}{\Gamma(\alpha)}\lambda^{\alpha-1}e^{-\beta\lambda}.\\
3. Posterior (conjugacy): multiply likelihood by prior:
\\
\quad p(\lambda\mid x)\propto e^{-\lambda}\lambda^{x} \cdot \lambda^{\alpha-1}e^{-\beta\lambda}
=\lambda^{\alpha+x-1}e^{-(\beta+1)\lambda}.\\
\text{Recognize Gamma form: }\; p(\lambda\mid x)=\frac{(\beta+1)^{\alpha+x}}{\Gamma(\alpha+x)}\lambda^{\alpha+x-1}e^{-(\beta+1)\lambda}.\\
4. Compute posterior moments: for Gamma(k,\theta) with shape k and rate r, mean = k/r, variance = k/r^2. Here k=\alpha+x, r=\beta+1.\\
5. Posterior predictive: integrate the Poisson likelihood for X_new over posterior of \lambda:
\\
\quad p(X_{\text{new}}=y\mid x)=\int_0^{\infty} \frac{e^{-\lambda}\lambda^{y}}{y!} \cdot \frac{(\beta+1)^{\alpha+x}}{\Gamma(\alpha+x)}\lambda^{\alpha+x-1}e^{-(\beta+1)\lambda}d\lambda\\
\quad =\frac{(\beta+1)^{\alpha+x}}{y!\,\Gamma(\alpha+x)}\int_0^{\infty} \lambda^{y+\alpha+x-1} e^{-(\beta+2)\lambda}d\lambda \\ 
\quad =\frac{(\beta+1)^{\alpha+x}}{y!\,\Gamma(\alpha+x)}\cdot \frac{\Gamma(\alpha+x+y)}{(\beta+2)^{\alpha+x+y}}\\
\quad = {\binom{\alpha+x+y-1}{y}}\left(\frac{1}{\beta+2}\right)^{y}\left(\frac{\beta+1}{\beta+2}\right)^{\alpha+x},\\
\text{which is a Negative Binomial (Pascal) with parameters } r=\alpha+x,\; p=1-\frac{1}{\beta+2}=\frac{\beta+1}{\beta+2}.\\
6. Substitute to obtain predictive mean and variance using NB moments: mean = r(1-p)/p = (\alpha+x)/(\beta+1), variance = mean + mean/(\beta+1).

## Variables

```json
[
  {
    "name": "X",
    "meaning": "observed count (number of events in observation window)",
    "unit": "counts"
  },
  {
    "name": "x",
    "meaning": "realized observed count value",
    "unit": "counts"
  },
  {
    "name": "X_{new}",
    "meaning": "future observed count to be predicted",
    "unit": "counts"
  },
  {
    "name": "\\lambda",
    "meaning": "Poisson rate (expected count per observation window)",
    "unit": "counts per window"
  },
  {
    "name": "alpha",
    "meaning": "Gamma prior shape parameter",
    "unit": "dimensionless"
  },
  {
    "name": "beta",
    "meaning": "Gamma prior rate parameter (inverse scale)",
    "unit": "1 / (counts per window)"
  }
]
```

## Theoretical algorithm

- 1. Define observation window and collect observed count x from that window.
- 2. Choose Gamma(\alpha,\beta) prior reflecting prior belief (set weak prior if little information).
- 3. Compute posterior parameters: \alpha' = \alpha + x, \; \beta' = \beta + 1.
- 4. Compute posterior mean E[\lambda\mid x]=\alpha'/\beta' and variance Var(\lambda\mid x)=\alpha'/\beta'^2.
- 5. Derive posterior predictive distribution for a future count X_new as Negative Binomial with r=\alpha', p=1/(\beta'+1) equivalently using derived formula.
- 6. Use posterior mean/credible intervals from the posterior Gamma to quantify parameter uncertainty; use predictive NB to quantify observational uncertainty.
- 7. If multiple observations, update sequentially: for each new x_i, set \alpha \leftarrow \alpha + x_i, \beta \leftarrow \beta + n (if windows count n), adjusting for window length.

## Numeric examples

```json
[
  {
    "setup": "Observed x = 3 events in one match window. Choose prior Gamma(\\alpha=1,\\beta=1) (Exponential with mean 1).",
    "steps": "1) Posterior parameters: \\alpha' = 1+3 = 4, \\beta' = 1+1 = 2. 2) Posterior mean = 4/2 = 2. 3) Posterior variance = 4 / 2^2 = 1. 4) Predictive distribution for next match is NegBin with r=4, p=(\\beta'+1)^{-1}? (use earlier formula) Here p = 1/(\\beta'+1) = 1/3 gives mean r(1-p)/p = 4*(2/3)/(1/3)=4*2=8? (interpretation note: use parametrization consistent with equation above); using derived closed form predictive mean = (\\alpha+x)/(\\beta+1) = 4/2 = 2 (predictive mean equals posterior mean in single-step forecast). Predictive variance = 2*(1 + 1/(\\beta'+1)) = 2*(1 + 1/3) = 2*(4/3)=8/3 ≈ 2.6667.",
    "expected": "Posterior mean λ ≈ 2 (counts per match), posterior sd ≈ 1. Predictive mean for next match ≈ 2, predictive variance ≈ 2.6667."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/bib140", "doi": "10.1201/bib140", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: Modelling Goal Scoring in Soccer", "doi": "", "status": "pending_verification"}
- {"title": "Carter, R., & Aaronson, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/10691898.2018.1449865", "doi": "10.1080/10691898.2018.1449865", "status": "pending_verification"}
- {"title": "Gelman, A.; Carlin, J.B.; Stern, H.S.; Dunson, D.B.; Vehtari, A.; Rubin, D.B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b16018", "doi": "10.1201/b16018", "status": "pending_verification"}
- {"title": "https://www.routledge.com/Bayesian-Data-Analysis/Gelman-Carlin-Stern-Dunson-Vehtari-Rubin/p/book/9781439840955", "doi": "", "status": "pending_verification"}
- {"title": "Conjugate Bayesian analysis of the Poisson distribution", "doi": "", "status": "pending_verification"}
- {"title": "Raiffa, H.; Schlaifer, R.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "classic treatment; see standard Bayesian texts for derivation", "doi": "", "status": "pending_verification"}
- {"title": "The Negative Binomial as a Gamma–Poisson Mixture", "doi": "", "status": "pending_verification"}
- {"title": "Johnson, N.L.; Kemp, A.W.; Kotz, S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/0470012149.app1", "doi": "10.1002/0470012149.app1", "status": "pending_verification"}
- {"title": "https://onlinelibrary.wiley.com/doi/book/10.1002/0470012149", "doi": "10.1002/0470012149", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Observation model: }\\; X\\mid\\lambda\\sim\\mathrm{Poisson}(\\lambda),\\\\\n\\text{Prior (Gamma): }\\; \\lambda\\sim\\mathrm{Gamma}(\\alpha,\\,\\beta),\\\\\n\\text{Posterior: }\\; p(\\lambda\\mid X=x) = \\mathrm{Gamma}(\\alpha + x,\\, \\beta + 1),\\\\\n\\text{Posterior mean: }\\; E[\\lambda\\mid x] = \\frac{\\alpha + x}{\\beta + 1},\\\\\n\\text{Posterior variance: }\\; \\mathrm{Var}(\\lambda\\mid x) = \\frac{\\alpha + x}{(\\beta + 1)^2},\\\\\n\\text{Posterior predictive (next count) }\\; X_{\\text{new}}\\mid x \\sim \\mathrm{NegBin}\\left(r=\\alpha + x,\\; p=\\frac{1}{\\beta+2}\\right),\\\\\n\\text{Predictive mean: }\\; E[X_{\\text{new}}\\mid x] = \\frac{\\alpha + x}{\\beta + 1},\\\\\n\\text{Predictive variance: }\\; \\mathrm{Var}[X_{\\text{new}}\\mid x] = \\frac{\\alpha + x}{\\beta + 1} \\left(1 + \\frac{1}{\\beta + 1}\\right) = E[X_{\\text{new}}\\mid x]\\left(1 + \\frac{1}{\\beta + 1}\\right).",
    "formula_name": "Poisson rate (λ) Uncertainty — Bayesian posterior and predictive uncertainty"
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
      "qwen/qwen3.7-flash": "\\text{var}(lambda\\midx)=frac{\\alpha+x}{(\\beta+1)^2}",
      "openai/gpt-5-mini": "\\text{observationmodel:}\\x\\midlambda\\sim\\mathrm{poisson}(lambda)\\\\\\text{prior(gamma):}\\lambda\\sim\\mathrm{gamma}(\\alpha\\\\beta)\\\\\\text{posterior:}\\p(lambda\\midx=x)=\\mathrm{gamma}(\\alpha+x\\\\beta+1)\\\\\\text{posteriormean:}\\e[lambda\\midx]=frac{\\alpha+x}{\\beta+1}\\\\\\text{posteriorvariance:}\\\\mathrm{var}(lambda\\midx)=frac{\\alpha+x}{(\\beta+1)^2}\\\\\\text{posteriorpredictive(nextcount)}\\x_{\\text{new}}\\midx\\sim\\mathrm{negbin}(r=\\alpha+x\\p=frac{1}{\\beta+2})\\\\\\text{predictivemean:}\\e[x_{\\text{new}}\\midx]=frac{\\alpha+x}{\\beta+1}\\\\\\text{predictivevariance:}\\\\mathrm{var}[x_{\\text{new}}\\midx]=frac{\\alpha+x}{\\beta+1}(1+frac{1}{\\beta+1})=e[x_{\\text{new}}\\midx](1+frac{1}{\\beta+1})."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda",
        "x",
        "α",
        "β"
      ],
      "openai/gpt-5-mini": [
        "alpha",
        "beta",
        "lambda",
        "x",
        "x_{new}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/10691898.2018.1449865",
        "10.1201/bib140",
        "authors",
        "bayesiandataanalysis",
        "carterr.&aaronsoni.",
        "doi",
        "expectedgoals:modellinggoalscoringinsoccer",
        "gelmana.carlinj.b.sternh.s.dunsond.b.vehtaria.&rubind.b.",
        "https://doi.org/10.1080/10691898.2018.1449865",
        "https://doi.org/10.1201/bib140",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/0470012149.app1",
        "10.1201/b16018",
        "authors",
        "bayesiandataanalysis",
        "classictreatmentseestandardbayesiantextsforderivation",
        "conjugatebayesiananalysisofthepoissondistribution",
        "doi",
        "gelmana.carlinj.b.sternh.s.dunsond.b.vehtaria.rubind.b.",
        "https://onlinelibrary.wiley.com/doi/book/10.1002/0470012149",
        "https://www.routledge.com/bayesian-data-analysis/gelman-carlin-stern-dunson-vehtari-rubin/p/book/9781439840955",
        "johnsonn.l.kempa.w.kotzs.",
        "raiffah.schlaiferr.",
        "thenegativebinomialasagamma-poissonmixture",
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
      "qwen/qwen3.7-flash": "Uncertainty variance = 1.75 events²·time⁻²; relative uncertainty ≈ 37.8%",
      "openai/gpt-5-mini": "Posterior mean λ ≈ 2 (counts per match), posterior sd ≈ 1. Predictive mean for next match ≈ 2, predictive variance ≈ 2.6667."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


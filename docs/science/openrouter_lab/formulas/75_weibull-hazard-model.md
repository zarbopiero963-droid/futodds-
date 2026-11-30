# 75 — Weibull Hazard Model (Parametric Survival, Proportional Hazards and Accelerated Failure Time forms)

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\begin{aligned}
&\text{Baseline Weibull survival and hazard (scale }\lambda>0,\; k>0\text{):}\\
&\quad S_0(t)=\exp\left(-\left(\frac{t}{\lambda}\right)^k\right),\\
&\quad f_0(t)=\frac{k}{\lambda}\left(\frac{t}{\lambda}\right)^{k-1} \exp\left(-\left(\frac{t}{\lambda}\right)^k\right),\\
&\quad h_0(t)=\frac{f_0(t)}{S_0(t)}=\frac{k}{\lambda}\left(\frac{t}{\lambda}\right)^{k-1}.\\
&\text{Proportional hazards (PH) Weibull with covariates }x:\quad h(t\mid x)=h_0(t)\exp(x^T\beta),\\
&\quad S(t\mid x)=\exp\left(-\exp(x^T\beta)\left(\frac{t}{\lambda}\right)^k\right).\\
&\text{Accelerated failure time (AFT) parametrisation (log-linear): }\log T=\mu+\sigma W,\; W\sim\text{Gumbel}(0,1)\\
&\quad\text{with }\sigma=1/k,\;\mu=\log\lambda - (\gamma/ k),\;\gamma\approx0.57721\\
&\quad\text{so }S(t\mid x)=\exp\left(-\left(\frac{t}{\tilde\lambda(x)}\right)^k\right),\;\tilde\lambda(x)=\lambda\exp(-x^T\beta/k).\\
\end{aligned}
$$

## Derivation

\begin{aligned}
&\text{Start from Weibull CDF: }F_0(t)=1-\exp\left(-\left(\tfrac{t}{\lambda}\right)^k\right).\\
&\text{Thus }S_0(t)=1-F_0(t)=\exp\left(-\left(\tfrac{t}{\lambda}\right)^k\right).\\
&\text{Differentiate }S_0:\quad f_0(t)=-\frac{d}{dt}S_0(t)=\frac{k}{\lambda}\left(\tfrac{t}{\lambda}\right)^{k-1} \exp\left(-\left(\tfrac{t}{\lambda}\right)^k\right).\\
&\text{Hazard }h_0(t)=\frac{f_0(t)}{S_0(t)}=\frac{k}{\lambda}\left(\tfrac{t}{\lambda}\right)^{k-1}.\\
&\text{Introduce multiplicative covariate effect (PH): assume }h(t\mid x)=h_0(t)\psi(x),\;\psi(x)=\exp(x^T\beta).\\
&\text{Then }S(t\mid x)=\exp\left(-\int_0^t h(u\mid x)\,du\right)=\exp\left(-\exp(x^T\beta)\int_0^t h_0(u)\,du\right).\\
&\text{Compute }\int_0^t h_0(u)\,du=\int_0^t \frac{k}{\lambda}\left(\tfrac{u}{\lambda}\right)^{k-1}du=\left(\tfrac{t}{\lambda}\right)^k.\\
&\text{Hence }S(t\mid x)=\exp\left(-\exp(x^T\beta)\left(\tfrac{t}{\lambda}\right)^k\right).\\
&\text{AFT link: write }S(t\mid x)=S_0\left(t\exp(-x^T\beta/k)\right)\Rightarrow \tilde\lambda(x)=\lambda\exp(-x^T\beta/k).\\
&\text{To relate to log-linear representation let }T=\exp(\mu+\sigma W),\;W\text{ with CDF }F_W(w)=1-\exp(-e^w).\\
&\text{Then }P(T>t)=P(W>\tfrac{\ln t-\mu}{\sigma})=\exp\left(-\exp\left(\tfrac{\ln t-\mu}{\sigma}\right)\right) =\exp\left(-\left(\tfrac{t}{e^{\mu}}\right)^{1/\sigma}\right).\\
&\text{Match with Weibull: }k=1/\sigma,\;\lambda=e^{\mu}.\\
\end{aligned}

## Variables

```json
[
  {
    "name": "t",
    "meaning": "time to event (observation time)",
    "unit": "time (e.g. days, years)"
  },
  {
    "name": "\\lambda",
    "meaning": "Weibull scale parameter (baseline)",
    "unit": "same as t"
  },
  {
    "name": "k",
    "meaning": "Weibull shape parameter",
    "unit": "dimensionless"
  },
  {
    "name": "h_0(t)",
    "meaning": "baseline hazard at time t",
    "unit": "1/time"
  },
  {
    "name": "S_0(t)",
    "meaning": "baseline survival function at time t (probability)",
    "unit": "unitless"
  },
  {
    "name": "x",
    "meaning": "covariate vector (features)",
    "unit": "depends on covariates"
  },
  {
    "name": "\\beta",
    "meaning": "regression coefficients for covariates (log hazard ratio)",
    "unit": "dimensionless"
  },
  {
    "name": "\\psi(x)=\\exp(x^T\\beta)",
    "meaning": "multiplicative hazard factor",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Specify model form: choose PH or AFT parametrisation and likelihood for observed (possibly right-censored) data.
- 2. Write complete-data likelihood for n subjects: for subject i with observed time t_i and event indicator d_i (1=event,0=censor): L=\prod_{i=1}^n [f(t_i\mid x_i)]^{d_i}[S(t_i\mid x_i)]^{1-d_i}.
- 3. Substitute Weibull f and S (with covariates): compute log-likelihood \ell(\theta)=\sum_i d_i\log h(t_i\mid x_i)-\sum_i\int_0^{t_i} h(u\mid x_i)du where \theta=(\lambda,k,\beta).
- 4. For frequentist MLE: maximize \ell(\theta) w.r.t parameters using numerical optimization (Newton-Raphson, BFGS), compute Hessian for covariance.
- 5. For Bayesian inference: specify priors for parameters, compute posterior p(\theta\mid data) \propto L(\theta)p(\theta) and sample/approximate (e.g. Laplace or MCMC).
- 6. Check model fit: residuals (Cox-Snell), graphical checks against nonparametric Kaplan–Meier or Cox partial likelihood, test proportionality if PH used.
- 7. Prediction: compute survival probabilities S(t\mid x) and hazard h(t\mid x); for predictive distributions integrate over posterior if Bayesian.
- 8. Sensitivity: probe priors, include frailty terms or time-varying covariates if independence assumptions fail.

## Numeric examples

```json
[
  {
    "setup": "n=3 subjects, covariate x (binary): x_1=0,d_1=1,t_1=2; x_2=1,d_2=1,t_2=3; x_3=0,d_3=0,t_3=4 (right-censored). Assume \\lambda=2, k=1.5, \\beta=\\log 2 (i.e. hazard ratio 2 for x=1).",
    "steps": "Compute baseline cumulative hazard H_0(t)=(t/\\lambda)^k. For i=1: H_0(2)=(2/2)^{1.5}=1^{1.5}=1. For i=2: H_0(3)=(3/2)^{1.5}=1.5^{1.5}\\approx1.837. For i=3: H_0(4)=(4/2)^{1.5}=2^{1.5}\\approx2.828.\nCompute subject-specific cumulative hazard H_i=\\exp(x_i^T\\beta) H_0(t_i). For i=1 x=0 => factor=1 => H_1=1. i=2 x=1 => factor=2 => H_2\\approx3.674. i=3 x=0 => H_3\\approx2.828.\nLikelihood contributions: for events: f(t)=h(t)S(t)=h(t)\\exp(-H_i); for censored: S(t)=\\exp(-H_i). Compute h(t)= (k/\\lambda)(t/\\lambda)^{k-1} \\exp(x^T\\beta). For i=1 baseline h_0(2)=(1.5/2)*(1)^{0.5}=0.75. h_1=0.75. f_1=0.75*e^{-1}=0.75*0.3679=0.2759.\nFor i=2 baseline h_0(3)=(1.5/2)*(1.5)^{0.5}=0.75*1.2247=0.9185. h_2=0.9185*2=1.837. f_2=1.837*e^{-3.674}=1.837*0.0254=0.0467.\nFor i=3 censored S_3=e^{-2.828}=0.0592.\nTotal likelihood L=f_1 f_2 S_3 \\approx 0.2759*0.0467*0.0592\\approx7.62\\times10^{-4}.",
    "expected": "Likelihood approximately 7.6e-4; log-likelihood approx \\ln L\\approx -7.18."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Regression Analysis of Censored Data", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Kalbfleisch, J.D., Prentice, R.L.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4612-4380-9", "doi": "10.1007/978-1-4612-4380-9", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Methods for Survival Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "Lee, E.T., Wang, J.W.", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9781420036159", "doi": "10.1201/9781420036159", "status": "pending_verification"}
- {"title": "https://www.taylorfrancis.com/books/9781420036159", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models Based on Counting Processes", "authors": "A. A. Andersen, O. Borgan, R. Gill, N. Keiding (editors)", "year": 1993, "doi": "10.1007/978-1-4757-2487-9", "url": "https://doi.org/10.1007/978-1-4757-2487-9", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Survival Analysis: Techniques for Censored and Truncated Data", "authors": "John P. Klein, Melvin L. Moeschberger", "year": 2003, "doi": "10.1007/b97377", "url": "https://doi.org/10.1007/b97377", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A tutorial on survival analysis", "authors": "M. Kleinbaum, M. Klein", "year": 2012, "doi": "10.1007/978-1-4419-6646-9", "url": "https://doi.org/10.1007/978-1-4419-6646-9", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n&\\text{Baseline Weibull survival and hazard (scale }\\lambda>0,\\; k>0\\text{):}\\\\\n&\\quad S_0(t)=\\exp\\left(-\\left(\\frac{t}{\\lambda}\\right)^k\\right),\\\\\n&\\quad f_0(t)=\\frac{k}{\\lambda}\\left(\\frac{t}{\\lambda}\\right)^{k-1} \\exp\\left(-\\left(\\frac{t}{\\lambda}\\right)^k\\right),\\\\\n&\\quad h_0(t)=\\frac{f_0(t)}{S_0(t)}=\\frac{k}{\\lambda}\\left(\\frac{t}{\\lambda}\\right)^{k-1}.\\\\\n&\\text{Proportional hazards (PH) Weibull with covariates }x:\\quad h(t\\mid x)=h_0(t)\\exp(x^T\\beta),\\\\\n&\\quad S(t\\mid x)=\\exp\\left(-\\exp(x^T\\beta)\\left(\\frac{t}{\\lambda}\\right)^k\\right).\\\\\n&\\text{Accelerated failure time (AFT) parametrisation (log-linear): }\\log T=\\mu+\\sigma W,\\; W\\sim\\text{Gumbel}(0,1)\\\\\n&\\quad\\text{with }\\sigma=1/k,\\;\\mu=\\log\\lambda - (\\gamma/ k),\\;\\gamma\\approx0.57721\\\\\n&\\quad\\text{so }S(t\\mid x)=\\exp\\left(-\\left(\\frac{t}{\\tilde\\lambda(x)}\\right)^k\\right),\\;\\tilde\\lambda(x)=\\lambda\\exp(-x^T\\beta/k).\\\\\n\\end{aligned}",
    "formula_name": "Weibull Hazard Model (Parametric Survival, Proportional Hazards and Accelerated Failure Time forms)"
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
      "qwen/qwen3.7-flash": "h(t\\mid\\mathbf{x})=lambdapt^{p-1}\\exp(\\boldsymbol{\\beta}^\\top\\mathbf{x})\\quads(t\\mid\\mathbf{x})=\\exp(-lambdat^p\\exp(\\boldsymbol{\\beta}^\\top\\mathbf{x}))",
      "openai/gpt-5-mini": "\\begin{aligned}&\\text{baselineweibullsurvivalandhazard(scale}lambda>0\\k>0\\text{):}\\\\&\\quads_0(t)=\\exp(-(frac{t}{lambda})^k)\\\\&\\quadf_0(t)=frac{k}{lambda}(frac{t}{lambda})^{k-1}\\exp(-(frac{t}{lambda})^k)\\\\&\\quadh_0(t)=frac{f_0(t)}{s_0(t)}=frac{k}{lambda}(frac{t}{lambda})^{k-1}.\\\\&\\text{proportionalhazards(ph)weibullwithcovariates}x:\\quadh(t\\midx)=h_0(t)\\exp(x^t\\beta)\\\\&\\quads(t\\midx)=\\exp(-\\exp(x^t\\beta)(frac{t}{lambda})^k).\\\\&\\text{acceleratedfailuretime(aft)parametrisation(log-linear):}\\logt=mu+sigmaw\\w\\sim\\text{gumbel}(01)\\\\&\\quad\\text{with}sigma=1/k\\mu=\\loglambda-(\\gamma/k)\\\\gamma\\approx0.57721\\\\&\\quad\\text{so}s(t\\midx)=\\exp(-(frac{t}{\\tildelambda(x)})^k)\\\\tildelambda(x)=lambda\\exp(-x^t\\beta/k).\\\\\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\boldsymbol{\\beta}",
        "\\mathbf{x}",
        "lambda",
        "p",
        "t"
      ],
      "openai/gpt-5-mini": [
        "\\beta",
        "\\psi(x)=\\exp(x^t\\beta)",
        "h_0(t)",
        "k",
        "lambda",
        "s_0(t)",
        "t",
        "x"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4612-4380-9",
        "10.1201/9781420036159",
        "authors",
        "doi",
        "https://link.springer.com/book/10.1007/978-1-4612-4380-9",
        "https://www.taylorfrancis.com/books/9781420036159",
        "kalbfleischj.d.prenticer.l.",
        "leee.t.wangj.w.",
        "statisticalmethodsforsurvivaldataanalysis",
        "theregressionanalysisofcensoreddata",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4419-6646-9",
        "10.1007/978-1-4757-2487-9",
        "10.1007/b97377"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "h(45) \\approx 0.546 min^{-1}, S(45) \\approx 0.294",
      "openai/gpt-5-mini": "Likelihood approximately 7.6e-4; log-likelihood approx \\ln L\\approx -7.18."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


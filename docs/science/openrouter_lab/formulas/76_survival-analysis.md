# 76 — General Survival Analysis Framework (Likelihood for Censored Data, Cox Proportional Hazards, Kaplan–Meier, and Frailty Extensions)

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
&\text{Data: }\{(t_i,d_i,x_i)\}_{i=1}^n,\quad d_i=1_{\{\text{event}\}}.\\
&\text{General likelihood for independent right-censored observations: }L(\theta)=\prod_{i=1}^n f(t_i\mid x_i,\theta)^{d_i} S(t_i\mid x_i,\theta)^{1-d_i}.\\
&\text{Equivalently in hazard form: }\ell(\theta)=\sum_i d_i\log h(t_i\mid x_i,\theta)-\sum_i\int_0^{t_i} h(u\mid x_i,\theta)\,du.\\
&\text{Cox partial likelihood (semiparametric PH): }L_p(\beta)=\prod_{i:d_i=1}\frac{\exp(x_i^T\beta)}{\sum_{j\in R(t_i)}\exp(x_j^T\beta)},\\
&\text{with risk set }R(t)=\{j: t_j\ge t\}.\\
&\text{Kaplan--Meier (nonparametric estimator of }S(t)):\\
&\quad\hat S_{KM}(t)=\prod_{t_i\le t}\left(1-\frac{d_i}{n_i}\right),\quad n_i=\#\{\text{at risk just before }t_i\}.\\
&\text{Frailty model (shared frailty u with density g): }h(t\mid x,u)=u\,h_0(t)\exp(x^T\beta),\\
&\quad\text{marginal survival }S(t\mid x)=\int_0^{\infty}\exp\left(-u\exp(x^T\beta)H_0(t)\right)g(u)\,du.
\end{aligned}
$$

## Derivation

\begin{aligned}
&\text{Start from independent subject contributions: observed time }t_i=\min(T_i,C_i),\ d_i=1_{\{T_i\le C_i\}}.\\
&\text{Density contribution: }\begin{cases} f_T(t_i)S_C(t_i) & d_i=1,\\ S_T(t_i)f_C(t_i) & d_i=0.\end{cases}\text{ If censoring independent, conditional likelihood factorizes to }f_T^{d_i}S_T^{1-d_i}.\\
&\text{This yields }L=\prod f(t_i)^{d_i}S(t_i)^{1-d_i}.\\
&\text{Express via hazard: }f(t)=h(t)\exp\left(-\int_0^t h(u)du\right),\ S(t)=\exp\left(-\int_0^t h(u)du\right).\\
&\text{Plugging in gives log-likelihood form used above.}\\
&\text{Cox partial likelihood: assume }h(t\mid x)=h_0(t)\exp(x^T\beta).\text{ The partial likelihood for }\beta\text{ conditions out }h_0(t).\\
&\text{At each event time }t_{(i)}\text{ the probability the observed subject fails given one failure is }\frac{h_0(t)\exp(x_i^T\beta)}{\sum_{j\in R(t)} h_0(t)\exp(x_j^T\beta)}=\frac{\exp(x_i^T\beta)}{\sum_{j\in R(t)}\exp(x_j^T\beta)}.\\
&\text{Multiply over all observed failures to get }L_p(\beta).
\end{aligned}

## Variables

```json
[
  {
    "name": "t_i",
    "meaning": "observed time for subject i (event or censoring)",
    "unit": "time"
  },
  {
    "name": "d_i",
    "meaning": "event indicator (1=event observed,0=censored)",
    "unit": "binary"
  },
  {
    "name": "x_i",
    "meaning": "covariate vector for subject i",
    "unit": "varies"
  },
  {
    "name": "h(t\\mid x,\\theta)",
    "meaning": "hazard function",
    "unit": "1/time"
  },
  {
    "name": "S(t\\mid x,\\theta)",
    "meaning": "survival function",
    "unit": "unitless"
  },
  {
    "name": "H_0(t)=\\int_0^t h_0(u)du",
    "meaning": "cumulative baseline hazard",
    "unit": "unitless"
  }
]
```

## Theoretical algorithm

- 1. Data preparation: construct (t_i,d_i,x_i), compute risk sets R(t) for event times; account for ties (Breslow/Efron).
- 2. Choose approach: nonparametric (KM), semiparametric (Cox), parametric (Weibull/Gompertz/Burr) or frailty extension.
- 3a. For KM: compute \hat S_{KM}(t) via product limit at observed event times.
- 3b. For Cox: maximize partial log-likelihood \ell_p(\beta)=\sum_{i:d_i=1}\left(x_i^T\beta-\log\sum_{j\in R(t_i)}\exp(x_j^T\beta)\right). Use Newton-Raphson.
- 3c. For parametric: maximize full log-likelihood or Bayesian posterior (see Weibull slot for parametric derivations).
- 4. Handle ties: use Breslow (approx), Efron (better), or exact discrete methods depending on event multiplicity.
- 5. Diagnostics: Schoenfeld residuals test proportionality, Martingale residuals for functional form, compare predicted vs KM.
- 6. Extensions: include time-dependent covariates, stratification, or frailty terms if clustering present.
- 7. Prediction: compute survival/hazard for covariate profiles; for cluster-level predictions integrate frailty posterior/marginal.

## Numeric examples

```json
[
  {
    "setup": "Cox partial likelihood for three subjects with event order: subject 1 fails at t=2 (x_1=0), subject 2 fails at t=3 (x_2=1), subject 3 censored at t=4 (x_3=0).",
    "steps": "Risk sets: at t=2, R(2)={1,2,3}; at t=3, R(3)={2,3}.\nPartial likelihood L_p= [exp(0)/ (e^{0}+e^{1}+e^{0})] * [exp(1)/(e^{1}+e^{0})] = [1/(1+e+1)] * [e/(e+1)]. Numerically e\\approx2.71828. First term=1/4.71828=0.21196. Second term=2.71828/3.71828=0.73106. Product=0.1549. Log-partial-likelihood approx -1.864.",
    "expected": "Maximize over \\beta to find MLE; here a single-point evaluation gives likelihood ~0.155 and log-partial-likelihood ~-1.864."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Regression Models and Life-Tables", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "D. R. Cox", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2985181", "doi": "10.2307/2985181", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The Statistical Analysis of Failure Time Data", "doi": "", "status": "pending_verification"}
- {"title": "J. D. Kalbfleisch, R. L. Prentice", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781118032985", "doi": "10.1002/9781118032985", "status": "pending_verification"}
- {"title": "On the use and interpretation of the Kaplan-Meier estimator and related statistics in clinical trials", "doi": "", "status": "pending_verification"}
- {"title": "E. L. Kaplan and P. Meier", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2281868", "doi": "10.2307/2281868", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n&\\text{Data: }\\{(t_i,d_i,x_i)\\}_{i=1}^n,\\quad d_i=1_{\\{\\text{event}\\}}.\\\\\n&\\text{General likelihood for independent right-censored observations: }L(\\theta)=\\prod_{i=1}^n f(t_i\\mid x_i,\\theta)^{d_i} S(t_i\\mid x_i,\\theta)^{1-d_i}.\\\\\n&\\text{Equivalently in hazard form: }\\ell(\\theta)=\\sum_i d_i\\log h(t_i\\mid x_i,\\theta)-\\sum_i\\int_0^{t_i} h(u\\mid x_i,\\theta)\\,du.\\\\\n&\\text{Cox partial likelihood (semiparametric PH): }L_p(\\beta)=\\prod_{i:d_i=1}\\frac{\\exp(x_i^T\\beta)}{\\sum_{j\\in R(t_i)}\\exp(x_j^T\\beta)},\\\\\n&\\text{with risk set }R(t)=\\{j: t_j\\ge t\\}.\\\\\n&\\text{Kaplan--Meier (nonparametric estimator of }S(t)):\\\\\n&\\quad\\hat S_{KM}(t)=\\prod_{t_i\\le t}\\left(1-\\frac{d_i}{n_i}\\right),\\quad n_i=\\#\\{\\text{at risk just before }t_i\\}.\\\\\n&\\text{Frailty model (shared frailty u with density g): }h(t\\mid x,u)=u\\,h_0(t)\\exp(x^T\\beta),\\\\\n&\\quad\\text{marginal survival }S(t\\mid x)=\\int_0^{\\infty}\\exp\\left(-u\\exp(x^T\\beta)H_0(t)\\right)g(u)\\,du.\n\\end{aligned}",
    "formula_name": "General Survival Analysis Framework (Likelihood for Censored Data, Cox Proportional Hazards, Kaplan–Meier, and Frailty Extensions)"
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
      "qwen/qwen3.7-flash": "l(\\boldsymbol{\\beta})=\\prod_{i:d_i=1}frac{\\exp(\\boldsymbol{\\beta}^\\top\\mathbf{x}_i)}{sum_{j\\inr_i}\\exp(\\boldsymbol{\\beta}^\\top\\mathbf{x}_j)}\\quad\\hat{lambda}_0(t)=sum_{t_i\\leqt}frac{d_i}{sum_{j\\inr_i}\\exp(\\hat{\\boldsymbol{\\beta}}^\\top\\mathbf{x}_j)}",
      "openai/gpt-5-mini": "\\begin{aligned}&\\text{data:}\\{(t_id_ix_i)\\}_{i=1}^n\\quadd_i=1_{\\{\\text{event}\\}}.\\\\&\\text{generallikelihoodforindependentright-censoredobservations:}l(\\theta)=\\prod_{i=1}^nf(t_i\\midx_i\\theta)^{d_i}s(t_i\\midx_i\\theta)^{1-d_i}.\\\\&\\text{equivalentlyinhazardform:}\\ell(\\theta)=sum_id_i\\logh(t_i\\midx_i\\theta)-sum_iint_0^{t_i}h(u\\midx_i\\theta)\\du.\\\\&\\text{coxpartiallikelihood(semiparametricph):}l_p(\\beta)=\\prod_{i:d_i=1}frac{\\exp(x_i^t\\beta)}{sum_{j\\inr(t_i)}\\exp(x_j^t\\beta)}\\\\&\\text{withriskset}r(t)=\\{j:t_j\\get\\}.\\\\&\\text{kaplan--meier(nonparametricestimatorof}s(t)):\\\\&\\quad\\hats_{km}(t)=\\prod_{t_i\\let}(1-frac{d_i}{n_i})\\quadn_i=\\#\\{\\text{atriskjustbefore}t_i\\}.\\\\&\\text{frailtymodel(sharedfrailtyuwithdensityg):}h(t\\midxu)=u\\h_0(t)\\exp(x^t\\beta)\\\\&\\quad\\text{marginalsurvival}s(t\\midx)=int_0^{\\infty}\\exp(-u\\exp(x^t\\beta)h_0(t))g(u)\\du.\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\boldsymbol{\\beta}",
        "\\mathbf{x}_i",
        "d_i",
        "r_i",
        "t"
      ],
      "openai/gpt-5-mini": [
        "d_i",
        "h(t\\midx\\theta)",
        "h_0(t)=int_0^th_0(u)du",
        "s(t\\midx\\theta)",
        "t_i",
        "x_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "openai/gpt-5-mini": [
        "10.1002/9781118032985",
        "10.2307/2281868",
        "10.2307/2985181",
        "authors",
        "d.r.cox",
        "doi",
        "e.l.kaplanandp.meier",
        "https://doi.org/10.1002/9781118032985",
        "https://doi.org/10.2307/2281868",
        "https://doi.org/10.2307/2985181",
        "j.d.kalbfleischr.l.prentice",
        "ontheuseandinterpretationofthekaplan-meierestimatorandrelatedstatisticsinclinicaltrials",
        "regressionmodelsandlife-tables",
        "thestatisticalanalysisoffailuretimedata",
        "title",
        "url",
        "year"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


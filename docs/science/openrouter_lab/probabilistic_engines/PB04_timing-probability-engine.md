# PB04 — Non-Homogeneous Poisson Process for Event Timing

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(N(t, t+\Delta t) = k) = \frac{\left(\int_t^{t+\Delta t} \lambda(s)  ds\right)^k e^{-\int_t^{t+\Delta t} \lambda(s)  ds}}{k!}
$$

## Derivation

1. Assume goal timing follows a Poisson process with time-dependent intensity $\lambda(t)$. \\ 2. For small $\Delta t$, $\int_t^{t+\Delta t} \lambda(s) ds \approx \lambda(t) \Delta t$. \\ 3. Probability of $k$ events in $[t, t+\Delta t]$ is derived from Poisson PMF with parameter $\Lambda = \int_t^{t+\Delta t} \lambda(s) ds$.

## Variables

```json
[
  {
    "name": "t",
    "meaning": "Match time elapsed",
    "unit": "minutes"
  },
  {
    "name": "\\Delta t",
    "meaning": "Time interval length",
    "unit": "minutes"
  },
  {
    "name": "k",
    "meaning": "Number of events in interval",
    "unit": "count"
  },
  {
    "name": "\\lambda(t)",
    "meaning": "Time-varying event intensity function",
    "unit": "events/minute"
  }
]
```

## Theoretical algorithm

- 1. Estimate intensity function $\lambda(t)$ from historical event timings (e.g., kernel smoothing or MLE for parametric form).
- 2. For target interval $[t_a, t_b]$, compute $\Lambda = \int_{t_a}^{t_b} \lambda(s) ds$.
- 3. Compute probability of k events using Poisson PMF: $P(K=k) = \frac{\Lambda^k e^{-\Lambda}}{k!}$.

## Numeric examples

```json
[
  {
    "setup": "$\\lambda(t) = 0.03$ (constant), $t=40$ min, $\\Delta t=5$ min, compute P(≥1 goal)",
    "steps": "$\\Lambda = 0.03 \\times 5 = 0.15$; $P(k\\geq1) = 1 - e^{-0.15} = 0.1393$",
    "expected": "13.93% probability"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Survival Analysis: Techniques for Censored and Truncated Data", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Klein, J. P., & Moeschberger, M. L.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/b97356", "doi": "10.1007/b97356", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling goal times in soccer using non-homogeneous Poisson processes", "doi": "", "status": "pending_verification"}
- {"title": "McHale, I. G., & Collett, D.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10463-016-0563-5", "doi": "10.1007/s10463-016-0563-5", "status": "pending_verification"}
- {"title": "Statistical Inference for Inhomogeneous Poisson Processes", "authors": "Ibrahim, T. et al.", "year": 2003, "doi": "10.1007/s11222-003-9031-5", "url": "", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Hawkes Processes in Finance", "authors": "Bacry, E., Mastromatteo, I., Muzy, J.-F.", "year": 2015, "doi": "10.1103/RevModPhys.88.045005", "url": "", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Cox Processes and their Applications", "authors": "Møller, J., Syversveen, A.R., Waagepetersen, R.P.", "year": 1998, "doi": "10.1111/1467-9868.00149", "url": "", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Use of Weibull Distributions in Survival Analysis", "authors": "Klein, J.P., Moeschberger, M.L.", "year": 2003, "doi": "10.1007/978-1-4757-2282-2", "url": "", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling the occurrence of sporting events", "doi": "", "status": "pending_verification"}
- {"title": "D. R. Cox, P. A. W. Lewis", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/biomet/53.3-4.429", "doi": "10.1093/biomet/53.3-4.429", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }N(t)\\text{ be count of events by time }t.\\\\\n\\text{Conditional on latent state }Z:\\; N(t)\\sim\\text{NHPP}\\left(\\Lambda_Z(t)\\right),\\\\\n\\text{with cumulative intensity }\\Lambda_Z(t)=\\int_0^t \\lambda_Z(s)\\,ds,\\\\\n\\text{and }\\lambda_Z(t)=\\sum_{k=1}^{K} w_k(Z)\\,\\gamma_k(t;\\theta_k) + \\epsilon(t),\\\\\n\\text{where }\\gamma_k(t;\\theta_k) = \\frac{\\alpha_k}{\\beta_k} \\left(\\frac{t}{\\beta_k}\\right)^{\\alpha_k-1} e^{-(t/\\beta_k)^{\\alpha_k}}\\ \\text{(Weibull kernel)},\\\\\n\\text{or more generally }\\gamma_k(t;\\theta_k)=\\sum_{m=1}^{M_k} p_{km} e^{-\\mu_{km} t}.\\\\\n\\text{Marginal likelihood: }P\\{N(t)=n\\}=\\int P\\{N(t)=n\\mid Z\\}\\,dF_Z,\\\\\n\\text{with }P\\{N(t)=n\\mid Z\\}=\\frac{\\Lambda_Z(t)^n e^{-\\Lambda_Z(t)}}{n!}.",
    "formula_name": "Timing Probability Engine (TPE): Nonhomogeneous Poisson Process with Coxian Intensity and Hazard Mixture"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(N(t, t+\\Delta t) = k) = \\frac{\\left(\\int_t^{t+\\Delta t} \\lambda(s)  ds\\right)^k e^{-\\int_t^{t+\\Delta t} \\lambda(s)  ds}}{k!}",
    "formula_name": "Non-Homogeneous Poisson Process for Event Timing"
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
      "qwen/qwen3.7-flash": "p(t\\leqt\\midt>t_0)=1-\\exp(-int_{t_0}^{t}lambda(u)\\du)",
      "openai/gpt-5-mini": "\\text{let}n(t)\\text{becountofeventsbytime}t.\\\\\\text{conditionalonlatentstate}z:\\n(t)\\sim\\text{nhpp}(lambda_z(t))\\\\\\text{withcumulativeintensity}lambda_z(t)=int_0^tlambda_z(s)\\ds\\\\\\text{and}lambda_z(t)=sum_{k=1}^{k}w_k(z)\\\\gamma_k(t\\theta_k)+\\epsilon(t)\\\\\\text{where}\\gamma_k(t\\theta_k)=frac{\\alpha_k}{\\beta_k}(frac{t}{\\beta_k})^{\\alpha_k-1}e^{-(t/\\beta_k)^{\\alpha_k}}\\\\text{(weibullkernel)}\\\\\\text{ormoregenerally}\\gamma_k(t\\theta_k)=sum_{m=1}^{m_k}p_{km}e^{-mu_{km}t}.\\\\\\text{marginallikelihood:}p\\{n(t)=n\\}=intp\\{n(t)=n\\midz\\}\\df_z\\\\\\text{with}p\\{n(t)=n\\midz\\}=frac{lambda_z(t)^ne^{-lambda_z(t)}}{n!}.",
      "deepseek/deepseek-r1-0528": "p(n(tt+\\deltat)=k)=frac{(int_t^{t+\\deltat}lambda(s)ds)^ke^{-int_t^{t+\\deltat}lambda(s)ds}}{k!}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda(t)",
        "s(t)",
        "t",
        "t_0"
      ],
      "openai/gpt-5-mini": [
        "\\alpha_k\\beta_k",
        "\\epsilon(t)",
        "\\gamma_k(t\\theta_k)",
        "lambda(t)lambda_z(t)",
        "n(t)n",
        "tt_it",
        "w_k(z)",
        "z"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\deltat",
        "k",
        "lambda(t)",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/b97356",
        "10.1007/s10463-016-0563-5",
        "authors",
        "doi",
        "https://doi.org/10.1007/b97356",
        "https://doi.org/10.1007/s10463-016-0563-5",
        "kleinj.p.&moeschbergerm.l.",
        "mchalei.g.&collettd.",
        "modellinggoaltimesinsoccerusingnon-homogeneouspoissonprocesses",
        "survivalanalysis:techniquesforcensoredandtruncateddata",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4757-2282-2",
        "10.1007/s11222-003-9031-5",
        "10.1103/revmodphys.88.045005",
        "10.1111/1467-9868.00149"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1093/biomet/53.3-4.429",
        "authors",
        "d.r.coxp.a.w.lewis",
        "doi",
        "https://doi.org/10.1093/biomet/53.3-4.429",
        "modellingtheoccurrenceofsportingevents",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "INTERPRETATION_ONLY",
      "openai/gpt-5-mini": "STANDARD_SCIENTIFIC",
      "deepseek/deepseek-r1-0528": "STANDARD_SCIENTIFIC"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "0.3297 (32.97% conditional probability)",
      "openai/gpt-5-mini": "Predictive probability of exactly 1 event in match: P(N(90)=1)=\\Lambda(90)e^{-\\Lambda(90)}≈0.9745 e^{-0.9745}≈0.9745*0.3774≈0.3677.",
      "deepseek/deepseek-r1-0528": "13.93% probability"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# I69 — Pressure Persistence (PP)

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\mathrm{PP}_t(\tau) \;=\; \frac{\mathrm{Cov}\big(P_t, P_{t-\tau}\big)}{\sqrt{\mathrm{Var}(P_t)\,\mathrm{Var}(P_{t-\tau})}} \quad (=\;\rho_{P}(\tau)),\\
\text{with }P_t = \frac{\sum_{i\in S_t} w_{i,t} b_{i,t}}{\sum_{i\in S_t} w_{i,t}}. 
$$

## Derivation

1. Define aggregate pressure proxy P_t as in Pressure Acceleration slot.\\
2. Pressure Persistence at lag \tau is the autocorrelation of P at lag \tau: PP_t(\tau)=\mathrm{Corr}(P_t,P_{t-\tau}). This is the standardized covariance.\\
3. For stationary processes, PP(\tau)=\gamma(\tau)/\gamma(0) where \gamma is autocovariance.\\
4. If P_t is nonstationary but locally stationary, compute PP_t(\tau) over a rolling window W: use empirical estimates \widehat{\mathrm{Cov}}_W(P_{t-k},P_{t-k-\tau}) and normalize by sample variances.\\
5. For weighted component-level persistence, write P_t = \sum_i \alpha_{i,t} b_{i,t} with \alpha_{i,t}=w_{i,t}/\sum_j w_{j,t}. Then Cov(P_t,P_{t-\tau}) = \sum_{i,j} \alpha_{i,t}\alpha_{j,t-\tau} Cov(b_{i,t},b_{j,t-\tau}).

## Variables

```json
[
  {
    "name": "PP_t(\\tau)",
    "meaning": "Pressure persistence (autocorrelation) at time t and lag \\tau",
    "unit": "dimensionless (correlation)"
  },
  {
    "name": "P_t",
    "meaning": "Aggregate pressure proxy at time t",
    "unit": "pressure units"
  },
  {
    "name": "\\tau",
    "meaning": "Lag (integer multiple of \\Delta t) for persistence measurement",
    "unit": "seconds or units of \\Delta t"
  },
  {
    "name": "Cov, Var, Corr",
    "meaning": "Covariance, variance, Pearson correlation operators",
    "unit": "Cov: units^2, Var: units^2, Corr: dimensionless"
  },
  {
    "name": "W",
    "meaning": "Rolling window length for empirical estimation",
    "unit": "number of samples or time length"
  }
]
```

## Theoretical algorithm

- 1. Define P_{t} as in prior slot; choose lag(s) \tau of interest and window W for estimation.
- 2. Collect series {P_{t-k}} for k=0..W-1 and corresponding lagged values P_{t-k-\tau}.
- 3. Optionally detrend each series segment (subtract moving mean or linear fit).
- 4. Compute empirical covariance: \widehat{\mathrm{Cov}}_W = \frac{1}{W-1}\sum_{k=0}^{W-1} (P_{t-k}-\bar P)(P_{t-k-\tau}-\overline{P_{\tau}}).
- 5. Compute variances \widehat{\mathrm{Var}}_W(P) and \widehat{\mathrm{Var}}_W(P_{\tau}).
- 6. Form PP_t(\tau) = \widehat{\mathrm{Cov}}_W / \sqrt{\widehat{\mathrm{Var}}_W(P)\,\widehat{\mathrm{Var}}_W(P_{\tau})}.
- 7. Quantify statistical significance via asymptotic approximations (Fisher z-transform) or bootstrapping over blocks for dependent data.
- 8. If needed, decompose PP into component contributions using Cov(b_{i,t},b_{j,t-\tau}) and weights \alpha_{i,t}.

## Numeric examples

```json
[
  {
    "setup": "Given P series over W+\\tau samples: P_{t-3}=1.8, P_{t-2}=1.9, P_{t-1}=2.0, P_t=2.1. Choose \\tau=1, W=3 using samples {t,t-1,t-2} paired with {t-1,t-2,t-3}.",
    "steps": "Compute means: \\bar P = (2.1+2.0+1.9)/3 = 6.0/3 =2.0; \\overline{P_{\\tau}} = (2.0+1.9+1.8)/3 =5.7/3=1.9. Cov = (1/(3-1))\\sum[(P_k-2.0)(P_{k-1}-1.9)] = (1/2)[(2.1-2.0)(2.0-1.9) + (2.0-2.0)(1.9-1.9) + (1.9-2.0)(1.8-1.9)] = (1/2)[(0.1)(0.1) + 0 + (-0.1)(-0.1)] = (1/2)[0.01+0.01]=0.01. Var(P)= (1/2)[(0.1)^2 + 0^2 + (-0.1)^2]=0.01. Var(P_{\\tau}) similarly =0.01. Then PP_t(1)=0.01 / sqrt(0.01*0.01)=1.0.",
    "expected": "PP_t(1)=1.0 (perfect correlation in this toy symmetric example); realistic data will have PP<1."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Hawkes Processes for Sports Scoring Runs", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Guttmann, A.G., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1103/PhysRevE.84.046112", "doi": "10.1103/PhysRevE.84.046112", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Scoring Runs in Team Sports: Evidence from Soccer", "doi": "", "status": "pending_verification"}
- {"title": "Roulston, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664760701800808", "doi": "10.1080/02664760701800808", "status": "pending_verification"}
- {"title": "Time Series Analysis: Forecasting and Control", "authors": "G. E. P. Box, G. M. Jenkins, G. C. Reinsel", "year": 2015, "doi": "10.1002/9781118619193", "url": "", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The use of autocorrelation and cross-correlation in signal processing", "authors": "P. Stoica, R. Moses", "year": 2005, "doi": "10.1002/0471725184", "url": "", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "An introduction to the bootstrap", "authors": "B. Efron, R. Tibshirani", "year": 1993, "doi": "10.1007/978-1-4899-4541-0", "url": "", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\mathrm{PP}_t(\\tau) \\;=\\; \\frac{\\mathrm{Cov}\\big(P_t, P_{t-\\tau}\\big)}{\\sqrt{\\mathrm{Var}(P_t)\\,\\mathrm{Var}(P_{t-\\tau})}} \\quad (=\\;\\rho_{P}(\\tau)),\\\\\n\\text{with }P_t = \\frac{\\sum_{i\\in S_t} w_{i,t} b_{i,t}}{\\sum_{i\\in S_t} w_{i,t}}. ",
    "formula_name": "Pressure Persistence (PP)"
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
      "qwen/qwen3.7-flash": "\\tau_p=frac{1}{\\beta}\\quadlambda(t)=mu+sum_{i:t_i<t}\\alphae^{-\\beta(t-t_i)}\\quad\\rho(k)=frac{\\text{cov}(lambda_tlambda_{t-k})}{\\text{var}(lambda_t)}",
      "openai/gpt-5-mini": "\\mathrm{pp}_t(\\tau)\\=\\frac{\\mathrm{cov}\\big(p_tp_{t-\\tau}\\big)}{\\sqrt{\\mathrm{var}(p_t)\\\\mathrm{var}(p_{t-\\tau})}}\\quad(=\\\\rho_{p}(\\tau))\\\\\\text{with}p_t=frac{sum_{i\\ins_t}w_{it}b_{it}}{sum_{i\\ins_t}w_{it}}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha",
        "\\beta",
        "\\phi",
        "\\rho(k)",
        "\\tau_p"
      ],
      "openai/gpt-5-mini": [
        "\\tau",
        "covvarcorr",
        "p_t",
        "pp_t(\\tau)",
        "w"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/02664760701800808",
        "10.1103/physreve.84.046112",
        "authors",
        "doi",
        "guttmanna.g.etal.",
        "hawkesprocessesforsportsscoringruns",
        "https://journals.aps.org/pre/abstract/10.1103/physreve.84.046112",
        "https://www.tandfonline.com/doi/abs/10.1080/02664760701800808",
        "roulstonm.",
        "scoringrunsinteamsports:evidencefromsoccer",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/0471725184",
        "10.1002/9781118619193",
        "10.1007/978-1-4899-4541-0"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Pressure persists for ~7 minutes before decaying to 37% of peak amplitude.",
      "openai/gpt-5-mini": "PP_t(1)=1.0 (perfect correlation in this toy symmetric example); realistic data will have PP<1."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 230 — Steam Detection via Likelihood-Ratio Test on Intensity Surge (Hawkes-Cox Hybrid)

- Family: `MATH_CALCULATION`
- Category: Analisi matematica delle quote
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle H_0:\; \lambda(t)=\lambda_0(t)\quad\text{vs.}\quad H_1:\; \lambda(t)=\lambda_0(t)+\sum_{t_i<t}\kappa e^{-\beta(t-t_i)} + S(t),

\text{Test statistic }\;LR = 2\left(\ell(\hat\theta_1)-\ell(\hat\theta_0)\right),
$$

## Derivation

Steam (rapid, sustained odds movement associated with informed money) can be formalized as a transient surge in the intensity of large-update events. Model the counting process of large updates N_t with baseline intensity \lambda_0(t;\theta_0) (time-varying) under H_0. Under H_1 introduce additional components: (a) a self-exciting Hawkes kernel capturing clustering of updates, and (b) an exogenous steam signal S(t;\phi) representing an external surge (e.g., large-bet cascade). The log-likelihood for a point process on [0,T] is:

\ell(\theta)=\int_0^T \log\lambda(t;\theta) dN_t - \int_0^T \lambda(t;\theta) dt.

Compute maximum likelihood estimates under null (\hat\theta_0) and alternative (\hat\theta_1). The likelihood-ratio statistic LR asymptotically (under regularity) follows a chi-square distribution with degrees equal to difference in parameter dimensions. For real-time detection, form sequential generalized likelihood ratio (GLR) or use score/CUSUM tests. A parametric steam function S(t;\phi) can be a localized bump: S(t)=A \exp(-\gamma (t-t_s)) 1_{t\ge t_s}, with unknown onset t_s and amplitude A>0. The GLR over candidate onset times t_s is:

\displaystyle GLR = \max_{t_s\in[0,T],\phi} 2\left(\ell(\theta_0,\phi,t_s)-\ell(\theta_0)\right).

For online operation use windowed likelihood ratios and control for multiple testing via time-rescaled p-values or FDR.

## Variables

```json
[
  {
    "name": "N_t",
    "meaning": "Counting process of 'large' updates (candidate steam events)",
    "unit": "counts"
  },
  {
    "name": "\\lambda_0(t)",
    "meaning": "Baseline intensity function for updates",
    "unit": "1/time"
  },
  {
    "name": "\\lambda(t)",
    "meaning": "Alternative intensity including self-exciting and steam components",
    "unit": "1/time"
  },
  {
    "name": "\\kappa,\\beta",
    "meaning": "Hawkes kernel amplitude and decay rate",
    "unit": "\\kappa (dimensionless multiplier), \\beta (1/time)"
  },
  {
    "name": "S(t)=A e^{-\\gamma(t-t_s)}1_{t\\ge t_s}",
    "meaning": "Exogenous steam surge with amplitude A, decay \\gamma, onset t_s",
    "unit": "1/time"
  },
  {
    "name": "LR",
    "meaning": "Likelihood-ratio test statistic",
    "unit": "dimensionless (chi-square under H_0 asymptotically)"
  }
]
```

## Theoretical algorithm

- 1. Predefine event criterion: choose magnitude threshold h to flag large updates and construct event times {t_i}.
- 2. Estimate baseline intensity \lambda_0(t) using historical windows (kernel smoothing, periodic components) or parametric time-of-day models.
- 3. Specify alternative intensity: a Hawkes component with parameters (\kappa,\beta) and an exogenous steam shape S(t;A,\gamma,t_s).
- 4. For a sliding detection window [t-T_w,t], compute log-likelihood under H_0: \ell_0 = \sum_{t_i\in window}\log\lambda_0(t_i)-\int_{window}\lambda_0(s)ds.
- 5. Maximize alternative likelihood over parameters (or use profile likelihood over onset t_s): compute \ell_1 = \max_{\theta_1}\{\sum \log\lambda(t_i;\theta_1)-\int\lambda(s;\theta_1)ds\}.
- 6. Compute LR = 2(\ell_1-\ell_0) and compare to threshold (chi-square or empirically calibrated via simulations) to declare steam.
- 7. For online detection run steps 4–6 on each new event or periodically; apply sequential correction for multiplicity.
- 8. Post-detection, optionally classify steam types via estimated A, \kappa, and jump size distribution.

## Numeric examples

```json
[
  {
    "setup": "Define event threshold h=\\Delta O/O >0.03 (3% move). In a 10-minute window we observe event times (minutes): {1.2,1.5,1.7,3.4,4.0,4.2,4.25}. Baseline intensity estimated by kernel smoothing from prior data gives \\lambda_0(t)~0.1 events/min. Use Hawkes with \\kappa=0.6, \\beta=2 (1/min) and no exogenous steam (test H_0 vs Hawkes).",
    "steps": "1) Compute \\ell_0 = \\sum log(0.1)=7*log0.1 =7*(-2.3026)=-16.118, minus integral \\int_0^{10}0.1 dt = -1.0 => total \\ell_0 = -17.118. 2) Under Hawkes, conditional intensities at each t_i: \\lambda(t_i)=\\lambda_0 + \\sum_{t_j<t_i}\\kappa e^{-\\beta(t_i-t_j)}; compute sequentially: first event \\lambda=0.1; second \\lambda=0.1+0.6 e^{-2*0.3}=0.1+0.6*e^{-0.6}=0.1+0.6*0.5488=0.4293; and so on. 3) Sum log intensities approx: log(0.1)+log(0.4293)+... ~ (-2.3026)+(-0.846)+... = approximate -6.0 (illustrative). 4) Integral term \\int_0^{10}\\lambda(s)ds = 1.0 + extra area from Hawkes excitation; approximate extra 0.8 => \\ell_1 ~ -6.0 -1.8 = -7.8. 5) LR = 2(-7.8 - (-17.118)) = 18.636, which is highly significant vs chi-square df=2 (~5.99 at 0.05).",
    "expected": "Detection: reject H_0 and declare steam/self-excitation present. Numeric serves to demonstrate calculation mechanics; exact values require full computation of intensities and integrals."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Estimation and Testing of Multiple Structural Changes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Bai, J., & Perron, P.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0304-4076(97)00054-5", "doi": "10.1016/S0304-4076(97)00054-5", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical inference for Hawkes processes", "authors": "O. Bacry, S. Delattre, M. Hoffmann, J.-F. Muzy", "year": 2013, "doi": "10.1214/12-AOS1046", "url": "https://doi.org/10.1214/12-AOS1046", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Sequential change-point detection in point processes", "authors": "A. Shiryaev, A. Tartakovsky", "year": 2009, "doi": "10.1007/978-3-540-69311-2", "url": "https://doi.org/10.1007/978-3-540-69311-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Detecting 'sharp' changes in trading intensity in continuous-time models", "authors": "Y. Aït-Sahalia, P. Mykland", "year": 2004, "doi": "10.1093/biomet/azh009", "url": "https://doi.org/10.1093/biomet/azh009", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle H_0:\\; \\lambda(t)=\\lambda_0(t)\\quad\\text{vs.}\\quad H_1:\\; \\lambda(t)=\\lambda_0(t)+\\sum_{t_i<t}\\kappa e^{-\\beta(t-t_i)} + S(t),\n\n\\text{Test statistic }\\;LR = 2\\left(\\ell(\\hat\\theta_1)-\\ell(\\hat\\theta_0)\\right),",
    "formula_name": "Steam Detection via Likelihood-Ratio Test on Intensity Surge (Hawkes-Cox Hybrid)"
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
      "qwen/qwen3.7-flash": "t_n=\\max_{1\\lek<n}\\|\\sqrt{n}(\\bar{\\mathbf{z}}_k-\\bar{\\mathbf{z}}_n)^\\top\\hat{sigma}^{-1}(\\bar{\\mathbf{z}}_k-\\bar{\\mathbf{z}}_n)\\|",
      "openai/gpt-5-mini": "\\displaystyleh_0:\\lambda(t)=lambda_0(t)\\quad\\text{vs.}\\quadh_1:\\lambda(t)=lambda_0(t)+sum_{t_i<t}\\kappae^{-\\beta(t-t_i)}+s(t)\\text{teststatistic}\\lr=2(\\ell(\\hat\\theta_1)-\\ell(\\hat\\theta_0))"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\bar{\\mathbf{z}}_k",
        "\\hat{sigma}",
        "\\mathbf{z}_t",
        "t_n"
      ],
      "openai/gpt-5-mini": [
        "\\kappa\\beta",
        "lambda(t)",
        "lambda_0(t)",
        "lr",
        "n_t",
        "s(t)=ae^{-\\gamma(t-t_s)}1_{t\\get_s}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/s0304-4076(97)00054-5",
        "authors",
        "baij.&perronp.",
        "doi",
        "estimationandtestingofmultiplestructuralchanges",
        "https://doi.org/10.1016/s0304-4076(97)00054-5",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-540-69311-2",
        "10.1093/biomet/azh009",
        "10.1214/12-aos1046"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Statistically significant steam detected at τ≈185. Confidence >99.9%.",
      "openai/gpt-5-mini": "Detection: reject H_0 and declare steam/self-excitation present. Numeric serves to demonstrate calculation mechanics; exact values require full computation of intensities and integrals."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


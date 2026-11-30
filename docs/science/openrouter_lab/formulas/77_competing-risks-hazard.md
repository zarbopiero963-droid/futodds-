# 77 — Competing-Risks Proportional Hazards (Cause-specific & Subdistribution)

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Cause-specific hazard for cause }k:\quad h_k(t\mid X)=\lim_{\Delta t\downarrow0}\frac{P\{t\le T< t+\Delta t,\;C=k\mid T\ge t, X\}}{\Delta t} = h_{0k}(t)\exp\{X^T\beta_k\},
\\
\text{Cumulative incidence for cause }k:\quad F_k(t\mid X)=\int_0^t S(u^-\mid X)\,h_k(u\mid X)\,du,
\\
\text{where }S(t\mid X)=\exp\Big\{-\sum_{j=1}^K\int_0^t h_j(u\mid X)\,du\Big\}.
\\
\text{Fine--Gray subdistribution model (subhazard):}\quad \tilde h_k(t\mid X)=\tilde h_{0k}(t)\exp\{X^T\gamma_k\}.

$$

## Derivation

1) Definition of cause-specific hazard:\\
Start from joint law of failure time T and cause C\ (C\in\{1,..,K\}). The instantaneous rate of failure due to cause k given survival to t is
\\
\displaystyle h_k(t\mid X)=\lim_{\Delta t\downarrow0}\frac{P\{t\le T< t+\Delta t, C=k\mid T\ge t, X\}}{\Delta t}.
\\
2) Factorization under proportional hazards assumption for cause k yields
\\
\displaystyle h_k(t\mid X)=h_{0k}(t)\exp\{X^T\beta_k\},
\\
where h_{0k}(t) is baseline cause-specific hazard and \beta_k are cause-specific log-hazard coefficients.\\
3) Overall survival obeys
\\
\displaystyle S(t\mid X)=P(T>t\mid X)=\exp\Big(-\sum_{j=1}^K\int_0^t h_j(u\mid X)\,du\Big),
\\
assuming absolutely continuous hazards and independent censoring.\\
4) Cumulative incidence (subdistribution function) for cause k is derived by integrating the cause-specific hazard weighted by survival from competing causes:
\\
\displaystyle F_k(t\mid X)=P(T\le t, C=k\mid X)=\int_0^t S(u^-\mid X)\,h_k(u\mid X)\,du.
\\
5) The Fine--Gray subdistribution hazard is defined via the hazard of the subdistribution process that treats competing events differently; modeling directly the subdistribution hazard leads to
\\
\displaystyle \tilde h_k(t\mid X)=\frac{d}{dt}\left[-\log(1-F_k(t\mid X))\right]=\tilde h_{0k}(t)\exp\{X^T\gamma_k\}.
\\
This model requires a distinct derivation: given the subdistribution function F_k(t), define the sub-survival as \tilde S_k(t)=1-F_k(t). Then the subhazard is \tilde h_k(t)= -\frac{\tilde S'_k(t)}{\tilde S_k(t)}. Modeling \tilde h_k with proportional form yields the Fine--Gray regression.

## Variables

```json
[
  {
    "name": "t",
    "meaning": "time since origin (e.g., match start)",
    "unit": "seconds or minutes"
  },
  {
    "name": "T",
    "meaning": "random failure time (time-to-event)",
    "unit": "seconds or minutes"
  },
  {
    "name": "C",
    "meaning": "discrete event cause index (1..K)",
    "unit": "none"
  },
  {
    "name": "X",
    "meaning": "covariate vector (can include time-fixed or time-dependent covariates)",
    "unit": "varies by covariate"
  },
  {
    "name": "h_k(t|X)",
    "meaning": "cause-specific hazard for cause k at time t",
    "unit": "1/time"
  },
  {
    "name": "h_{0k}(t)",
    "meaning": "baseline cause-specific hazard for cause k",
    "unit": "1/time"
  },
  {
    "name": "\\beta_k",
    "meaning": "cause-specific log-hazard coefficients (vector)",
    "unit": "dimensionless"
  },
  {
    "name": "S(t|X)",
    "meaning": "overall survival function (no event by t)",
    "unit": "probability"
  },
  {
    "name": "F_k(t|X)",
    "meaning": "cumulative incidence (subdistribution) function for cause k",
    "unit": "probability"
  },
  {
    "name": "\\tilde h_k(t|X)",
    "meaning": "subdistribution (Fine--Gray) hazard for cause k",
    "unit": "1/time"
  },
  {
    "name": "\\gamma_k",
    "meaning": "Fine--Gray log-subhazard coefficients",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Data preparation: collect (T_i, C_i, X_i) for i=1..n with right-censoring indicators; define causes C in {1..K}.
- 2. Choose modeling strategy: (A) cause-specific Cox-type hazards per cause or (B) Fine--Gray subdistribution for target cause(s).
- 3. If (A): specify h_{0k}(t) nonparametrically (partial likelihood) or parametrically (Weibull etc.). Write log-partial-likelihood for cause k treating other causes and censoring as censored observations.
- 4. Estimate \beta_k by maximizing partial likelihood (frequentist) or by posterior sampling with priors for \beta_k and prior/process for h_{0k}(t).
- 5. Compute cumulative baseline hazard estimates \hat H_{0k}(t)=\int_0^t \hat h_{0k}(u)du and survival S(t|X)=\exp(-\sum_j X^T\hat\beta_j * \hat H_{0j}(t) ) in parametric case, or use Breslow estimator for nonparametric baseline.
- 6. Obtain cumulative incidence estimates F_k(t|X)=\int_0^t S(u^-|X)\hat h_k(u|X)du (numerical integration or closed-form for parametric baselines).
- 7. If (B) Fine--Gray: construct risk sets that retain individuals with competing events via weighting; fit proportional subhazard model to obtain \gamma_k and baseline subhazard \tilde h_{0k}(t).
- 8. In Bayesian approach: specify priors on coefficients and baseline hazards; run MCMC or variational inference to obtain posterior samples for parameters and quantities of interest (cause-specific hazards, CIFs).
- 9. Model checking: perform Schoenfeld-type residual checks for proportionality, calibration of cumulative incidence via time-dependent Brier score, and sensitivity to censoring assumptions.
- 10. Use fitted model for prediction (individual CIF curves), policy evaluation, or decision-making; propagate parameter uncertainty into predicted quantities.

## Numeric examples

```json
[
  {
    "setup": "Two competing causes: home goal (k=1) or away goal (k=2). Historical dataset n=1000 intervals (minute resolution). Use parametric Weibull baseline for each cause: h_{0k}(t)=\\lambda_k\\rho_k t^{\\rho_k-1}. Covariate X: indicator home team strong (1 if rating>opponent by >0.1), single coefficient per cause.",
    "steps": "Assume estimates: \\hat\\lambda_1=0.02, \\hat\\rho_1=1.2, \\hat\\beta_1=0.5; \\hat\\lambda_2=0.015, \\hat\\rho_2=1.1, \\hat\\beta_2=-0.3. For a match with X=1 compute h_1(t|X)=0.02*1.2*t^{0.2}*exp(0.5)=0.024*t^{0.2}*1.6487=0.0396*t^{0.2}. Similarly h_2(t|X)=0.015*1.1*t^{0.1}*exp(-0.3)=0.0165*t^{0.1}*0.7408=0.0122*t^{0.1}. Compute cumulative hazards H_1(90)=\\int_0^{90}0.0396 t^{0.2}dt=0.0396*(90^{1.2}/1.2)≈0.0396*(90^{1.2}/1.2). Numerically 90^{1.2}=~90*90^{0.2}≈90*1.933≈173.97; so H_1(90)≈0.0396*(173.97/1.2)=0.0396*144.975≈5.74. Similarly H_2(90)≈0.0122*(90^{1.1}/1.1); 90^{1.1}≈90*90^{0.1}≈90*1.258=113.22; H_2≈0.0122*(113.22/1.1)=0.0122*102.02≈1.25. Overall survival S(90|X)=exp(-(5.74+1.25))=exp(-6.99)=0.00092. CIF for home at 90: F_1(90)=\\int_0^{90}S(u)h_1(u)du ≈ 1 - exp(-H_1(90)) convolved with competing hazard yields numeric F_1≈ (approx) 0.9991*(5.74/(5.74+1.25))≈0.821 (illustrative) — in practice compute numeric integral with finer grid.",
    "expected": "Predicted probability by 90' that a home goal was the first event among these causes ≈0.82, away ≈0.18, no event negligible under given parameterization."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Regression Model and Cause-Specific Hazards for Analysis of Competing Risks Data", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Fine JP, Gray RJ", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/(SICI)1097-0258(19990330)18:6<711::AID-SIM61>3.0.CO;2-P", "doi": "10.1002/(SICI)1097-0258(19990330)18:6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Competing risks and multistate models with R", "authors": "M.M. Putter, M. van den Berg, H. van Houwelingen", "year": 2007, "doi": "10.1007/978-0-387-75960-9", "url": "https://doi.org/10.1007/978-0-387-75960-9", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Regression modeling of competing risks data based on subdistribution hazards", "authors": "R.J. Gray; J.P. Fine", "year": 1999, "doi": "10.1093/biomet/86.4.1136", "url": "https://doi.org/10.1093/biomet/86.4.1136", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The analysis of failure times in the presence of competing risks", "authors": "P. Andersen, O. Borgan, R. Gill, N. Keiding", "year": 1993, "doi": "10.1007/978-1-4684-6696-2", "url": "https://doi.org/10.1007/978-1-4684-6696-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Cause-specific hazard for cause }k:\\quad h_k(t\\mid X)=\\lim_{\\Delta t\\downarrow0}\\frac{P\\{t\\le T< t+\\Delta t,\\;C=k\\mid T\\ge t, X\\}}{\\Delta t} = h_{0k}(t)\\exp\\{X^T\\beta_k\\},\n\\\\\n\\text{Cumulative incidence for cause }k:\\quad F_k(t\\mid X)=\\int_0^t S(u^-\\mid X)\\,h_k(u\\mid X)\\,du,\n\\\\\n\\text{where }S(t\\mid X)=\\exp\\Big\\{-\\sum_{j=1}^K\\int_0^t h_j(u\\mid X)\\,du\\Big\\}.\n\\\\\n\\text{Fine--Gray subdistribution model (subhazard):}\\quad \\tilde h_k(t\\mid X)=\\tilde h_{0k}(t)\\exp\\{X^T\\gamma_k\\}.\n",
    "formula_name": "Competing-Risks Proportional Hazards (Cause-specific & Subdistribution)"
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
      "qwen/qwen3.7-flash": "lambda_{k}(t)=\\lim_{\\deltat\\to0}frac{p(t\\let<t+\\deltatj=k\\midt\\get)}{\\deltat}",
      "openai/gpt-5-mini": "\\text{cause-specifichazardforcause}k:\\quadh_k(t\\midx)=\\lim_{\\deltat\\downarrow0}frac{p\\{t\\let<t+\\deltat\\c=k\\midt\\getx\\}}{\\deltat}=h_{0k}(t)\\exp\\{x^t\\beta_k\\}\\\\\\text{cumulativeincidenceforcause}k:\\quadf_k(t\\midx)=int_0^ts(u^-\\midx)\\h_k(u\\midx)\\du\\\\\\text{where}s(t\\midx)=\\exp\\big\\{-sum_{j=1}^kint_0^th_j(u\\midx)\\du\\big\\}.\\\\\\text{fine--graysubdistributionmodel(subhazard):}\\quad\\tildeh_k(t\\midx)=\\tildeh_{0k}(t)\\exp\\{x^t\\gamma_k\\}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "f_k(t)",
        "j",
        "t"
      ],
      "openai/gpt-5-mini": [
        "\\beta_k",
        "\\gamma_k",
        "\\tildeh_k(t|x)",
        "c",
        "f_k(t|x)",
        "h_k(t|x)",
        "h_{0k}(t)",
        "s(t|x)",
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
        "10.1002/(sici)1097-0258(19990330)18:6<711::aid-sim61>3.0.co2-p",
        "authors",
        "doi",
        "finejpgrayrj",
        "https://doi.org/10.1002/(sici)1097-0258(19990330)18:6<711::aid-sim61>3.0.co2-p",
        "regressionmodelandcause-specifichazardsforanalysisofcompetingrisksdata",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-0-387-75960-9",
        "10.1007/978-1-4684-6696-2",
        "10.1093/biomet/86.4.1136"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Cumulative Incidence Probability ~ 0.151",
      "openai/gpt-5-mini": "Predicted probability by 90' that a home goal was the first event among these causes ≈0.82, away ≈0.18, no event negligible under given parameterization."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


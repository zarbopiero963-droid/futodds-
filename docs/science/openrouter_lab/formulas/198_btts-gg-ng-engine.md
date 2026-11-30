# 198 — BTTS (Both Teams To Score) / GG-NG (Goal/No Goal) Probabilistic Engine — Poisson-Bivariate with Dependency (Copula) and Match-State Adjustment

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Let }X_1,X_2\text{ be goals by home and away.}\\
\text{Marginals: }X_i\sim\mathrm{Poisson}(\lambda_i),\\
\text{with }\lambda_i=\mu_i\cdot T,\\
\mu_i=\exp(\beta_{0,i}+\sum_{k} \beta_{k,i} z_{k}),\\
\\
\text{Dependency via Frank copula }C_{\theta}:\\
C_{\theta}(u,v)=-\frac{1}{\theta}\ln\left(1+\frac{(e^{-\theta u}-1)(e^{-\theta v}-1)}{e^{-\theta}-1}\right),\\
u_i=F_{\mathrm{Pois}(\lambda_i)}(x_i)=\sum_{m=0}^{x_i}\frac{\lambda_i^{m} e^{-\lambda_i}}{m!}.\\
\\
\text{BTTS ("GG") probability }P_{\mathrm{GG}}=1-P(X_1=0\text{ or }X_2=0)=1-P(X_1=0)-P(X_2=0)+P(X_1=0,X_2=0),\\
\text{with }P(X_1=0,X_2=0)=C_{\theta}\big( e^{-\lambda_1}, e^{-\lambda_2} \big ) - C_{\theta}\big( e^{-\lambda_1},0^-\big ) - C_{\theta}\big(0^-, e^{-\lambda_2}\big ) + C_{\theta}(0^-,0^-),\\
\text{(practically) }P(X_1=0,X_2=0)=C_{\theta}(e^{-\lambda_1},e^{-\lambda_2}).\\
\\
\text{NG probability }P_{\mathrm{NG}}=P(X_1=0\;\text{or}\;X_2=0)=P(X_1=0)+P(X_2=0)-P(X_1=0,X_2=0).\\
\\
\text{Live / time-adjustment: for elapsed time }t\text{ in match (0\le t\le T): }\\
\lambda_i(t)=\lambda_i\cdot\frac{T-t}{T} \cdot \kappa_i(\text{state}),\\
\kappa_i(\text{state})=\exp(\gamma_{0,i}+\gamma_{1,i}\Delta_s+\gamma_{2,i}I_{\text{red}}+\dots),\\
\text{where }\Delta_s=\text{score difference (home-away)}.\\
\\
\text{Full expression used numerically: }P_{\mathrm{GG}}(t)=1-e^{-\lambda_1(t)}-e^{-\lambda_2(t)}+C_{\theta}(e^{-\lambda_1(t)},e^{-\lambda_2(t)}).
$$

## Derivation

1) Marginal Poisson modelling: assume goals for each team are point processes with independent increments and approximately constant intensity over short intervals; then counts over a full-match window T are Poisson with mean rates \lambda_i=\int_0^T\mu_i(s)\,ds. In practice we parametrize \mu_i(s) by covariates z_k and log-link: \\
\mu_i(s)\approx\exp(\beta_{0,i}+\sum_k\beta_{k,i} z_k(s)). \\
\\
2) BTTS event: by definition BTTS occurs iff X_1\ge1 and X_2\ge1, so P_{GG}=1-P(X_1=0\cup X_2=0). Using inclusion–exclusion: P(A\cup B)=P(A)+P(B)-P(A\cap B). Let A=\{X_1=0\}, B=\{X_2=0\}. Then P_{GG}=1-P(X_1=0)-P(X_2=0)+P(X_1=0,X_2=0). \\
\\
3) Marginal zero probabilities from Poisson: P(X_i=0)=e^{-\lambda_i}. \\
\\
4) Joint zero probability requires a joint distribution. If X_1,X_2 independent then P(X_1=0,X_2=0)=e^{-\lambda_1}e^{-\lambda_2}. Empirically football goals are slightly positively correlated; to introduce dependence while preserving Poisson marginals we use a copula construction on the discrete margins. For continuous margins U_i=F_i(X_i) and copula C_{\theta} we set P(X_1=0,X_2=0)=P(U_1\le u_1,U_2\le u_2) with u_i=P(X_i\le0)=e^{-\lambda_i}. For the Frank copula the CDF mapping yields the closed-form expression given. For practical computation the leading term is C_{\theta}(e^{-\lambda_1},e^{-\lambda_2}). \\
\\
5) The Frank copula parameter \theta controls dependency: \theta=0 implies independence; \theta>0 yields positive dependence. Choice justified by its ability to model positive/negative dependence and analytic tractability. \\
\\
6) Live-time adjustment: under an in-play setting intensities change with elapsed time and match state. If remaining time is proportion (T-t)/T and state multipliers \kappa_i incorporate shot-rates, red cards and score effects, then remaining expected goals are scaled accordingly: \lambda_i(t)=\lambda_i\cdot\frac{T-t}{T}\kappa_i(state). Substituting these into marginal zeros and copula argument yields time-dependent probabilities.

## Variables

```json
[
  {
    "name": "X_1",
    "meaning": "goals scored by home team in period",
    "unit": "goals (count)"
  },
  {
    "name": "X_2",
    "meaning": "goals scored by away team in period",
    "unit": "goals (count)"
  },
  {
    "name": "\\lambda_i",
    "meaning": "expected goals for team i over the considered interval",
    "unit": "goals"
  },
  {
    "name": "\\mu_i",
    "meaning": "instantaneous goal intensity (rate) for team i",
    "unit": "goals per unit time"
  },
  {
    "name": "T",
    "meaning": "full-match nominal duration",
    "unit": "minutes (typically 90)"
  },
  {
    "name": "t",
    "meaning": "elapsed time since match start",
    "unit": "minutes"
  },
  {
    "name": "\\theta",
    "meaning": "copula dependence parameter (Frank)",
    "unit": "dimensionless"
  },
  {
    "name": "C_{\\theta}(u,v)",
    "meaning": "copula CDF with parameter \\theta evaluated at (u,v)",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "z_k",
    "meaning": "covariates (team strength, home advantage, form, market odds, etc.)",
    "unit": "various (dimensionless standardized)"
  },
  {
    "name": "\\kappa_i(state)",
    "meaning": "live-state multiplicative intensity modifier for team i",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Collect pre-match covariates z_k for both teams (ELO, league strength, home advantage, recent form, head-to-head).
- 2. Fit marginal Poisson log-linear models: estimate \beta coefficients by maximum likelihood (or Bayesian inference) using historical match counts.
- 3. Estimate dependence parameter \theta: compute empirical joint frequencies (counts of zeros and small counts) and fit copula parameter by composite likelihood or inference-for-margins (IFM) method.
- 4. For pre-match application: compute \lambda_i=\exp(\beta_{0,i}+\sum_k\beta_{k,i} z_k) for match interval T.
- 5. For live application at time t: compute remaining-window rates \lambda_i(t)=\lambda_i\cdot\frac{T-t}{T}\cdot\kappa_i(state) with state-derived \kappa_i.
- 6. Obtain marginal zero probabilities p_i=\exp(-\lambda_i(t)).
- 7. Compute joint zero probability via copula: p_{00}=C_{\theta}(p_1,p_2) (Frank copula formula).
- 8. Compute P_{GG}=1-p_1-p_2+p_{00} and P_{NG}=p_1+p_2-p_{00}.
- 9. Optionally smooth or calibrate probabilities to market-implied probabilities using a shrinkage toward implied odds or apply calibration via Platt scaling / isotonic regression.
- 10. Report probabilities with confidence intervals derived from parameter covariance (delta method or posterior samples).

## Numeric examples

```json
[
  {
    "setup": "Pre-match: estimated marginal means \\lambda_1=1.2 (home), \\lambda_2=0.8 (away). Dependence parameter \\theta=2. Compute BTTS probability.",
    "steps": "1) p1=e^{-1.2}=0.3011942119; p2=e^{-0.8}=0.4493289641. 2) Evaluate Frank copula C_{\\theta}(p1,p2) with \\theta=2: C= -1/2 ln\\left(1+\\frac{(e^{-2 p1}-1)(e^{-2 p2}-1)}{e^{-2}-1}\\right). Compute intermediate: e^{-2 p1}=e^{-0.6023884}=0.547, e^{-2 p2}=e^{-0.8986579}=0.407. Numerator=(0.547-1)(0.407-1)=(-0.453)(-0.593)=0.2689. Denominator=e^{-2}-1=0.1353-1=-0.8647. Fraction=0.2689/(-0.8647)=-0.311. 1+fraction=0.689. -1/2 ln(0.689)= -0.5*(-0.371)=0.1855. Thus p00≈0.1855. 3) P_GG=1-p1-p2+p00=1-0.30119-0.44933+0.1855=0.43498 (~43.5%).",
    "expected": "BTTS probability ≈ 0.435; NG probability ≈ 0.565."
  },
  {
    "setup": "Live at t=60 minutes (T=90), same pre-match \\lambda_i, no special state multiplier (\\kappa_i=1).",
    "steps": "Remaining-proportion=(90-60)/90=1/3. \\lambda_1(t)=1.2*(1/3)=0.4; \\lambda_2(t)=0.8*(1/3)=0.2666667. p1=e^{-0.4}=0.67032; p2=e^{-0.2666667}=0.7650. Compute Frank C with p1,p2 (same \\theta=2): e^{-2 p1}=e^{-1.34064}=0.262, e^{-2 p2}=e^{-1.53}=0.217. Numerator=(0.262-1)(0.217-1)=(-0.738)(-0.783)=0.5778. Denominator=-0.8647 -> fraction=-0.668. 1+fraction=0.332. -1/2 ln(0.332)= -0.5*(-1.103)=0.5515 => p00=0.5515. P_GG=1-0.67032-0.7650+0.5515=0.1162 (~11.6%).",
    "expected": "In-play remaining BTTS probability ≈ 11.6% (low because most remaining goals probability mass is zeros)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores Using the Bivariate Poisson Distribution", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Vernon, J. R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11009-011-9245-8", "doi": "10.1007/s11009-011-9245-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Soccer Match Results", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00401706.2002.10172198", "doi": "10.1080/00401706.2002.10172198", "status": "pending_verification"}
- {"title": "A bivariate Poisson distribution", "authors": "I. M. Kocherlakota, K. Kocherlakota", "year": 1992, "doi": "10.1007/978-1-4757-5585-9", "url": "https://doi.org/10.1007/978-1-4757-5585-9", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modeling association between count variables: a comparison of the bivariate Poisson and copula approaches", "authors": "Panagiotelis, Smith, and Weitzenfeld (example paper)", "year": 2012, "doi": "10.1016/j.csda.2011.10.014", "url": "https://doi.org/10.1016/j.csda.2011.10.014", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On modeling association between count variables using copulas: a review", "authors": "Nikoloulopoulos, Joe, Li", "year": 2012, "doi": "10.1080/03610918.2012.663242", "url": "https://doi.org/10.1080/03610918.2012.663242", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Statistical Modelling of Goal Scoring in Soccer", "authors": "Maher (1982)", "year": 1982, "doi": "10.2307/2346390", "url": "https://doi.org/10.2307/2346390", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On the choice of copulas for modeling dependence with discrete margins", "authors": "Genest and Ne\\'sleh (2007)", "year": 2007, "doi": "10.1214/009053606000001412", "url": "https://doi.org/10.1214/009053606000001412", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }X_1,X_2\\text{ be goals by home and away.}\\\\\n\\text{Marginals: }X_i\\sim\\mathrm{Poisson}(\\lambda_i),\\\\\n\\text{with }\\lambda_i=\\mu_i\\cdot T,\\\\\n\\mu_i=\\exp(\\beta_{0,i}+\\sum_{k} \\beta_{k,i} z_{k}),\\\\\n\\\\\n\\text{Dependency via Frank copula }C_{\\theta}:\\\\\nC_{\\theta}(u,v)=-\\frac{1}{\\theta}\\ln\\left(1+\\frac{(e^{-\\theta u}-1)(e^{-\\theta v}-1)}{e^{-\\theta}-1}\\right),\\\\\nu_i=F_{\\mathrm{Pois}(\\lambda_i)}(x_i)=\\sum_{m=0}^{x_i}\\frac{\\lambda_i^{m} e^{-\\lambda_i}}{m!}.\\\\\n\\\\\n\\text{BTTS (\"GG\") probability }P_{\\mathrm{GG}}=1-P(X_1=0\\text{ or }X_2=0)=1-P(X_1=0)-P(X_2=0)+P(X_1=0,X_2=0),\\\\\n\\text{with }P(X_1=0,X_2=0)=C_{\\theta}\\big( e^{-\\lambda_1}, e^{-\\lambda_2} \\big ) - C_{\\theta}\\big( e^{-\\lambda_1},0^-\\big ) - C_{\\theta}\\big(0^-, e^{-\\lambda_2}\\big ) + C_{\\theta}(0^-,0^-),\\\\\n\\text{(practically) }P(X_1=0,X_2=0)=C_{\\theta}(e^{-\\lambda_1},e^{-\\lambda_2}).\\\\\n\\\\\n\\text{NG probability }P_{\\mathrm{NG}}=P(X_1=0\\;\\text{or}\\;X_2=0)=P(X_1=0)+P(X_2=0)-P(X_1=0,X_2=0).\\\\\n\\\\\n\\text{Live / time-adjustment: for elapsed time }t\\text{ in match (0\\le t\\le T): }\\\\\n\\lambda_i(t)=\\lambda_i\\cdot\\frac{T-t}{T} \\cdot \\kappa_i(\\text{state}),\\\\\n\\kappa_i(\\text{state})=\\exp(\\gamma_{0,i}+\\gamma_{1,i}\\Delta_s+\\gamma_{2,i}I_{\\text{red}}+\\dots),\\\\\n\\text{where }\\Delta_s=\\text{score difference (home-away)}.\\\\\n\\\\\n\\text{Full expression used numerically: }P_{\\mathrm{GG}}(t)=1-e^{-\\lambda_1(t)}-e^{-\\lambda_2(t)}+C_{\\theta}(e^{-\\lambda_1(t)},e^{-\\lambda_2(t)}).",
    "formula_name": "BTTS (Both Teams To Score) / GG-NG (Goal/No Goal) Probabilistic Engine — Poisson-Bivariate with Dependency (Copula) and Match-State Adjustment"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{let}(g_hg_a)\\text{bejointgoalcounts.}\\\\&\\text{usingbivariatepoisson:}g_h=x_1+x_3\\quadg_a=x_2+x_3\\\\&x_1\\sim\\text{poisson}(lambda_1)x_2\\sim\\text{poisson}(lambda_2)x_3\\sim\\text{poisson}(lambda_3)\\text{independent.}\\\\&lambda_h=lambda_1+lambda_3\\quadlambda_a=lambda_2+lambda_3\\\\&\\text{gg(bothteamsscore)event:}e_{gg}=\\{g_h\\ge1\\capg_a\\ge1\\}\\\\&\\text{ng(nogoal)event:}e_{ng}=\\{g_h=0\\cupg_a=0\\}\\\\&p(gg)=1-p(g_h=0)-p(g_a=0)+p(g_h=0g_a=0)\\\\&p(ng)=p(g_h=0)+p(g_a=0)-p(g_h=0g_a=0)\\end{aligned}",
      "openai/gpt-5-mini": "\\text{let}x_1x_2\\text{begoalsbyhomeandaway.}\\\\\\text{marginals:}x_i\\sim\\mathrm{poisson}(lambda_i)\\\\\\text{with}lambda_i=mu_i\\cdott\\\\mu_i=\\exp(\\beta_{0i}+sum_{k}\\beta_{ki}z_{k})\\\\\\\\\\text{dependencyviafrankcopula}c_{\\theta}:\\\\c_{\\theta}(uv)=-frac{1}{\\theta}\\ln(1+frac{(e^{-\\thetau}-1)(e^{-\\thetav}-1)}{e^{-\\theta}-1})\\\\u_i=f_{\\mathrm{pois}(lambda_i)}(x_i)=sum_{m=0}^{x_i}frac{lambda_i^{m}e^{-lambda_i}}{m!}.\\\\\\\\\\text{btts(\"gg\")probability}p_{\\mathrm{gg}}=1-p(x_1=0\\text{or}x_2=0)=1-p(x_1=0)-p(x_2=0)+p(x_1=0x_2=0)\\\\\\text{with}p(x_1=0x_2=0)=c_{\\theta}\\big(e^{-lambda_1}e^{-lambda_2}\\big)-c_{\\theta}\\big(e^{-lambda_1}0^-\\big)-c_{\\theta}\\big(0^-e^{-lambda_2}\\big)+c_{\\theta}(0^-0^-)\\\\\\text{(practically)}p(x_1=0x_2=0)=c_{\\theta}(e^{-lambda_1}e^{-lambda_2}).\\\\\\\\\\text{ngprobability}p_{\\mathrm{ng}}=p(x_1=0\\\\text{or}\\x_2=0)=p(x_1=0)+p(x_2=0)-p(x_1=0x_2=0).\\\\\\\\\\text{live/time-adjustment:forelapsedtime}t\\text{inmatch(0\\let\\let):}\\\\lambda_i(t)=lambda_i\\cdotfrac{t-t}{t}\\cdot\\kappa_i(\\text{state})\\\\\\kappa_i(\\text{state})=\\exp(\\gamma_{0i}+\\gamma_{1i}\\delta_s+\\gamma_{2i}i_{\\text{red}}+\\dots)\\\\\\text{where}\\delta_s=\\text{scoredifference(home-away)}.\\\\\\\\\\text{fullexpressionusednumerically:}p_{\\mathrm{gg}}(t)=1-e^{-lambda_1(t)}-e^{-lambda_2(t)}+c_{\\theta}(e^{-lambda_1(t)}e^{-lambda_2(t)})."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$lambda_1$",
        "$lambda_2$",
        "$lambda_3$",
        "$lambda_a$",
        "$lambda_h$"
      ],
      "openai/gpt-5-mini": [
        "\\kappa_i(state)",
        "\\theta",
        "c_{\\theta}(uv)",
        "lambda_i",
        "mu_i",
        "t",
        "x_1",
        "x_2",
        "z_k"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s11009-011-9245-8",
        "10.1080/00401706.2002.10172198",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/s11009-011-9245-8",
        "https://www.tandfonline.com/doi/abs/10.1080/00401706.2002.10172198",
        "modellingassociationfootballscoresusingthebivariatepoissondistribution",
        "pollardr.",
        "statisticalmodelsforsoccermatchresults",
        "title",
        "url",
        "vernonj.r.",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4757-5585-9",
        "10.1016/j.csda.2011.10.014",
        "10.1080/03610918.2012.663242",
        "10.1214/009053606000001412",
        "10.2307/2346390"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "GG Probability: 50.9%, NG Probability: 49.1%",
      "openai/gpt-5-mini": "In-play remaining BTTS probability ≈ 11.6% (low because most remaining goals probability mass is zeros)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


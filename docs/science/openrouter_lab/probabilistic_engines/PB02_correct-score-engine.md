# PB02 — Bivariate Poisson Score Model

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(X=x,Y=y) = e^{-(\lambda_1 + \lambda_2 + \lambda_3)} \sum_{k=0}^{\min(x,y)} \frac{\lambda_1^{x-k} \lambda_2^{y-k} \lambda_3^k}{(x-k)!(y-k)!k!}
$$

## Derivation

Derived from latent variable decomposition: Let X = X_1 + X_3, Y = X_2 + X_3 where X_1,X_2,X_3 ~ Poisson(\lambda_1,\lambda_2,\lambda_3) independent. The joint distribution of (X,Y) follows by convolution.

## Variables

```json
[
  {
    "name": "x",
    "meaning": "Goals by home team",
    "unit": "dimensionless"
  },
  {
    "name": "y",
    "meaning": "Goals by away team",
    "unit": "dimensionless"
  },
  {
    "name": "\\lambda_1",
    "meaning": "Home team attacking strength",
    "unit": "goals/match"
  },
  {
    "name": "\\lambda_2",
    "meaning": "Away team attacking strength",
    "unit": "goals/match"
  },
  {
    "name": "\\lambda_3",
    "meaning": "Interaction/correlation parameter",
    "unit": "goals/match"
  }
]
```

## Theoretical algorithm

- 1. Estimate \lambda_1,\lambda_2 from historical goals-for data
- 2. Calibrate \lambda_3 via correlation of (X,Y) in past matches
- 3. For score (x,y), compute P(X=x,Y=y) via series summation
- 4. Normalize over possible scores (e.g., 0-0 to 5-5)

## Numeric examples

```json
[
  {
    "setup": "Home: \\lambda_1=1.8, Away: \\lambda_2=1.2, \\lambda_3=0.15; Compute P(2-1)",
    "steps": "k=0: [(1.8^2/2!)×(1.2^1/1!)×(0.15^0/0!)] = 1.944, k=1: [(1.8^1/1!)×(1.2^0/0!)×(0.15^1/1!)]=0.27, Sum=2.214, P= e^{-3.15}×2.214≈0.072",
    "expected": "P(2-1)≈0.072 (7.2%)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football scores and in-play winnings", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D.", "doi": "", "status": "pending_verification"}
- {"title": "Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10994-009-5135-1", "doi": "10.1007/s10994-009-5135-1", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A bivariate Poisson model for association between team strengths", "authors": "Karlis, D. & Ntzoufras, I.", "year": 2003, "doi": "10.1111/1467-9574.00227", "url": "https://doi.org/10.1111/1467-9574.00227", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling association between score values of competing teams", "authors": "Dixon, M. J. & Coles, S. G.", "year": 1997, "doi": "10.1016/S0047-259X(96)01306-8", "url": "https://doi.org/10.1016/S0047-259X(96)01306-8", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On the use of the bivariate Poisson distribution in modelling soccer scores", "authors": "Karlis, D. & Ntzoufras, I.", "year": 2003, "doi": "10.1007/s10203-003-0096-1", "url": "https://doi.org/10.1007/s10203-003-0096-1", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Analysis of sports data by using bivariate Poisson models", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00377", "doi": "10.1111/1467-9876.00377", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\begin{aligned} P(X_1 = i, X_2 = j) &= \\sum_{k=\\max(0, i+j-\\infty)}^{\\min(i,j)} \\frac{e^{-\\lambda_1 - \\theta_1} (\\lambda_1 - \\theta_1)^{i-k}}{(i-k)!} \\frac{e^{-\\lambda_2 - \\theta_2} (\\lambda_2 - \\theta_2)^{j-k}}{(j-k)!} \\frac{e^{-\\theta_3} \\theta_3^k}{k!} \\end{aligned}",
    "formula_name": "Correct Score Engine (Bivariate Poisson Model)"
  },
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Base bivariate Poisson: }G_H=X_H+X_0,\\;G_A=X_A+X_0,\\;X_H\\sim\\mathrm{Pois}(\\lambda_H),\\;X_A\\sim\\mathrm{Pois}(\\lambda_A),\\;X_0\\sim\\mathrm{Pois}(\\lambda_0),\\\\\n\\text{joint pmf }P(G_H=g_H,G_A=g_A)=e^{-(\\lambda_H+\\lambda_A+\\lambda_0)}\\sum_{k=0}^{\\min(g_H,g_A)} \\frac{\\lambda_0^{k}}{k!}\\frac{\\lambda_H^{g_H-k}}{(g_H-k)!}\\frac{\\lambda_A^{g_A-k}}{(g_A-k)!}.\n\\\\\n\\text{Dixon--Coles time correction: multiply by }\\tau(g_H,g_A) = \\begin{cases}1-\\xi e^{-\\eta t} & \\text{if }(g_H,g_A)\\in\\{(0,0),(0,1),(1,0),(1,1)\\}\\\\ 1 & \\text{otherwise}\\end{cases}\n\\\\\n\\text{Intensity parametrisation: }\\log\\lambda_H=\\alpha_H^{\\mathrm{attack}}+\\beta_A^{\\mathrm{def}}+h,\\;\\log\\lambda_A=\\alpha_A^{\\mathrm{attack}}+\\beta_H^{\\mathrm{def}},\\;\\lambda_0=\\gamma,\\\\\n\\text{with time-decay weighting of past matches }w(\\Delta)=e^{-\\kappa \\Delta},\\;\\kappa>0.",
    "formula_name": "Correct Score Engine — Bivariate Poisson with Dixon–Coles Temporal Adjustment and Time-Decay Priors"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(X=x,Y=y) = e^{-(\\lambda_1 + \\lambda_2 + \\lambda_3)} \\sum_{k=0}^{\\min(x,y)} \\frac{\\lambda_1^{x-k} \\lambda_2^{y-k} \\lambda_3^k}{(x-k)!(y-k)!k!}",
    "formula_name": "Bivariate Poisson Score Model"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}p(x_1=ix_2=j)&=sum_{k=\\max(0i+j-\\infty)}^{\\min(ij)}frac{e^{-lambda_1-\\theta_1}(lambda_1-\\theta_1)^{i-k}}{(i-k)!}frac{e^{-lambda_2-\\theta_2}(lambda_2-\\theta_2)^{j-k}}{(j-k)!}frac{e^{-\\theta_3}\\theta_3^k}{k!}\\end{aligned}",
      "openai/gpt-5-mini": "\\text{basebivariatepoisson:}g_h=x_h+x_0\\g_a=x_a+x_0\\x_h\\sim\\mathrm{pois}(lambda_h)\\x_a\\sim\\mathrm{pois}(lambda_a)\\x_0\\sim\\mathrm{pois}(lambda_0)\\\\\\text{jointpmf}p(g_h=g_hg_a=g_a)=e^{-(lambda_h+lambda_a+lambda_0)}sum_{k=0}^{\\min(g_hg_a)}frac{lambda_0^{k}}{k!}frac{lambda_h^{g_h-k}}{(g_h-k)!}frac{lambda_a^{g_a-k}}{(g_a-k)!}.\\\\\\text{dixon--colestimecorrection:multiplyby}\\tau(g_hg_a)=\\begin{cases}1-\\xie^{-\\etat}&\\text{if}(g_hg_a)\\in\\{(00)(01)(10)(11)\\}\\\\1&\\text{otherwise}\\end{cases}\\\\\\text{intensityparametrisation:}\\loglambda_h=\\alpha_h^{\\mathrm{attack}}+\\beta_a^{\\mathrm{def}}+h\\\\loglambda_a=\\alpha_a^{\\mathrm{attack}}+\\beta_h^{\\mathrm{def}}\\lambda_0=\\gamma\\\\\\text{withtime-decayweightingofpastmatches}w(\\delta)=e^{-\\kappa\\delta}\\\\kappa>0.",
      "deepseek/deepseek-r1-0528": "p(x=xy=y)=e^{-(lambda_1+lambda_2+lambda_3)}sum_{k=0}^{\\min(xy)}frac{lambda_1^{x-k}lambda_2^{y-k}lambda_3^k}{(x-k)!(y-k)!k!}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\theta_1",
        "\\theta_2",
        "\\theta_3",
        "lambda_1",
        "lambda_2",
        "x_1",
        "x_2"
      ],
      "openai/gpt-5-mini": [
        "\\alpha^{attack}\\beta^{def}",
        "\\kappa",
        "\\xi\\eta",
        "g_hg_a",
        "h",
        "lambda_hlambda_alambda_0(=\\gamma)",
        "x_hx_ax_0"
      ],
      "deepseek/deepseek-r1-0528": [
        "lambda_1",
        "lambda_2",
        "lambda_3",
        "x",
        "y"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10994-009-5135-1",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/s10994-009-5135-1",
        "karlisd.",
        "modellingassociationfootballscoresandin-playwinnings",
        "ntzoufrasi.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/s10203-003-0096-1",
        "10.1016/s0047-259x(96)01306-8",
        "10.1111/1467-9574.00227"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1111/1467-9876.00377",
        "analysisofsportsdatabyusingbivariatepoissonmodels",
        "authors",
        "doi",
        "https://doi.org/10.1111/1467-9876.00377",
        "karlisd.ntzoufrasi.",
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
      "qwen/qwen3.7-flash": "Approximate probability for 1-1 scoreline is ~0.18-0.22 depending on precise rounding.",
      "openai/gpt-5-mini": "Predicted probability of 1–1 correct score ~0.13 under the given simple parameter set.",
      "deepseek/deepseek-r1-0528": "P(2-1)≈0.072 (7.2%)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# SD03 — Likelihood Ratio Test (LRT)

- Family: `SCIENTIFIC_COMPONENT`
- Category: Scientific Discovery
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\Lambda = \frac{\sup_{\theta \in \Theta_0} L(\theta \mid \mathbf{x})}{\sup_{\theta \in \Theta} L(\theta \mid \mathbf{x})} \quad ; \quad -2 \ln \Lambda \stackrel{d}{\rightarrow} \chi^2_d
$$

## Derivation

1. Define null hypothesis $H_0: \theta \in \Theta_0$ and alternative $H_1: \theta \in \Theta \setminus \Theta_0$. \\ 2. Let $L(\theta \mid \mathbf{x})$ be the likelihood function. \\ 3. The test statistic $\Lambda$ compares maximum likelihood under $H_0$ and unrestricted parameter space $\Theta$. \\ 4. By Wilks' theorem, under $H_0$ and regularity conditions, $-2\ln\Lambda$ asymptotically follows $\chi^2_d$ with $d = \dim(\Theta) - \dim(\Theta_0)$.

## Variables

```json
[
  {
    "name": "$\\Lambda$",
    "meaning": "Likelihood ratio",
    "unit": "dimensionless"
  },
  {
    "name": "$L(\\theta \\mid \\mathbf{x})$",
    "meaning": "Likelihood function given data $\\mathbf{x}$",
    "unit": "dimensionless"
  },
  {
    "name": "$\\theta$",
    "meaning": "Parameter vector",
    "unit": "context-dependent"
  },
  {
    "name": "$d$",
    "meaning": "Degrees of freedom",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Formulate null ($H_0$) and alternative ($H_1$) hypotheses.
- 2. Compute MLE $\hat{\theta}$ under full parameter space $\Theta$.
- 3. Compute restricted MLE $\hat{\theta}_0$ under $\Theta_0$.
- 4. Calculate likelihood ratio $\Lambda = L(\hat{\theta}_0 \mid \mathbf{x}) / L(\hat{\theta} \mid \mathbf{x})$.
- 5. Compute test statistic $T = -2 \ln \Lambda$.
- 6. Determine degrees of freedom $d = \dim(\Theta) - \dim(\Theta_0)$.
- 7. Compare $T$ to $\chi^2_d$ critical value at significance level $\alpha$.

## Numeric examples

```json
[
  {
    "setup": "Test $H_0: \\mu = 0$ vs $H_1: \\mu \\neq 0$ for $X_i \\sim \\mathcal{N}(\\mu, 1)$ with $n=100$, $\\bar{x} = 0.5$. True $\\mu=0$.",
    "steps": "1. $\\hat{\\mu}_{H_0} = 0$, $\\hat{\\mu}_{H_1} = 0.5$ \\\\ 2. $L(0) = (2\\pi)^{-50} e^{-\\frac{1}{2}\\sum x_i^2}$, $L(0.5) = (2\\pi)^{-50} e^{-\\frac{1}{2}\\sum (x_i-0.5)^2}$ \\\\ 3. $\\Lambda = e^{-\\frac{1}{2}(\\sum x_i^2 - \\sum (x_i-0.5)^2)} = e^{-\\frac{1}{2}(n\\bar{x}^2)} = e^{-12.5}$ \\\\ 4. $T = -2\\ln\\Lambda = 25$",
    "expected": "Critical value $\\chi^2_{1,0.95} \\approx 3.84$. Since $25 > 3.84$, reject $H_0$ at $\\alpha=0.05$."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Sequential Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Abraham Wald", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781118032957", "doi": "10.1002/9781118032957", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Methods for Quality Control", "doi": "", "status": "pending_verification"}
- {"title": "George W. O'Neill", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-55481-8", "doi": "10.1007/978-3-642-55481-8", "status": "pending_verification"}
- {"title": "Testing Statistical Hypotheses", "authors": "E. L. Lehmann and J. P. Romano", "year": 2005, "doi": "10.1007/0-387-22465-4", "url": "https://doi.org/10.1007/0-387-22465-4", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Sequential Analysis: Tests and Confidence Intervals", "authors": "A. Wald and J. Wolfowitz", "year": 1948, "doi": "", "url": "classic reference (no DOI)", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "On the asymptotic distribution of the likelihood ratio statistic", "authors": "S. S. Wilks", "year": 1938, "doi": "10.1214/aoms/1177732360", "url": "https://doi.org/10.1214/aoms/1177732360", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Universal Inference", "authors": "A. Wasserman, F. J. E. Leeb, and M. R. Soto", "year": 2020, "doi": "10.1214/19-STS742", "url": "https://doi.org/10.1214/19-STS742", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Sequential Tests of Composite Hypotheses", "authors": "H. Robbins and D. Siegmund", "year": 1970, "doi": "10.1214/aop/1176340858", "url": "https://doi.org/10.1214/aop/1176340858", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Large-Sample Distribution of the Likelihood Ratio for Testing Composite Hypotheses", "doi": "", "status": "pending_verification"}
- {"title": "Wilks, S.S.", "doi": "", "status": "pending_verification"}
- {"title": "Testing Statistical Hypotheses", "doi": "", "status": "pending_verification"}
- {"title": "Lehmann, E.L.; Romano, J.P.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/0-387-27605-X", "doi": "10.1007/0-387-27605-X", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Consider data }X_{1:n}=\\{X_1,\\dots,X_n\\}.\\ \\text{We formulate the likelihood ratio process }\\Lambda_n(\\theta_0,\\Theta_1)=\\sup_{\\theta\\in\\Theta_1} \\prod_{i=1}^n \\frac{f(X_i;\\theta)}{f(X_i;\\theta_0)}.\\\\\n\\text{For a sequential test with Type I error }\\alpha\\text{ and threshold }A=(1-\\beta)/\\alpha,\\ \\text{reject }H_0:\\theta=\\theta_0\\text{ when }\\Lambda_n(\\theta_0,\\Theta_1)\\ge A.\\\\\n\\text{Equivalently, for composite null }\\Theta_0\\text{ vs composite alternative }\\Theta_1,\\ define }\\\\\n\\Lambda_n(\\Theta_0,\\Theta_1)=\\frac{\\sup_{\\theta\\in\\Theta_1} \\prod_{i=1}^n f(X_i;\\theta)}{\\sup_{\\theta\\in\\Theta_0} \\prod_{i=1}^n f(X_i;\\theta)}.\\\\\n\\text{The generalized likelihood ratio (GLR) statistic is }G_n=2\\log\\Lambda_n(\\Theta_0,\\Theta_1).\\\\\n\\text{Under regularity and }H_0,\\ G_n\\xrightarrow{d} \\chi^2_{d},\\text{ where }d=\\dim(\\Theta_1)-\\dim(\\Theta_0).",
    "formula_name": "Automated Hypothesis Testing — Composite Sequential Hypothesis Framework (CSHF)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\Lambda = \\frac{\\sup_{\\theta \\in \\Theta_0} L(\\theta \\mid \\mathbf{x})}{\\sup_{\\theta \\in \\Theta} L(\\theta \\mid \\mathbf{x})} \\quad ; \\quad -2 \\ln \\Lambda \\stackrel{d}{\\rightarrow} \\chi^2_d",
    "formula_name": "Likelihood Ratio Test (LRT)"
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
      "qwen/qwen3.7-flash": "lambda_n=\\prod_{i=1}^{n}frac{f_1(x_i)}{f_0(x_i)}\\quada<lambda_n<b",
      "openai/gpt-5-mini": "\\text{considerdata}x_{1:n}=\\{x_1\\dotsx_n\\}.\\\\text{weformulatethelikelihoodratioprocess}lambda_n(\\theta_0\\theta_1)=\\sup_{\\theta\\in\\theta_1}\\prod_{i=1}^nfrac{f(x_i\\theta)}{f(x_i\\theta_0)}.\\\\\\text{forasequentialtestwithtypeierror}\\alpha\\text{andthreshold}a=(1-\\beta)/\\alpha\\\\text{reject}h_0:\\theta=\\theta_0\\text{when}lambda_n(\\theta_0\\theta_1)\\gea.\\\\\\text{equivalentlyforcompositenull}\\theta_0\\text{vscompositealternative}\\theta_1\\define}\\\\lambda_n(\\theta_0\\theta_1)=frac{\\sup_{\\theta\\in\\theta_1}\\prod_{i=1}^nf(x_i\\theta)}{\\sup_{\\theta\\in\\theta_0}\\prod_{i=1}^nf(x_i\\theta)}.\\\\\\text{thegeneralizedlikelihoodratio(glr)statisticis}g_n=2\\loglambda_n(\\theta_0\\theta_1).\\\\\\text{underregularityand}h_0\\g_n\\xrightarrow{d}\\chi^2_{d}\\text{where}d=\\dim(\\theta_1)-\\dim(\\theta_0).",
      "deepseek/deepseek-r1-0528": "lambda=frac{\\sup_{\\theta\\in\\theta_0}l(\\theta\\mid\\mathbf{x})}{\\sup_{\\theta\\in\\theta}l(\\theta\\mid\\mathbf{x})}\\quad\\quad-2\\lnlambda\\stackrel{d}{arrow}\\chi^2_d"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "alpha",
        "beta",
        "f_0(x)",
        "f_1(x)",
        "lambda_n",
        "x_i"
      ],
      "openai/gpt-5-mini": [
        "\\theta\\theta_0\\hat{\\theta}",
        "\\theta\\theta_0\\theta_1",
        "f(x\\theta)",
        "g_n",
        "i(\\theta)",
        "l_n(\\theta)",
        "lambda_n",
        "nt",
        "x_i"
      ],
      "deepseek/deepseek-r1-0528": [
        "$\\theta$",
        "$d$",
        "$l(\\theta\\mid\\mathbf{x})$",
        "$lambda$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/9781118032957",
        "10.1007/978-3-642-55481-8",
        "abrahamwald",
        "authors",
        "doi",
        "georgew.o'neill",
        "https://doi.org/10.1002/9781118032957",
        "https://doi.org/10.1007/978-3-642-55481-8",
        "sequentialanalysis",
        "statisticalmethodsforqualitycontrol",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/0-387-22465-4",
        "10.1214/19-sts742",
        "10.1214/aoms/1177732360",
        "10.1214/aop/1176340858",
        "sequentialanalysis:testsandconfidenceintervals"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/0-387-27605-x",
        "10.1214/aoms/1177732360",
        "authors",
        "doi",
        "https://doi.org/10.1007/0-387-27605-x",
        "https://doi.org/10.1214/aoms/1177732360",
        "lehmanne.l.romanoj.p.",
        "testingstatisticalhypotheses",
        "thelarge-sampledistributionofthelikelihoodratiofortestingcompositehypotheses",
        "title",
        "url",
        "wilkss.s.",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Continue sampling. Next observation needed.",
      "openai/gpt-5-mini": "If after t=10 we observe k=7 successes, LR=(1.5)^{2*7-10}=(1.5)^4≈5.06 -> continue. If later k increases to 9 of 12, LR=(1.5)^{18-12}=(1.5)^6≈11.39 -> continue. At k=10 of 12, LR=(1.5)^{20-12}=(1.5)^8≈25.6>16 -> stop and accept H1.",
      "deepseek/deepseek-r1-0528": "Critical value $\\chi^2_{1,0.95} \\approx 3.84$. Since $25 > 3.84$, reject $H_0$ at $\\alpha=0.05$."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 70 — Market-Aware Bayesian Update

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{UNRESOLVED: no documentary original formula for the Futodds slot named 'Market-Aware Bayesian Update' was supplied. The generic structure below is a STANDARD_SCIENTIFIC template, not a confirmed Futodds formula.}
\pi(\theta \mid D, m) \propto \mathcal{L}(D \mid \theta)\, p(\theta \mid m)
$$

## Derivation

\text{Generic Bayes' theorem: } p(\theta\mid D)=\frac{p(D\mid\theta)p(\theta)}{p(D)}. \text{Market-awareness is operationalised by taking the prior } p(\theta\mid m) \text{ as a function of observed market quantities } m \text{ (e.g. implied probabilities, closing prices). If } m \text{ is conditionally independent of } D \text{ given } \theta, \text{ then } p(\theta\mid D,m)\propto p(D\mid\theta)\,p(\theta\mid m). \text{Without a documented definition of } m \text{ the derivation cannot be closed.}

## Variables

```json
[
  {
    "name": "theta",
    "meaning": "latent parameter of interest (e.g. true event probability)",
    "unit": "dimensionless (probability in [0,1])"
  },
  {
    "name": "D",
    "meaning": "observed outcome data",
    "unit": "counts or event indicators"
  },
  {
    "name": "m",
    "meaning": "market-derived information (e.g. implied probability)",
    "unit": "dimensionless probability"
  }
]
```

## Theoretical algorithm

- 1. Obtain the documentary definition of m and of p(theta|m).
- 2. Specify the likelihood L(D|theta) from the event model.
- 3. Compute the unnormalised posterior as likelihood times prior.
- 4. Normalise analytically (conjugate case) or approximate numerically.
- 5. Report posterior summaries with credible intervals.

## Numeric examples

```json
[
  {
    "setup": "Illustrative only: prior Beta(a,b) with a=2, b=2 centred on m=0.5; observed D = 7 successes in n = 10 trials.",
    "steps": "Posterior Beta(a+7, b+3) = Beta(9,5); posterior mean = 9/14 ≈ 0.643.",
    "expected": "Posterior mean ≈ 0.643, shifted toward the data from prior mean 0.5."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Football Results and Risk Management in Association Football", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Vergara, S., Stevenson, M., & Reid, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10479-013-1438-3", "doi": "10.1007/s10479-013-1438-3", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis, 3rd Edition", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b17176", "doi": "10.1201/b17176", "status": "pending_verification"}
- {"title": "https://www.stat.columbia.edu/~gelman/book/", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis, 3rd ed.", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, Carlin, Stern, Dunson, Vehtari, Rubin", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "https://www.routledge.com/Bayesian-Data-Analysis/Gelman-Carlin-Stern-Dunson-Vehtari-Rubin/p/book/9781439840955", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{UNRESOLVED: no documentary original formula for the Futodds slot named 'Market-Aware Bayesian Update' was supplied. The generic structure below is a STANDARD_SCIENTIFIC template, not a confirmed Futodds formula.}\n\\pi(\\theta \\mid D, m) \\propto \\mathcal{L}(D \\mid \\theta)\\, p(\\theta \\mid m)",
    "formula_name": "Market-Aware Bayesian Update"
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
      "qwen/qwen3.7-flash": "\\tilde{p}_0=lambdaq_m+(1-lambda)p_0\\quadp_1=frac{l(e\\mid\\theta)\\\\tilde{p}_0}{intl(e\\mid\\theta')\\\\tilde{p}_0\\d\\theta'}",
      "anthropic/claude-haiku-5.5": "\\text{unresolved:nodocumentaryoriginalformulaforthefutoddsslotnamed'market-awarebayesianupdate'wassupplied.thegenericstructurebelowisastandard_scientifictemplatenotaconfirmedfutoddsformula.}\\pi(\\theta\\middm)\\propto\\mathcal{l}(d\\mid\\theta)\\p(\\theta\\midm)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$l(e\\mid\\theta)$",
        "$lambda$",
        "$p_0$",
        "$p_1$",
        "$q_m$"
      ],
      "anthropic/claude-haiku-5.5": [
        "d",
        "m",
        "theta"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10479-013-1438-3",
        "10.1201/b17176",
        "authors",
        "bayesiandataanalysis3rdedition",
        "doi",
        "gelmana.carlinj.b.sternh.s.dunsond.b.vehtaria.&rubind.b.",
        "https://link.springer.com/article/10.1007/s10479-013-1438-3",
        "https://www.stat.columbia.edu/~gelman/book/",
        "modellingfootballresultsandriskmanagementinassociationfootball",
        "title",
        "url",
        "vergaras.stevensonm.&reidi.",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "authors",
        "bayesiandataanalysis3rded.",
        "doi",
        "gelmancarlinsterndunsonvehtarirubin",
        "https://www.routledge.com/bayesian-data-analysis/gelman-carlin-stern-dunson-vehtari-rubin/p/book/9781439840955",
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
      "qwen/qwen3.7-flash": "STANDARD_SCIENTIFIC",
      "anthropic/claude-haiku-5.5": "STILL_UNRESOLVED"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Posterior probability $p_1 \\approx 0.616$",
      "anthropic/claude-haiku-5.5": "Posterior mean ≈ 0.643, shifted toward the data from prior mean 0.5."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


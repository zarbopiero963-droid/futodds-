# 183 — 100k Match Simulation (Monte Carlo Match Outcome Ensemble)

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Estimate of expectation: }\; \hat{\mu} = \frac{1}{N}\sum_{i=1}^{N} g(X^{(i)}), \\\\ \text{with } X^{(i)} \sim F_{X} \text{ (possibly dependent structure)}, \\\\ \text{and variance estimate }\; \widehat{\mathrm{Var}}(\hat{\mu}) = \frac{1}{N(N-1)}\sum_{i=1}^{N} \left(g(X^{(i)}) - \hat{\mu}\right)^2, \\\\ \text{Confidence interval (CLT): }\; \hat{\mu} \pm z_{1-\alpha/2}\sqrt{\widehat{\mathrm{Var}}(\hat{\mu})}.
$$

## Derivation

We seek an estimator for E[g(X)] where X is a random vector describing match features (scores, events). Generate N iid or exchangeable samples X^{(1)},...,X^{(N)} from the model F_X. The sample mean is unbiased if samples are iid: \\\\ E[\hat{\mu}] = E\left[\frac{1}{N}\sum_{i} g(X^{(i)})\right] = \frac{1}{N}\sum_{i} E[g(X^{(i)})] = E[g(X)]. \\\\ By the classical CLT, if Var(g(X))=\sigma^2<\infty, then \sqrt{N}(\hat{\mu}-E[g(X)]) \xrightarrow{d} N(0,\sigma^2). We estimate \sigma^2 by the sample variance s^2 = \frac{1}{N-1}\sum_{i}(g(X^{(i)})-\hat{\mu})^2 giving the variance of the mean s^2/N. For dependent or stratified draws, use appropriate variance estimators (see block bootstrap or batch means).

## Variables

```json
[
  {
    "name": "N",
    "meaning": "number of Monte Carlo simulated match realizations",
    "unit": "dimensionless (count)"
  },
  {
    "name": "X^{(i)}",
    "meaning": "random vector describing the i-th simulated match outcome and features (e.g., final score, event times)",
    "unit": "problem-specific (scores, time)"
  },
  {
    "name": "F_X",
    "meaning": "probability model (joint distribution) used to draw simulations",
    "unit": "probability distribution"
  },
  {
    "name": "g(\\cdot)",
    "meaning": "quantity of interest (indicator of event, payoff, probability estimate)",
    "unit": "depends on g (e.g., probability, payoff units)"
  },
  {
    "name": "\\hat{\\mu}",
    "meaning": "Monte Carlo estimate of E[g(X)]",
    "unit": "same as g"
  },
  {
    "name": "s^2",
    "meaning": "sample variance of g(X) over simulations",
    "unit": "(g units)^2"
  },
  {
    "name": "z_{1-\\alpha/2}",
    "meaning": "standard normal quantile for two-sided confidence interval",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Specify generative model F_X for match outcomes (marginal distributions and dependence/coupling).
- 2. Define quantity of interest g(X) (e.g., indicator(home win), payoff function).
- 3. Choose N = 100000 (or other budget).
- 4. For i = 1..N: draw X^{(i)} ~ F_X (respecting any copula/dependence structure).
- 5. Compute g_i = g(X^{(i)}) and accumulate sum and sum-of-squares.
- 6. Compute sample mean \hat{\mu} = (1/N)\sum_{i} g_i and sample variance s^2 = (1/(N-1))\sum_{i}(g_i-\hat{\mu})^2.
- 7. Compute standard error se = s/\sqrt{N} and confidence interval \hat{\mu} \pm z_{1-\alpha/2} se.
- 8. If variance reduction is required, apply control variates, antithetic variates, importance sampling or stratification and recompute unbiased estimates with adjusted variance estimator.
- 9. Validate outputs by convergence diagnostics: monitor running mean and variance, perform replicate batches, or compute effective sample size if dependent draws.

## Numeric examples

```json
[
  {
    "setup": "Estimate probability home team scores >=2 goals where X is final home goals H ~ Poisson(\\lambda_H=1.5), away goals A ~ Poisson(\\lambda_A=1.0) independent; g(X)=I[H\\ge2]. N=100000.",
    "steps": "Analytic true p = 1 - (P(H=0)+P(H=1)) = 1 - (e^{-1.5}+1.5 e^{-1.5}) = 1 - e^{-1.5}(1+1.5). Numerically e^{-1.5}=0.223130, so p=1 - 0.223130*(2.5)=1 - 0.557826=0.442174. Monte Carlo: draw 100000 Poisson(1.5) samples, compute fraction with H>=2 -> \\hat{\\mu}. Sample variance s^2 = \\hat{\\mu}(1-\\hat{\\mu}). se = sqrt(s^2/N). For p~0.4422, s^2~0.2462, se~0.00157. 95% CI ~ 0.4422 \\pm 1.96*0.00157 => [0.4391,0.4453].",
    "expected": "\\hat{\\mu} approx 0.442 with 95% CI width ~0.0062 (as above)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Monte Carlo Methods in Financial Engineering", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Glasserman, P.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-21617-1", "doi": "10.1007/978-0-387-21617-1", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Between Scores in Football", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.2517-6161.1997.tb02126.x", "doi": "10.1111/j.2517-6161.1997.tb02126.x", "status": "pending_verification"}
- {"title": "P. Glasserman", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4757-3916-8", "doi": "10.1007/978-1-4757-3916-8", "status": "pending_verification"}
- {"title": "A Practical Guide to Monte Carlo Methods for Option Pricing", "doi": "", "status": "pending_verification"}
- {"title": "N. Metropolis et al.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Estimate of expectation: }\\; \\hat{\\mu} = \\frac{1}{N}\\sum_{i=1}^{N} g(X^{(i)}), \\\\\\\\ \\text{with } X^{(i)} \\sim F_{X} \\text{ (possibly dependent structure)}, \\\\\\\\ \\text{and variance estimate }\\; \\widehat{\\mathrm{Var}}(\\hat{\\mu}) = \\frac{1}{N(N-1)}\\sum_{i=1}^{N} \\left(g(X^{(i)}) - \\hat{\\mu}\\right)^2, \\\\\\\\ \\text{Confidence interval (CLT): }\\; \\hat{\\mu} \\pm z_{1-\\alpha/2}\\sqrt{\\widehat{\\mathrm{Var}}(\\hat{\\mu})}.",
    "formula_name": "100k Match Simulation (Monte Carlo Match Outcome Ensemble)"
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
      "qwen/qwen3.7-flash": "\\hat{p}_a=frac{1}{n}sum_{i=1}^{n}\\mathbb{i}(x_i\\ina)",
      "openai/gpt-5-mini": "\\text{estimateofexpectation:}\\\\hat{mu}=frac{1}{n}sum_{i=1}^{n}g(x^{(i)})\\\\\\\\\\text{with}x^{(i)}\\simf_{x}\\text{(possiblydependentstructure)}\\\\\\\\\\text{andvarianceestimate}\\\\widehat{\\mathrm{var}}(\\hat{mu})=frac{1}{n(n-1)}sum_{i=1}^{n}(g(x^{(i)})-\\hat{mu})^2\\\\\\\\\\text{confidenceinterval(clt):}\\\\hat{mu}\\pmz_{1-\\alpha/2}\\sqrt{\\widehat{\\mathrm{var}}(\\hat{mu})}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\hat{p}_a",
        "a",
        "n",
        "x_i"
      ],
      "openai/gpt-5-mini": [
        "\\hat{mu}",
        "f_x",
        "g(\\cdot)",
        "n",
        "s^2",
        "x^{(i)}",
        "z_{1-\\alpha/2}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-21617-1",
        "10.1111/j.2517-6161.1997.tb02126.x",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "glassermanp.",
        "https://doi.org/10.1007/978-0-387-21617-1",
        "https://doi.org/10.1111/j.2517-6161.1997.tb02126.x",
        "modellingassociationbetweenscoresinfootball",
        "montecarlomethodsinfinancialengineering",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4757-3916-8",
        "apracticalguidetomontecarlomethodsforoptionpricing",
        "authors",
        "doi",
        "https://doi.org/10.1007/978-1-4757-3916-8",
        "montecarlomethodsinfinancialengineering",
        "n.metropolisetal.",
        "p.glasserman",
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
      "qwen/qwen3.7-flash": "\\hat{p}_{HW} \\in [0.530, 0.534] with 95% confidence",
      "openai/gpt-5-mini": "\\hat{\\mu} approx 0.442 with 95% CI width ~0.0062 (as above)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


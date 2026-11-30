# 181 — Monte Carlo Simulation

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\hat\mu_N=\frac1N\sum_{j=1}^N f(X^{(j)}),\quad X^{(j)}\overset{iid}{\sim}p,\qquad \mathrm{Var}(\hat\mu_N)=\frac{\sigma^2}{N},\quad \hat\mu_N\pm z_{1-\alpha/2}\frac{\hat\sigma}{\sqrt N}
$$

## Derivation

Target: \mu=\mathbb E_p[f(X)]=\int f(x)p(x)\,dx. By the strong law of large numbers \hat\mu_N\to\mu a.s. when \mathbb E|f|<\infty. By the Lindeberg–Lévy CLT, \sqrt N(\hat\mu_N-\mu)\Rightarrow\mathcal N(0,\sigma^2), \sigma^2=\mathrm{Var}_p(f). The estimator's variance decays as 1/N, so the standard error decays as N^{-1/2}, independent of dimension. Estimating \sigma^2 by \hat\sigma^2=\frac{1}{N-1}\sum(f_j-\hat\mu_N)^2 yields an asymptotic (1-\alpha) confidence interval. For ensembles or copula-based joint scenarios, X^{(j)} is drawn from the joint law implied by the marginals and dependence structure (see copula slots), so the same estimator applies to the joint expectation.

## Variables

```json
[
  {
    "name": "X^{(j)}",
    "meaning": "j-th simulated random draw from target distribution p",
    "unit": "domain-dependent (e.g. goals, currency)"
  },
  {
    "name": "f",
    "meaning": "functional of interest (payoff, indicator, loss)",
    "unit": "domain-dependent"
  },
  {
    "name": "N",
    "meaning": "number of simulation replications",
    "unit": "count"
  },
  {
    "name": "\\hat\\mu_N",
    "meaning": "Monte Carlo estimate of E_p[f]",
    "unit": "same as f"
  },
  {
    "name": "\\sigma^2",
    "meaning": "variance of f under p",
    "unit": "(unit of f)^2"
  },
  {
    "name": "\\alpha",
    "meaning": "confidence level complement",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Specify target distribution p (or joint law) and functional f.
- 2. Choose N from the required standard error: N \ge (z\sigma/\varepsilon)^2.
- 3. Generate N draws X^{(j)} from p using a documented generator and seed.
- 4. Evaluate f_j=f(X^{(j)}) for each draw.
- 5. Compute \hat\mu_N and \hat\sigma.
- 6. Report the interval \hat\mu_N\pm z_{1-\alpha/2}\hat\sigma/\sqrt N and optionally apply control variates to reduce \sigma.

## Numeric examples

```json
[
  {
    "setup": "Estimate P(X>2) for X~N(0,1), target standard error 0.001.",
    "steps": "p=0.0228, \\sigma^2=p(1-p)=0.02228, N\\ge(1.96)^2\\cdot0.02228/10^{-6}\\approx 85{,}600 draws; \\hat\\mu=0.0231 from simulation, SE=\\sqrt{0.0231(0.9769)/85600}\\approx 0.00051.",
    "expected": "Estimate ≈ 0.023 with 95% CI ≈ [0.0221, 0.0241], covering true 0.0228."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Monte Carlo Methods in Statistical Physics", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Newman, M. E. J., & Barkema, G. T.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/acprof:oso/9780198517983.001.0001", "doi": "10.1093/acprof:oso/9780198517983.001.0001", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Mechanics of Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "Froehlich, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1103/PhysRevE.91.012801", "doi": "10.1103/PhysRevE.91.012801", "status": "pending_verification"}
- {"title": "Monte Carlo Methods in Financial Engineering", "doi": "", "status": "pending_verification"}
- {"title": "Glasserman, P.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-21617-1", "doi": "10.1007/978-0-387-21617-1", "status": "pending_verification"}
- {"title": "Monte Carlo Theory, Methods and Examples", "doi": "", "status": "pending_verification"}
- {"title": "Owen, A.B.", "doi": "", "status": "pending_verification"}
- {"title": "https://artowen.su.domains/mc/", "doi": "", "status": "pending_verification"}
- {"title": "Monte Carlo Strategies in Scientific Computing", "doi": "", "status": "pending_verification"}
- {"title": "Liu, J.S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-76371-2", "doi": "10.1007/978-0-387-76371-2", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\hat\\mu_N=\\frac1N\\sum_{j=1}^N f(X^{(j)}),\\quad X^{(j)}\\overset{iid}{\\sim}p,\\qquad \\mathrm{Var}(\\hat\\mu_N)=\\frac{\\sigma^2}{N},\\quad \\hat\\mu_N\\pm z_{1-\\alpha/2}\\frac{\\hat\\sigma}{\\sqrt N}",
    "formula_name": "Monte Carlo Simulation"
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
      "qwen/qwen3.7-flash": "\\hat{e}[l]=frac{1}{n}sum_{j=1}^{n}l(x_j)\\quadx_j\\simp(x|\\theta)\\quadn\\to\\infty",
      "anthropic/claude-haiku-5.5": "\\hatmu_n=frac1nsum_{j=1}^nf(x^{(j)})\\quadx^{(j)}\\overset{iid}{\\sim}p\\qquad\\mathrm{var}(\\hatmu_n)=frac{sigma^2}{n}\\quad\\hatmu_n\\pmz_{1-\\alpha/2}frac{\\hatsigma}{\\sqrtn}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "e[l]",
        "n",
        "x_j",
        "θ"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\alpha",
        "\\hatmu_n",
        "f",
        "n",
        "sigma^2",
        "x^{(j)}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1093/acprof:oso/9780198517983.001.0001",
        "10.1103/physreve.91.012801",
        "authors",
        "doi",
        "froehlichj.",
        "https://doi.org/10.1093/acprof:oso/9780198517983.001.0001",
        "https://doi.org/10.1103/physreve.91.012801",
        "montecarlomethodsinstatisticalphysics",
        "newmanm.e.j.&barkemag.t.",
        "statisticalmechanicsofsportsbetting",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-0-387-21617-1",
        "10.1007/978-0-387-76371-2",
        "authors",
        "doi",
        "glassermanp.",
        "https://artowen.su.domains/mc/",
        "https://doi.org/10.1007/978-0-387-21617-1",
        "https://doi.org/10.1007/978-0-387-76371-2",
        "liuj.s.",
        "montecarlomethodsinfinancialengineering",
        "montecarlostrategiesinscientificcomputing",
        "montecarlotheorymethodsandexamples",
        "owena.b.",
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
      "qwen/qwen3.7-flash": "Estimated Win Rate ~0.59, Expected Value ~0.18 units",
      "anthropic/claude-haiku-5.5": "Estimate ≈ 0.023 with 95% CI ≈ [0.0221, 0.0241], covering true 0.0228."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


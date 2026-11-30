# QR10 — Metropolis-Hastings Algorithm

- Family: `SCIENTIFIC_COMPONENT`
- Category: Quantitative Research
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
A(x, x') = \min\left(1, \frac{P(x') Q(x | x')}{P(x) Q(x' | x)}\right)
$$

## Derivation

Derived from detailed balance condition: \\ P(x) T(x \to x') = P(x') T(x' \to x) \\ where transition probability T(x \to x') = Q(x' | x) A(x, x'). Solving for A(x, x') yields the acceptance ratio.

## Variables

```json
[
  {
    "name": "A(x, x')",
    "meaning": "Acceptance probability for transition from x to x'",
    "unit": "dimensionless"
  },
  {
    "name": "P(x)",
    "meaning": "Target probability density at state x",
    "unit": "dimensionless (probability density)"
  },
  {
    "name": "Q(x' | x)",
    "meaning": "Proposal density for x' given current state x",
    "unit": "dimensionless (conditional density)"
  }
]
```

## Theoretical algorithm

- 1. Initialize starting state x_0
- 2. For t=0 to N-1:
-    a. Generate proposal x' ~ Q(· | x_t)
-    b. Compute acceptance ratio α = min(1, [P(x')Q(x_t|x')]/[P(x_t)Q(x'|x_t)])
-    c. Draw u ~ Uniform(0,1)
-    d. If u ≤ α, set x_{t+1} = x'; else x_{t+1} = x_t
- 3. Apply burn-in and thinning to collected samples

## Numeric examples

```json
[
  {
    "setup": "Target: Standard Normal P(x)∝exp(-x²/2); Proposal: Q(x'|x)=N(x, σ=1); Start: x_0=0",
    "steps": "Propose x'=1.2 → α=min(1, [exp(-0.72)/exp(0)]·[N(0|1.2,1)/N(1.2|0,1)])=min(1,0.486)=0.486; u=0.3 < 0.486 → accept",
    "expected": "After 10k iterations, sample mean ≈0, variance≈1"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Monte Carlo Sampling Methods Using Markov Chains and Their Applications", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Metropolis, N., Rosenbluth, A.W., Rosenbluth, M.N., Teller, A.H., Teller, E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1103/PhysRev.106.663", "doi": "10.1103/PhysRev.106.663", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Sampling-Based Strategies for Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "Brooks, S., Gelman, A., Jones, G.L., Meng, X.-L.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4419-9680-2", "doi": "10.1007/978-1-4419-9680-2", "status": "pending_verification"}
- {"title": "Markov Chain Monte Carlo in Practice", "doi": "", "status": "pending_verification"}
- {"title": "W. R. Gilks, S. Richardson, D. J. Spiegelhalter", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9781420049722", "doi": "10.1201/9781420049722", "status": "pending_verification"}
- {"title": "https://www.taylorfrancis.com/books/9781420049722", "doi": "", "status": "pending_verification"}
- {"title": "An Introduction to MCMC for Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "C. Andrieu, N. de Freitas, A. Doucet, M. I. Jordan", "doi": "", "status": "pending_verification"}
- {"title": "10.1023/A:1020281327116", "doi": "10.1023/A:1020281327116", "status": "pending_verification"}
- {"title": "Equation of State Calculations by Fast Computing Machines", "doi": "", "status": "pending_verification"}
- {"title": "Metropolis, N.; Rosenbluth, A.W.; et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1063/1.1699114", "doi": "10.1063/1.1699114", "status": "pending_verification"}
- {"title": "Hastings, W.K.", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/biomet/57.1.97", "doi": "10.1093/biomet/57.1.97", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\pi(x) = \\frac{1}{Z} P(x)",
    "formula_name": "MCMC Laboratory"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "A(x, x') = \\min\\left(1, \\frac{P(x') Q(x | x')}{P(x) Q(x' | x)}\\right)",
    "formula_name": "Metropolis-Hastings Algorithm"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{targetdistribution:}\\pi(x)\\proptof(x)\\\\&\\text{proposaldistribution:}q(x'|x)\\\\&\\text{acceptanceprobability:}\\alpha(xx')=\\min(1frac{\\pi(x')q(x|x')}{\\pi(x)q(x'|x)})\\\\&\\text{updaterule:}x_{new}=\\begin{cases}x'&\\text{withprob}\\alpha(xx')\\\\x&\\text{withprob}1-\\alpha(xx')\\end{cases}\\end{aligned}",
      "google/gemini-2.5-flash": "\\pi(x)=frac{1}{z}p(x)",
      "deepseek/deepseek-r1-0528": "a(xx')=\\min(1frac{p(x')q(x|x')}{p(x)q(x'|x)})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\alpha(xx')$",
        "$\\pi(x)$",
        "$q(x'|x)$",
        "$x$",
        "$x'$"
      ],
      "google/gemini-2.5-flash": [
        "$\\pi(x)$",
        "$p(x)$",
        "$t(x'|x)$",
        "$x$",
        "$z$"
      ],
      "deepseek/deepseek-r1-0528": [
        "a(xx')",
        "p(x)",
        "q(x'|x)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4419-9680-2",
        "10.1103/physrev.106.663",
        "authors",
        "brookss.gelmana.jonesg.l.mengx.-l.",
        "doi",
        "https://journals.aps.org/pr/abstract/10.1103/physrev.106.663",
        "https://link.springer.com/book/10.1007/978-1-4419-9680-2",
        "metropolisn.rosenblutha.w.rosenbluthm.n.tellera.h.tellere.",
        "montecarlosamplingmethodsusingmarkovchainsandtheirapplications",
        "sampling-basedstrategiesformachinelearning",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1023/a:1020281327116",
        "10.1201/9781420049722",
        "anintroductiontomcmcformachinelearning",
        "authors",
        "c.andrieun.defreitasa.doucetm.i.jordan",
        "doi",
        "https://link.springer.com/article/10.1023/a:1020281327116",
        "https://www.taylorfrancis.com/books/9781420049722",
        "markovchainmontecarloinpractice",
        "title",
        "url",
        "w.r.gilkss.richardsond.j.spiegelhalter",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1063/1.1699114",
        "10.1093/biomet/57.1.97",
        "authors",
        "doi",
        "equationofstatecalculationsbyfastcomputingmachines",
        "hastingsw.k.",
        "https://doi.org/10.1063/1.1699114",
        "https://doi.org/10.1093/biomet/57.1.97",
        "metropolisn.rosenblutha.w.etal.",
        "montecarlosamplingmethodsusingmarkovchainsandtheirapplications",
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
      "qwen/qwen3.7-flash": "Probability of moving to 0.5 is 88.2%. If accepted, next step compares $\\pi(0)$ vs $\\pi(0.5)$ again if proposing back.",
      "google/gemini-2.5-flash": "After a sufficient number of samples, the mean of the collected samples will approximate 0, and the standard deviation will approximate 1, consistent with the properties of $N(0,1)$.",
      "deepseek/deepseek-r1-0528": "After 10k iterations, sample mean ≈0, variance≈1"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


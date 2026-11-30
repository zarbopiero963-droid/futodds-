# QR09 — Sequential Monte Carlo (Particle Filter)

- Family: `SCIENTIFIC_COMPONENT`
- Category: Quantitative Research
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
w_t^{(i)} = w_{t-1}^{(i)} \frac{p(\mathbf{y}_t | \mathbf{x}_t^{(i)}) p(\mathbf{x}_t^{(i)} | \mathbf{x}_{t-1}^{(i)})}{q(\mathbf{x}_t^{(i)} | \mathbf{x}_{t-1}^{(i)}, \mathbf{y}_t)}
$$

## Derivation

1. Start from Bayes' theorem: $p(\mathbf{x}_{0:t} | \mathbf{y}_{1:t}) \propto p(\mathbf{y}_t | \mathbf{x}_t) p(\mathbf{x}_t | \mathbf{x}_{t-1}) p(\mathbf{x}_{0:t-1} | \mathbf{y}_{1:t-1})$ \\ 2. Approximate posterior via importance sampling: $\hat{p}(\mathbf{x}_{0:t} | \mathbf{y}_{1:t}) = \sum_{i=1}^N w_t^{(i)} \delta_{\mathbf{x}_{0:t}^{(i)}}(d\mathbf{x}_{0:t})$ \\ 3. Derive weight recursion: $w_t^{(i)} \propto w_{t-1}^{(i)} \frac{\text{target dist.}}{\text{proposal dist.}}$

## Variables

```json
[
  {
    "name": "$\\mathbf{x}_t^{(i)}$",
    "meaning": "i-th particle state vector at time t",
    "unit": "State-space units (problem-dependent)"
  },
  {
    "name": "$\\mathbf{y}_t$",
    "meaning": "Observation vector at time t",
    "unit": "Measurement units"
  },
  {
    "name": "$w_t^{(i)}$",
    "meaning": "Normalized importance weight of i-th particle",
    "unit": "Dimensionless"
  },
  {
    "name": "$N$",
    "meaning": "Number of particles",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Initialize: Draw $\{\mathbf{x}_0^{(i)}\}_{i=1}^N \sim p(\mathbf{x}_0)$, set $w_0^{(i)} = 1/N$
- 2. For each time step $t=1$ to $T$:
-    a. Propagate: Sample $\mathbf{x}_t^{(i)} \sim q(\mathbf{x}_t | \mathbf{x}_{t-1}^{(i)}, \mathbf{y}_t)$
-    b. Weight: Compute unnormalized weights $\tilde{w}_t^{(i)} = w_{t-1}^{(i)} \frac{p(\mathbf{y}_t | \mathbf{x}_t^{(i)}) p(\mathbf{x}_t^{(i)} | \mathbf{x}_{t-1}^{(i)})}{q(\mathbf{x}_t^{(i)} | \mathbf{x}_{t-1}^{(i)}, \mathbf{y}_t)}$
-    c. Normalize: $w_t^{(i)} = \tilde{w}_t^{(i)} / \sum_{j=1}^N \tilde{w}_t^{(j)}$
-    d. Resample if $N_{\text{eff}} = 1 / \sum_{i=1}^N (w_t^{(i)})^2 < \text{threshold}$
- 3. Output: Approximate $E[f(\mathbf{x}_t)] \approx \sum_{i=1}^N w_t^{(i)} f(\mathbf{x}_t^{(i)})$

## Numeric examples

```json
[
  {
    "setup": "Track 1D object: $x_t = 0.5x_{t-1} + \\nu_t$, $y_t = x_t^2/20 + \\epsilon_t$ with $\\nu_t \\sim \\mathcal{N}(0,1)$, $\\epsilon_t \\sim \\mathcal{N}(0,1)$, $x_0=0$. True state trajectory: [0, 0.4, 0.15]",
    "steps": "1. Initialize 3 particles: [-0.2, 0.1, 0.3] with weights [1/3, 1/3, 1/3] \\n 2. At t=1: Observation y₁=0.15 \\n   - Propagate: x₁⁽ⁱ⁾ ~ q = p(x₁|x₀) → [0.1, -0.4, 0.2] \\n   - Weights: wᵢ ∝ 𝒩(y₁=0.15 | x₁⁽ⁱ⁾²/20, 1) → [0.31, 0.39, 0.30] → normalized [0.31, 0.39, 0.30]",
    "expected": "State estimate: $\\hat{x}_1 = 0.1\\times0.31 + (-0.4)\\times0.39 + 0.2\\times0.30 = -0.061$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Particle Filters for Real-Time Application: A Survey", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Arulampalam, M.S., Maskell, S., Gordon, N., Clapp, T.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/7.1038116", "doi": "10.1109/7.1038116", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/1038116", "doi": "", "status": "pending_verification"}
- {"title": "Sequential Monte Carlo Methods in Practice", "doi": "", "status": "pending_verification"}
- {"title": "Doucet, A., De Freitas, J., Gordon, N.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4757-3437-9", "doi": "10.1007/978-1-4757-3437-9", "status": "pending_verification"}
- {"title": "Sequential Monte Carlo Methods in Practice", "authors": "Arnaud Doucet, Nando de Freitas, Neil Gordon", "year": 2001, "doi": "10.1007/978-1-4757-3437-1", "url": "https://link.springer.com/book/10.1007/978-1-4757-3437-1", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "An Introduction to Sequential Monte Carlo Methods", "authors": "Arnaud Doucet, Adam M. Johansen", "year": 2011, "doi": "10.1007/978-1-4419-7345-9_1", "url": "https://link.springer.com/chapter/10.1007/978-1-4419-7345-9_1", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Particle Filters for Tracking with Measurement Origin Uncertainty", "authors": "Neil J. Gordon, David J. Salmond, Adrian F. M. Smith", "year": 1993, "doi": "10.1049/ip-f-2.140.1.240", "url": "https://ieeexplore.ieee.org/document/255019", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Novel approach to nonlinear/non-Gaussian Bayesian state estimation", "doi": "", "status": "pending_verification"}
- {"title": "Gordon, N.J.; Salmond, D.J.; Smith, A.F.M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1049/ip-f-2.1993.0015", "doi": "10.1049/ip-f-2.1993.0015", "status": "pending_verification"}
- {"title": "Doucet, A.; de Freitas, N.; Gordon, N.", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned}\n\\text{Weight Update: } w_t^{(i)} &= w_{t-1}^{(i)} \\frac{p(y_t | x_t^{(i)}) p(x_t^{(i)} | x_{t-1}^{(i)})}{q(x_t^{(i)} | x_{t-1}^{(i)}, y_t)} \\\\\n\\text{Normalized Weights: } \\tilde{w}_t^{(i)} &= \\frac{w_t^{(i)}}{\\sum_{j=1}^N w_t^{(j)}} \\\\\n\\text{Effective Sample Size (ESS): } N_{eff} &= \\frac{1}{\\sum_{i=1}^N (\\tilde{w}_t^{(i)})^2}\n\\end{aligned}",
    "formula_name": "Sequential Monte Carlo (SMC) / Particle Filter"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "w_t^{(i)} = w_{t-1}^{(i)} \\frac{p(\\mathbf{y}_t | \\mathbf{x}_t^{(i)}) p(\\mathbf{x}_t^{(i)} | \\mathbf{x}_{t-1}^{(i)})}{q(\\mathbf{x}_t^{(i)} | \\mathbf{x}_{t-1}^{(i)}, \\mathbf{y}_t)}",
    "formula_name": "Sequential Monte Carlo (Particle Filter)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{givenobservations}y_{1:t}\\text{targetposterior}p(x_{1:t}|y_{1:t})\\\\&\\text{approximation:}\\hat{p}(x_{1:t}|y_{1:t})=sum_{i=1}^nw_t^{(i)}\\delta_{x_t^{(i)}}(x)\\\\&\\text{weightupdate:}w_t^{(i)}\\proptow_{t-1}^{(i)}\\cdotp(y_t|x_t^{(i)})\\\\&\\text{statetransition:}x_t^{(i)}\\simq(x_t|x_{t-1}^{(i)}y_t)\\\\&\\text{normalization:}z_t=sum_{j=1}^nw_{t-1}^{(j)}p(y_t|x_t^{(j)})\\quad\\text{(ifimportancesampling)}\\end{aligned}",
      "google/gemini-2.5-flash": "\\begin{aligned}\\text{weightupdate:}w_t^{(i)}&=w_{t-1}^{(i)}frac{p(y_t|x_t^{(i)})p(x_t^{(i)}|x_{t-1}^{(i)})}{q(x_t^{(i)}|x_{t-1}^{(i)}y_t)}\\\\\\text{normalizedweights:}\\tilde{w}_t^{(i)}&=frac{w_t^{(i)}}{sum_{j=1}^nw_t^{(j)}}\\\\\\text{effectivesamplesize(ess):}n_{eff}&=frac{1}{sum_{i=1}^n(\\tilde{w}_t^{(i)})^2}\\end{aligned}",
      "deepseek/deepseek-r1-0528": "w_t^{(i)}=w_{t-1}^{(i)}frac{p(\\mathbf{y}_t|\\mathbf{x}_t^{(i)})p(\\mathbf{x}_t^{(i)}|\\mathbf{x}_{t-1}^{(i)})}{q(\\mathbf{x}_t^{(i)}|\\mathbf{x}_{t-1}^{(i)}\\mathbf{y}_t)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$n$",
        "$p(x_t|x_{t-1})$",
        "$p(y_t|x_t)$",
        "$q(x_t|x_{t-1}y_t)$",
        "$w_t^{(i)}$",
        "$x_t$",
        "$y_t$"
      ],
      "google/gemini-2.5-flash": [
        "$\\tilde{w}_t^{(i)}$",
        "$n$",
        "$n_{eff}$",
        "$p(x_t^{(i)}|x_{t-1}^{(i)})$",
        "$p(y_t|x_t^{(i)})$",
        "$q(x_t^{(i)}|x_{t-1}^{(i)}y_t)$",
        "$w_t^{(i)}$",
        "$x_t^{(i)}$",
        "$y_t$"
      ],
      "deepseek/deepseek-r1-0528": [
        "$\\mathbf{x}_t^{(i)}$",
        "$\\mathbf{y}_t$",
        "$n$",
        "$w_t^{(i)}$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4757-3437-9",
        "10.1109/7.1038116",
        "arulampalamm.s.maskells.gordonn.clappt.",
        "authors",
        "doi",
        "douceta.defreitasj.gordonn.",
        "https://ieeexplore.ieee.org/document/1038116",
        "https://link.springer.com/book/10.1007/978-1-4757-3437-9",
        "particlefiltersforreal-timeapplication:asurvey",
        "sequentialmontecarlomethodsinpractice",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-1-4419-7345-9_1",
        "10.1007/978-1-4757-3437-1",
        "10.1049/ip-f-2.140.1.240"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/978-1-4757-3437-9",
        "10.1049/ip-f-2.1993.0015",
        "authors",
        "doi",
        "douceta.defreitasn.gordonn.",
        "gordonn.j.salmondd.j.smitha.f.m.",
        "https://doi.org/10.1049/ip-f-2.1993.0015",
        "novelapproachtononlinear/non-gaussianbayesianstateestimation",
        "sequentialmontecarlomethodsinpractice",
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
      "qwen/qwen3.7-flash": "Particle 2 dominates the estimate. Estimated mean $\\hat{x}_1 \\approx 0.041(-1.5) + 0.831(0.5) + 0.127(3) \\approx 0.65$.",
      "google/gemini-2.5-flash": "The posterior mean estimate for $x_1$ would be $\\hat{x}_1 = \\sum \\tilde{w}_1^{(i)} x_1^{(i)}$. Before resampling: $\\hat{x}_1 = 0.447 \\times 0.2 + 0.270 \\times (-0.8) + 0.283 \\times 1.5 \\approx 0.0894 - 0.216 + 0.4245 = 0.2979$. After resampling (with the example outcome): $\\hat{x}_1 = (1/3) \\times 0.2 + (1/3) \\times 0.2 + (1/3) \\times 1.5 = (1/3) \\times 1.9 \\approx 0.633$. The true posterior mean for this linear Gaussian case can be calculated analytically, providing a benchmark for the SMC estimate.",
      "deepseek/deepseek-r1-0528": "State estimate: $\\hat{x}_1 = 0.1\\times0.31 + (-0.4)\\times0.39 + 0.2\\times0.30 = -0.061$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


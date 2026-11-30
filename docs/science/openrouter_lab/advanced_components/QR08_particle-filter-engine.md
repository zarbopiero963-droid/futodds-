# QR08 — Sequential Monte Carlo (Particle Filter)

- Family: `SCIENTIFIC_COMPONENT`
- Category: Quantitative Research
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
p(z_t | x_{1:t}) \approx \sum_{i=1}^N w_t^{(i)} \delta(z_t - z_t^{(i)}), \quad w_t^{(i)} \propto w_{t-1}^{(i)} \frac{p(x_t | z_t^{(i)}) p(z_t^{(i)} | z_{t-1}^{(i)})}{q(z_t^{(i)} | z_{t-1}^{(i)}, x_t)}
$$

## Derivation

Derived from sequential importance sampling:\\1. Approximate posterior as weighted particles $\{z_t^{(i)}, w_t^{(i)}\}_{i=1}^N$\\2. Propagate via proposal distribution $q(z_t | z_{t-1}, x_t)$\\3. Update weights by importance ratio: $\tilde{w}_t^{(i)} = w_{t-1}^{(i)} \frac{p(x_t|z_t^{(i)})p(z_t^{(i)}|z_{t-1}^{(i)})}{q(z_t^{(i)}|z_{t-1}^{(i)},x_t)}$\\4. Normalize: $w_t^{(i)} = \tilde{w}_t^{(i)} / \sum_j \tilde{w}_t^{(j)}$\\Resampling when effective sample size $N_{\text{eff}} < N/2$ prevents degeneracy.

## Variables

```json
[
  {
    "name": "z_t^{(i)}",
    "meaning": "i-th particle state at time t",
    "unit": "Continuous (state-space dimension)"
  },
  {
    "name": "w_t^{(i)}",
    "meaning": "Normalized weight of particle i",
    "unit": "Dimensionless"
  },
  {
    "name": "x_t",
    "meaning": "Observation at time t",
    "unit": "Continuous or discrete (domain-specific)"
  },
  {
    "name": "N",
    "meaning": "Number of particles",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Initialize: Draw $z_0^{(i)} \sim p(z_0)$, $w_0^{(i)} = 1/N$
- 2. For $t=1$ to $T$:
-    a. Propagate: $z_t^{(i)} \sim q(z_t | z_{t-1}^{(i)}, x_t)$
-    b. Weight: $\tilde{w}_t^{(i)} = w_{t-1}^{(i)} \frac{p(x_t|z_t^{(i)})p(z_t^{(i)}|z_{t-1}^{(i)})}{q(z_t^{(i)}|z_{t-1}^{(i)},x_t)}$
-    c. Normalize: $w_t^{(i)} = \tilde{w}_t^{(i)} / \sum_j \tilde{w}_t^{(j)}$
-    d. Compute $N_{\text{eff}} = 1 / \sum_{i=1}^N (w_t^{(i)})^2$
-    e. If $N_{\text{eff}} < \text{threshold}$, resample particles with replacement
- 3. Output: Approximate posterior $\hat{p}(z_t|x_{1:t}) = \sum_i w_t^{(i)} \delta(z_t - z_t^{(i)})$

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Particle Filters: A Modern Guide", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Arnaud Doucet, Nando de Freitas, Neil Gordon", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4615-0870-8_1", "doi": "10.1007/978-1-4615-0870-8_1", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Novel approach to nonlinear/non-Gaussian Bayesian state estimation", "authors": "Gordon, N.J.; Salmond, D.J.; Smith, A.F.M.", "year": 1993, "doi": "10.1049/ip-f-2.1993.0015", "url": "https://doi.org/10.1049/ip-f-2.1993.0015", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Tutorial on Particle Filtering and Smoothing: Fifteen years later", "authors": "Doucet, A.; Johansen, A.M.", "year": 2009, "doi": "10.1093/oxfordhb/9780199559084.013.0008", "url": "https://doi.org/10.1093/oxfordhb/9780199559084.013.0008", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned}\n\\text{The core idea is to approximate the posterior distribution } p(x_t | y_{1:t}) \\text{ using a set of weighted samples (particles).}\n\\\\ \\text{Weight update for particle } i: w_t^{(i)} \\propto w_{t-1}^{(i)} \\cdot p(y_t | x_t^{(i)})\n\\\\ \\text{Normalized weights: } \\tilde{w}_t^{(i)} = \\frac{w_t^{(i)}}{\\sum_{j=1}^N w_t^{(j)}}\n\\\\ \\text{State propagation (sampling from proposal): } x_t^{(i)} \\sim q(x_t | x_{t-1}^{(i)}, y_t)\n\\\\ \\text{Often, the proposal is the state transition model: } q(x_t | x_{t-1}^{(i)}, y_t) = p(x_t | x_{t-1}^{(i)})\n\\end{aligned}",
    "formula_name": "Particle Filter (Sequential Monte Carlo Method)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "p(z_t | x_{1:t}) \\approx \\sum_{i=1}^N w_t^{(i)} \\delta(z_t - z_t^{(i)}), \\quad w_t^{(i)} \\propto w_{t-1}^{(i)} \\frac{p(x_t | z_t^{(i)}) p(z_t^{(i)} | z_{t-1}^{(i)})}{q(z_t^{(i)} | z_{t-1}^{(i)}, x_t)}",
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
      "qwen/qwen3.7-flash": "\\begin{aligned}p(x_t|y_{1:t})&\\approxsum_{i=1}^mw_t^{(i)}\\delta(x_t-x_t^{(i)})\\\\w_t^{(i)}&\\proptow_{t-1}^{(i)}\\cdotp(y_t|x_t^{(i)})p(x_t^{(i)}|x_{t-1}^{(i)})\\\\\\hat{x}_t&=sum_{i=1}^mw_t^{(i)}x_t^{(i)}\\end{aligned}",
      "google/gemini-2.5-flash": "\\begin{aligned}\\text{thecoreideaistoapproximatetheposteriordistribution}p(x_t|y_{1:t})\\text{usingasetofweightedsamples(particles).}\\\\\\text{weightupdateforparticle}i:w_t^{(i)}\\proptow_{t-1}^{(i)}\\cdotp(y_t|x_t^{(i)})\\\\\\text{normalizedweights:}\\tilde{w}_t^{(i)}=frac{w_t^{(i)}}{sum_{j=1}^nw_t^{(j)}}\\\\\\text{statepropagation(samplingfromproposal):}x_t^{(i)}\\simq(x_t|x_{t-1}^{(i)}y_t)\\\\\\text{oftentheproposalisthestatetransitionmodel:}q(x_t|x_{t-1}^{(i)}y_t)=p(x_t|x_{t-1}^{(i)})\\end{aligned}",
      "deepseek/deepseek-r1-0528": "p(z_t|x_{1:t})\\approxsum_{i=1}^nw_t^{(i)}\\delta(z_t-z_t^{(i)})\\quadw_t^{(i)}\\proptow_{t-1}^{(i)}frac{p(x_t|z_t^{(i)})p(z_t^{(i)}|z_{t-1}^{(i)})}{q(z_t^{(i)}|z_{t-1}^{(i)}x_t)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "m",
        "w_t^{(i)}",
        "x_t",
        "y_t"
      ],
      "google/gemini-2.5-flash": [
        "$\\tilde{w}_t^{(i)}$",
        "$n$",
        "$p(x_t|x_{t-1})$",
        "$p(y_t|x_t)$",
        "$q(x_t|x_{t-1}^{(i)}y_t)$",
        "$w_t^{(i)}$",
        "$x_t$",
        "$y_t$"
      ],
      "deepseek/deepseek-r1-0528": [
        "n",
        "w_t^{(i)}",
        "x_t",
        "z_t^{(i)}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4615-0870-8_1",
        "arnauddoucetnandodefreitasneilgordon",
        "authors",
        "doi",
        "https://link.springer.com/chapter/10.1007/978-1-4615-0870-8_1",
        "particlefilters:amodernguide",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [],
      "deepseek/deepseek-r1-0528": [
        "10.1049/ip-f-2.1993.0015",
        "10.1093/oxfordhb/9780199559084.013.0008"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Posterior mean converges to true position within error bounds proportional to $1/\\sqrt{M}$.",
      "google/gemini-2.5-flash": "The estimated state $\\hat{x}_1$ after resampling (and before resetting weights for the next step) would be the average of the resampled particles. If we use the weighted average of the particles before resampling:\n$\\hat{x}_1 = \\tilde{w}_1^{(1)} x_1^{(1)} + \\tilde{w}_1^{(2)} x_1^{(2)} + \\tilde{w}_1^{(3)} x_1^{(3)}$\n$= 0.0186 \\cdot (-1.8) + 0.4907 \\cdot 0.2 + 0.4907 \\cdot 2.8$\n$= -0.03348 + 0.09814 + 1.37396 = 1.43862$.\nThis estimate is close to the observation $y_1 = 1.5$, reflecting the filter's ability to incorporate new measurements."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


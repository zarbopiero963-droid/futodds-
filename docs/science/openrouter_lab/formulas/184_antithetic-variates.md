# 184 — Antithetic Variates for Monte Carlo Variance Reduction

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Antithetic estimator: }\; \hat{\mu}_{AV} = \frac{1}{2N}\sum_{i=1}^{N} \left[g(X^{(i)}) + g(\tilde{X}^{(i)})\right], \\\\ \text{where } X^{(i)} = T(U^{(i)}), \; \tilde{X}^{(i)} = T(1-U^{(i)}), \; U^{(i)}\sim \text{Uniform}(0,1)^d. \\\\ \mathrm{Var}(\hat{\mu}_{AV}) = \frac{1}{4N} \left[ 2\sigma_g^2 + 2\mathrm{Cov}\left(g(X),g(\tilde{X})\right)\right] = \frac{\sigma_g^2 + \mathrm{Cov}(g,g_{\text{ant}})}{2N}.
$$

## Derivation

Let U\sim Uniform(0,1)^d and map to model variable X=T(U). For each U^{(i)} draw its antithetic counterpart 1-U^{(i)} and form paired outputs g_i=g(T(U^{(i)})), g_i^\ast=g(T(1-U^{(i)})). The paired mean m_i=(g_i+g_i^\ast)/2 has expectation E[m_i]=E[g(X)] if the mapping T preserves measure. The variance of m_i equals (1/4)(Var(g_i)+Var(g_i^\ast)+2Cov(g_i,g_i^\ast))=(1/2)\sigma_g^2 + (1/2)Cov(g,g_{ant}). Averaging over N independent pairs yields Var(\hat{\mu}_{AV}) = Var(m_i)/N. Antithetic reduces variance when Cov(g,g_{ant})<0, ideally Cov = -\sigma_g^2 gives zero variance. Construction of T and choice of antithetic transform aim to induce negative correlation between pair outputs.

## Variables

```json
[
  {
    "name": "U^{(i)}",
    "meaning": "d-dimensional IID Uniform(0,1) vector for i-th sample",
    "unit": "dimensionless"
  },
  {
    "name": "T(\\cdot)",
    "meaning": "deterministic transform mapping uniform draws to model variables X",
    "unit": "depends on X"
  },
  {
    "name": "X^{(i)}",
    "meaning": "simulated model variable from U^{(i)} via T",
    "unit": "match-specific units"
  },
  {
    "name": "\\tilde{X}^{(i)}",
    "meaning": "antithetic counterpart obtained by transforming 1-U^{(i)}",
    "unit": "match-specific units"
  },
  {
    "name": "g(\\cdot)",
    "meaning": "observable/function of interest",
    "unit": "same as in slot 183"
  },
  {
    "name": "\\hat{\\mu}_{AV}",
    "meaning": "antithetic estimator of E[g(X)]",
    "unit": "same as g"
  }
]
```

## Theoretical algorithm

- 1. Define g(X) and map T: U\mapsto X such that X~F_X when U~Uniform(0,1)^d.
- 2. Choose N, the number of antithetic pairs (so total model draws = 2N).
- 3. For i=1..N: sample U^{(i)}~Uniform(0,1)^d independently.
- 4. Compute X^{(i)} = T(U^{(i)}) and antithetic \tilde{X}^{(i)} = T(1-U^{(i)}) (component-wise complement) or other chosen reflection.
- 5. Compute g_i=g(X^{(i)}), g_i^\ast=g(\tilde{X}^{(i)}).
- 6. Compute pair mean m_i=(g_i+g_i^\ast)/2 and accumulate overall mean \hat{\mu}_{AV}=(1/N)\sum m_i.
- 7. Estimate variance via sample variance of m_i: s_m^2 = (1/(N-1))\sum (m_i-\hat{\mu}_{AV})^2 and se = \sqrt{s_m^2/N}.
- 8. Diagnose effectiveness: compute empirical correlation r = Corr(g_i,g_i^\ast). Variance reduction factor ~ (1+r)/2 relative to simple Monte Carlo.
- 9. If r not sufficiently negative, consider alternative antithetic transforms (per-dimension reflection, scrambled low-discrepancy sequences, or combine with control variates).

## Numeric examples

```json
[
  {
    "setup": "Estimate p = P(H\\ge2) with H~Poisson(\\lambda=1.5) using inverse CDF mapping T(u)=F^{-1}(u) for univariate U. Use N=50000 pairs (total 100k draws).",
    "steps": "Inverse CDF for Poisson implemented deterministically: for each U draw compute H= min{h: F_H(h)\\ge u}. Antithetic counterpart uses 1-u mapping. For Poisson with monotone inverse CDF, g(H)=I[H\\ge2] is decreasing in u: larger u -> larger H -> g likely 1, so g(u) and g(1-u) are negatively correlated. Theoretical variance reduction: empirical Corr(g,g_ant) ~ -0.2 (example). Then Var reduction factor ~ (1+(-0.2))/2 = 0.4. Simple MC se ~ sqrt(p(1-p)/100000)=~0.00157; antithetic se ~ sqrt(0.4)*0.00157=0.000994.",
    "expected": "Antithetic estimator \\hat{\\mu}_{AV} approx 0.442 with se ~0.0010, ~36% reduction in se relative to simple Monte Carlo."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Simulation and the Monte Carlo Method", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Rubinstein, R.Y., Kroese, D.P.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781119205065", "doi": "10.1002/9781119205065", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Monte Carlo Statistical Methods", "doi": "", "status": "pending_verification"}
- {"title": "Robert, C.P., Casella, G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4757-4145-8", "doi": "10.1007/978-1-4757-4145-8", "status": "pending_verification"}
- {"title": "Monte Carlo Methods and Quasi-Monte Carlo Methods", "doi": "", "status": "pending_verification"}
- {"title": "P. L'Ecuyer and C. Lemieux", "doi": "", "status": "pending_verification"}
- {"title": "10.1142/9789812813501_0008", "doi": "10.1142/9789812813501_0008", "status": "pending_verification"}
- {"title": "Variance Reduction Techniques for Simulation", "doi": "", "status": "pending_verification"}
- {"title": "G. S. Fishman", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4612-0649-4", "doi": "10.1007/978-1-4612-0649-4", "status": "pending_verification"}
- {"title": "Antithetic Variates for Estimating Integrals", "doi": "", "status": "pending_verification"}
- {"title": "Hammersley and Morton", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Antithetic estimator: }\\; \\hat{\\mu}_{AV} = \\frac{1}{2N}\\sum_{i=1}^{N} \\left[g(X^{(i)}) + g(\\tilde{X}^{(i)})\\right], \\\\\\\\ \\text{where } X^{(i)} = T(U^{(i)}), \\; \\tilde{X}^{(i)} = T(1-U^{(i)}), \\; U^{(i)}\\sim \\text{Uniform}(0,1)^d. \\\\\\\\ \\mathrm{Var}(\\hat{\\mu}_{AV}) = \\frac{1}{4N} \\left[ 2\\sigma_g^2 + 2\\mathrm{Cov}\\left(g(X),g(\\tilde{X})\\right)\\right] = \\frac{\\sigma_g^2 + \\mathrm{Cov}(g,g_{\\text{ant}})}{2N}.",
    "formula_name": "Antithetic Variates for Monte Carlo Variance Reduction"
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
      "qwen/qwen3.7-flash": "\\hat{\\theta}_{av}=frac{1}{2m}sum_{i=1}^{m}[f(u_i)+f(1-u_i)]",
      "openai/gpt-5-mini": "\\text{antitheticestimator:}\\\\hat{mu}_{av}=frac{1}{2n}sum_{i=1}^{n}[g(x^{(i)})+g(\\tilde{x}^{(i)})]\\\\\\\\\\text{where}x^{(i)}=t(u^{(i)})\\\\tilde{x}^{(i)}=t(1-u^{(i)})\\u^{(i)}\\sim\\text{uniform}(01)^d.\\\\\\\\\\mathrm{var}(\\hat{mu}_{av})=frac{1}{4n}[2sigma_g^2+2\\mathrm{cov}(g(x)g(\\tilde{x}))]=frac{sigma_g^2+\\mathrm{cov}(gg_{\\text{ant}})}{2n}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\hat{\\theta}_{av}",
        "f(\\cdot)",
        "m",
        "u_i"
      ],
      "openai/gpt-5-mini": [
        "\\hat{mu}_{av}",
        "\\tilde{x}^{(i)}",
        "g(\\cdot)",
        "t(\\cdot)",
        "u^{(i)}",
        "x^{(i)}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/9781119205065",
        "10.1007/978-1-4757-4145-8",
        "authors",
        "doi",
        "https://doi.org/10.1002/9781119205065",
        "https://doi.org/10.1007/978-1-4757-4145-8",
        "montecarlostatisticalmethods",
        "robertc.p.casellag.",
        "rubinsteinr.y.kroesed.p.",
        "simulationandthemontecarlomethod",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4612-0649-4",
        "10.1142/9789812813501_0008",
        "antitheticvariatesforestimatingintegrals",
        "authors",
        "doi",
        "g.s.fishman",
        "hammersleyandmorton",
        "https://doi.org/10.1007/978-1-4612-0649-4",
        "https://doi.org/10.1142/9789812813501_0008",
        "montecarlomethodsandquasi-montecarlomethods",
        "p.l'ecuyerandc.lemieux",
        "title",
        "url",
        "variancereductiontechniquesforsimulation",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Variance reduction ratio ≈ 0.43; 95% CI width shrinks by √2.3 ≈ 1.5x",
      "openai/gpt-5-mini": "Antithetic estimator \\hat{\\mu}_{AV} approx 0.442 with se ~0.0010, ~36% reduction in se relative to simple Monte Carlo."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


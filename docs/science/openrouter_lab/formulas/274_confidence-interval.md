# 274 — Confidence Interval

- Family: `MATH_CALCULATION`
- Category: Incertezza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\text{CI}_{1-\alpha} = \left[ \bar{x} - t_{n-1,\,1-\alpha/2} \frac{s}{\sqrt{n}}, \quad \bar{x} + t_{n-1,\,1-\alpha/2} \frac{s}{\sqrt{n}} \right]
$$

## Derivation

1. Let $X_1, \dots, X_n \overset{i.i.d.}{\sim} F$ with unknown mean $\mu$ and finite variance $\sigma^2$.\n2. Define sample mean $\bar{X} = \frac{1}{n}\sum X_i$ and sample variance $S^2 = \frac{1}{n-1}\sum (X_i - \bar{X})^2$.\n3. By the Central Limit Theorem, $\sqrt{n}(\bar{X}-\mu)/\sigma \xrightarrow{d} \mathcal{N}(0,1)$.\n4. Replace $\sigma$ with $S$ to form the Student pivot: $T = \frac{\bar{X}-\mu}{S/\sqrt{n}}$. Under normality, $T \sim t_{n-1}$.\n5. Invert the probability statement $P(-t_{\nu,\,1-\alpha/2} \leq T \leq t_{\nu,\,1-\alpha/2}) = 1-\alpha$.\n6. Solve for $\mu$: $P(\bar{X} - t_{\nu,\,1-\alpha/2}\frac{S}{\sqrt{n}} \leq \mu \leq \bar{X} + t_{\nu,\,1-\alpha/2}\frac{S}{\sqrt{n}}) = 1-\alpha$.\n7. The random interval covering $\mu$ with frequency $1-\alpha$ over repeated sampling is the stated formula.

## Variables

```json
[
  {
    "name": "$\\bar{x}$",
    "meaning": "Sample arithmetic mean",
    "unit": "Same as $x$"
  },
  {
    "name": "$s$",
    "meaning": "Sample standard deviation",
    "unit": "Same as $x$"
  },
  {
    "name": "$n$",
    "meaning": "Sample size",
    "unit": "dimensionless count"
  },
  {
    "name": "$t_{n-1,\\,1-\\alpha/2}$",
    "meaning": "Critical value from Student's t-distribution",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mu$",
    "meaning": "Population mean parameter",
    "unit": "Same as $x$"
  }
]
```

## Theoretical algorithm

- 1. Collect $n$ observations $x_1, \dots, x_n$.
- 2. Compute $\bar{x} = \frac{1}{n}\sum x_i$.
- 3. Compute unbiased variance $s^2 = \frac{1}{n-1}\sum (x_i - \bar{x})^2$.
- 4. Set degrees of freedom $\nu = n-1$.
- 5. Retrieve $t$-quantile $t_{\nu,\,1-\alpha/2}$ from statistical tables or numerical inversion of the CDF.
- 6. Calculate margin of error $E = t_{\nu,\,1-\alpha/2} \cdot \frac{s}{\sqrt{n}}$.
- 7. Return interval $[\bar{x} - E, \bar{x} + E]$.

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


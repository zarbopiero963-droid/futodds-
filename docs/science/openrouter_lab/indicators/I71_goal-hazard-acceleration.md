# I71 — Goal Hazard Acceleration (GHA) — Second Derivative of Goal Hazard Process

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle GHA(t) \;=\; \frac{d^2}{dt^2} \Lambda(t) \;=\; \frac{d}{dt}\lambda_G(t) \\ \text{with } \lambda_G(t)=\sum_{k=1}^N \eta_k\,K(t-t_k),
$$

## Derivation

We define a scalar goal hazard intensity process \lambda_G(t) representing instantaneous likelihood density (hazard rate) of a goal occurrence per unit time. Let observed shot-like events or pre-goal indicators be indexed by k with timestamps t_k and marks/features x_k mapped to intrinsic contributions \eta_k. Convolving these impulses with a smooth kernel K(\tau) gives

\begin{align*}
\lambda_G(t) &= \sum_{k: t_k\le t} \eta_k\,K(t-t_k).
\end{align*}

To measure acceleration — the change in the rate of change of goal hazard — we take the temporal derivative of \lambda_G(t). The first derivative (velocity) is d\lambda_G/dt, the second derivative (acceleration) is d^2\Lambda/dt^2. For discrete kernel K(\tau) that is twice differentiable, we have

\begin{align*}
GHA(t) &= \frac{d}{dt}\lambda_G(t) = \sum_k \eta_k\,K'(t-t_k), \\
\frac{d^2}{dt^2}\Lambda(t) &= \sum_k \eta_k\,K''(t-t_k).
\end{align*}

A practical kernel choice is the Gaussian kernel K(\tau)=\frac{1}{\sigma\sqrt{2\pi}}\exp(-\tau^2/(2\sigma^2)). Then

\begin{align*}
K'(\tau) &= -\frac{\tau}{\sigma^2}K(\tau), \\ K''(\tau) &= \left(\frac{\tau^2}{\sigma^4}-\frac{1}{\sigma^2}\right)K(\tau).
\end{align*}

Hence GHA(t)=\sum_k \eta_k (-\frac{t-t_k}{\sigma^2})K(t-t_k) and the acceleration (second derivative) is the sum of K''. The measure GHA(t) can be scaled to units of hazard change per second (or per unit time squared for second derivative).

## Variables

```json
[
  {
    "name": "GHA(t)",
    "meaning": "Goal Hazard Acceleration (first derivative of goal hazard) at time t",
    "unit": "AU s^{-1} (change in hazard per second) or if second derivative used: AU s^{-2}"
  },
  {
    "name": "\\lambda_G(t)",
    "meaning": "goal hazard (instantaneous hazard rate) at time t",
    "unit": "AU s^{-1}"
  },
  {
    "name": "\\Lambda(t)",
    "meaning": "cumulative hazard (integral of \\lambda_G)",
    "unit": "AU"
  },
  {
    "name": "\\eta_k",
    "meaning": "intrinsic contribution (mark) from event k to the goal hazard",
    "unit": "AU"
  },
  {
    "name": "K(\\tau)",
    "meaning": "smoothing kernel (unit-integral or scaled)",
    "unit": "s^{-1} if normalized to integrate to 1 over time"
  },
  {
    "name": "\\sigma",
    "meaning": "kernel bandwidth (time scale of smoothing)",
    "unit": "s"
  }
]
```

## Theoretical algorithm

- 1. Collect ordered events { (t_k, x_k) } that plausibly contribute to goal hazard (e.g., shots, through-balls, dangerous passes).
- 2. Map event features x_k to marks \eta_k using calibrated mapping S(x_k).
- 3. Choose kernel K(\tau) with bandwidth \sigma ensuring differentiability (Gaussian recommended for analytic derivatives).
- 4. For current time t compute contributions K(t-t_k) and derivatives K'(t-t_k), K''(t-t_k) for all k with t_k\le t (or causal kernel restricts to t_k\le t).
- 5. Compute \lambda_G(t)=\sum_k \eta_k K(t-t_k).
- 6. Compute GHA_velocity(t)=d\lambda_G/dt = \sum_k \eta_k K'(t-t_k). Optionally compute GHA_accel(t)=d^2\Lambda/dt^2=\sum_k \eta_k K''(t-t_k).
- 7. Scale or normalize GHA by baseline variance to interpret magnitudes; threshold accelerations to detect rapid increases in goal risk.

## Numeric examples

```json
[
  {
    "setup": "Two events: t_1=50s with \\eta_1=1.2 AU, t_2=58s with \\eta_2=2.0 AU. Use Gaussian kernel K(\\tau)=(1/(\\sigma\\sqrt{2\\pi}))exp(-\\tau^2/(2\\sigma^2)) with \\sigma=4s. Evaluate at t=62s.",
    "steps": "Compute \\tau_1=12s, \\tau_2=4s. K(12)= (1/(4*2.5066))exp(-144/(32))=0.0997*exp(-4.5)=0.0997*0.0111=0.00111. K(4)=0.0997*exp(-0.5)=0.0997*0.6065=0.0605.\nK'(\\tau)=-\\tau/\\sigma^2*K(\\tau). So K'(12) = -12/16*0.00111 = -0.08325*0.00111 = -9.24e-5. K'(4) = -4/16*0.0605 = -0.25*0.0605 = -0.01513.\nCompute \\lambda_G(62)=1.2*0.00111 + 2.0*0.0605 = 0.001332 + 0.121 = 0.122332 AU s^{-1}.\nGHA_velocity(62)=\\sum \\eta_k K'(t-t_k) = 1.2*(-9.24e-5) + 2.0*(-0.01513) = -1.11e-4 -0.03026 = -0.03037 AU s^{-2}.\nOptionally compute K'': K''(\\tau)=(\\tau^2/\\sigma^4 - 1/\\sigma^2)K(\\tau). For \\tau=4: (16/256 - 1/16)= (0.0625 - 0.0625)=0 so K''(4)=0. For \\tau=12: (144/256 - 1/16)= (0.5625 - 0.0625)=0.5 so K''(12)=0.5*0.00111=0.000555.\nAcceleration (second derivative) = sum \\eta_k K'' = 1.2*0.000555 + 2.0*0 = 0.000666 AU s^{-3} (units depend on interpretation).",
    "expected": "At t=62s, \\lambda_G≈0.1223 AU s^{-1}, GHA_velocity≈-0.0304 AU s^{-2} (hazard decreasing), and second-derivative approx 0.000666 AU s^{-3} indicating slight convexity due to the older event."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Dynamic Modeling of Soccer Match Outcomes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "E. Fokianos, B. Friedl", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s001800300138", "doi": "10.1007/s001800300138", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Kernel Smoothing Methods for Hazard Rate Estimation", "doi": "", "status": "pending_verification"}
- {"title": "J. Fan, I. Gijbels", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9780429258481", "doi": "10.1201/9780429258481", "status": "pending_verification"}
- {"title": "Statistical models for earthquake clustering", "doi": "", "status": "pending_verification"}
- {"title": "Y. Ogata", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1365-246X.1988.tb01351.x", "doi": "10.1111/j.1365-246X.1988.tb01351.x", "status": "pending_verification"}
- {"title": "Nonparametric estimation of derivatives of point process intensities", "doi": "", "status": "pending_verification"}
- {"title": "P. Reynaud-Bouret, S. Gaiffas", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/ECP.v15-1342", "doi": "10.1214/ECP.v15-1342", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle GHA(t) \\;=\\; \\frac{d^2}{dt^2} \\Lambda(t) \\;=\\; \\frac{d}{dt}\\lambda_G(t) \\\\ \\text{with } \\lambda_G(t)=\\sum_{k=1}^N \\eta_k\\,K(t-t_k),",
    "formula_name": "Goal Hazard Acceleration (GHA) — Second Derivative of Goal Hazard Process"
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
      "qwen/qwen3.7-flash": "\\mathcal{a}(t)=frac{d^2}{dt^2}h(t)=frac{dlambda(t)}{dt}",
      "openai/gpt-5-mini": "\\displaystylegha(t)\\=\\frac{d^2}{dt^2}lambda(t)\\=\\frac{d}{dt}lambda_g(t)\\\\\\text{with}lambda_g(t)=sum_{k=1}^n\\eta_k\\k(t-t_k)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathcal{a}(t)$",
        "$lambda(t)$",
        "$t$"
      ],
      "openai/gpt-5-mini": [
        "\\eta_k",
        "gha(t)",
        "k(\\tau)",
        "lambda(t)",
        "lambda_g(t)",
        "sigma"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s001800300138",
        "10.1201/9780429258481",
        "authors",
        "doi",
        "dynamicmodelingofsoccermatchoutcomes",
        "e.fokianosb.friedl",
        "https://doi.org/10.1007/s001800300138",
        "https://doi.org/10.1201/9780429258481",
        "j.fani.gijbels",
        "kernelsmoothingmethodsforhazardrateestimation",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1111/j.1365-246x.1988.tb01351.x",
        "10.1214/ecp.v15-1342",
        "authors",
        "doi",
        "https://doi.org/10.1111/j.1365-246x.1988.tb01351.x",
        "https://doi.org/10.1214/ecp.v15-1342",
        "nonparametricestimationofderivativesofpointprocessintensities",
        "p.reynaud-bourets.gaiffas",
        "statisticalmodelsforearthquakeclustering",
        "title",
        "url",
        "y.ogata",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Constant positive acceleration indicating steadily increasing pressure.",
      "openai/gpt-5-mini": "At t=62s, \\lambda_G≈0.1223 AU s^{-1}, GHA_velocity≈-0.0304 AU s^{-2} (hazard decreasing), and second-derivative approx 0.000666 AU s^{-3} indicating slight convexity due to the older event."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


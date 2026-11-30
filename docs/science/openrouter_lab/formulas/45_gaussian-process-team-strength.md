# 45 — Gaussian Process Team Strength (GP latent-strength model for team ratings)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\begin{aligned}
&f(\cdot) \sim \mathcal{GP}\big(m(\cdot),\,k_\theta(\cdot,\cdot)\big),\qquad s_i(t)=f(\mathbf{x}_i(t)),\\
&y_{ij}=s_{h(i,j)}(t_{ij})-s_{a(i,j)}(t_{ij})+\varepsilon_{ij}, \qquad \varepsilon_{ij}\sim\mathcal{N}(0,\sigma_\varepsilon^2),\\
&P(\text{home win})=\Phi\!\left(\frac{\mu_{h}-\mu_{a}+\eta}{\sqrt{\sigma_h^2+\sigma_a^2+\sigma_\varepsilon^2}}\right)
\end{aligned}
$$

## Derivation

1.\; \text{Place a prior on the latent strength function } f:\; f\sim\mathcal{GP}(0,k). \\
2.\; \text{For } N \text{ observed team-pair results with inputs } X=\{\mathbf{x}_n\} \text{ (e.g. team identity plus time } t_n\text{) and margins } y_n:\\
\quad \mathbf{y}\mid f \sim \mathcal{N}(\mathbf{f}_D,\sigma_\varepsilon^2 I) \text{ with } \mathbf{f}_D=f(X_D)\text{, a difference operator } D \text{ mapping strengths to margins.}\\
3.\; \text{Marginal likelihood (Gaussian conjugacy):}\\
\quad \mathbf{y}\sim\mathcal{N}(0,\,K_y),\quad K_y=D K D^\top+\sigma_\varepsilon^2 I.\\
4.\; \log p(\mathbf{y}\mid\theta)=-\tfrac12\mathbf{y}^\top K_y^{-1}\mathbf{y}-\tfrac12\log|K_y|-\tfrac N2\log 2\pi.\\
5.\; \text{Posterior predictive for a new fixture } g: \; \mu_*=\mathbf{k}_*^\top K_y^{-1}\mathbf{y},\; \sigma_*^2=k_{**}-\mathbf{k}_*^\top K_y^{-1}\mathbf{k}_*, \text{ with } \mathbf{k}_* \text{ the covariance between } D f_* \text{ and } \mathbf{y}.\\
6.\; \text{Win probability follows by integrating the Gaussian margin over the margin-to-outcome link, yielding the probit expression above.}

## Variables

```json
[
  {
    "name": "s_i(t)",
    "meaning": "latent strength of team i at time t (rating scale)",
    "unit": "rating points (dimensionless, Elo-like scale)"
  },
  {
    "name": "x_i(t)",
    "meaning": "input vector for team i (identity embedding, time, covariates)",
    "unit": "mixed; time in days or match index"
  },
  {
    "name": "y_ij",
    "meaning": "observed goal/score margin of fixture between home h and away a",
    "unit": "goals (or points)"
  },
  {
    "name": "eta",
    "meaning": "home advantage offset",
    "unit": "rating points"
  },
  {
    "name": "sigma_epsilon",
    "meaning": "observation noise standard deviation",
    "unit": "goals"
  },
  {
    "name": "k_theta",
    "meaning": "kernel with hyperparameters theta (amplitude, lengthscale)",
    "unit": "rating^2 (amplitude); time units (lengthscale)"
  },
  {
    "name": "K_y",
    "meaning": "marginal covariance of observed margins",
    "unit": "goals^2"
  },
  {
    "name": "Phi",
    "meaning": "standard normal CDF",
    "unit": "dimensionless probability"
  }
]
```

## Theoretical algorithm

- 1. Fix a kernel family k_theta and a mean function m (zero or league-level constant).
- 2. Build the design operator D that maps the strength vector of all teams at relevant times to predicted margins, including the home-advantage term eta.
- 3. Form K_y = D K D^T + sigma_epsilon^2 I using the kernel matrix K over (team, time) inputs.
- 4. Estimate theta and sigma_epsilon by maximising the log marginal likelihood, or by placing priors and sampling the posterior.
- 5. Compute alpha = K_y^{-1} y via Cholesky factorisation to obtain the posterior mean weights.
- 6. For each target fixture, compute the predictive mean mu_* and variance sigma_*^2 from the cross-covariance vector k_*.
- 7. Map the predictive margin distribution to outcome probabilities with the probit or a discrete goal-count link.
- 8. Propagate uncertainty of strengths into odds and into any downstream Kelly-type or calibration step.

## Numeric examples

```json
[
  {
    "setup": "Two teams A and B, sigma_f = 0.8 goals, ell = 60 days, sigma_epsilon = 1.3 goals, eta = 0.3 goals. Current posterior means of strength: s_A = 0.40, s_B = -0.10; posterior variances v_A = 0.05, v_B = 0.06.",
    "steps": "Predicted mean margin mu = (s_A - s_B) + eta = 0.40 - (-0.10) + 0.30 = 0.80 goals. Predictive variance = v_A + v_B + sigma_epsilon^2 = 0.05 + 0.06 + 1.69 = 1.80, so sd = 1.342. Probit argument z = 0.80 / 1.342 = 0.596. P(home win, margin>0 under Gaussian approx) = Phi(0.596) ~ 0.724.",
    "expected": "Home win probability approximately 0.72 under the Gaussian margin model; the discrete goal-count model would adjust this (draws are not captured by the probit alone)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Gaussian Processes for Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Rasmussen, C.E., Williams, C.K.I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.7551/mitpress/3206.001.0001", "doi": "10.7551/mitpress/3206.001.0001", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://gaussianprocess.org/gpml/", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Football Match Outcomes with Gaussian Processes", "doi": "", "status": "pending_verification"}
- {"title": "Baio, M., Blangiardo, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10651-010-0144-5", "doi": "10.1007/s10651-010-0144-5", "status": "pending_verification"}
- {"title": "Dixon and Coles: Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "authors": "M. J. Dixon, S. G. Coles", "year": 1997, "doi": "10.1111/1467-9876.00065", "url": "https://doi.org/10.1111/1467-9876.00065", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Elo ratings: a general approach to rating in sport (Glicko system)", "authors": "M. E. Glickman", "year": 1999, "doi": "10.1111/1467-9876.00138", "url": "https://doi.org/10.1111/1467-9876.00138", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\begin{aligned}\n&f(\\cdot) \\sim \\mathcal{GP}\\big(m(\\cdot),\\,k_\\theta(\\cdot,\\cdot)\\big),\\qquad s_i(t)=f(\\mathbf{x}_i(t)),\\\\\n&y_{ij}=s_{h(i,j)}(t_{ij})-s_{a(i,j)}(t_{ij})+\\varepsilon_{ij}, \\qquad \\varepsilon_{ij}\\sim\\mathcal{N}(0,\\sigma_\\varepsilon^2),\\\\\n&P(\\text{home win})=\\Phi\\!\\left(\\frac{\\mu_{h}-\\mu_{a}+\\eta}{\\sqrt{\\sigma_h^2+\\sigma_a^2+\\sigma_\\varepsilon^2}}\\right)\n\\end{aligned}",
    "formula_name": "Gaussian Process Team Strength (GP latent-strength model for team ratings)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}s(t)&\\sim\\mathcal{gp}(m(t)k(tt'))\\\\k(tt')&=sigma_f^2\\exp(-frac{(t-t')^2}{2l^2})+sigma_n^2\\delta_{tt'}\\\\\\hat{s}(t^*)&=\\mathbf{k}_*^t(k+sigma_n^2i)^{-1}\\mathbf{s}\\end{aligned}",
      "anthropic/claude-haiku-5.5": "\\begin{aligned}&f(\\cdot)\\sim\\mathcal{gp}\\big(m(\\cdot)\\k_\\theta(\\cdot\\cdot)\\big)\\qquads_i(t)=f(\\mathbf{x}_i(t))\\\\&y_{ij}=s_{h(ij)}(t_{ij})-s_{a(ij)}(t_{ij})+\\varepsilon_{ij}\\qquad\\varepsilon_{ij}\\sim\\mathcal{n}(0sigma_\\varepsilon^2)\\\\&p(\\text{homewin})=\\phi\\!(frac{mu_{h}-mu_{a}+\\eta}{\\sqrt{sigma_h^2+sigma_a^2+sigma_\\varepsilon^2}})\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$k(tt')$",
        "$l$",
        "$s(t)$",
        "$sigma_f^2$",
        "$sigma_n^2$"
      ],
      "anthropic/claude-haiku-5.5": [
        "eta",
        "k_theta",
        "k_y",
        "phi",
        "s_i(t)",
        "sigma_epsilon",
        "x_i(t)",
        "y_ij"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10651-010-0144-5",
        "10.7551/mitpress/3206.001.0001",
        "authors",
        "baiom.blangiardom.",
        "doi",
        "gaussianprocessesformachinelearning",
        "https://gaussianprocess.org/gpml/",
        "https://link.springer.com/article/10.1007/s10651-010-0144-5",
        "modellingfootballmatchoutcomeswithgaussianprocesses",
        "rasmussenc.e.williamsc.k.i.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "10.1111/1467-9876.00138",
        "10.7551/mitpress/3206.001.0001"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Smoothed estimate reflecting recent form but dampened by length-scale.",
      "anthropic/claude-haiku-5.5": "Home win probability approximately 0.72 under the Gaussian margin model; the discrete goal-count model would adjust this (draws are not captured by the probit alone)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


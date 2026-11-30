# 67 — Dynamic Bayesian Model

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} p(\mathbf{x}_t | \mathbf{y}_{1:t}) &= \frac{p(\mathbf{y}_t | \mathbf{x}_t) p(\mathbf{x}_t | \mathbf{y}_{1:t-1})}{p(\mathbf{y}_t | \mathbf{y}_{1:t-1})} \\ p(\mathbf{x}_t | \mathbf{y}_{1:t-1}) &= \int p(\mathbf{x}_t | \mathbf{x}_{t-1}) p(\mathbf{x}_{t-1} | \mathbf{y}_{1:t-1}) d\mathbf{x}_{t-1} \end{aligned}
$$

## Derivation

A Dynamic Bayesian Model (DBM) extends the principles of Bayesian inference to systems that evolve over time. The core idea is to model the state of a system at time $t$, denoted $\mathbf{x}_t$, as a hidden variable, and observations at time $t$, denoted $\mathbf{y}_t$, as observed variables. The evolution of the system is governed by a state transition model, $p(\mathbf{x}_t | \mathbf{x}_{t-1})$, and the relationship between the hidden state and observations is described by an observation model, $p(\mathbf{y}_t | \mathbf{x}_t)$.

The derivation follows the standard recursive Bayesian filtering framework, often referred to as the Bayes filter. The goal is to compute the posterior distribution of the current state given all past and current observations, $p(\mathbf{x}_t | \mathbf{y}_{1:t})$.

1.  **Prediction Step (Prior Update):** At time $t-1$, we have the posterior distribution $p(\mathbf{x}_{t-1} | \mathbf{y}_{1:t-1})$. To predict the state at time $t$ before observing $\mathbf{y}_t$, we integrate over all possible previous states, using the state transition model:
    $$ p(\mathbf{x}_t | \mathbf{y}_{1:t-1}) = \int p(\mathbf{x}_t | \mathbf{x}_{t-1}) p(\mathbf{x}_{t-1} | \mathbf{y}_{1:t-1}) d\mathbf{x}_{t-1} $$
    This is the Chapman-Kolmogorov equation applied to the state space.

2.  **Update Step (Posterior Update):** Once the new observation $\mathbf{y}_t$ becomes available, we update our belief about $\mathbf{x}_t$ using Bayes' theorem:
    $$ p(\mathbf{x}_t | \mathbf{y}_{1:t}) = \frac{p(\mathbf{y}_t | \mathbf{x}_t) p(\mathbf{x}_t | \mathbf{y}_{1:t-1})}{p(\mathbf{y}_t | \mathbf{y}_{1:t-1})} $$
    Here, $p(\mathbf{y}_t | \mathbf{x}_t)$ is the observation model (likelihood), $p(\mathbf{x}_t | \mathbf{y}_{1:t-1})$ is the predicted prior from the previous step, and $p(\mathbf{y}_t | \mathbf{y}_{1:t-1})$ is the normalization constant (marginal likelihood of the observation), which can be computed by integrating the numerator over $\mathbf{x}_t$:
    $$ p(\mathbf{y}_t | \mathbf{y}_{1:t-1}) = \int p(\mathbf{y}_t | \mathbf{x}_t) p(\mathbf{x}_t | \mathbf{y}_{1:t-1}) d\mathbf{x}_t $$

These two steps, prediction and update, are applied recursively as new observations arrive, forming the basis of dynamic Bayesian inference.

## Variables

```json
[
  {
    "name": "$\\mathbf{x}_t$",
    "meaning": "Hidden state vector at time $t$",
    "unit": "Dimensionless (or context-specific, e.g., goals scored)"
  },
  {
    "name": "$\\mathbf{y}_t$",
    "meaning": "Observation vector at time $t$",
    "unit": "Dimensionless (or context-specific, e.g., match outcome)"
  },
  {
    "name": "$p(\\mathbf{x}_t | \\mathbf{x}_{t-1})$",
    "meaning": "State transition probability distribution (model)",
    "unit": "Dimensionless"
  },
  {
    "name": "$p(\\mathbf{y}_t | \\mathbf{x}_t)$",
    "meaning": "Observation probability distribution (likelihood)",
    "unit": "Dimensionless"
  },
  {
    "name": "$p(\\mathbf{x}_t | \\mathbf{y}_{1:t})$",
    "meaning": "Posterior distribution of the state at time $t$ given observations up to time $t$",
    "unit": "Dimensionless"
  },
  {
    "name": "$p(\\mathbf{x}_t | \\mathbf{y}_{1:t-1})$",
    "meaning": "Prior distribution of the state at time $t$ given observations up to time $t-1$",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1.  **Initialization:** Define the initial prior distribution $p(\mathbf{x}_0)$. This can be a diffuse prior or an informed prior based on historical data.
- 2.  **For each time step $t = 1, 2, \dots$:**
- 3.  **Prediction Step:** Compute the predicted prior distribution for the current state $\mathbf{x}_t$ using the state transition model and the posterior from the previous step:
-     $p(\mathbf{x}_t | \mathbf{y}_{1:t-1}) = \int p(\mathbf{x}_t | \mathbf{x}_{t-1}) p(\mathbf{x}_{t-1} | \mathbf{y}_{1:t-1}) d\mathbf{x}_{t-1}$.
-     If $t=1$, use $p(\mathbf{x}_0)$ in place of $p(\mathbf{x}_{t-1} | \mathbf{y}_{1:t-1})$.
- 4.  **Observation:** Obtain the new observation $\mathbf{y}_t$.
- 5.  **Update Step:** Compute the posterior distribution for the current state $\mathbf{x}_t$ using Bayes' theorem, incorporating the new observation:
-     $p(\mathbf{x}_t | \mathbf{y}_{1:t}) = \frac{p(\mathbf{y}_t | \mathbf{x}_t) p(\mathbf{x}_t | \mathbf{y}_{1:t-1})}{\int p(\mathbf{y}_t | \mathbf{x}_t) p(\mathbf{x}_t | \mathbf{y}_{1:t-1}) d\mathbf{x}_t}$.
- 6.  **Repeat:** Proceed to the next time step, using $p(\mathbf{x}_t | \mathbf{y}_{1:t})$ as the prior for the prediction step at $t+1$ (i.e., $p(\mathbf{x}_{t+1} | \mathbf{y}_{1:t})$).

## Numeric examples

```json
[
  {
    "setup": "Consider a simple 1D linear Gaussian DBM (Kalman Filter). Hidden state $x_t$ (e.g., team's true attacking strength) evolves as $x_t = x_{t-1} + w_t$, where $w_t \\sim N(0, \\sigma_w^2)$. Observation $y_t$ (e.g., goals scored in a match) is $y_t = x_t + v_t$, where $v_t \\sim N(0, \\sigma_v^2)$. Assume $x_0 \\sim N(\\mu_0, \\Sigma_0)$.\nLet $\\mu_0 = 0$, $\\Sigma_0 = 100$ (large variance for diffuse prior). $\\sigma_w^2 = 0.1$, $\\sigma_v^2 = 1$. First observation $y_1 = 2$.",
    "steps": "1.  **Initialization:** $p(x_0) = N(0, 100)$.\n2.  **Prediction for $t=1$:**\n    $p(x_1 | y_{1:0}) = \\int p(x_1 | x_0) p(x_0) dx_0 = N(x_1; \\mu_0, \\Sigma_0 + \\sigma_w^2) = N(x_1; 0, 100 + 0.1) = N(x_1; 0, 100.1)$.\n    So, $\\mu_{1|0} = 0$, $\\Sigma_{1|0} = 100.1$.\n3.  **Observation:** $y_1 = 2$.\n4.  **Update for $t=1$:**\n    The posterior $p(x_1 | y_1)$ is Gaussian with mean $\\mu_{1|1}$ and variance $\\Sigma_{1|1}$.\n    Kalman gain $K_1 = \\Sigma_{1|0} (\\Sigma_{1|0} + \\sigma_v^2)^{-1} = 100.1 / (100.1 + 1) = 100.1 / 101.1 \\approx 0.9901$.\n    $\\mu_{1|1} = \\mu_{1|0} + K_1 (y_1 - \\mu_{1|0}) = 0 + 0.9901 (2 - 0) = 1.9802$.\n    $\\Sigma_{1|1} = (1 - K_1) \\Sigma_{1|0} = (1 - 0.9901) \\times 100.1 = 0.0099 \\times 100.1 \\approx 0.991$.\n    (Alternatively, $\\Sigma_{1|1} = (\\Sigma_{1|0}^{-1} + \\sigma_v^{-2})^{-1} = (1/100.1 + 1/1)^{-1} = (0.00999 + 1)^{-1} = 1/1.00999 \\approx 0.9901$).\n    So, $p(x_1 | y_1) = N(1.9802, 0.991)$.",
    "expected": "After observing $y_1=2$, the estimated hidden state $x_1$ is $N(1.9802, 0.991)$. The mean has shifted towards the observation, and the variance has significantly reduced, reflecting increased certainty."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Optimal Filtering", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Anderson, B.D.O.", "doi": "", "status": "pending_verification"}
- {"title": "Moore, J.B.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/JPROC.1981.11825", "doi": "10.1109/JPROC.1981.11825", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/1460383", "doi": "", "status": "pending_verification"}
- {"title": "Probabilistic Graphical Models: Principles and Techniques", "doi": "", "status": "pending_verification"}
- {"title": "Daphne Koller, Nir Friedman", "doi": "", "status": "pending_verification"}
- {"title": "10.7551/mitpress/8718.001.0001", "doi": "10.7551/mitpress/8718.001.0001", "status": "pending_verification"}
- {"title": "https://mitpress.mit.edu/books/probabilistic-graphical-models", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Filtering and Smoothing", "doi": "", "status": "pending_verification"}
- {"title": "Simo Särkkä", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9781139344203", "doi": "10.1017/CBO9781139344203", "status": "pending_verification"}
- {"title": "https://www.cambridge.org/core/books/bayesian-filtering-and-smoothing/111046182914561081387600", "doi": "", "status": "pending_verification"}
- {"title": "An Introduction to Kalman Filtering with Applications", "doi": "", "status": "pending_verification"}
- {"title": "Greg Welch, Gary Bishop", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-28984-1_1", "doi": "10.1007/978-0-387-28984-1_1", "status": "pending_verification"}
- {"title": "https://www.cs.unc.edu/~welch/media/pdf/kalman_intro.pdf", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} p(\\mathbf{x}_t | \\mathbf{y}_{1:t}) &= \\frac{p(\\mathbf{y}_t | \\mathbf{x}_t) p(\\mathbf{x}_t | \\mathbf{y}_{1:t-1})}{p(\\mathbf{y}_t | \\mathbf{y}_{1:t-1})} \\\\ p(\\mathbf{x}_t | \\mathbf{y}_{1:t-1}) &= \\int p(\\mathbf{x}_t | \\mathbf{x}_{t-1}) p(\\mathbf{x}_{t-1} | \\mathbf{y}_{1:t-1}) d\\mathbf{x}_{t-1} \\end{aligned}",
    "formula_name": "Dynamic Bayesian Model"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}p(x_t|x_{t-1}u_t)&=\\mathcal{n}(x_tfx_{t-1}+bu_tq)\\\\p(z_t|x_t)&=\\mathcal{n}(z_thx_tr)\\\\\\hat{x}_{t|t-1}&=f\\hat{x}_{t-1|t-1}+bu_t\\\\p_{t|t-1}&=fp_{t-1|t-1}f^t+q\\\\k_t&=p_{t|t-1}h^t(hp_{t|t-1}h^t+r)^{-1}\\\\\\hat{x}_{t|t}&=\\hat{x}_{t|t-1}+k_t(z_t-h\\hat{x}_{t|t-1})\\\\p_{t|t}&=(i-k_th)p_{t|t-1}\\end{aligned}",
      "google/gemini-2.5-flash": "\\begin{aligned}p(\\mathbf{x}_t|\\mathbf{y}_{1:t})&=frac{p(\\mathbf{y}_t|\\mathbf{x}_t)p(\\mathbf{x}_t|\\mathbf{y}_{1:t-1})}{p(\\mathbf{y}_t|\\mathbf{y}_{1:t-1})}\\\\p(\\mathbf{x}_t|\\mathbf{y}_{1:t-1})&=intp(\\mathbf{x}_t|\\mathbf{x}_{t-1})p(\\mathbf{x}_{t-1}|\\mathbf{y}_{1:t-1})d\\mathbf{x}_{t-1}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "f",
        "h",
        "q",
        "r",
        "u_t",
        "x_t",
        "z_t"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbf{x}_t$",
        "$\\mathbf{y}_t$",
        "$p(\\mathbf{x}_t|\\mathbf{x}_{t-1})$",
        "$p(\\mathbf{x}_t|\\mathbf{y}_{1:t-1})$",
        "$p(\\mathbf{x}_t|\\mathbf{y}_{1:t})$",
        "$p(\\mathbf{y}_t|\\mathbf{x}_t)$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1109/jproc.1981.11825",
        "andersonb.d.o.",
        "authors",
        "doi",
        "https://ieeexplore.ieee.org/document/1460383",
        "moorej.b.",
        "optimalfiltering",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-0-387-28984-1_1",
        "10.1017/cbo9781139344203",
        "10.7551/mitpress/8718.001.0001",
        "anintroductiontokalmanfilteringwithapplications",
        "authors",
        "bayesianfilteringandsmoothing",
        "daphnekollernirfriedman",
        "doi",
        "gregwelchgarybishop",
        "https://mitpress.mit.edu/books/probabilistic-graphical-models",
        "https://www.cambridge.org/core/books/bayesian-filtering-and-smoothing/111046182914561081387600",
        "https://www.cs.unc.edu/~welch/media/pdf/kalman_intro.pdf",
        "probabilisticgraphicalmodels:principlesandtechniques",
        "simosärkkä",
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
      "qwen/qwen3.7-flash": "If P_pred=1.01, K≈0.502. New weight on measurement is ~50%.",
      "google/gemini-2.5-flash": "After observing $y_1=2$, the estimated hidden state $x_1$ is $N(1.9802, 0.991)$. The mean has shifted towards the observation, and the variance has significantly reduced, reflecting increased certainty."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


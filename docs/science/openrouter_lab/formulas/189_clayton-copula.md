# 189 — Clayton Copula

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} C_{\theta}(u_1, \dots, u_d) &= \left(\sum_{i=1}^d u_i^{-\theta} - d + 1\right)^{-1/\theta} \quad \text{for } \theta \in [-1, \infty) \setminus \{0\} \\ C_{0}(u_1, \dots, u_d) &= \prod_{i=1}^d u_i \quad \text{(Independence case, as } \theta \to 0) \\ c_{\theta}(u_1, \dots, u_d) &= \left(\prod_{i=1}^d u_i^{-(\theta+1)}\right) \left(\sum_{i=1}^d u_i^{-\theta} - d + 1\right)^{-1/\theta - d} \prod_{j=1}^{d-1} (1 + j\theta) \end{aligned}
$$

## Derivation

The Clayton copula is a member of the Archimedean copula family. Archimedean copulas are characterized by a generator function $\psi: [0,1] \to [0, \infty]$ that is continuous, strictly decreasing, convex, and satisfies $\psi(1)=0$. The copula CDF is given by $C(u_1, \dots, u_d) = \psi^{-1}(\sum_{i=1}^d \psi(u_i))$. \\ For the Clayton copula, the generator function is $\psi(t) = \frac{1}{\theta}(t^{-\theta} - 1)$ for $\theta \in [-1, \infty) \setminus \{0\}$. \\ To find the inverse generator function $\psi^{-1}(y)$: \\ $y = \frac{1}{\theta}(t^{-\theta} - 1)$ \\ $\theta y = t^{-\theta} - 1$ \\ $t^{-\theta} = 1 + \theta y$ \\ $t = (1 + \theta y)^{-1/\theta}$ \\ So, $\psi^{-1}(y) = (1 + \theta y)^{-1/\theta}$. \\ Now, substitute this into the Archimedean copula formula: \\ $C_{\theta}(u_1, \dots, u_d) = \psi^{-1}\left(\sum_{i=1}^d \psi(u_i)\right)$ \\ $C_{\theta}(u_1, \dots, u_d) = \left(1 + \theta \sum_{i=1}^d \frac{1}{\theta}(u_i^{-\theta} - 1)\right)^{-1/\theta}$ \\ $C_{\theta}(u_1, \dots, u_d) = \left(1 + \sum_{i=1}^d (u_i^{-\theta} - 1)\right)^{-1/\theta}$ \\ $C_{\theta}(u_1, \dots, u_d) = \left(1 + \sum_{i=1}^d u_i^{-\theta} - \sum_{i=1}^d 1\right)^{-1/\theta}$ \\ $C_{\theta}(u_1, \dots, u_d) = \left(\sum_{i=1}^d u_i^{-\theta} - d + 1\right)^{-1/\theta}$. \\ This is the CDF of the Clayton copula. \\ For the density function $c_{\theta}(u_1, \dots, u_d)$, we need to differentiate the CDF with respect to each $u_i$. For a general Archimedean copula, the density is given by: \\ $c(u_1, \dots, u_d) = \psi^{(d)}(\sum_{i=1}^d \psi(u_i)) \prod_{i=1}^d \psi'(u_i)$, where $\psi^{(d)}$ is the $d$-th derivative of $\psi^{-1}$. \\ A more direct way for the Clayton copula is to use the general formula for Archimedean copula densities: \\ $c(u_1, \dots, u_d) = \left(\prod_{i=1}^d \frac{\partial \psi(u_i)}{\partial u_i}\right) \frac{\partial^d}{\partial y^d} \psi^{-1}(y) \Big|_{y=\sum \psi(u_i)}$ \\ Let's compute the derivatives: \\ $\psi'(t) = \frac{d}{dt} \left(\frac{1}{\theta}(t^{-\theta} - 1)\right) = \frac{1}{\theta}(-\theta t^{-\theta-1}) = -t^{-(	heta+1)}$ \\ Let $S = \sum_{i=1}^d \psi(u_i) = \frac{1}{\theta}(\sum_{i=1}^d u_i^{-\theta} - d)$. \\ The $d$-th derivative of $\psi^{-1}(y) = (1 + \theta y)^{-1/\theta}$ with respect to $y$: \\ $\frac{d}{dy} \psi^{-1}(y) = (-1/\theta)(1+\theta y)^{-1/\theta - 1} (\theta) = -(1+\theta y)^{-1/\theta - 1}$ \\ $\frac{d^2}{dy^2} \psi^{-1}(y) = -(-1/\theta - 1)(1+\theta y)^{-1/\theta - 2} (\theta) = (1+\theta)(1+\theta y)^{-1/\theta - 2}$ \\ $\frac{d^3}{dy^3} \psi^{-1}(y) = (1+\theta)(-1/\theta - 2)(1+\theta y)^{-1/\theta - 3} (\theta) = -(1+\theta)(1+2\theta)(1+\theta y)^{-1/\theta - 3}$ \\ In general, $\frac{d^k}{dy^k} \psi^{-1}(y) = (-1)^k \prod_{j=0}^{k-1} (1+j\theta) (1+\theta y)^{-1/\theta - k}$. \\ For $d$ dimensions, we need the $d$-th derivative: \\ $\frac{d^d}{dy^d} \psi^{-1}(y) = (-1)^d \prod_{j=0}^{d-1} (1+j\theta) (1+\theta y)^{-1/\theta - d}$. \\ Now, substitute $y = S = \frac{1}{\theta}(\sum_{i=1}^d u_i^{-\theta} - d)$: \\ $1+\theta S = 1 + \theta \frac{1}{\theta}(\sum_{i=1}^d u_i^{-\theta} - d) = 1 + \sum_{i=1}^d u_i^{-\theta} - d$. \\ So, $\frac{d^d}{dy^d} \psi^{-1}(S) = (-1)^d \prod_{j=0}^{d-1} (1+j\theta) (\sum_{i=1}^d u_i^{-\theta} - d + 1)^{-1/\theta - d}$. \\ The product of marginal derivatives is $\prod_{i=1}^d \psi'(u_i) = \prod_{i=1}^d (-u_i^{-(	heta+1)}) = (-1)^d \prod_{i=1}^d u_i^{-(	heta+1)}$. \\ Combining these for the density: \\ $c_{\theta}(u_1, \dots, u_d) = \left((-1)^d \prod_{i=1}^d u_i^{-(	heta+1)}\right) \left((-1)^d \prod_{j=0}^{d-1} (1+j\theta) (\sum_{i=1}^d u_i^{-\theta} - d + 1)^{-1/\theta - d}\right)$ \\ $c_{\theta}(u_1, \dots, u_d) = \left(\prod_{i=1}^d u_i^{-(	heta+1)}\right) \left(\sum_{i=1}^d u_i^{-\theta} - d + 1\right)^{-1/\theta - d} \prod_{j=0}^{d-1} (1+j\theta)$. \\ Note that the term $j=0$ in the product $\prod_{j=0}^{d-1} (1+j\theta)$ is $(1+0\theta) = 1$. So it can be written as $\prod_{j=1}^{d-1} (1+j\theta)$ if $d>1$. For $d=1$, the product is empty and equals 1. For $d=2$, it is $(1+\theta)$. This is consistent with standard bivariate Clayton copula density formulas. \\ The case $\theta=0$ corresponds to independence, where $C_0(u_1, \dots, u_d) = \prod u_i$. This can be shown by taking the limit as $\theta \to 0$ using L'Hôpital's rule for the CDF.

## Variables

```json
[
  {
    "name": "$C_{\\theta}(u_1, \\dots, u_d)$",
    "meaning": "Cumulative Distribution Function (CDF) of the Clayton copula",
    "unit": "Dimensionless (probability)"
  },
  {
    "name": "$c_{\\theta}(u_1, \\dots, u_d)$",
    "meaning": "Probability Density Function (PDF) of the Clayton copula",
    "unit": "Dimensionless"
  },
  {
    "name": "$u_i$",
    "meaning": "Value of the $i$-th marginal CDF, $F_i(x_i)$, representing a quantile of the $i$-th variable",
    "unit": "Dimensionless (probability, $u_i \\in [0,1]$)"
  },
  {
    "name": "$d$",
    "meaning": "Number of variables (dimension of the copula)",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. **Define Marginal Distributions:** For each variable $X_i$, determine its empirical or theoretical marginal CDF, $F_i(x_i)$.
- 2. **Transform to Uniform Marginals:** Apply the probability integral transform to each observation $x_{ij}$ for variable $X_i$ to obtain $u_{ij} = F_i(x_{ij})$. This transforms the original data to values in $[0,1]$.
- 3. **Estimate Dependence Parameter $\theta$:** Estimate the parameter $\theta$ from the transformed data $\mathbf{u}_j = (u_{1j}, \dots, u_{dj})^T$. This can be done using methods like Maximum Likelihood Estimation (MLE), Inference Functions for Margins (IFM), or method of moments (e.g., relating $\theta$ to Kendall's $\tau$ or Spearman's $\rho$). For the bivariate case, Kendall's $\tau = \frac{\theta}{\theta+2}$ implies $\theta = \frac{2\tau}{1-\tau}$.
- 4. **Construct Copula CDF/PDF:** Use the estimated $\theta$ in the Clayton copula formula to model the joint distribution of the uniform marginals.
- 5. **Evaluate Joint Probability/Density:** To find the joint probability $P(X_1 \le x_1, \dots, X_d \le x_d)$, first compute $u_i = F_i(x_i)$ for each $i$. Then evaluate $C_{\theta}(u_1, \dots, u_d)$. To find the joint density, use the copula density formula $c_{\theta}(u_1, \dots, u_d)$.
- 6. **Simulation (if needed):** To simulate from a Clayton copula, one common method for Archimedean copulas is to use the algorithm by Genest and MacKay (1986) or a simplified version for Clayton. For example, for $d=2$, draw $V \sim \text{Gamma}(1/\theta, 1)$ and $U_1 \sim U(0,1)$. Then $U_2 = \psi^{-1}(\psi(U_1) + \psi(V))$. More generally, for $d$ dimensions, draw $V \sim \text{Gamma}(1/\theta, 1)$ and $E_1, \dots, E_d \sim \text{Exp}(1)$. Then $U_i = (1 + \theta E_i/V)^{-1/\theta}$. Finally, apply $F_i^{-1}$ to get samples in the original scale.

## Numeric examples

```json
[
  {
    "setup": "Consider a bivariate Clayton copula ($d=2$) with a dependence parameter $\\theta = 2$. We want to find the copula density at $u_1 = 0.75$ and $u_2 = 0.90$.",
    "steps": "1. **Calculate the terms in the density formula:**\n   $u_1^{-(\\theta+1)} = 0.75^{-(2+1)} = 0.75^{-3} = (3/4)^{-3} = (4/3)^3 = 64/27 \\approx 2.3704$\n   $u_2^{-(\\theta+1)} = 0.90^{-(2+1)} = 0.90^{-3} = (9/10)^{-3} = (10/9)^3 = 1000/729 \\approx 1.3717$\n   $\\prod_{i=1}^2 u_i^{-(\\theta+1)} = (64/27) \\cdot (1000/729) \\approx 2.3704 \\cdot 1.3717 \\approx 3.2519$\n\n   $u_1^{-\\theta} = 0.75^{-2} = (3/4)^{-2} = (4/3)^2 = 16/9 \\approx 1.7778$\n   $u_2^{-\\theta} = 0.90^{-2} = (9/10)^{-2} = (10/9)^2 = 100/81 \\approx 1.2346$\n   $\\sum_{i=1}^2 u_i^{-\\theta} - d + 1 = (16/9) + (100/81) - 2 + 1 = 144/81 + 100/81 - 1 = 244/81 - 81/81 = 163/81 \\approx 2.0123$\n\n   The exponent for the second term is $-1/\\theta - d = -1/2 - 2 = -2.5$.\n\n   The product term $\\prod_{j=1}^{d-1} (1 + j\\theta)$ for $d=2$ is just $(1 + 1\\theta) = (1+2) = 3$.\n\n2. **Substitute into the density formula:**\n   $c_{\\theta}(u_1, u_2) = \\left(\\prod_{i=1}^2 u_i^{-(\\theta+1)}\\right) \\left(\\sum_{i=1}^2 u_i^{-\\theta} - d + 1\\right)^{-1/\\theta - d} \\prod_{j=1}^{d-1} (1 + j\\theta)$\n   $c_{2}(0.75, 0.90) = (3.2519) \\cdot (2.0123)^{-2.5} \\cdot (3)$\n   $c_{2}(0.75, 0.90) = 3.2519 \\cdot (1/2.0123^{2.5}) \\cdot 3$\n   $c_{2}(0.75, 0.90) = 3.2519 \\cdot (1/5.733) \\cdot 3$\n   $c_{2}(0.75, 0.90) = 3.2519 \\cdot 0.1744 \\cdot 3 \\approx 1.702$",
    "expected": "The Clayton copula density $c_{2}(0.75, 0.90) \\approx 1.702$."
  }
]
```

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} C_{\\theta}(u_1, \\dots, u_d) &= \\left(\\sum_{i=1}^d u_i^{-\\theta} - d + 1\\right)^{-1/\\theta} \\quad \\text{for } \\theta \\in [-1, \\infty) \\setminus \\{0\\} \\\\ C_{0}(u_1, \\dots, u_d) &= \\prod_{i=1}^d u_i \\quad \\text{(Independence case, as } \\theta \\to 0) \\\\ c_{\\theta}(u_1, \\dots, u_d) &= \\left(\\prod_{i=1}^d u_i^{-(\\theta+1)}\\right) \\left(\\sum_{i=1}^d u_i^{-\\theta} - d + 1\\right)^{-1/\\theta - d} \\prod_{j=1}^{d-1} (1 + j\\theta) \\end{aligned}",
    "formula_name": "Clayton Copula"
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
      "qwen/qwen3.7-flash": "c_{\\theta}(uv)=\\max((u^{-\\theta}+v^{-\\theta}-1)^{-1/\\theta}0)\\quad\\theta>0",
      "google/gemini-2.5-flash": "\\begin{aligned}c_{\\theta}(u_1\\dotsu_d)&=(sum_{i=1}^du_i^{-\\theta}-d+1)^{-1/\\theta}\\quad\\text{for}\\theta\\in[-1\\infty)\\setminus\\{0\\}\\\\c_{0}(u_1\\dotsu_d)&=\\prod_{i=1}^du_i\\quad\\text{(independencecaseas}\\theta\\to0)\\\\c_{\\theta}(u_1\\dotsu_d)&=(\\prod_{i=1}^du_i^{-(\\theta+1)})(sum_{i=1}^du_i^{-\\theta}-d+1)^{-1/\\theta-d}\\prod_{j=1}^{d-1}(1+j\\theta)\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\theta",
        "uv"
      ],
      "google/gemini-2.5-flash": [
        "$c_{\\theta}(u_1\\dotsu_d)$",
        "$d$",
        "$u_i$"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "C(0.2,0.3)\\approx 0.1687",
      "google/gemini-2.5-flash": "The Clayton copula density $c_{2}(0.75, 0.90) \\approx 1.702$."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


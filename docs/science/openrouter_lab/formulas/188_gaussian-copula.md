# 188 — Gaussian Copula

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} C_{\Sigma}(u_1, \dots, u_d) &= \Phi_{\Sigma}(\Phi^{-1}(u_1), \dots, \Phi^{-1}(u_d)) \\ c_{\Sigma}(u_1, \dots, u_d) &= \frac{\partial^d C_{\Sigma}(u_1, \dots, u_d)}{\partial u_1 \dots \partial u_d} \\ &= \frac{1}{\sqrt{\det(\Sigma)}} \exp\left(-\frac{1}{2} \mathbf{x}^T (\Sigma^{-1} - I) \mathbf{x}\right) \prod_{i=1}^d \frac{1}{\phi(\Phi^{-1}(u_i))} \end{aligned}
$$

## Derivation

Sklar's Theorem states that for any multivariate cumulative distribution function (CDF) $F(x_1, \dots, x_d)$ with continuous marginal CDFs $F_1(x_1), \dots, F_d(x_d)$, there exists a unique copula $C$ such that $F(x_1, \dots, x_d) = C(F_1(x_1), \dots, F_d(x_d))$. Conversely, if $C$ is a copula and $F_1, \dots, F_d$ are univariate CDFs, then $C(F_1(x_1), \dots, F_d(x_d))$ is a multivariate CDF. \\ The Gaussian copula is constructed by taking a multivariate normal distribution and transforming its marginals to uniform distributions using the probability integral transform. Let $\mathbf{X} = (X_1, \dots, X_d)$ be a random vector following a multivariate normal distribution with mean vector $\mathbf{\mu}$ and covariance matrix $\Sigma$. Its CDF is $\Phi_{\Sigma}(\mathbf{x})$. The marginal CDFs are $\Phi_i(x_i)$, which are univariate normal CDFs. \\ By Sklar's Theorem, the copula $C$ associated with $\Phi_{\Sigma}$ is given by $C(u_1, \dots, u_d) = \Phi_{\Sigma}(\Phi_1^{-1}(u_1), \dots, \Phi_d^{-1}(u_d))$. \\ For the Gaussian copula, we assume that the marginal distributions are standard normal, i.e., $\Phi_i(x_i) = \Phi(x_i)$, where $\Phi$ is the CDF of the standard normal distribution. Thus, $\Phi_i^{-1}(u_i) = \Phi^{-1}(u_i)$. \\ The density of the Gaussian copula, $c_{\Sigma}(u_1, \dots, u_d)$, is obtained by differentiating the copula CDF with respect to each $u_i$. Let $\mathbf{x} = (x_1, \dots, x_d)$ where $x_i = \Phi^{-1}(u_i)$. The density of the multivariate normal distribution is $\phi_{\Sigma}(\mathbf{x}) = \frac{1}{\sqrt{(2\pi)^d \det(\Sigma)}} \exp\left(-\frac{1}{2} (\mathbf{x} - \mathbf{\mu})^T \Sigma^{-1} (\mathbf{x} - \mathbf{\mu})\right)$. Assuming $\mathbf{\mu} = \mathbf{0}$ for simplicity (as the copula only captures dependence structure, not location), we have $\phi_{\Sigma}(\mathbf{x}) = \frac{1}{\sqrt{(2\pi)^d \det(\Sigma)}} \exp\left(-\frac{1}{2} \mathbf{x}^T \Sigma^{-1} \mathbf{x}\right)$. \\ The copula density is given by $c(u_1, \dots, u_d) = \frac{\phi_{\Sigma}(\Phi^{-1}(u_1), \dots, \Phi^{-1}(u_d))}{\prod_{i=1}^d \phi(\Phi^{-1}(u_i))}$, where $\phi$ is the PDF of the standard normal distribution. \\ Substituting the expressions for $\phi_{\Sigma}$ and $\phi$: \\ $c_{\Sigma}(u_1, \dots, u_d) = \frac{\frac{1}{\sqrt{(2\pi)^d \det(\Sigma)}} \exp\left(-\frac{1}{2} \mathbf{x}^T \Sigma^{-1} \mathbf{x}\right)}{\prod_{i=1}^d \frac{1}{\sqrt{2\pi}} \exp\left(-\frac{1}{2} x_i^2\right)}$ \\ $c_{\Sigma}(u_1, \dots, u_d) = \frac{1}{\sqrt{\det(\Sigma)}} \exp\left(-\frac{1}{2} \mathbf{x}^T \Sigma^{-1} \mathbf{x} + \frac{1}{2} \sum_{i=1}^d x_i^2\right)$ \\ Since $\sum_{i=1}^d x_i^2 = \mathbf{x}^T I \mathbf{x}$, where $I$ is the identity matrix, we can write: \\ $c_{\Sigma}(u_1, \dots, u_d) = \frac{1}{\sqrt{\det(\Sigma)}} \exp\left(-\frac{1}{2} \mathbf{x}^T (\Sigma^{-1} - I) \mathbf{x}\right)$. \\ This is the density function. The CDF form is directly from Sklar's Theorem. The product term in the density equation is often written as $\prod_{i=1}^d \frac{1}{\phi(\Phi^{-1}(u_i))}$ to explicitly show the division by marginal densities, which simplifies to the exponential form above.

## Variables

```json
[
  {
    "name": "$C_{\\Sigma}(u_1, \\dots, u_d)$",
    "meaning": "Cumulative Distribution Function (CDF) of the Gaussian copula",
    "unit": "Dimensionless (probability)"
  },
  {
    "name": "$c_{\\Sigma}(u_1, \\dots, u_d)$",
    "meaning": "Probability Density Function (PDF) of the Gaussian copula",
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
  },
  {
    "name": "$\\Phi_{\\Sigma}$",
    "meaning": "CDF of the $d$-variate standard normal distribution with correlation matrix $\\Sigma$",
    "unit": "Dimensionless (probability)"
  },
  {
    "name": "$\\Phi^{-1}$",
    "meaning": "Quantile function (inverse CDF) of the univariate standard normal distribution",
    "unit": "Dimensionless (standard deviations)"
  },
  {
    "name": "$\\mathbf{x}$",
    "meaning": "Vector of inverse standard normal CDF values, $\\mathbf{x} = (\\Phi^{-1}(u_1), \\dots, \\Phi^{-1}(u_d))^T$",
    "unit": "Dimensionless (standard deviations)"
  },
  {
    "name": "$\\phi$",
    "meaning": "PDF of the univariate standard normal distribution",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. **Define Marginal Distributions:** For each variable $X_i$, determine its empirical or theoretical marginal CDF, $F_i(x_i)$.
- 2. **Transform to Uniform Marginals:** Apply the probability integral transform to each observation $x_{ij}$ for variable $X_i$ to obtain $u_{ij} = F_i(x_{ij})$. This transforms the original data to values in $[0,1]$.
- 3. **Transform to Standard Normal Quantiles:** For each $u_{ij}$, compute the corresponding standard normal quantile $z_{ij} = \Phi^{-1}(u_{ij})$. This maps the uniform marginals to a standard normal scale.
- 4. **Estimate Correlation Matrix:** Estimate the Pearson correlation matrix $\Sigma$ from the transformed data $\mathbf{z}_j = (z_{1j}, \dots, z_{dj})^T$. This matrix captures the dependence structure in the latent Gaussian space.
- 5. **Construct Copula CDF/PDF:** Use the estimated $\Sigma$ in the Gaussian copula formula to model the joint distribution of the uniform marginals. For simulation, draw samples from a multivariate normal distribution with correlation matrix $\Sigma$, then apply $\Phi$ to get uniform samples, and finally apply $F_i^{-1}$ to get samples in the original scale.
- 6. **Evaluate Joint Probability/Density:** To find the joint probability $P(X_1 \le x_1, \dots, X_d \le x_d)$, first compute $u_i = F_i(x_i)$ for each $i$. Then evaluate $C_{\Sigma}(u_1, \dots, u_d) = \Phi_{\Sigma}(\Phi^{-1}(u_1), \dots, \Phi^{-1}(u_d))$. To find the joint density, use the copula density formula $c_{\Sigma}(u_1, \dots, u_d)$.
- 7. **Conditional Distributions (if needed):** Conditional distributions can be derived from the copula density and marginals. For example, $f(x_1|x_2) = c(F_1(x_1), F_2(x_2)) f_1(x_1) / f_2(x_2)$ for a bivariate case, where $f_i$ are marginal PDFs.

## Numeric examples

```json
[
  {
    "setup": "Consider a bivariate Gaussian copula ($d=2$) with a correlation coefficient $\\rho = 0.5$. We want to find the copula density at $u_1 = 0.75$ and $u_2 = 0.90$.",
    "steps": "1. **Calculate inverse standard normal CDFs:**\n   $x_1 = \\Phi^{-1}(0.75) \\approx 0.6745$\n   $x_2 = \\Phi^{-1}(0.90) \\approx 1.2816$\n2. **Form the correlation matrix $\\Sigma$ and its inverse $\\Sigma^{-1}$:**\n   $\\Sigma = \\begin{pmatrix} 1 & 0.5 \\\\ 0.5 & 1 \\end{pmatrix}$\n   $\\det(\\Sigma) = 1 \\cdot 1 - 0.5 \\cdot 0.5 = 0.75$\n   $\\Sigma^{-1} = \\frac{1}{0.75} \\begin{pmatrix} 1 & -0.5 \\\\ -0.5 & 1 \\end{pmatrix} = \\begin{pmatrix} 4/3 & -2/3 \\\\ -2/3 & 4/3 \\end{pmatrix}$\n3. **Calculate $(\\Sigma^{-1} - I)$:**\n   $(\\Sigma^{-1} - I) = \\begin{pmatrix} 4/3-1 & -2/3 \\\\ -2/3 & 4/3-1 \\end{pmatrix} = \\begin{pmatrix} 1/3 & -2/3 \\\\ -2/3 & 1/3 \\end{pmatrix}$\n4. **Calculate $\\mathbf{x}^T (\\Sigma^{-1} - I) \\mathbf{x}$:**\n   $\\mathbf{x} = \\begin{pmatrix} 0.6745 \\\\ 1.2816 \\end{pmatrix}$\n   $\\mathbf{x}^T (\\Sigma^{-1} - I) \\mathbf{x} = \\begin{pmatrix} 0.6745 & 1.2816 \\end{pmatrix} \\begin{pmatrix} 1/3 & -2/3 \\\\ -2/3 & 1/3 \\end{pmatrix} \\begin{pmatrix} 0.6745 \\\\ 1.2816 \\end{pmatrix}$\n   $= \\begin{pmatrix} 0.6745 & 1.2816 \\end{pmatrix} \\begin{pmatrix} (1/3)(0.6745) - (2/3)(1.2816) \\\\ (-2/3)(0.6745) + (1/3)(1.2816) \\end{pmatrix}$\n   $= \\begin{pmatrix} 0.6745 & 1.2816 \\end{pmatrix} \\begin{pmatrix} 0.2248 - 0.8544 \\\\ -0.4497 + 0.4272 \\end{pmatrix}$\n   $= \\begin{pmatrix} 0.6745 & 1.2816 \\end{pmatrix} \\begin{pmatrix} -0.6296 \\\\ -0.0225 \\end{pmatrix}$\n   $= (0.6745)(-0.6296) + (1.2816)(-0.0225) \\approx -0.4247 - 0.0288 = -0.4535$\n5. **Calculate the copula density:**\n   $c_{\\Sigma}(u_1, u_2) = \\frac{1}{\\sqrt{\\det(\\Sigma)}} \\exp\\left(-\\frac{1}{2} \\mathbf{x}^T (\\Sigma^{-1} - I) \\mathbf{x}\\right)$\n   $= \\frac{1}{\\sqrt{0.75}} \\exp\\left(-\\frac{1}{2} (-0.4535)\\right)$\n   $= \\frac{1}{0.8660} \\exp(0.22675) \\approx 1.1547 \\cdot 1.2545 \\approx 1.4489$",
    "expected": "The Gaussian copula density $c_{\\Sigma}(0.75, 0.90) \\approx 1.4489$."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "An Introduction to Copulas", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Nelsen, R.B.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/0-387-31472-1", "doi": "10.1007/0-387-31472-1", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Dependence Modeling with Copulas", "doi": "", "status": "pending_verification"}
- {"title": "Joe, H.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4614-7893-0", "doi": "10.1007/978-1-4614-7893-0", "status": "pending_verification"}
- {"title": "Roger B. Nelsen", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/0-387-28678-0", "doi": "10.1007/0-387-28678-0", "status": "pending_verification"}
- {"title": "Copula Methods in Finance", "doi": "", "status": "pending_verification"}
- {"title": "Jan-Frederik Mai, Matthias Scherer", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781118267022", "doi": "10.1002/9781118267022", "status": "pending_verification"}
- {"title": "Modelling dependence with copulas", "doi": "", "status": "pending_verification"}
- {"title": "Harry Joe", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9781482253072", "doi": "10.1201/9781482253072", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} C_{\\Sigma}(u_1, \\dots, u_d) &= \\Phi_{\\Sigma}(\\Phi^{-1}(u_1), \\dots, \\Phi^{-1}(u_d)) \\\\ c_{\\Sigma}(u_1, \\dots, u_d) &= \\frac{\\partial^d C_{\\Sigma}(u_1, \\dots, u_d)}{\\partial u_1 \\dots \\partial u_d} \\\\ &= \\frac{1}{\\sqrt{\\det(\\Sigma)}} \\exp\\left(-\\frac{1}{2} \\mathbf{x}^T (\\Sigma^{-1} - I) \\mathbf{x}\\right) \\prod_{i=1}^d \\frac{1}{\\phi(\\Phi^{-1}(u_i))} \\end{aligned}",
    "formula_name": "Gaussian Copula"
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
      "qwen/qwen3.7-flash": "c_{sigma}(u_1\\dotsu_d)=\\phi_{sigma}\\big(\\phi^{-1}(u_1)\\dots\\phi^{-1}(u_d)\\big)",
      "google/gemini-2.5-flash": "\\begin{aligned}c_{sigma}(u_1\\dotsu_d)&=\\phi_{sigma}(\\phi^{-1}(u_1)\\dots\\phi^{-1}(u_d))\\\\c_{sigma}(u_1\\dotsu_d)&=frac{\\partial^dc_{sigma}(u_1\\dotsu_d)}{\\partialu_1\\dots\\partialu_d}\\\\&=frac{1}{\\sqrt{\\det(sigma)}}\\exp(-frac{1}{2}\\mathbf{x}^t(sigma^{-1}-i)\\mathbf{x})\\prod_{i=1}^dfrac{1}{\\phi(\\phi^{-1}(u_i))}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\phi",
        "\\phi_{sigma}",
        "sigma",
        "u_i"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbf{x}$",
        "$\\phi$",
        "$\\phi^{-1}$",
        "$\\phi_{sigma}$",
        "$c_{sigma}(u_1\\dotsu_d)$",
        "$d$",
        "$u_i$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/0-387-31472-1",
        "10.1007/978-1-4614-7893-0",
        "anintroductiontocopulas",
        "authors",
        "dependencemodelingwithcopulas",
        "doi",
        "https://doi.org/10.1007/0-387-31472-1",
        "https://doi.org/10.1007/978-1-4614-7893-0",
        "joeh.",
        "nelsenr.b.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1002/9781118267022",
        "10.1007/0-387-28678-0",
        "10.1201/9781482253072",
        "anintroductiontocopulas",
        "authors",
        "copulamethodsinfinance",
        "doi",
        "harryjoe",
        "https://doi.org/10.1002/9781118267022",
        "https://doi.org/10.1007/0-387-28678-0",
        "https://doi.org/10.1201/9781482253072",
        "jan-frederikmaimatthiasscherer",
        "modellingdependencewithcopulas",
        "rogerb.nelsen",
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
      "qwen/qwen3.7-flash": "C(0.5,0.5)\\approx 0.5833",
      "google/gemini-2.5-flash": "The Gaussian copula density $c_{\\Sigma}(0.75, 0.90) \\approx 1.4489$."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


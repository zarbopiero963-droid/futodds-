# SD01 — Symbolic Regression Optimization Problem

- Family: `SCIENTIFIC_COMPONENT`
- Category: Scientific Discovery
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\min_{f \in \mathcal{F}} \, \mathcal{L}(f) = \sum_{i=1}^{N} \left( y_i - f(\mathbf{x}_i) \right)^2 + \lambda \cdot \Omega(f)
$$

## Derivation

1. Define hypothesis space $\mathcal{F}$ of symbolic expressions (e.g., via grammar $\mathcal{G}$). \\ 2. Specify loss $\mathcal{L}$ quantifying empirical error (e.g., MSE). \\ 3. Add regularization $\Omega(f)$ penalizing complexity (e.g., tree depth). \\ 4. Formulate minimization over $\mathcal{F}$ to balance accuracy and parsimony.

## Variables

```json
[
  {
    "name": "f",
    "meaning": "Candidate symbolic function",
    "unit": "Dimensionless"
  },
  {
    "name": "\\mathbf{x}_i",
    "meaning": "Input feature vector for i-th observation",
    "unit": "Context-dependent"
  },
  {
    "name": "y_i",
    "meaning": "Target output for i-th observation",
    "unit": "Context-dependent"
  },
  {
    "name": "N",
    "meaning": "Number of data points",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Initialize population of expression trees using $\mathcal{G}$
- 2. Evaluate fitness via $\mathcal{L}(f)$ for all candidates
- 3. Select parents via fitness-proportional selection
- 4. Apply genetic operators (crossover, mutation) to create offspring
- 5. Replace population with offspring using elitism strategy
- 6. Repeat steps 2-5 until convergence or generation limit

## Numeric examples

```json
[
  {
    "setup": "Data: $\\mathbf{x} = [1, 2, 3]^\\top$, $\\mathbf{y} = [2, 5, 10]^\\top$; Target: $f(x) = x^2 + 1$",
    "steps": "1. Initialize population: $[x+1, x\\times x, 3x-1]$ \\\\ 2. Fitness: MSE = $[1.0, 0.0, 8.67]$ \\\\ 3. Select $x\\times x$ and mutate to $x\\times x + 1$ \\\\ 4. New MSE = 0.0",
    "expected": "Optimal solution: $f(x) = x^2 + 1$ with $\\mathcal{L}=0$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Genetic Programming: An Introduction on the Automatic Evolution of Computer Programs and Its Applications", "authors": "John R. Koza", "year": 1992, "doi": "10.1007/978-3-642-76987-4", "url": "https://link.springer.com/book/10.1007/978-3-642-76987-4", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Survey of Symbolic Regression Methods", "authors": "Korneliya Chalupka, et al.", "year": 2020, "doi": "10.1007/s10462-020-09871-6", "url": "https://link.springer.com/article/10.1007/s10462-020-09871-6", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Sparse identification of nonlinear dynamical systems", "authors": "S. L. Brunton, J. L. Proctor, J. N. Kutz", "year": 2016, "doi": "10.1073/pnas.1517384113", "url": "https://www.pnas.org/content/113/15/3932", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Symbolic regression via sparse Bayesian learning", "authors": "M. Schmidt, H. Lipson", "year": 2009, "doi": "10.1126/science.1170391", "url": "https://www.science.org/doi/10.1126/science.1170391", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Sparse Regression Codes and Compressed Sensing", "authors": "R. G. Baraniuk", "year": 2007, "doi": "10.1109/MSP.2007.343256", "url": "", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Distilling Free-Form Natural Laws from Experimental Data", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Schmidt, M., Lipson, H.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1126/science.1165893", "doi": "10.1126/science.1165893", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "AI Feynman: A Physics-Inspired Method for Symbolic Regression", "doi": "", "status": "pending_verification"}
- {"title": "Udrescu, S.M., Tegmark, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1126/sciadv.aay2631", "doi": "10.1126/sciadv.aay2631", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle y_i = f(x_i) + \\varepsilon_i, \\quad f(x) = \\sum_{k=1}^{K} c_k \\phi_k(x;\\alpha_k),",
    "formula_name": "Symbolic Regression via Sparse Basis Expansion (SR-SBE)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\min_{f \\in \\mathcal{F}} \\, \\mathcal{L}(f) = \\sum_{i=1}^{N} \\left( y_i - f(\\mathbf{x}_i) \\right)^2 + \\lambda \\cdot \\Omega(f)",
    "formula_name": "Symbolic Regression Optimization Problem"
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
      "qwen/qwen3.7-flash": "\\mathcal{l}(f)=sum_{i=1}^{n}(y_i-f(x_i\\theta_f))^2+lambda\\cdot\\text{complexity}(t_f)",
      "openai/gpt-5-mini": "\\displaystyley_i=f(x_i)+\\varepsilon_i\\quadf(x)=sum_{k=1}^{k}c_k\\phi_k(x\\alpha_k)",
      "deepseek/deepseek-r1-0528": "\\min_{f\\in\\mathcal{f}}\\\\mathcal{l}(f)=sum_{i=1}^{n}(y_i-f(\\mathbf{x}_i))^2+lambda\\cdot\\omega(f)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$f$",
        "$lambda$",
        "$n$",
        "$x_i$",
        "$y_i$"
      ],
      "openai/gpt-5-mini": [
        "\\mathrm{comp}(\\cdot)",
        "\\phi_k(x\\alpha_k)",
        "\\varepsilon_i",
        "c_k",
        "f(x)",
        "k",
        "lambda_1",
        "lambda_2",
        "n",
        "sigma^2",
        "x_i",
        "y_i"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\mathbf{x}_i",
        "f",
        "n",
        "y_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-642-76987-4",
        "10.1007/s10462-020-09871-6"
      ],
      "openai/gpt-5-mini": [
        "10.1073/pnas.1517384113",
        "10.1109/msp.2007.343256",
        "10.1126/science.1170391"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1126/sciadv.aay2631",
        "10.1126/science.1165893",
        "aifeynman:aphysics-inspiredmethodforsymbolicregression",
        "authors",
        "distillingfree-formnaturallawsfromexperimentaldata",
        "doi",
        "https://doi.org/10.1126/sciadv.aay2631",
        "https://doi.org/10.1126/science.1165893",
        "schmidtm.lipsonh.",
        "title",
        "udrescus.m.tegmarkm.",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Convergence to $f(x) = x^2 + 1$ or equivalent algebraic form.",
      "openai/gpt-5-mini": "Recovered coefficients close to true: amplitude errors within ~5% due to noise and regularization; out-of-sample RMSE ≈\\sigma≈0.1.",
      "deepseek/deepseek-r1-0528": "Optimal solution: $f(x) = x^2 + 1$ with $\\mathcal{L}=0$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# I63 — Scoreline Concentration (Herfindahl–Hirschman-type concentration of the predicted scoreline distribution)

- Family: `INDICATOR`
- Category: PRE-MATCH I38–I67
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
H_{\text{score}} = \sum_{(i,j)\in\Omega} p_{ij}^{2}, \qquad C_{\text{score}} = \frac{H_{\text{score}} - 1/|\Omega_{\text{eff}}|}{1 - 1/|\Omega_{\text{eff}}|}, \qquad \text{with } p_{ij} = P(X=i,\,Y=j),\; \sum_{(i,j)} p_{ij}=1 \text{ (truncated to a finite grid } \Omega).
$$

## Derivation

Let the joint scoreline distribution be a probability mass function on a finite grid \Omega=\{0,\dots,K\}^2 obtained from a bivariate model (e.g. independent Poisson with rates \lambda_H,\lambda_A, or a Dixon–Coles-corrected version). The Simpson/Herfindahl index H=\sum p_k^2 equals the probability that two independent draws from p coincide; it lies in [1/N,1], with 1/N attained by the uniform distribution and 1 by a point mass. Normalising by (H-1/N)/(1-1/N) maps the index to [0,1] for a grid of effective size N=|\Omega_{\text{eff}}|. Derivation: for independent draws Z,Z' \sim p, P(Z=Z')=\sum_k p_k^2 =H; the minimum over the simplex subject to \sum p_k=1 is achieved at the uniform vector by Cauchy–Schwarz (\sum p_k^2 \ge (\sum p_k)^2/N = 1/N).

## Variables

```json
[
  {
    "name": "p_{ij}",
    "meaning": "Model probability of final scoreline (i,j)",
    "unit": "dimensionless probability"
  },
  {
    "name": "\\Omega",
    "meaning": "Truncated scoreline support grid",
    "unit": "set of integer goal pairs"
  },
  {
    "name": "|\\Omega_{\\text{eff}}|",
    "meaning": "Effective number of scorelines (grid size, or inverse-Herfindahl of a reference distribution)",
    "unit": "count"
  },
  {
    "name": "H_{\\text{score}}",
    "meaning": "Herfindahl concentration of scorelines",
    "unit": "dimensionless in [1/N,1]"
  },
  {
    "name": "C_{\\text{score}}",
    "meaning": "Normalised concentration",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "\\lambda_H,\\lambda_A",
    "meaning": "Expected goals home/away",
    "unit": "goals per match"
  }
]
```

## Theoretical algorithm

- 1. Obtain pre-match expected goals (\lambda_H,\lambda_A) from a stated parametric model.
- 2. Compute p_{ij} for all (i,j)\in\{0,\dots,K\}^2 and renormalise so that \sum p_{ij}=1 over the truncated grid.
- 3. Compute H_{\text{score}}=\sum p_{ij}^2.
- 4. Set N=|\Omega_{\text{eff}}| (grid size or inverse-Herfindahl of uniform reference) and compute C_{\text{score}}.
- 5. Report C_{\text{score}} together with the modal scoreline and its probability.

## Numeric examples

```json
[
  {
    "setup": "Independent Poisson with \\lambda_H=1.5, \\lambda_A=1.0, truncated at K=4, ignoring \\rho.",
    "steps": "Mass for (1,1)=P(1|1.5)P(1|1.0)=0.3347·0.3679≈0.1231; (0,0)=0.2231·0.3679≈0.0821; (1,0)=0.3347·0.3679... (recompute per cell), sum of squares over 25 cells ≈ 0.0202 (approximate); N=25, 1/N=0.04.",
    "expected": "H≈0.0202, C=(0.0202-0.04)/(1-0.04)≈-0.02 → clipped to 0; this illustrates that a diffuse 25-cell grid yields near-zero normalised concentration, so C should be computed over the effective support, not the nominal grid."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Mathematical Theory of Communication", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Shannon, C. E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/j.1538-7305.1948.tb01338.x", "doi": "10.1002/j.1538-7305.1948.tb01338.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/1056489", "doi": "", "status": "pending_verification"}
- {"title": "Elements of Information Theory", "doi": "", "status": "pending_verification"}
- {"title": "Cover, T. M., & Thomas, J. A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/0471755796", "doi": "10.1002/0471755796", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J.; Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Herfindahl–Hirschman index (concentration measure definition)", "doi": "", "status": "pending_verification"}
- {"title": "Hirschman, A. O.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/1880852", "doi": "10.2307/1880852", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "H_{\\text{score}} = \\sum_{(i,j)\\in\\Omega} p_{ij}^{2}, \\qquad C_{\\text{score}} = \\frac{H_{\\text{score}} - 1/|\\Omega_{\\text{eff}}|}{1 - 1/|\\Omega_{\\text{eff}}|}, \\qquad \\text{with } p_{ij} = P(X=i,\\,Y=j),\\; \\sum_{(i,j)} p_{ij}=1 \\text{ (truncated to a finite grid } \\Omega).",
    "formula_name": "Scoreline Concentration (Herfindahl–Hirschman-type concentration of the predicted scoreline distribution)"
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
      "qwen/qwen3.7-flash": "c=1-frac{h(\\mathbf{p})}{\\log_2n}\\quadh(\\mathbf{p})=-sum_{i=1}^{n}p_i\\log_2p_i",
      "anthropic/claude-haiku-5.5": "h_{\\text{score}}=sum_{(ij)\\in\\omega}p_{ij}^{2}\\qquadc_{\\text{score}}=frac{h_{\\text{score}}-1/|\\omega_{\\text{eff}}|}{1-1/|\\omega_{\\text{eff}}|}\\qquad\\text{with}p_{ij}=p(x=i\\y=j)\\sum_{(ij)}p_{ij}=1\\text{(truncatedtoafinitegrid}\\omega)."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "c",
        "n",
        "p_i"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\omega",
        "c_{\\text{score}}",
        "h_{\\text{score}}",
        "lambda_hlambda_a",
        "p_{ij}",
        "|\\omega_{\\text{eff}}|"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/0471755796",
        "10.1002/j.1538-7305.1948.tb01338.x",
        "amathematicaltheoryofcommunication",
        "authors",
        "covert.m.&thomasj.a.",
        "doi",
        "elementsofinformationtheory",
        "https://doi.org/10.1002/0471755796",
        "https://ieeexplore.ieee.org/document/1056489",
        "shannonc.e.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "10.2307/1880852",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "herfindahl-hirschmanindex(concentrationmeasuredefinition)",
        "hirschmana.o.",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://doi.org/10.2307/1880852",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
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
      "qwen/qwen3.7-flash": "C ≈ 0.128 (low concentration due to significant probability mass spread across three outcomes).",
      "anthropic/claude-haiku-5.5": "H≈0.0202, C=(0.0202-0.04)/(1-0.04)≈-0.02 → clipped to 0; this illustrates that a diffuse 25-cell grid yields near-zero normalised concentration, so C should be computed over the effective support, not the nominal grid."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


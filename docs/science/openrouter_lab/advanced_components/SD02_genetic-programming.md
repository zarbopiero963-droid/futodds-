# SD02 — Genetic Programming Schema Theorem

- Family: `SCIENTIFIC_COMPONENT`
- Category: Scientific Discovery
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
m(H, t+1) \geq m(H, t) \cdot \frac{f(H, t)}{\bar{f}(t)} \left[ 1 - p_c \frac{\delta(H)}{L-1} - p_m \cdot o(H) \right]
$$

## Derivation

1. Define schema $H$ as expression subtree template. \\ 2. Calculate survival probability under selection: $P_{\text{sel}} = f(H,t)/\bar{f}(t)$. \\ 3. Account for disruption: crossover ($p_c \delta(H)/(L-1)$) and mutation ($p_m o(H)$). \\ 4. Combine via minimum expected instances (Holland, 1975).

## Variables

```json
[
  {
    "name": "m(H,t)",
    "meaning": "Instances of schema H at generation t",
    "unit": "Count"
  },
  {
    "name": "f(H,t)",
    "meaning": "Mean fitness of schema H",
    "unit": "Fitness units"
  },
  {
    "name": "\\bar{f}(t)",
    "meaning": "Population mean fitness",
    "unit": "Fitness units"
  },
  {
    "name": "\\delta(H)",
    "meaning": "Defining length of H",
    "unit": "Nodes"
  },
  {
    "name": "o(H)",
    "meaning": "Order of H (defining nodes)",
    "unit": "Count"
  }
]
```

## Theoretical algorithm

- 1. Encode solutions as expression trees
- 2. Define fitness function $\phi: \mathcal{F} \rightarrow \mathbb{R}$
- 3. Initialize population of $P$ random trees
- 4. While not converged:
-    a. Evaluate $\phi(f)$ for all $f \in \text{population}$
-    b. Select parents via $p_{\text{sel}} \propto \phi(f)$
-    c. Apply subtree crossover with prob $p_c$
-    d. Apply point mutation with prob $p_m$
-    e. Form new generation with elitism

## Numeric examples

```json
[
  {
    "setup": "Population: 100 trees, $\\bar{f}=10$, schema H: $f(H)=12$, $\\delta(H)=3$, $o(H)=2$, $L=20$, $p_c=0.8$, $p_m=0.05$",
    "steps": "1. Current $m(H,t)=5$ \\\\ 2. Survival factor: $12/10 = 1.2$ \\\\ 3. Disruption: $0.8\\times3/19 + 0.05\\times2 = 0.226$ \\\\ 4. $m(H,t+1) \\geq 5 \\times 1.2 \\times (1 - 0.226) = 4.644$",
    "expected": "At least 4.644 instances expected (actual ≥5 via ceiling)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Adaptation in Natural and Artificial Systems", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "John H. Holland", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.3998/mbp.12326429.0001.001", "doi": "10.3998/mbp.12326429.0001.001", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://press.umich.edu/titleDetail?id=12326429", "doi": "", "status": "pending_verification"}
- {"title": "Genetic Programming III: Darwinian Invention & Problem Solving", "doi": "", "status": "pending_verification"}
- {"title": "Koza, J.R., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511624507", "doi": "10.1017/CBO9780511624507", "status": "pending_verification"}
- {"title": "https://www.cambridge.org/core/books/genetic-programming-iii/", "doi": "", "status": "pending_verification"}
- {"title": "Genetic Programming: On the Programming of Computers by Means of Natural Selection", "authors": "J. R. Koza", "year": 1992, "doi": "", "url": "https://mitpress.mit.edu/9780262111706/genetic-programming/", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Pareto Genetic Programming for Multi-objective Symbolic Regression", "authors": "R. Cuadrado, J. A. Lozano, P. A. Sevilla, E. Alba", "year": 2010, "doi": "10.1007/978-3-642-13013-0_27", "url": "", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Field Guide to Genetic Programming", "authors": "Ricardo Poli, William B. Langdon, Nicholas F. McPhee", "year": 2008, "doi": "", "url": "http://lulu.com", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Koza, J.R.", "doi": "", "status": "pending_verification"}
- {"title": "ISBN 0-262-11170-5", "doi": "", "status": "pending_verification"}
- {"title": "Holland, J.H.", "doi": "", "status": "pending_verification"}
- {"title": "10.7551/mitpress/1090.001.0001", "doi": "10.7551/mitpress/1090.001.0001", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle \\min_{T\\in\\mathcal{T}} \\left\\{ \\mathcal{L}(T) = \\frac{1}{2n}\\sum_{i=1}^n\\big(y_i - g_T(x_i)\\big)^2 ,\\quad \\mathrm{Complexity}(T) = \\mathrm{size}(T)\\right\\},",
    "formula_name": "Genetic Programming for Symbolic Regression (GP-SR) with Pareto Front Complexity Control"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "m(H, t+1) \\geq m(H, t) \\cdot \\frac{f(H, t)}{\\bar{f}(t)} \\left[ 1 - p_c \\frac{\\delta(H)}{L-1} - p_m \\cdot o(H) \\right]",
    "formula_name": "Genetic Programming Schema Theorem"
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
      "qwen/qwen3.7-flash": "w(f)=frac{1}{z}\\exp(-frac{e(f)}{k_bt})\\quad\\text{or}\\quads_{rank}=frac{1}{sum_{j=1}^{m}e^{-c(r_j-r_{best})}}",
      "openai/gpt-5-mini": "\\displaystyle\\min_{t\\in\\mathcal{t}}\\{\\mathcal{l}(t)=frac{1}{2n}sum_{i=1}^n\\big(y_i-g_t(x_i)\\big)^2\\quad\\mathrm{complexity}(t)=\\mathrm{size}(t)\\}",
      "deepseek/deepseek-r1-0528": "m(ht+1)\\geqm(ht)\\cdotfrac{f(ht)}{\\bar{f}(t)}[1-p_cfrac{\\delta(h)}{l-1}-p_m\\cdoto(h)]"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$c$",
        "$e(f)$",
        "$k_bt$",
        "$r_j$",
        "$w(f)$"
      ],
      "openai/gpt-5-mini": [
        "f",
        "g_t(x)",
        "mu",
        "n",
        "p",
        "t",
        "v"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\bar{f}(t)",
        "\\delta(h)",
        "f(ht)",
        "m(ht)",
        "o(h)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1017/cbo9780511624507",
        "10.3998/mbp.12326429.0001.001",
        "adaptationinnaturalandartificialsystems",
        "authors",
        "doi",
        "geneticprogrammingiii:darwinianinvention&problemsolving",
        "https://press.umich.edu/titledetail?id=12326429",
        "https://www.cambridge.org/core/books/genetic-programming-iii/",
        "johnh.holland",
        "kozaj.r.etal.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-642-13013-0_27",
        "afieldguidetogeneticprogramming",
        "geneticprogramming:ontheprogrammingofcomputersbymeansofnaturalselection"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.7551/mitpress/1090.001.0001",
        "adaptationinnaturalandartificialsystems",
        "authors",
        "doi",
        "geneticprogramming:ontheprogrammingofcomputersbymeansofnaturalselection",
        "hollandj.h.",
        "https://doi.org/10.7551/mitpress/1090.001.0001",
        "isbn0-262-11170-5",
        "kozaj.r.",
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
      "qwen/qwen3.7-flash": "Individual with error 10 has highest selection probability (~0.5), ensuring elitism and pressure.",
      "openai/gpt-5-mini": "GP recovers a tree whose algebraic simplification approximates the true function; MSE on validation ~0.01 (RMSE~0.1), complexity ~10-20 nodes.",
      "deepseek/deepseek-r1-0528": "At least 4.644 instances expected (actual ≥5 via ceiling)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# QR15 — Quadratic Optimization for Balanced Bookmaking

- Family: `SCIENTIFIC_COMPONENT`
- Category: Quantitative Research
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
\min_{\mathbf{x}} \sum_{i=1}^{n} \left( x_i - p_i \right)^2 \quad \text{subject to} \quad \sum_{i=1}^{n} x_i = 1 + \epsilon \quad \text{and} \quad x_i \leq 1 \quad \forall i
$$

## Derivation

1. \text{ Let implied probability } x_i = 1 / o_i \text{ for decimal odds } o_i. \\ 2. \text{ Minimize squared deviation between } x_i \text{ and true probabilities } p_i \text{ to reflect accurate odds.} \\ 3. \text{ Constraint } \sum x_i = 1 + \epsilon \text{ ensures overround } \epsilon \text{ for guaranteed profit.} \\ 4. \text{ Solve via Lagrange multipliers: } \mathcal{L} = \sum (x_i - p_i)^2 + \mu \left( \sum x_i - 1 - \epsilon \right). \\ 5. \text{ Set } \frac{\partial \mathcal{L}}{\partial x_i} = 0 \Rightarrow x_i = p_i - \mu / 2, \text{ then substitute into constraint.}

## Variables

```json
[
  {
    "name": "x_i",
    "meaning": "Implied probability of outcome i",
    "unit": "dimensionless"
  },
  {
    "name": "p_i",
    "meaning": "True probability estimate for outcome i",
    "unit": "dimensionless"
  },
  {
    "name": "o_i",
    "meaning": "Decimal odds for outcome i",
    "unit": "dimensionless"
  },
  {
    "name": "\\epsilon",
    "meaning": "Target overround (bookmaker's profit margin)",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Estimate true probabilities p_i for all n outcomes.
- 2. Set target overround ε based on market conditions.
- 3. Formulate constrained quadratic program: min Σ(x_i - p_i)² s.t. Σx_i = 1+ε, x_i ≤ 1.
- 4. Solve via Lagrange multipliers: μ = [Σp_i - (1+ε)] / (n/2).
- 5. Compute x_i = p_i - μ/2 for all i.
- 6. Convert to odds: o_i = 1 / x_i.

## Numeric examples

```json
[
  {
    "setup": "Football match: p_H=0.65, p_D=0.25, p_A=0.10; ε=0.08 (8% overround).",
    "steps": "Σp_i=1.00 → μ=[1.00 - 1.08]/(3/2)=[-0.08]/1.5≈-0.0533 → x_H=0.65 - (-0.0533)/2≈0.6767, x_D=0.25 - (-0.0533)/2≈0.2767, x_A=0.10 - (-0.0533)/2≈0.1267 → Σx_i=1.08 → o_H=1/0.6767≈1.478, o_D=1/0.2767≈3.614, o_A=1/0.1267≈7.892.",
    "expected": "Odds: Home 1.48, Draw 3.61, Away 7.89; Sum 1/x_i = 1.08 confirms 8% overround."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Numerical Optimization", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Nocedal, Jorge", "doi": "", "status": "pending_verification"}
- {"title": "Wright, Stephen J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-40065-5", "doi": "10.1007/978-0-387-40065-5", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Sequential Quadratic Programming Method for Nonlinear Programming Problems", "doi": "", "status": "pending_verification"}
- {"title": "Powell, M. J. D.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF00934900", "doi": "10.1007/BF00934900", "status": "pending_verification"}
- {"title": "Convex Optimization", "authors": "Stephen Boyd, Lieven Vandenberghe", "year": 2004, "doi": "10.1017/CBO9780511804441", "url": "https://doi.org/10.1017/CBO9780511804441", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Introduction to Operations Research", "authors": "Frederick S. Hillier, Gerald J. Lieberman", "year": 2015, "doi": "", "url": "https://www.mheducation.com/highered/product/introduction-operations-research-hillier-lieberman/9781259252591.html", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Optimal Bookmaking", "doi": "", "status": "pending_verification"}
- {"title": "Ottaviani, M.; Sørensen, P.N.", "doi": "", "status": "pending_verification"}
- {"title": "10.2139/ssrn.1107114", "doi": "10.2139/ssrn.1107114", "status": "pending_verification"}
- {"title": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1107114", "doi": "", "status": "pending_verification"}
- {"title": "The Mathematics of Bookmaking", "doi": "", "status": "pending_verification"}
- {"title": "Buchdahl, J.", "doi": "", "status": "pending_verification"}
- {"title": "https://www.amazon.com/Double-Edge-Football-Betting-Joseph-Buchdahl/dp/095513280X", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned}\n\\min_{\\mathbf{x}} \\quad & f(\\mathbf{x}) \\\\\n\\text{s.t.} \\quad & g_i(\\mathbf{x}) \\le 0, \\quad i=1, \\dots, m \\\\\n& h_j(\\mathbf{x}) = 0, \\quad j=1, \\dots, p \\\\\n& \\mathbf{x} \\in X\n\\end{aligned}",
    "formula_name": "Mathematical Optimization Engine"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\min_{\\mathbf{x}} \\sum_{i=1}^{n} \\left( x_i - p_i \\right)^2 \\quad \\text{subject to} \\quad \\sum_{i=1}^{n} x_i = 1 + \\epsilon \\quad \\text{and} \\quad x_i \\leq 1 \\quad \\forall i",
    "formula_name": "Quadratic Optimization for Balanced Bookmaking"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\min_{d\\in\\mathbb{r}^n}\\quadq(d)=\\nabla_xl(x_klambda_k)^td+frac{1}{2}d^tb_kd\\\\&\\text{s.t.}\\quadc_i(x_k)+\\nablac_i(x_k)^td=0\\quadi\\in\\mathcal{e}\\\\&\\quad\\quad\\c_j(x_k)+\\nablac_j(x_k)^td\\geq0\\quadj\\in\\mathcal{i}\\\\&\\text{where}l(xlambda)=f(x)-sum_{i=1}^mlambda_ic_i(x)\\text{isthelagrangianand}b_k\\approx\\nabla_{xx}^2l(x_klambda_k).\\end{aligned}",
      "google/gemini-2.5-flash": "\\begin{aligned}\\min_{\\mathbf{x}}\\quad&f(\\mathbf{x})\\\\\\text{s.t.}\\quad&g_i(\\mathbf{x})\\le0\\quadi=1\\dotsm\\\\&h_j(\\mathbf{x})=0\\quadj=1\\dotsp\\\\&\\mathbf{x}\\inx\\end{aligned}",
      "deepseek/deepseek-r1-0528": "\\min_{\\mathbf{x}}sum_{i=1}^{n}(x_i-p_i)^2\\quad\\text{subjectto}\\quadsum_{i=1}^{n}x_i=1+\\epsilon\\quad\\text{and}\\quadx_i\\leq1\\quad\\foralli"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "b_k",
        "c_i(x)",
        "c_j(x)",
        "d",
        "f(x)",
        "l(xlambda)",
        "lambda",
        "x"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbf{x}$",
        "$f(\\mathbf{x})$",
        "$g_i(\\mathbf{x})$",
        "$h_j(\\mathbf{x})$",
        "$m$",
        "$p$",
        "$x$"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\epsilon",
        "o_i",
        "p_i",
        "x_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-40065-5",
        "10.1007/bf00934900",
        "asequentialquadraticprogrammingmethodfornonlinearprogrammingproblems",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/bf00934900",
        "https://link.springer.com/book/10.1007/978-0-387-40065-5",
        "nocedaljorge",
        "numericaloptimization",
        "powellm.j.d.",
        "title",
        "url",
        "wrightstephenj.",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-0-387-40065-5",
        "10.1017/cbo9780511804441",
        "introductiontooperationsresearch"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.2139/ssrn.1107114",
        "authors",
        "buchdahlj.",
        "doi",
        "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1107114",
        "https://www.amazon.com/double-edge-football-betting-joseph-buchdahl/dp/095513280x",
        "optimalbookmaking",
        "ottavianim.sørensenp.n.",
        "themathematicsofbookmaking",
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
      "qwen/qwen3.7-flash": "Converges to $x^* = [1, 1]^T$ with $f(x^*)=2$ and $\\lambda^*=2$.",
      "google/gemini-2.5-flash": "The minimum value of $f(x_1, x_2)$ is -27, occurring at the point $(x_1, x_2) = (7,3)$. This is the optimal solution.",
      "deepseek/deepseek-r1-0528": "Odds: Home 1.48, Draw 3.61, Away 7.89; Sum 1/x_i = 1.08 confirms 8% overround."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


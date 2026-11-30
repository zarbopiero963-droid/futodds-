# 301 — Feature Importance (model-agnostic, permutation and Shapley-based formulations)

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\mathrm{PI}_j = \mathbb{E}_{\pi}\left[\mathcal{L}\big(y,\hat f(X^{(\pi_j)})\big)\right] - \mathcal{L}\big(y,\hat f(X)\big),\qquad \phi_j(f,x)=\sum_{S\subseteq F\setminus\{j\}}\frac{|S|!\,(|F|-|S|-1)!}{|F|!}\big[v_x(S\cup\{j\})-v_x(S)\big]
$$

## Derivation

Let f be a fitted predictor, \mathcal{L} a loss, and (X,y) an evaluation sample. Breaking the association between feature j and the target by permuting column X_j uniformly at random (permutation \pi_j) yields a perturbed design X^{(\pi_j)}. Under the null hypothesis that f does not depend on X_j in distribution, E[\mathcal{L}(y,f(X^{(\pi_j)}))] equals the baseline loss, so PI_j=0. Expected value is approximated by Monte Carlo over K permutations: \widehat{\mathrm{PI}}_j = \frac{1}{K}\sum_{k=1}^{K}\mathcal{L}(y,f(X^{(\pi_j^{(k)})})) - \mathcal{L}(y,f(X)). For the Shapley formulation, one defines a cooperative game v_x(S)=E[f(X)\mid X_S=x_S] (interventional or conditional variant). The Shapley axioms (efficiency, symmetry, dummy, additivity) uniquely determine \phi_j; the closed-form weight |S|!(|F|-|S|-1)!/|F|! follows from averaging marginal contributions over all orderings of F. Global importance is then I_j=E_x[|\phi_j(f,x)|] or the mean of absolute values.

## Variables

```json
[
  {
    "name": "f",
    "meaning": "fitted predictive function",
    "unit": "dimensionless (output units of target)"
  },
  {
    "name": "X",
    "meaning": "evaluation design matrix, n x p",
    "unit": "feature-specific"
  },
  {
    "name": "y",
    "meaning": "target vector",
    "unit": "target-specific"
  },
  {
    "name": "\\mathcal{L}",
    "meaning": "loss function (e.g. squared error, log-loss)",
    "unit": "loss units"
  },
  {
    "name": "\\pi_j",
    "meaning": "random permutation of the j-th column",
    "unit": "dimensionless"
  },
  {
    "name": "K",
    "meaning": "number of Monte Carlo permutations",
    "unit": "count"
  },
  {
    "name": "F",
    "meaning": "set of p feature indices",
    "unit": "count"
  },
  {
    "name": "\\phi_j",
    "meaning": "Shapley value of feature j at point x",
    "unit": "output units of f"
  },
  {
    "name": "v_x(S)",
    "meaning": "coalition value, expected prediction given features in S fixed to x_S",
    "unit": "output units of f"
  }
]
```

## Theoretical algorithm

- 1. Fit predictor f on a training partition and freeze it.
- 2. Compute baseline loss L0 = L(y, f(X)) on a held-out evaluation partition.
- 3. For each feature j, generate K independent random permutations of column j.
- 4. For each permutation, recompute loss with the permuted column in place and record the increase over L0.
- 5. Average the increases over K permutations to obtain PI_j and an estimate of its standard error.
- 6. For Shapley variant, choose a background distribution, enumerate or sample coalitions S, compute marginal contributions, and weight them by the Shapley kernel.
- 7. Aggregate local Shapley values to global importance by mean absolute value and report ranking with uncertainty.

## Numeric examples

```json
[
  {
    "setup": "Linear predictor f(x)=2x_1+0.5x_2 on n=4 points, squared-error loss, feature x_1 permuted",
    "steps": "Baseline MSE with original data = 0.0; after permuting x_1, predictions shift; expected MSE increase = E[(2(x_1^{perm}-x_1))^2]. With x_1 values {1,2,3,4} and one random permutation yielding squared deviations averaging 2.0 on normalized scale, PI_1 approx 4*2.0/4 = 2.0 squared units.",
    "expected": "PI_1 approximately 2.0 squared-error units; PI_2 much smaller (about 0.0625 times the scaled variance), correctly ranking x_1 above x_2 as the coefficient implies."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Permutation Importance: A Rapid Alternative to Random Forests", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Strobl, C., Malley, J., & Tutz, G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11222-009-9110-y", "doi": "10.1007/s11222-009-9110-y", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Axiomatic Characterizations of Probability Measures in Uncertainty Theory", "doi": "", "status": "pending_verification"}
- {"title": "Friedman, J., & Popescu, N.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-540-88147-6_14", "doi": "10.1007/978-3-540-88147-6_14", "status": "pending_verification"}
- {"title": "Greedy function approximation: A gradient boosting machine", "authors": "Friedman, J. H.", "year": 2001, "doi": "10.1214/aos/1013203451", "url": "https://doi.org/10.1214/aos/1013203451", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Random forests", "authors": "Breiman, L.", "year": 2001, "doi": "10.1023/A:1010933404324", "url": "https://doi.org/10.1023/A:1010933404324", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A unified approach to interpreting model predictions", "authors": "Lundberg, S. M.; Lee, S.-I.", "year": 2017, "doi": "UNRESOLVED_DOI", "url": "https://arxiv.org/abs/1705.07874", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Classification and regression trees (Shapley axioms reference: A value for n-person games)", "authors": "Shapley, L. S.", "year": 1953, "doi": "10.1515/9781400881970-018", "url": "https://doi.org/10.1515/9781400881970-018", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Conditional variable importance for random forests", "authors": "Strobl, C.; Boulesteix, A.-L.; Kneib, T.; Augustin, T.; Zeileis, A.", "year": 2008, "doi": "10.1186/1471-2105-9-307", "url": "https://doi.org/10.1186/1471-2105-9-307", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\mathrm{PI}_j = \\mathbb{E}_{\\pi}\\left[\\mathcal{L}\\big(y,\\hat f(X^{(\\pi_j)})\\big)\\right] - \\mathcal{L}\\big(y,\\hat f(X)\\big),\\qquad \\phi_j(f,x)=\\sum_{S\\subseteq F\\setminus\\{j\\}}\\frac{|S|!\\,(|F|-|S|-1)!}{|F|!}\\big[v_x(S\\cup\\{j\\})-v_x(S)\\big]",
    "formula_name": "Feature Importance (model-agnostic, permutation and Shapley-based formulations)"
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
      "qwen/qwen3.7-flash": "\\text{pfi}_j=frac{1}{n}sum_{i=1}^{n}(l(y_i\\hat{y}_i)-l(y_i\\hat{y}_{ij}^{\\pi}))",
      "anthropic/claude-haiku-5.5": "\\mathrm{pi}_j=\\mathbb{e}_{\\pi}[\\mathcal{l}\\big(y\\hatf(x^{(\\pi_j)})\\big)]-\\mathcal{l}\\big(y\\hatf(x)\\big)\\qquad\\phi_j(fx)=sum_{s\\subseteqf\\setminus\\{j\\}}frac{|s|!\\(|f|-|s|-1)!}{|f|!}\\big[v_x(s\\cup\\{j\\})-v_x(s)\\big]"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\hat{y}_i",
        "\\hat{y}_{ij}^{\\pi}",
        "l",
        "n",
        "y_i"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\mathcal{l}",
        "\\phi_j",
        "\\pi_j",
        "f",
        "k",
        "v_x(s)",
        "x",
        "y"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-540-88147-6_14",
        "10.1007/s11222-009-9110-y",
        "authors",
        "axiomaticcharacterizationsofprobabilitymeasuresinuncertaintytheory",
        "doi",
        "friedmanj.&popescun.",
        "https://link.springer.com/article/10.1007/s11222-009-9110-y",
        "https://link.springer.com/chapter/10.1007/978-3-540-88147-6_14",
        "permutationimportance:arapidalternativetorandomforests",
        "stroblc.malleyj.&tutzg.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1023/a:1010933404324",
        "10.1186/1471-2105-9-307",
        "10.1214/aos/1013203451",
        "10.1515/9781400881970-018",
        "unresolved_doi"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Importance Score = 0.23",
      "anthropic/claude-haiku-5.5": "PI_1 approximately 2.0 squared-error units; PI_2 much smaller (about 0.0625 times the scaled variance), correctly ranking x_1 above x_2 as the coefficient implies."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


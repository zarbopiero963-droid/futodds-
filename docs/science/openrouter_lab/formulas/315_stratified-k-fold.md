# 315 — Stratified K-Fold Cross-Validation

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\pi_c^{(k)} = \frac{|\{i\in\mathcal{V}_k: y_i=c\}|}{|\mathcal{V}_k|}\;\approx\;\pi_c=\frac{|\{i: y_i=c\}|}{n}\quad\forall\,k,c
$$

## Derivation

Let classes c\in\{1,\dots,C\} have population proportions \pi_c. Stratification constructs folds such that the within-fold class proportions match the global ones. For a fold of size m_k=|\mathcal{V}_k|, the expected count of class c is m_k\pi_c; sampling without replacement within strata gives a hypergeometric count N_{kc}\sim\mathrm{Hypergeom}(n,\,n_c,\,m_k), with E[N_{kc}]=m_k\pi_c and Var(N_{kc}) = m_k\pi_c(1-\pi_c)\frac{n-m_k}{n-1}. Stratification therefore reduces the between-fold variance of class composition relative to simple random partitioning, which is the reason the estimator's fold-to-fold variance is reduced when the loss is class-dependent.

## Variables

```json
[
  {
    "name": "C",
    "meaning": "number of classes",
    "unit": "dimensionless count"
  },
  {
    "name": "n_c",
    "meaning": "number of observations in class c",
    "unit": "count"
  },
  {
    "name": "\\pi_c",
    "meaning": "global class proportion",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "N_{kc}",
    "meaning": "count of class c in fold k",
    "unit": "count"
  },
  {
    "name": "m_k",
    "meaning": "size of fold k",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Compute global class proportions \pi_c from all labels.
- 2. Partition each class-c subset into K sub-groups of size as close as possible to n_c/K.
- 3. Assign sub-group j of every class to fold j, so each fold inherits proportions close to \pi_c.
- 4. Proceed with the standard K-fold loop of Slot 314 on these stratified folds.
- 5. Verify, for diagnostics, that |\pi_c^{(k)}-\pi_c| is small for all k, c.

## Numeric examples

```json
[
  {
    "setup": "n=100, K=5, classes: n_1=30, n_2=70, so \\pi_1=0.30, \\pi_2=0.70.",
    "steps": "Each fold of size 20 should contain 6 of class 1 and 14 of class 2 (20·0.30=6, 20·0.70=14). Stratified assignment gives exactly these counts in each fold.",
    "expected": "All five folds have class-1 proportion 0.30 exactly; hypergeometric variance of N_{k1} is 0 under exact stratification, versus ≈ 20·0.3·0.7·(80/99) ≈ 3.39 under simple random partitioning."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Scikit-learn: Machine Learning in Python", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pedregosa, F., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.1201.0490", "doi": "10.48550/arXiv.1201.0490", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1201.0490", "doi": "", "status": "pending_verification"}
- {"title": "On the stratification of multi-label data", "doi": "", "status": "pending_verification"}
- {"title": "Sechidis, Tsoumakas, Vlahavas", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-23808-6_10", "doi": "10.1007/978-3-642-23808-6_10", "status": "pending_verification"}
- {"title": "Cross-validation: what does it estimate and how well does it do it?", "doi": "", "status": "pending_verification"}
- {"title": "Bates, Hastie, Tibshirani", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.2023.2197686", "doi": "10.1080/01621459.2023.2197686", "status": "pending_verification"}
- {"title": "A study of cross-validation and bootstrap for accuracy estimation and model selection", "doi": "", "status": "pending_verification"}
- {"title": "Kohavi", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "https://www.ijcai.org/Proceedings/95-2/Papers/016.pdf", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\pi_c^{(k)} = \\frac{|\\{i\\in\\mathcal{V}_k: y_i=c\\}|}{|\\mathcal{V}_k|}\\;\\approx\\;\\pi_c=\\frac{|\\{i: y_i=c\\}|}{n}\\quad\\forall\\,k,c",
    "formula_name": "Stratified K-Fold Cross-Validation"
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
      "qwen/qwen3.7-flash": "\\text{stratificationconstraint}:\\forallk\\in\\{1..k\\}\\forallc\\in\\mathcal{c}frac{|s_k\\capc_c|}{|s_k|}\\approxfrac{|\\mathcal{d}\\capc_c|}{|\\mathcal{d}|}",
      "anthropic/claude-haiku-5.5": "\\pi_c^{(k)}=frac{|\\{i\\in\\mathcal{v}_k:y_i=c\\}|}{|\\mathcal{v}_k|}\\\\approx\\\\pi_c=frac{|\\{i:y_i=c\\}|}{n}\\quad\\forall\\kc"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$c_c$",
        "$n_c$",
        "$n_{ck}$",
        "$s_k$"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\pi_c",
        "c",
        "m_k",
        "n_c",
        "n_{kc}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.48550/arxiv.1201.0490",
        "authors",
        "doi",
        "https://arxiv.org/abs/1201.0490",
        "pedregosaf.etal.",
        "scikit-learn:machinelearninginpython",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-3-642-23808-6_10",
        "10.1080/01621459.2023.2197686",
        "astudyofcross-validationandbootstrapforaccuracyestimationandmodelselection",
        "authors",
        "bateshastietibshirani",
        "cross-validation:whatdoesitestimateandhowwelldoesitdoit?",
        "doi",
        "https://doi.org/10.1007/978-3-642-23808-6_10",
        "https://doi.org/10.1080/01621459.2023.2197686",
        "https://www.ijcai.org/proceedings/95-2/papers/016.pdf",
        "kohavi",
        "onthestratificationofmulti-labeldata",
        "sechidistsoumakasvlahavas",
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
      "qwen/qwen3.7-flash": "Folds 1 and 2 contain minority class B. Other folds do not. This is the best possible approximation given constraints.",
      "anthropic/claude-haiku-5.5": "All five folds have class-1 proportion 0.30 exactly; hypergeometric variance of N_{k1} is 0 under exact stratification, versus ≈ 20·0.3·0.7·(80/99) ≈ 3.39 under simple random partitioning."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


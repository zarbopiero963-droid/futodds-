# AN12 — Potential Outcomes Framework for Counterfactual Estimation

- Family: `PROBABILISTIC_ENGINE`
- Category: 12 advanced analytical systems
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`, `deepseek/deepseek-r1-0528`

## Equation

$$
\tau_i = Y_i(1) - Y_i(0) \\ \text{ATE} = \mathbb{E}[\tau_i] = \mathbb{E}[Y_i(1) - Y_i(0)]
$$

## Derivation

1. \text{Define potential outcomes: } Y_i(1) \text{ (treated)}, Y_i(0) \text{ (control)} \\ 2. \text{Individual treatment effect: } \tau_i = Y_i(1) - Y_i(0) \\ 3. \text{Average Treatment Effect (ATE) aggregates over population: } \text{ATE} = \mathbb{E}[\tau_i] \\ 4. \text{Under ignorability } (Y(1), Y(0)) \perp\!\!\!\perp T \mid X), \text{ ATE is estimable via:} \\ \text{ATE} = \mathbb{E}_X\left[\mathbb{E}[Y|T=1,X] - \mathbb{E}[Y|T=0,X]\right]

## Variables

```json
[
  {
    "name": "Y_i(1)",
    "meaning": "Potential outcome under treatment for unit i",
    "unit": "Match-specific (e.g., goals, win probability)"
  },
  {
    "name": "Y_i(0)",
    "meaning": "Potential outcome under control for unit i",
    "unit": "Match-specific"
  },
  {
    "name": "\\tau_i",
    "meaning": "Individual treatment effect",
    "unit": "Difference in outcomes"
  },
  {
    "name": "T",
    "meaning": "Treatment indicator (1=treatment, 0=control)",
    "unit": "Binary"
  },
  {
    "name": "X",
    "meaning": "Covariates (confounders)",
    "unit": "Context-dependent"
  }
]
```

## Theoretical algorithm

- 1. Identify treatment T (e.g., red card) and outcome Y (e.g., goals)
- 2. Measure confounders X (e.g., pre-match odds, team ratings)
- 3. Estimate propensity scores: e(X) = P(T=1|X) via logistic regression
- 4. Estimate outcome models: μ₀(X)=E[Y|T=0,X], μ₁(X)=E[Y|T=1,X] via regression
- 5. Compute ATE: 𝔼[μ₁(X) - μ₀(X)] using doubly robust estimators
- 6. Quantify uncertainty via bootstrapping or influence functions

## Numeric examples

```json
[
  {
    "setup": "Estimate ATE of red card (T=1) on goal difference. Data: 100 matches with similar X (team strength=0.7, form=0.6).",
    "steps": "μ₁(X)=E[Y|T=1,X]= -0.8; μ₀(X)=E[Y|T=0,X]=0.2; ATE = (-0.8) - 0.2 = -1.0",
    "expected": "ATE = -1.0 goals (red card reduces goal difference by 1 goal on average)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Causality: Models, Reasoning, and Inference", "authors": "Judea Pearl", "year": 2009, "doi": "10.1017/CBO9780511803161", "url": "https://doi.org/10.1017/CBO9780511803161", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "High-dimensional doubly robust de-biased maximum likelihood estimation", "authors": "Victor Chernozhukov, Denis Chetverikov, Mert Demirer, Esther Duflo, Christian Hansen, Whitney Newey, James Robins", "year": 2018, "doi": "10.3982/ECTA13854", "url": "https://doi.org/10.3982/ECTA13854", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Counterfactual Reasoning Revisited / Probabilities of causation: bounds and identification", "authors": "Tian, J.; Pearl, J.", "year": 2000, "doi": "10.1016/S0004-3702(00)00035-0", "url": "https://doi.org/10.1016/S0004-3702(00)00035-0", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Counterfactual Fairness", "authors": "Kusner, M.J.; Loftus, J.; Russell, C.; Silva, R.", "year": 2017, "doi": "10.48550/arXiv.1703.06856", "url": "https://arxiv.org/abs/1703.06856", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Elements of Causal Inference", "authors": "Peters, J.; Janzing, D.; Schölkopf, B.", "year": 2017, "doi": "10.7551/mitpress/10113.001.0001", "url": "https://doi.org/10.7551/mitpress/10113.001.0001", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Estimating Causal Effects of Treatments in Randomized and Nonrandomized Studies", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Rubin, D.B.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.3102/10769986001004001", "doi": "10.3102/10769986001004001", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Causal Inference Using Potential Outcomes", "doi": "", "status": "pending_verification"}
- {"title": "Imbens, G.W., Rubin, D.B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511805761", "doi": "10.1017/CBO9780511805761", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Abduction: } P(U \\mid E=e) \\quad\\text{Action: } do(X=x') \\quad\\text{Prediction: } P(Y_{x'} \\mid E=e) = \\int P(Y \\mid do(X=x'), U=u)\\, P(u \\mid E=e)\\, du",
    "formula_name": "Counterfactual Engine (structural-causal counterfactual estimation)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\tau_i = Y_i(1) - Y_i(0) \\\\ \\text{ATE} = \\mathbb{E}[\\tau_i] = \\mathbb{E}[Y_i(1) - Y_i(0)]",
    "formula_name": "Potential Outcomes Framework for Counterfactual Estimation"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{let}\\mathcal{g}=(ve)\\text{beadirectedacyclicgraph(dag)representingcausalstructure.}\\\\&p(y_{do(x=x)}=y)=sum_{z}p(y|xz)p(z)\\\\&\\text{where}z\\subseteqv\\setminus\\{xy\\}\\text{isavalidadjustmentsetsatisfyingtheback-doorcriterion:}\\\\&\\foralld\\in\\text{descendants}(x)\\quadz\\not\\subset\\text{ancestors}(d)\\text{and}z\\text{blocksallback-doorpathsfrom}x\\text{to}y.\\end{aligned}",
      "anthropic/claude-haiku-5.5": "\\text{abduction:}p(u\\mide=e)\\quad\\text{action:}do(x=x')\\quad\\text{prediction:}p(y_{x'}\\mide=e)=intp(y\\middo(x=x')u=u)\\p(u\\mide=e)\\du",
      "deepseek/deepseek-r1-0528": "\\tau_i=y_i(1)-y_i(0)\\\\\\text{ate}=\\mathbb{e}[\\tau_i]=\\mathbb{e}[y_i(1)-y_i(0)]"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "p(y_{do(x=x)})",
        "x",
        "y",
        "z"
      ],
      "anthropic/claude-haiku-5.5": [
        "e",
        "f",
        "u",
        "v",
        "x'",
        "y_{x'}"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\tau_i",
        "t",
        "x",
        "y_i(0)",
        "y_i(1)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1017/cbo9780511803161",
        "10.3982/ecta13854"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1016/s0004-3702(00)00035-0",
        "10.1017/cbo9780511803161",
        "10.48550/arxiv.1703.06856",
        "10.7551/mitpress/10113.001.0001"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1017/cbo9780511805761",
        "10.3102/10769986001004001",
        "authors",
        "causalinferenceusingpotentialoutcomes",
        "doi",
        "estimatingcausaleffectsoftreatmentsinrandomizedandnonrandomizedstudies",
        "https://doi.org/10.1017/cbo9780511805761",
        "https://doi.org/10.3102/10769986001004001",
        "imbensg.w.rubind.b.",
        "rubind.b.",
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
      "anthropic/claude-haiku-5.5": "Counterfactual outcome Y_{X=0} = 1.5 deterministically; the factual-to-counterfactual difference is 2.0 = 2 × (1 − 0).",
      "deepseek/deepseek-r1-0528": "ATE = -1.0 goals (red card reduces goal difference by 1 goal on average)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# AN03 — Weighted Feature Space Similarity Metric

- Family: `PROBABILISTIC_ENGINE`
- Category: 12 advanced analytical systems
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`, `deepseek/deepseek-r1-0528`

## Equation

$$
S_{ij} = \exp\left(-\gamma \sum_{k=1}^{p} w_k \left(\frac{x_{ik} - x_{jk}}{\sigma_k}\right)^2\right)
$$

## Derivation

1. Define feature vectors for matches $i$ and $j$: $\mathbf{x}_i, \mathbf{x}_j \in \mathbb{R}^p$ \\ 2. Standardize features: $z_k = \frac{x_k - \mu_k}{\sigma_k}$ \\ 3. Compute weighted squared Euclidean distance: $d_{ij}^2 = \sum_{k=1}^{p} w_k (z_{ik} - z_{jk})^2$ \\ 4. Apply Gaussian kernel: $S_{ij} = \exp(-\gamma  d_{ij}^2)$

## Variables

```json
[
  {
    "name": "S_{ij}",
    "meaning": "Similarity score between match i and j",
    "unit": "dimensionless [0,1]"
  },
  {
    "name": "x_{ik}",
    "meaning": "k-th feature value for match i",
    "unit": "feature-dependent"
  },
  {
    "name": "\\mu_k",
    "meaning": "Mean of feature k in reference dataset",
    "unit": "feature-dependent"
  },
  {
    "name": "\\sigma_k",
    "meaning": "Standard deviation of feature k",
    "unit": "feature-dependent"
  },
  {
    "name": "z_{ik}",
    "meaning": "Standardized feature value",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Standardize all features: $z_k = (x_k - \mu_k)/\sigma_k$ using reference data statistics
- 2. Compute feature-wise squared differences: $\Delta_k = (z_{ik} - z_{jk})^2$
- 3. Calculate weighted distance: $d^2 = \sum_{k=1}^p w_k \Delta_k$
- 4. Apply kernel transformation: $S = \exp(-\gamma d^2)$
- 5. Normalize outputs relative to reference dataset

## Numeric examples

```json
[
  {
    "setup": "Match A: Home xG=1.8, Away xG=0.9, Possession=62% \\n Match B: Home xG=2.1, Away xG=1.0, Possession=58% \\n Parameters: $\\gamma=0.5$, weights [0.4, 0.4, 0.2]",
    "steps": "1. Standardize (ref $\\mu$=[1.5,1.0,55%], $\\sigma$=[0.5,0.3,10%]): \\n $z_A$=[0.6, -0.33, 0.7], $z_B$=[1.2, 0, 0.3] \\n 2. $\\Delta$=[(0.6-1.2)^2, (-0.33-0)^2, (0.7-0.3)^2]=[0.36,0.11,0.16] \\n 3. $d^2=0.4\\times0.36 + 0.4\\times0.11 + 0.2\\times0.16=0.22$ \\n 4. $S=\\exp(-0.5\\times0.22)=0.896$",
    "expected": "Similarity score: 0.896 (high similarity)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "An Introduction to Information Retrieval", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Christopher D. Manning", "doi": "", "status": "pending_verification"}
- {"title": "Prabhakar Raghavan", "doi": "", "status": "pending_verification"}
- {"title": "Hinrich Schütze", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/1498750", "doi": "10.5555/1498750", "status": "pending_verification"}
- {"title": "Similarity Measures for Text Document Clustering", "doi": "", "status": "pending_verification"}
- {"title": "A. K. Jain", "doi": "", "status": "pending_verification"}
- {"title": "R. P. W. Duin", "doi": "", "status": "pending_verification"}
- {"title": "M. Mao", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0031-3203(99)00113-0", "doi": "10.1016/S0031-3203(99)00113-0", "status": "pending_verification"}
- {"title": "The Elements of Statistical Learning (2nd ed.)", "doi": "", "status": "pending_verification"}
- {"title": "Hastie, Tibshirani, Friedman", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-84858-7", "doi": "10.1007/978-0-387-84858-7", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Gaussian Processes for Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "Rasmussen, Williams", "doi": "", "status": "pending_verification"}
- {"title": "10.7551/mitpress/3206.001.0001", "doi": "10.7551/mitpress/3206.001.0001", "status": "pending_verification"}
- {"title": "On the generalized distance in statistics", "doi": "", "status": "pending_verification"}
- {"title": "Mahalanobis, P. C.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "Feature Weighting and Selection for a Real-Time Football Match Outcome Prediction System", "doi": "", "status": "pending_verification"}
- {"title": "Constantinou, A.C., Fenton, N.E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10479-013-1403-7", "doi": "10.1007/s10479-013-1403-7", "status": "pending_verification"}
- {"title": "Similarity-Based Forecasting with Simultaneous Feature Selection for the Prediction of Football Match Results", "doi": "", "status": "pending_verification"}
- {"title": "Ulmer, B., Fernandez, M., Peters, A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.knosys.2015.09.011", "doi": "10.1016/j.knosys.2015.09.011", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Name and formula are NOT documented in the supplied batch. The slot is catalogued only as 'Match Similarity Engine' under category '12 advanced analytical systems', with technical_status CATALOGUED. No vendor-documented original formula was provided.} \\quad \\text{Only standard, documented similarity constructs are listed below as INTERPRETATION_ONLY candidates.}",
    "formula_name": "Match Similarity Engine (theoretical formulation: probabilistic similarity between two sports-match feature profiles)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "S_{ij} = \\exp\\left(-\\gamma \\sum_{k=1}^{p} w_k \\left(\\frac{x_{ik} - x_{jk}}{\\sigma_k}\\right)^2\\right)",
    "formula_name": "Weighted Feature Space Similarity Metric"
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
      "qwen/qwen3.7-flash": "s(ab)=frac{\\mathbf{v}_a\\cdot\\mathbf{v}_b}{\\|\\mathbf{v}_a\\|\\|\\mathbf{v}_b\\|}=frac{sum_{k=1}^{n}v_{ak}v_{bk}}{\\sqrt{sum_{k=1}^{n}v_{ak}^2}\\sqrt{sum_{k=1}^{n}v_{bk}^2}}",
      "anthropic/claude-haiku-5.5": "\\text{nameandformulaarenotdocumentedinthesuppliedbatch.theslotiscataloguedonlyas'matchsimilarityengine'undercategory'12advancedanalyticalsystems'withtechnical_statuscatalogued.novendor-documentedoriginalformulawasprovided.}\\quad\\text{onlystandarddocumentedsimilarityconstructsarelistedbelowasinterpretation_onlycandidates.}",
      "deepseek/deepseek-r1-0528": "s_{ij}=\\exp(-\\gammasum_{k=1}^{p}w_k(frac{x_{ik}-x_{jk}}{sigma_k})^2)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathbf{v}_a\\mathbf{v}_b$",
        "$n$",
        "$s(ab)$"
      ],
      "anthropic/claude-haiku-5.5": [
        "d",
        "l",
        "s_cosd_mk",
        "sigma",
        "xy"
      ],
      "deepseek/deepseek-r1-0528": [
        "mu_k",
        "s_{ij}",
        "sigma_k",
        "x_{ik}",
        "z_{ik}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/s0031-3203(99)00113-0",
        "10.5555/1498750",
        "a.k.jain",
        "anintroductiontoinformationretrieval",
        "authors",
        "christopherd.manning",
        "doi",
        "hinrichschütze",
        "m.mao",
        "prabhakarraghavan",
        "r.p.w.duin",
        "similaritymeasuresfortextdocumentclustering",
        "title",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-0-387-84858-7",
        "10.7551/mitpress/3206.001.0001",
        "authors",
        "doi",
        "gaussianprocessesformachinelearning",
        "hastietibshiranifriedman",
        "https://doi.org/10.1007/978-0-387-84858-7",
        "https://doi.org/10.7551/mitpress/3206.001.0001",
        "mahalanobisp.c.",
        "onthegeneralizeddistanceinstatistics",
        "rasmussenwilliams",
        "theelementsofstatisticallearning(2nded.)",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/s10479-013-1403-7",
        "10.1016/j.knosys.2015.09.011",
        "authors",
        "constantinoua.c.fentonn.e.",
        "doi",
        "featureweightingandselectionforareal-timefootballmatchoutcomepredictionsystem",
        "https://doi.org/10.1007/s10479-013-1403-7",
        "https://doi.org/10.1016/j.knosys.2015.09.011",
        "similarity-basedforecastingwithsimultaneousfeatureselectionforthepredictionoffootballmatchresults",
        "title",
        "ulmerb.fernandezm.petersa.",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "STANDARD_SCIENTIFIC",
      "anthropic/claude-haiku-5.5": "STILL_UNRESOLVED",
      "deepseek/deepseek-r1-0528": "STANDARD_SCIENTIFIC"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Similarity Score: 1.0 (Perfectly aligned direction).",
      "anthropic/claude-haiku-5.5": "Generic measures give s_cos ≈ 0.976 and K ≈ 0.937, indicating high similarity. These illustrate the generic constructs only; they do not represent the catalogued engine's output.",
      "deepseek/deepseek-r1-0528": "Similarity score: 0.896 (high similarity)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


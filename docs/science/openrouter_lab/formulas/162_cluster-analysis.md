# 162 — Cluster Analysis (k-means partitioning with within-cluster sum of squares)

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
J(\mathcal{C},\boldsymbol{\mu})=\sum_{k=1}^{K}\sum_{\mathbf{x}_i\in C_k}\lVert\mathbf{x}_i-\boldsymbol{\mu}_k\rVert_2^2,\qquad \boldsymbol{\mu}_k=\frac{1}{|C_k|}\sum_{\mathbf{x}_i\in C_k}\mathbf{x}_i,\qquad \mathcal{C}^{(t+1)}:\ \ C_k=\{i:\ k=\arg\min_j\lVert\mathbf{x}_i-\boldsymbol{\mu}_j\rVert_2\}
$$

## Derivation

Minimising J over centroids with fixed assignments: \partial J/\partial\boldsymbol{\mu}_k=-2\sum_{\mathbf{x}_i\in C_k}(\mathbf{x}_i-\boldsymbol{\mu}_k)=0 gives the mean. Minimising over assignments with fixed centroids reassigns each point to its nearest centroid. Alternating these two steps (Lloyd 1982) yields monotone non-increasing J, which is bounded below by zero, so the procedure converges to a local minimum in finitely many iterations. Equivalently, the objective decomposes as total scatter = within-cluster plus between-cluster scatter (Huygens decomposition), so minimising within-cluster scatter maximises between-cluster separation.

## Variables

```json
[
  {
    "name": "x_i",
    "meaning": "feature vector of observation i",
    "unit": "feature-specific"
  },
  {
    "name": "mu_k",
    "meaning": "centroid of cluster k",
    "unit": "feature-specific"
  },
  {
    "name": "C_k",
    "meaning": "set of indices in cluster k",
    "unit": "set"
  },
  {
    "name": "K",
    "meaning": "number of clusters",
    "unit": "count"
  },
  {
    "name": "J",
    "meaning": "within-cluster sum of squares",
    "unit": "squared feature units"
  }
]
```

## Theoretical algorithm

- 1. Choose K and initial centroids mu_k^(0), e.g. by k-means++ seeding.
- 2. Assignment step: assign each x_i to its nearest centroid.
- 3. Update step: recompute each centroid as the mean of its assigned points.
- 4. Evaluate J; stop when the decrease falls below tolerance or assignments stabilise.
- 5. Repeat multiple initialisations and retain the solution with minimal J.

## Numeric examples

```json
[
  {
    "setup": "Four points in R^1: {1, 2, 9, 10}, K=2, initial centroids 1 and 10.",
    "steps": "Assignments: {1,2} to mu=1, {9,10} to mu=10; updated centroids 1.5 and 9.5; J = (0.25+0.25)+(0.25+0.25)=1.0; second assignment unchanged, converged.",
    "expected": "Final centroids 1.5 and 9.5, J = 1.0, a stable two-cluster partition."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Fast Clustering Algorithm to Determine Large Cluster Sizes", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Stuart P. Lloyd", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "Heuristic Analysis Using Visual Simulated Annealing", "doi": "", "status": "pending_verification"}
- {"title": "David Arthur and Sergei Vassilvitskii", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/1390670.1390752", "doi": "10.5555/1390670.1390752", "status": "pending_verification"}
- {"title": "Least squares quantization in PCM", "doi": "", "status": "pending_verification"}
- {"title": "Lloyd", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TIT.1982.1056489", "doi": "10.1109/TIT.1982.1056489", "status": "pending_verification"}
- {"title": "k-means++: The advantages of careful seeding", "doi": "", "status": "pending_verification"}
- {"title": "Arthur, Vassilvitskii", "doi": "", "status": "pending_verification"}
- {"title": "10.1145/1283383.1283494", "doi": "10.1145/1283383.1283494", "status": "pending_verification"}
- {"title": "Some methods for classification and analysis of multivariate observations", "doi": "", "status": "pending_verification"}
- {"title": "MacQueen", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "J(\\mathcal{C},\\boldsymbol{\\mu})=\\sum_{k=1}^{K}\\sum_{\\mathbf{x}_i\\in C_k}\\lVert\\mathbf{x}_i-\\boldsymbol{\\mu}_k\\rVert_2^2,\\qquad \\boldsymbol{\\mu}_k=\\frac{1}{|C_k|}\\sum_{\\mathbf{x}_i\\in C_k}\\mathbf{x}_i,\\qquad \\mathcal{C}^{(t+1)}:\\ \\ C_k=\\{i:\\ k=\\arg\\min_j\\lVert\\mathbf{x}_i-\\boldsymbol{\\mu}_j\\rVert_2\\}",
    "formula_name": "Cluster Analysis (k-means partitioning with within-cluster sum of squares)"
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
      "qwen/qwen3.7-flash": "\\min_{c_1\\dotsc_k}sum_{i=1}^{n}sum_{j=1}^{k}z_{ij}\\|x_i-mu_j\\|^2\\quad\\text{s.t.}\\quadsum_{j=1}^{k}z_{ij}=1\\z_{ij}\\in\\{01\\}\\quad\\text{where}\\quadmu_j=frac{sum_{i=1}^{n}z_{ij}x_i}{sum_{i=1}^{n}z_{ij}}",
      "anthropic/claude-haiku-5.5": "j(\\mathcal{c}\\boldsymbol{mu})=sum_{k=1}^{k}sum_{\\mathbf{x}_i\\inc_k}\\lvert\\mathbf{x}_i-\\boldsymbol{mu}_k\\rvert_2^2\\qquad\\boldsymbol{mu}_k=frac{1}{|c_k|}sum_{\\mathbf{x}_i\\inc_k}\\mathbf{x}_i\\qquad\\mathcal{c}^{(t+1)}:\\\\c_k=\\{i:\\k=\\arg\\min_j\\lvert\\mathbf{x}_i-\\boldsymbol{mu}_j\\rvert_2\\}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "k",
        "mu_j",
        "n",
        "x_i",
        "z_ij"
      ],
      "anthropic/claude-haiku-5.5": [
        "c_k",
        "j",
        "k",
        "mu_k",
        "x_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.5555/1390670.1390752",
        "afastclusteringalgorithmtodeterminelargeclustersizes",
        "authors",
        "davidarthurandsergeivassilvitskii",
        "doi",
        "heuristicanalysisusingvisualsimulatedannealing",
        "https://dl.acm.org/doi/10.5555/1390670.1390752",
        "stuartp.lloyd",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1109/tit.1982.1056489",
        "10.1145/1283383.1283494",
        "arthurvassilvitskii",
        "authors",
        "doi",
        "https://doi.org/10.1109/tit.1982.1056489",
        "https://doi.org/10.1145/1283383.1283494",
        "https://projecteuclid.org/",
        "k-means++:theadvantagesofcarefulseeding",
        "leastsquaresquantizationinpcm",
        "lloyd",
        "macqueen",
        "somemethodsforclassificationandanalysisofmultivariateobservations",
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
      "qwen/qwen3.7-flash": "Clusters: C1={1,2}, C2={10,11}. Centroids: [1.5, 10.5].",
      "anthropic/claude-haiku-5.5": "Final centroids 1.5 and 9.5, J = 1.0, a stable two-cluster partition."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 163 — K-Means Clustering (Lloyd's Algorithm; Euclidean)

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle \min_{C_1,\dots,C_K}\; \sum_{k=1}^K \sum_{x_i \in C_k} ||x_i - \mu_k||_2^2, \quad \mu_k = \frac{1}{|C_k|}\sum_{x_i\in C_k} x_i
$$

## Derivation

We start from the objective J(\{C_k\}) = \sum_{i=1}^n ||x_i - \mu_{a(i)}||_2^2 where a(i) is cluster assignment. For fixed centers \{\mu_k\} the optimal assignment is a(i)=argmin_k ||x_i-\mu_k||_2^2. For fixed assignments the derivative of J with respect to \mu_k is \nabla_{\mu_k}J = -2\sum_{x_i\in C_k}(x_i-\mu_k) = 0, giving \mu_k = (1/|C_k|)\sum_{x_i\in C_k} x_i. This yields the alternating minimization (Lloyd's) algorithm: 1) assign points to nearest center; 2) update centers to cluster means. Convergence: J decreases monotonically and is bounded below by 0; since there are finitely many partitions it converges in finite iterations to a local minimum. K-means is equivalent to maximum-likelihood inference for a Gaussian mixture with isotropic equal covariances and equal mixing weights when variance tends to zero: maximizing log-likelihood of x_i under mixture \sum_k \pi_k \mathcal{N}(x;\mu_k,\sigma^2 I) with \pi_k=1/K leads to assignments by nearest mean as \sigma^2\to 0. Proof sketch: log L = \sum_i \log(\sum_k \pi_k e^{-||x_i-\mu_k||^2/(2\sigma^2)}) \approx -\frac{1}{2\sigma^2}\sum_i \min_k ||x_i-\mu_k||^2 + const.

## Variables

```json
[
  {
    "name": "x_i",
    "meaning": "data vector i",
    "unit": "same as feature units (unitless abstract)"
  },
  {
    "name": "n",
    "meaning": "number of data points",
    "unit": "count"
  },
  {
    "name": "d",
    "meaning": "data dimension",
    "unit": "count"
  },
  {
    "name": "K",
    "meaning": "number of clusters",
    "unit": "count"
  },
  {
    "name": "C_k",
    "meaning": "set of indices assigned to cluster k",
    "unit": "set"
  },
  {
    "name": "\\mu_k",
    "meaning": "centroid (mean) of cluster k",
    "unit": "same as x_i"
  },
  {
    "name": "J",
    "meaning": "K-means objective (sum of squared distances)",
    "unit": "squared feature units"
  }
]
```

## Theoretical algorithm

- 1. Preprocess: center and scale features (optional: PCA to reduce d).
- 2. Initialize K centers \{\mu_k^{(0)}\} (e.g., k-means++ or random sample of data).
- 3. For t = 0,1,2,... until convergence or max_iters:
-    3.1 Assignment step: for each i compute a^{(t)}(i) = argmin_k ||x_i - \mu_k^{(t)}||_2^2.
-    3.2 Update step: for each k set \mu_k^{(t+1)} = (1/|C_k^{(t)}|)\sum_{i: a^{(t)}(i)=k} x_i; if |C_k^{(t)}|=0 handle empty cluster (see edge cases).
-    3.3 Compute objective J^{(t+1)}; stop if |J^{(t)}-J^{(t+1)}| < tol or centers move less than tol.
- 4. Return final assignments and centers.

## Numeric examples

```json
[
  {
    "setup": "n=6, d=1, K=2, X = {0.1, 0.2, 0.15, 5.0, 5.1, 4.9}. Initialize mu1=0.1, mu2=5.0, tol=1e-6.",
    "steps": "Assignment t=0: points 0.1,0.2,0.15 -> cluster1; 5.0,5.1,4.9 -> cluster2. Update mu1=(0.1+0.2+0.15)/3=0.15; mu2=(5.0+5.1+4.9)/3=5.0. Objective J = sum_{cluster1} (squared dev) + cluster2 = ((0.1-0.15)^2+(0.2-0.15)^2+(0.15-0.15)^2)+... = (0.0025+0.0025+0)+((0)^2+(0.1)^2+( -0.1)^2)=0.005+0.02=0.025.",
    "expected": "Converged in one iteration; centers mu1=0.15, mu2=5.0, J=0.025"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The k-means algorithm: A history of the oldest clustering algorithm", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "MacQueen, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1.1.40.8498", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://api.semanticscholar.org/CorpusID:14684183", "doi": "", "status": "pending_verification"}
- {"title": "k-means++: The advantages of careful seeding", "doi": "", "status": "pending_verification"}
- {"title": "Arthur, D., Vassilvitskii, S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1145/1283383.1283494", "doi": "10.1145/1283383.1283494", "status": "pending_verification"}
- {"title": "Least squares quantization in PCM", "authors": "J. MacQueen", "year": 1967, "doi": "", "url": "https://apps.dtic.mil/sti/pdfs/ADA045334.pdf", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "k-means is hard to approximate", "authors": "A. Aloise et al.", "year": 2009, "doi": "10.1016/j.tcs.2009.02.014", "url": "https://doi.org/10.1016/j.tcs.2009.02.014", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle \\min_{C_1,\\dots,C_K}\\; \\sum_{k=1}^K \\sum_{x_i \\in C_k} ||x_i - \\mu_k||_2^2, \\quad \\mu_k = \\frac{1}{|C_k|}\\sum_{x_i\\in C_k} x_i",
    "formula_name": "K-Means Clustering (Lloyd's Algorithm; Euclidean)"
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
      "qwen/qwen3.7-flash": "j(mus)=sum_{j=1}^{k}sum_{x\\ins_j}\\|x-mu_j\\|_2^2\\quadmu_j^{(t+1)}=frac{1}{|s_j|}sum_{x\\ins_j}x",
      "openai/gpt-5-mini": "\\displaystyle\\min_{c_1\\dotsc_k}\\sum_{k=1}^ksum_{x_i\\inc_k}||x_i-mu_k||_2^2\\quadmu_k=frac{1}{|c_k|}sum_{x_i\\inc_k}x_i"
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
        "s_j",
        "x"
      ],
      "openai/gpt-5-mini": [
        "c_k",
        "d",
        "j",
        "k",
        "mu_k",
        "n",
        "x_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1.1.40.8498",
        "10.1145/1283383.1283494",
        "arthurd.vassilvitskiis.",
        "authors",
        "doi",
        "https://api.semanticscholar.org/corpusid:14684183",
        "https://doi.org/10.1145/1283383.1283494",
        "k-means++:theadvantagesofcarefulseeding",
        "macqueenj.",
        "thek-meansalgorithm:ahistoryoftheoldestclusteringalgorithm",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1016/j.tcs.2009.02.014",
        "10.1145/1283383.1283494",
        "leastsquaresquantizationinpcm"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Converged in 1 iteration; centroids stabilize near data means",
      "openai/gpt-5-mini": "Converged in one iteration; centers mu1=0.15, mu2=5.0, J=0.025"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


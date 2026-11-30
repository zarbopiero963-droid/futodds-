# SD04 — Bayesian Optimal Experimental Design via Expected Information Gain

- Family: `SCIENTIFIC_COMPONENT`
- Category: Scientific Discovery
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\text{EIG}(\xi) = \mathbb{E}_{p(y|\xi)} \left[ \text{KL}\left( p(\theta | y, \xi) \parallel p(\theta) \right) \right] = \mathbb{E}_{p(\theta, y|\xi)} \left[ \log \frac{p(y | \theta, \xi)}{p(y | \xi)} \right]
$$

## Derivation

The Expected Information Gain (EIG) derives from Kullback-Leibler divergence properties. Starting from mutual information: \[ I(\theta; y | \xi) = \iint p(\theta, y|\xi) \log \frac{p(\theta, y|\xi)}{p(\theta)p(y|\xi)}  d\theta  dy \] Using conditional probability: \[ p(\theta, y|\xi) = p(y|\theta,\xi)p(\theta) \] and marginalization: \[ p(y|\xi) = \int p(y|\theta,\xi)p(\theta)  d\theta \] simplifies to the EIG expression.

## Variables

```json
[
  {
    "name": "\\theta",
    "meaning": "Model parameters",
    "unit": "Model-specific (e.g., dimensionless)"
  },
  {
    "name": "y",
    "meaning": "Experimental outcome",
    "unit": "Experiment-specific (e.g., meters, seconds)"
  },
  {
    "name": "\\xi",
    "meaning": "Experimental design configuration",
    "unit": "Design-specific (e.g., concentration units)"
  }
]
```

## Theoretical algorithm

- 1. Define prior distribution \( p(\theta) \) and likelihood \( p(y|\theta,\xi) \)
- 2. For candidate design \( \xi \), generate \( N \) prior samples: \( \theta_i \sim p(\theta) \)
- 3. For each \( \theta_i \), sample observation: \( y_i \sim p(y|\theta_i,\xi) \)
- 4. Estimate marginal likelihood \( p(y_i|\xi) = \frac{1}{M} \sum_{j=1}^M p(y_i|\theta_j,\xi) \) using \( M \) auxiliary samples
- 5. Compute EIG: \( \widehat{\text{EIG}}(\xi) = \frac{1}{N} \sum_{i=1}^N \log \frac{p(y_i|\theta_i,\xi)}{\widehat{p}(y_i|\xi)} \)
- 6. Optimize \( \xi \) to maximize EIG using stochastic optimization

## Numeric examples

```json
[
  {
    "setup": "Linear model: \\( y = a\\xi + \\epsilon, \\epsilon \\sim \\mathcal{N}(0,1) \\); Prior: \\( a \\sim \\mathcal{N}(0,1) \\); Design space: \\( \\xi \\in [-2,2] \\)",
    "steps": "1. Sample \\( a_i \\sim \\mathcal{N}(0,1) \\); 2. Generate \\( y_i \\sim \\mathcal{N}(a_i\\xi,1) \\); 3. Estimate \\( \\widehat{p}(y_i|\\xi) = \\frac{1}{1000} \\sum \\mathcal{N}(y_i|a_j\\xi,1) \\); 4. Compute \\( \\widehat{\\text{EIG}}(1.5) = \\frac{1}{1000} \\sum \\log \\frac{\\mathcal{N}(y_i|a_i\\cdot1.5,1)}{\\widehat{p}(y_i|1.5)} \\)",
    "expected": "EIG ≈ 0.28 at ξ=1.5 (maximum at extremes ξ=±2)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Bandit Problems and Indexing", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Vincent A. Chuang, et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/MSP.2011.942458", "doi": "10.1109/MSP.2011.942458", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "On the Complexity of Bandit Algorithm Selection", "doi": "", "status": "pending_verification"}
- {"title": "Peter Auer, Nicolò Cesa-Bianchi, Paul Fischer", "doi": "", "status": "pending_verification"}
- {"title": "10.1023/A:1013689704352", "doi": "10.1023/A:1013689704352", "status": "pending_verification"}
- {"title": "Bayesian Experimental Design and Active Learning", "authors": "Ryan P. Adams, David J.C. MacKay", "year": 2006, "doi": "10.1016/j.patrec.2006.05.002", "url": "https://doi.org/10.1016/j.patrec.2006.05.002", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Optimal Bayesian Experimental Design — a Review", "authors": "C. P. Robert, J. M. Bernardo", "year": 2001, "doi": "10.1007/978-1-4613-0123-4_6", "url": "https://doi.org/10.1007/978-1-4613-0123-4_6", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Active Learning Literature Survey", "authors": "Burr Settles", "year": 2010, "doi": "", "url": "https://burrsettles.com/pub/settles.activelearning.pdf", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Bayesian Experimental Design: A Review", "doi": "", "status": "pending_verification"}
- {"title": "Chaloner, K.; Verdinelli, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2291267", "doi": "10.2307/2291267", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2291267", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Select } a_t^* = \\arg\\max_{a \\in \\mathcal{A}_t} \\mathbb{E}_{y\\sim p(y\\mid \\theta, a)}\\Big[ U\\big( p(\\theta\\mid \\mathcal{D}_{t-1} \\cup \\{(a,y)\\}) \\big) \\Big], \\\\\\ where \\\\ p(\\theta\\mid\\mathcal{D}_{t-1}) \\propto p(\\mathcal{D}_{t-1}\\mid\\theta) p(\\theta),",
    "formula_name": "Automated Experiment Engine (Bayesian Optimal Experiment Design with Sequential Decision Rule)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\text{EIG}(\\xi) = \\mathbb{E}_{p(y|\\xi)} \\left[ \\text{KL}\\left( p(\\theta | y, \\xi) \\parallel p(\\theta) \\right) \\right] = \\mathbb{E}_{p(\\theta, y|\\xi)} \\left[ \\log \\frac{p(y | \\theta, \\xi)}{p(y | \\xi)} \\right]",
    "formula_name": "Bayesian Optimal Experimental Design via Expected Information Gain"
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
      "qwen/qwen3.7-flash": "\\hat{mu}_k(t)=frac{1}{n_k(t)}sum_{i=1}^{n_k(t)}r_{ki}\\quada_t=\\arg\\max_{k}(\\hat{mu}_k(t)+c\\sqrt{frac{\\lnt}{n_k(t)}})",
      "openai/gpt-5-mini": "\\text{select}a_t^*=\\arg\\max_{a\\in\\mathcal{a}_t}\\mathbb{e}_{y\\simp(y\\mid\\thetaa)}\\big[u\\big(p(\\theta\\mid\\mathcal{d}_{t-1}\\cup\\{(ay)\\})\\big)\\big]\\\\\\where\\\\p(\\theta\\mid\\mathcal{d}_{t-1})\\proptop(\\mathcal{d}_{t-1}\\mid\\theta)p(\\theta)",
      "deepseek/deepseek-r1-0528": "\\text{eig}(\\xi)=\\mathbb{e}_{p(y|\\xi)}[\\text{kl}(p(\\theta|y\\xi)\\parallelp(\\theta))]=\\mathbb{e}_{p(\\thetay|\\xi)}[\\logfrac{p(y|\\theta\\xi)}{p(y|\\xi)}]"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "c",
        "k",
        "n_k(t)",
        "r_{ki}",
        "t"
      ],
      "openai/gpt-5-mini": [
        "\\mathcal{a}_t",
        "\\mathcal{d}_{t-1}",
        "\\theta",
        "a",
        "a_t^*",
        "p(\\theta)",
        "p(y\\mida\\theta)",
        "t",
        "u(\\cdot)",
        "y"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\theta",
        "\\xi",
        "y"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1023/a:1013689704352",
        "10.1109/msp.2011.942458",
        "authors",
        "banditproblemsandindexing",
        "doi",
        "https://doi.org/10.1023/a:1013689704352",
        "https://doi.org/10.1109/msp.2011.942458",
        "onthecomplexityofbanditalgorithmselection",
        "peterauernicolòcesa-bianchipaulfischer",
        "title",
        "url",
        "vincenta.chuangetal.",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4613-0123-4_6",
        "10.1016/j.patrec.2006.05.002",
        "activelearningliteraturesurvey"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.2307/2291267",
        "authors",
        "bayesianexperimentaldesign:areview",
        "chalonerk.verdinellii.",
        "doi",
        "https://www.jstor.org/stable/2291267",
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
      "qwen/qwen3.7-flash": "Select Arm 1 for next trial.",
      "openai/gpt-5-mini": "Select a=2 which yields posterior variance 0.2 (precision 5).",
      "deepseek/deepseek-r1-0528": "EIG ≈ 0.28 at ξ=1.5 (maximum at extremes ξ=±2)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


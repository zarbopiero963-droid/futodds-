# SD10 — Bayesian Falsification Test

- Family: `SCIENTIFIC_COMPONENT`
- Category: Scientific Discovery
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\text{BF} = \frac{p(\mathcal{D} | H_0)}{p(\mathcal{D} | H_1)} \quad \text{where} \quad H_0: \text{Model } \mathcal{M} \text{ is adequate}
$$

## Derivation

1. \text{Define null hypothesis } H_0: \mathcal{M} \text{ is true}\\2. \text{Define alternative } H_1: \mathcal{M} \text{ is inadequate}\\3. \text{Compute marginal likelihood } p(\mathcal{D} | H_i) = \int p(\mathcal{D} | \theta_i, H_i) p(\theta_i | H_i) d\theta_i\\4. \text{Form Bayes factor BF comparing evidence for } H_0 \text{ vs } H_1

## Variables

```json
[
  {
    "name": "\\mathcal{D}",
    "meaning": "Observed dataset",
    "unit": "N samples × d features"
  },
  {
    "name": "\\theta_i",
    "meaning": "Model parameters under H_i",
    "unit": "Dimensionless"
  },
  {
    "name": "\\text{BF}",
    "meaning": "Bayes factor",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Specify H_0 (target model) and H_1 (falsifying model)
- 2. Compute marginal likelihood for H_0: p(\mathcal{D} | H_0)
- 3. Compute marginal likelihood for H_1: p(\mathcal{D} | H_1)
- 4. Calculate BF = p(\mathcal{D} | H_0) / p(\mathcal{D} | H_1)
- 5. Reject H_0 if BF < k (e.g., k=0.01 for strong evidence)

## Numeric examples

```json
[
  {
    "setup": "H_0: Linear regression, H_1: Quadratic regression, n=100, BF threshold=0.01",
    "steps": "p(\\mathcal{D}|H_0)=1.2e-5, p(\\mathcal{D}|H_1)=8.7e-4",
    "expected": "BF = (1.2e-5)/(8.7e-4) ≈ 0.0138 → Reject H_0"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Distribution-Free Theory of Nonparametric Regression", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Lei, G., Rosset, S., Tibshirani, R., & Wang, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/17-STS638", "doi": "10.1214/17-STS638", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/journals/annals-of-applied-statistics/volume-13/issue-3/A-distribution-free-theory-of-nonparametric-regression/10.1214/17-STS638.full", "doi": "10.1214/17-STS638.full", "status": "pending_verification"}
- {"title": "Conformal Prediction: A Gentle Introduction", "doi": "", "status": "pending_verification"}
- {"title": "Angelopoulos, A., & Bates, S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1162/tacl_a_00513", "doi": "10.1162/tacl_a_00513", "status": "pending_verification"}
- {"title": "https://aclanthology.org/2022.tacl-1.2.pdf", "doi": "", "status": "pending_verification"}
- {"title": "Sequential Analysis", "authors": "A. Wald", "year": 1947, "doi": "10.2307/1969187", "url": "https://doi.org/10.2307/1969187", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Optional stopping revisited: Bayes, likelihood and repeated testing", "authors": "D. Rafi, M. D. Dudley", "year": 2017, "doi": "10.1214/16-AOS1471", "url": "https://doi.org/10.1214/16-AOS1471", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Safe rules for sequential testing", "authors": "J. H. M. Janssen, et al. (e-process literature overview)", "year": 2020, "doi": "10.1214/19-STS736", "url": "https://doi.org/10.1214/19-STS736", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "E-variables: A new approach to hypothesis testing", "authors": "P. Grunwald, A. Shafer (survey elements)", "year": 2020, "doi": "10.1093/biomet/asaa017", "url": "https://doi.org/10.1093/biomet/asaa017", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bayesian Model Falsification", "doi": "", "status": "pending_verification"}
- {"title": "Box, G.E.P.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2984410", "doi": "10.2307/2984410", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2984410", "doi": "", "status": "pending_verification"}
- {"title": "Bayes Factors", "doi": "", "status": "pending_verification"}
- {"title": "Kass, R.E., Raftery, A.E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.1995.10476572", "doi": "10.1080/01621459.1995.10476572", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle BF_t(\\mathcal{H}_0,\\mathcal{H}_1) \\;=\\; \\frac{\\int \\prod_{i=1}^t p(x_i\\mid\\theta)\\, d\\Pi_1(\\theta)}{\\int \\prod_{i=1}^t p(x_i\\mid\\theta)\\, d\\Pi_0(\\theta)},\\\\\n\\text{Reject }\\mathcal{H}_0\\text{ at time }t\\text{ if }BF_t\\ge B_+\\quad\\text{(evidence for }\\mathcal{H}_1\\text{)},\\quad\\text{or if }BF_t\\le B_-\\text{ (evidence for }\\mathcal{H}_0\\text{)}.",
    "formula_name": "Model Falsification Engine: Sequential Hypothesis Testing with Severance (Sequential Bayes Factor + Optional Stopping Control)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\text{BF} = \\frac{p(\\mathcal{D} | H_0)}{p(\\mathcal{D} | H_1)} \\quad \\text{where} \\quad H_0: \\text{Model } \\mathcal{M} \\text{ is adequate}",
    "formula_name": "Bayesian Falsification Test"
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
      "qwen/qwen3.7-flash": "\\hat{c}_{1-\\alpha}=\\{y:frac{1}{n+1}sum_{i=1}^{n+1}\\mathbb{i}\\{s_i\\geqs_{n+1}\\}>\\alpha\\}",
      "openai/gpt-5-mini": "\\displaystylebf_t(\\mathcal{h}_0\\mathcal{h}_1)\\=\\frac{int\\prod_{i=1}^tp(x_i\\mid\\theta)\\d\\pi_1(\\theta)}{int\\prod_{i=1}^tp(x_i\\mid\\theta)\\d\\pi_0(\\theta)}\\\\\\text{reject}\\mathcal{h}_0\\text{attime}t\\text{if}bf_t\\geb_+\\quad\\text{(evidencefor}\\mathcal{h}_1\\text{)}\\quad\\text{orif}bf_t\\leb_-\\text{(evidencefor}\\mathcal{h}_0\\text{)}.",
      "deepseek/deepseek-r1-0528": "\\text{bf}=frac{p(\\mathcal{d}|h_0)}{p(\\mathcal{d}|h_1)}\\quad\\text{where}\\quadh_0:\\text{model}\\mathcal{m}\\text{isadequate}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha",
        "\\hat{c}",
        "n",
        "s_i"
      ],
      "openai/gpt-5-mini": [
        "\\alpha\\beta",
        "\\pi_0\\pi_1",
        "b_+b_-",
        "bf_t",
        "m_k(x_{1:t})",
        "p(x|\\theta)",
        "t",
        "x_i"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\mathcal{d}",
        "\\text{bf}",
        "\\theta_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1162/tacl_a_00513",
        "10.1214/17-sts638",
        "adistribution-freetheoryofnonparametricregression",
        "angelopoulosa.&batess.",
        "authors",
        "conformalprediction:agentleintroduction",
        "doi",
        "https://aclanthology.org/2022.tacl-1.2.pdf",
        "https://projecteuclid.org/journals/annals-of-applied-statistics/volume-13/issue-3/a-distribution-free-theory-of-nonparametric-regression/10.1214/17-sts638.full",
        "leig.rossets.tibshiranir.&wangj.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1093/biomet/asaa017",
        "10.1214/16-aos1471",
        "10.1214/19-sts736",
        "10.2307/1969187"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1080/01621459.1995.10476572",
        "10.2307/2984410",
        "authors",
        "bayesfactors",
        "bayesianmodelfalsification",
        "boxg.e.p.",
        "doi",
        "https://doi.org/10.1080/01621459.1995.10476572",
        "https://www.jstor.org/stable/2984410",
        "kassr.e.rafterya.e.",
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
      "qwen/qwen3.7-flash": "Coverage guaranteed to be at least 90% marginally.",
      "openai/gpt-5-mini": "BF_4 = 0.8; no stop; continue sampling.",
      "deepseek/deepseek-r1-0528": "BF = (1.2e-5)/(8.7e-4) ≈ 0.0138 → Reject H_0"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


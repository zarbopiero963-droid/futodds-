# 93 — Conditional Match-State Engine (Hidden Markov forward filter with conditional outcome probabilities)

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\alpha_t(k)=b_k(o_t)\sum_{j}\alpha_{t-1}(j)\,P_{jk}(\Delta t_t),\qquad \gamma_t(k)=\frac{\alpha_t(k)}{\sum_{m}\alpha_t(m)},\qquad \mathbb{P}(Y=1\mid \mathcal{F}_t)=\sum_k \gamma_t(k)\,\theta_k
$$

## Derivation

Hidden Markov model with latent regime S_t, transition matrices P(\Delta t)=e^{\mathbf{Q}\Delta t}, and emission densities b_k(o)=p(o\mid S_t=k). Forward recursion: \alpha_t(k)=p(o_{1:t},S_t=k), with \alpha_1(k)=\pi_0(k)b_k(o_1). Bayes' rule yields the filtered posterior \gamma_t(k)=p(S_t=k\mid o_{1:t}). Conditional match-state probability: given regime k, the outcome Y has Bernoulli parameter \theta_k, so \mathbb{P}(Y=1\mid o_{1:t})=\sum_k\gamma_t(k)\theta_k by the law of total probability under conditional independence of Y and o_{1:t} given S_t.

## Variables

```json
[
  {
    "name": "o_t",
    "meaning": "observed live evidence vector at time t",
    "unit": "domain-dependent (e.g. counts or rates)"
  },
  {
    "name": "\\alpha_t(k)",
    "meaning": "joint forward probability of observations and regime k",
    "unit": "dimensionless probability"
  },
  {
    "name": "\\gamma_t(k)",
    "meaning": "filtered regime posterior",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "b_k(o)",
    "meaning": "emission likelihood of evidence under regime k",
    "unit": "density or probability"
  },
  {
    "name": "\\theta_k",
    "meaning": "conditional outcome probability given regime k",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "Y",
    "meaning": "binary match-state outcome",
    "unit": "{0,1}"
  }
]
```

## Theoretical algorithm

- 1. Initialise \alpha_1(k)=\pi_0(k)b_k(o_1).
- 2. For each t, compute predicted prior \sum_j\gamma_{t-1}(j)P_{jk}(\Delta t_t).
- 3. Multiply by emission b_k(o_t) to obtain \alpha_t(k); normalise to \gamma_t(k).
- 4. Compute \mathbb{P}(Y=1\mid\mathcal{F}_t)=\sum_k\gamma_t(k)\theta_k.
- 5. Propagate uncertainty via the posterior variance \sum_k\gamma_t(k)\theta_k(1-\theta_k)+\mathrm{Var}_\gamma(\theta).

## Numeric examples

```json
[
  {
    "setup": "K=2, \\gamma_{t-1}=(0.2,0.8), P(\\Delta t)=\\begin{pmatrix}0.9&0.1\\\\0.3&0.7\\end{pmatrix}, b(o_t)=(0.5,0.1), \\theta=(0.3,0.7).",
    "steps": "Predicted prior: (0.2·0.9+0.8·0.3, 0.2·0.1+0.8·0.7)=(0.42,0.58). Multiply by emissions: (0.21,0.058); normalise: \\gamma_t=(0.7836,0.2164). \\mathbb{P}(Y=1)=0.7836·0.3+0.2164·0.7=0.3862.",
    "expected": "Filtered match-state probability ≈ 0.386, shifted toward regime 1 by the observation."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Markov Chain Model for Soccer Match Data", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karol J. Langford", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.2014.906863", "doi": "10.1080/01621459.2014.906863", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Tutorial on Hidden Markov Models and Selected Applications in Speech Recognition", "doi": "", "status": "pending_verification"}
- {"title": "Rabiner, L.R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/5.18626", "doi": "10.1109/5.18626", "status": "pending_verification"}
- {"title": "Inference in Hidden Markov Models", "doi": "", "status": "pending_verification"}
- {"title": "Cappé, O., Moulines, E., Rydén, T.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/0-387-28982-8", "doi": "10.1007/0-387-28982-8", "status": "pending_verification"}
- {"title": "Hidden Markov Models for Time Series: An Introduction Using R", "doi": "", "status": "pending_verification"}
- {"title": "Zucchini, W., MacDonald, I.L., Langrock, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b20790", "doi": "10.1201/b20790", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\mathbf{P}(S_{t+1} | S_t, \\mathcal{H}_t) = \\frac{\\exp(\\boldsymbol{\\theta}^T \\phi(S_t, \\mathcal{H}_t))}{\\sum_{s' \\in \\mathcal{S}} \\exp(\\boldsymbol{\\theta}^T \\phi(s', \\mathcal{H}_t))}",
    "formula_name": "Conditional Match-State Engine (CMSE)"
  },
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\alpha_t(k)=b_k(o_t)\\sum_{j}\\alpha_{t-1}(j)\\,P_{jk}(\\Delta t_t),\\qquad \\gamma_t(k)=\\frac{\\alpha_t(k)}{\\sum_{m}\\alpha_t(m)},\\qquad \\mathbb{P}(Y=1\\mid \\mathcal{F}_t)=\\sum_k \\gamma_t(k)\\,\\theta_k",
    "formula_name": "Conditional Match-State Engine (Hidden Markov forward filter with conditional outcome probabilities)"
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
      "qwen/qwen3.7-flash": "\\mathbf{p}(s_{t+1}|s_t\\mathcal{h}_t)=frac{\\exp(\\boldsymbol{\\theta}^t\\phi(s_t\\mathcal{h}_t))}{sum_{s'\\in\\mathcal{s}}\\exp(\\boldsymbol{\\theta}^t\\phi(s'\\mathcal{h}_t))}",
      "anthropic/claude-haiku-5.5": "\\alpha_t(k)=b_k(o_t)sum_{j}\\alpha_{t-1}(j)\\p_{jk}(\\deltat_t)\\qquad\\gamma_t(k)=frac{\\alpha_t(k)}{sum_{m}\\alpha_t(m)}\\qquad\\mathbb{p}(y=1\\mid\\mathcal{f}_t)=sum_k\\gamma_t(k)\\\\theta_k"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\boldsymbol{\\theta}",
        "\\mathcal{h}_t",
        "\\phi",
        "s_t",
        "s_{t+1}"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\alpha_t(k)",
        "\\gamma_t(k)",
        "\\theta_k",
        "b_k(o)",
        "o_t",
        "y"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/01621459.2014.906863",
        "amarkovchainmodelforsoccermatchdata",
        "authors",
        "doi",
        "https://www.tandfonline.com/doi/full/10.1080/01621459.2014.906863",
        "karolj.langford",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/0-387-28982-8",
        "10.1109/5.18626",
        "10.1201/b20790",
        "atutorialonhiddenmarkovmodelsandselectedapplicationsinspeechrecognition",
        "authors",
        "cappéo.moulinese.rydént.",
        "doi",
        "hiddenmarkovmodelsfortimeseries:anintroductionusingr",
        "https://doi.org/10.1007/0-387-28982-8",
        "https://doi.org/10.1109/5.18626",
        "https://doi.org/10.1201/b20790",
        "inferenceinhiddenmarkovmodels",
        "rabinerl.r.",
        "title",
        "url",
        "year",
        "zucchiniw.macdonaldi.l.langrockr."
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "P(1-0) = 1.46/2.77 ≈ 0.527. P(1-1) = 1.31/2.77 ≈ 0.473.",
      "anthropic/claude-haiku-5.5": "Filtered match-state probability ≈ 0.386, shifted toward regime 1 by the observation."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


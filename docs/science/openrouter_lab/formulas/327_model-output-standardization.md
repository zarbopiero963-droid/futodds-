# 327 — Model Output Standardization

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\tilde x_{i} = \frac{x_i - \mu}{\sigma}, \qquad \mu=\frac{1}{n}\sum_{i=1}^n x_i,\quad \sigma^2=\frac{1}{n-1}\sum_{i=1}^n (x_i-\mu)^2. \\ \text{Robust variant: } \tilde x_i=\frac{x_i-\mathrm{med}(x)}{1.4826\cdot \mathrm{MAD}(x)}. \\ \text{Softmax-normalised probability vector: } \pi_k = \frac{\exp(s_k/T)}{\sum_j \exp(s_j/T)}.
$$

## Derivation

Standardisation is the affine map x\mapsto (x-\mu)/\sigma, chosen so the transformed sample has zero mean and unit (unbiased) variance; the n-1 denominator follows from Bessel's correction, which makes \sigma^2 an unbiased estimator of the population variance under i.i.d. sampling. The MAD constant 1.4826 = 1/\Phi^{-1}(3/4) makes MAD\cdot1.4826 a consistent estimator of \sigma under normality. Softmax maps unconstrained scores s_k to the simplex, and temperature T controls entropy: as T\to0 it approaches argmax, as T\to\infty it approaches uniform. Gradient-free normalisation preserves ordering and, for affine transforms, preserves ratios of differences.

## Variables

```json
[
  {
    "name": "x_i",
    "meaning": "raw model output for observation i",
    "unit": "same as model output"
  },
  {
    "name": "\\mu, \\sigma",
    "meaning": "sample mean and standard deviation",
    "unit": "same as x"
  },
  {
    "name": "\\mathrm{MAD}",
    "meaning": "median absolute deviation",
    "unit": "same as x"
  },
  {
    "name": "s_k, T",
    "meaning": "logit score and softmax temperature",
    "unit": "logit units; T>0 dimensionless"
  },
  {
    "name": "\\pi_k",
    "meaning": "normalised softmax probability",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Fix a reference window W strictly prior to the evaluation time.
- 2. Compute \mu and \sigma (or med and MAD) on W.
- 3. Apply the affine map to each raw output x_i.
- 4. For probability-valued outputs, map scores through softmax with chosen T.
- 5. Verify transformed reference statistics: mean 0, variance 1 (or median 0, scale 1).

## Numeric examples

```json
[
  {
    "setup": "Reference outputs x=(2, 4, 4, 4, 5, 5, 7, 9), n=8.",
    "steps": "\\mu=5; \\sum(x-\\mu)^2=32; \\sigma^2=32/7=4.571, \\sigma=2.138. For x=9: \\tilde x=(9-5)/2.138=1.871.",
    "expected": "Standardised value 1.87."
  },
  {
    "setup": "Scores s=(1.0, 2.0, 0.5), T=1.",
    "steps": "Subtract max: (-1, 0, -1.5); exp: (0.3679, 1, 0.2231); sum 1.5910; \\pi=(0.2312, 0.6285, 0.1402).",
    "expected": "Probabilities (0.231, 0.629, 0.140)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Introduction to Statistical Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "James, G., Witten, D., Hastie, T., & Tibshirani, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4614-7138-7", "doi": "10.1007/978-1-4614-7138-7", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.statlearning.com/", "doi": "", "status": "pending_verification"}
- {"title": "Pattern Recognition and Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "Bishop, C. M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-77539-8", "doi": "10.1007/978-0-387-77539-8", "status": "pending_verification"}
- {"title": "Robust Statistics", "doi": "", "status": "pending_verification"}
- {"title": "Huber, P.J., Ronchetti, E.M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9780470434697", "doi": "10.1002/9780470434697", "status": "pending_verification"}
- {"title": "Deep Learning", "doi": "", "status": "pending_verification"}
- {"title": "Goodfellow, I., Bengio, Y., Courville, A.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "https://www.deeplearningbook.org/", "doi": "", "status": "pending_verification"}
- {"title": "On Calibration of Modern Neural Networks", "doi": "", "status": "pending_verification"}
- {"title": "Guo, C., Pleiss, G., Sun, Y., Weinberger, K.Q.", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.1706.04599", "doi": "10.48550/arXiv.1706.04599", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\tilde x_{i} = \\frac{x_i - \\mu}{\\sigma}, \\qquad \\mu=\\frac{1}{n}\\sum_{i=1}^n x_i,\\quad \\sigma^2=\\frac{1}{n-1}\\sum_{i=1}^n (x_i-\\mu)^2. \\\\ \\text{Robust variant: } \\tilde x_i=\\frac{x_i-\\mathrm{med}(x)}{1.4826\\cdot \\mathrm{MAD}(x)}. \\\\ \\text{Softmax-normalised probability vector: } \\pi_k = \\frac{\\exp(s_k/T)}{\\sum_j \\exp(s_j/T)}.",
    "formula_name": "Model Output Standardization"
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
      "qwen/qwen3.7-flash": "z_i=frac{x_i-mu}{sigma}",
      "anthropic/claude-haiku-5.5": "\\tildex_{i}=frac{x_i-mu}{sigma}\\qquadmu=frac{1}{n}sum_{i=1}^nx_i\\quadsigma^2=frac{1}{n-1}sum_{i=1}^n(x_i-mu)^2.\\\\\\text{robustvariant:}\\tildex_i=frac{x_i-\\mathrm{med}(x)}{1.4826\\cdot\\mathrm{mad}(x)}.\\\\\\text{softmax-normalisedprobabilityvector:}\\pi_k=frac{\\exp(s_k/t)}{sum_j\\exp(s_j/t)}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "mu",
        "sigma",
        "x_i",
        "z_i"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\mathrm{mad}",
        "\\pi_k",
        "musigma",
        "s_kt",
        "x_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-0-387-77539-8",
        "10.1007/978-1-4614-7138-7",
        "authors",
        "bishopc.m.",
        "doi",
        "https://link.springer.com/book/10.1007/978-0-387-77539-8",
        "https://www.statlearning.com/",
        "introductiontostatisticallearning",
        "jamesg.wittend.hastiet.&tibshiranir.",
        "patternrecognitionandmachinelearning",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1002/9780470434697",
        "10.48550/arxiv.1706.04599",
        "authors",
        "deeplearning",
        "doi",
        "goodfellowi.bengioy.courvillea.",
        "guoc.pleissg.suny.weinbergerk.q.",
        "https://doi.org/10.1002/9780470434697",
        "https://doi.org/10.48550/arxiv.1706.04599",
        "https://www.deeplearningbook.org/",
        "huberp.j.ronchettie.m.",
        "oncalibrationofmodernneuralnetworks",
        "robuststatistics",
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
      "qwen/qwen3.7-flash": "Mean of Z ~ 0, Std Dev of Z ~ 1. Specific z-score for 1.5 is approx 1.414.",
      "anthropic/claude-haiku-5.5": "Probabilities (0.231, 0.629, 0.140)."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 159 — Gaussian Naive Bayes (GNB)

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\hat{y}=\arg\max_{c\in\mathcal{C}}\; \log P(Y=c)+\sum_{j=1}^{d}\log \mathcal{N}\!\left(x_j;\,\mu_{cj},\,\sigma_{cj}^{2}\right),\qquad \mathcal{N}(x;\mu,\sigma^2)=\frac{1}{\sqrt{2\pi\sigma^2}}\exp\!\left(-\frac{(x-\mu)^2}{2\sigma^2}\right)
$$

## Derivation

By Bayes' theorem, P(Y=c\mid x)\propto P(Y=c)\,p(x\mid Y=c). The naive conditional-independence assumption p(x\mid c)=\prod_{j}p(x_j\mid c) factorises the likelihood. Choosing p(x_j\mid c)=\mathcal{N}(\mu_{cj},\sigma_{cj}^2) and taking logs yields the discriminant g_c(x)=\log\pi_c-\tfrac12\sum_j\left[\log(2\pi\sigma_{cj}^2)+(x_j-\mu_{cj})^2/\sigma_{cj}^2\right]. Maximum-likelihood estimates are \hat\pi_c=n_c/n, \hat\mu_{cj}=\tfrac{1}{n_c}\sum_{i:y_i=c}x_{ij}, \hat\sigma_{cj}^2=\tfrac{1}{n_c}\sum_{i:y_i=c}(x_{ij}-\hat\mu_{cj})^2 (often with a variance floor \varepsilon added). Because the quadratic term is per-class, decision boundaries are quadratic in x when \sigma_{cj} differ across classes, and linear when they are shared.

## Variables

```json
[
  {
    "name": "x",
    "meaning": "feature vector in R^d",
    "unit": "feature-dependent (dimensionless after standardisation)"
  },
  {
    "name": "y",
    "meaning": "class label in C",
    "unit": "categorical"
  },
  {
    "name": "\\pi_c",
    "meaning": "class prior P(Y=c)",
    "unit": "probability (dimensionless)"
  },
  {
    "name": "\\mu_{cj}",
    "meaning": "mean of feature j in class c",
    "unit": "same as x_j"
  },
  {
    "name": "\\sigma_{cj}^2",
    "meaning": "variance of feature j in class c",
    "unit": "(unit of x_j)^2"
  },
  {
    "name": "n_c",
    "meaning": "number of training samples of class c",
    "unit": "count"
  },
  {
    "name": "d",
    "meaning": "number of features",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Partition training data by class and compute empirical priors pi_c = n_c / n.
- 2. For each class c and feature j compute mu_cj and sigma_cj^2 by maximum likelihood.
- 3. Apply the variance floor sigma_cj^2 <- sigma_cj^2 + epsilon to avoid division by zero.
- 4. For a new x, evaluate the log-discriminant g_c(x) for every class.
- 5. Output argmax_c g_c(x); posterior probabilities follow from softmax of g_c(x).

## Numeric examples

```json
[
  {
    "setup": "Two classes, d=1, class A: x={1,2,3} (mu=2, sigma^2=2/3 ML), class B: x={5,6,7} (mu=6, sigma^2=2/3); equal priors 0.5; query x=3.",
    "steps": "log N(3;2,2/3)= -0.5 log(2 pi *0.6667) - (1)^2/(2*0.6667) = -0.5*1.4 - 0.75 = -1.45. log N(3;6,2/3)= -0.7 - (9)/(1.3333) = -0.7-6.75 = -7.45. Discriminants add log 0.5 equally.",
    "expected": "Class A wins by a margin of 6.0 nats; predicted class A with posterior ~ 0.9975."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Pattern Recognition and Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Christopher M. Bishop", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/0-387-29449-0", "doi": "10.1007/0-387-29449-0", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Machine Learning: A Probabilistic Perspective", "doi": "", "status": "pending_verification"}
- {"title": "Kevin P. Murphy", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511801427", "doi": "10.1017/CBO9780511801427", "status": "pending_verification"}
- {"title": "Naive Bayes Text Classification", "doi": "", "status": "pending_verification"}
- {"title": "Rish, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/IJCNN.2001.938407", "doi": "10.1109/IJCNN.2001.938407", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/938407", "doi": "", "status": "pending_verification"}
- {"title": "An empirical study of the naive bayes classifier", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/645530.657790", "doi": "10.5555/645530.657790", "status": "pending_verification"}
- {"title": "C. M. Bishop", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/", "doi": "", "status": "pending_verification"}
- {"title": "Idiot's Bayes: Not So Stupid After All?", "doi": "", "status": "pending_verification"}
- {"title": "D. J. Hand and K. Yu", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/3315487", "doi": "10.2307/3315487", "status": "pending_verification"}
- {"title": "The Elements of Statistical Learning (2nd ed.)", "doi": "", "status": "pending_verification"}
- {"title": "T. Hastie, R. Tibshirani, J. Friedman", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-84858-7", "doi": "10.1007/978-0-387-84858-7", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "P(y | x_1, \\dots, x_d) = \\frac{P(y) \\prod_{j=1}^{d} P(x_j | y)}{P(x_1, \\dots, x_d)} \\\\ P(x_j | y = c) = \\frac{1}{\\sqrt{2\\pi\\sigma_{jc}^2}} \\exp\\left(-\\frac{(x_j - \\mu_{jc})^2}{2\\sigma_{jc}^2}\\right) \\\\ \\hat{y} = \\arg\\max_{c} \\left[ \\ln P(y=c) + \\sum_{j=1}^{d} \\left( -\\frac{(x_j - \\mu_{jc})^2}{2\\sigma_{jc}^2} - \\ln(\\sqrt{2\\pi\\sigma_{jc}^2}) \\right) \\right]",
    "formula_name": "Gaussian Naive Bayes (GNB)"
  },
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\hat{y}=\\arg\\max_{c\\in\\mathcal{C}}\\; \\log P(Y=c)+\\sum_{j=1}^{d}\\log \\mathcal{N}\\!\\left(x_j;\\,\\mu_{cj},\\,\\sigma_{cj}^{2}\\right),\\qquad \\mathcal{N}(x;\\mu,\\sigma^2)=\\frac{1}{\\sqrt{2\\pi\\sigma^2}}\\exp\\!\\left(-\\frac{(x-\\mu)^2}{2\\sigma^2}\\right)",
    "formula_name": "Gaussian Naive Bayes (GNB)"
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
      "qwen/qwen3.7-flash": "p(y|x_1\\dotsx_d)=frac{p(y)\\prod_{j=1}^{d}p(x_j|y)}{p(x_1\\dotsx_d)}\\\\p(x_j|y=c)=frac{1}{\\sqrt{2\\pisigma_{jc}^2}}\\exp(-frac{(x_j-mu_{jc})^2}{2sigma_{jc}^2})\\\\\\hat{y}=\\arg\\max_{c}[\\lnp(y=c)+sum_{j=1}^{d}(-frac{(x_j-mu_{jc})^2}{2sigma_{jc}^2}-\\ln(\\sqrt{2\\pisigma_{jc}^2}))]",
      "anthropic/claude-haiku-5.5": "\\hat{y}=\\arg\\max_{c\\in\\mathcal{c}}\\\\logp(y=c)+sum_{j=1}^{d}\\log\\mathcal{n}\\!(x_j\\mu_{cj}\\sigma_{cj}^{2})\\qquad\\mathcal{n}(xmusigma^2)=frac{1}{\\sqrt{2\\pisigma^2}}\\exp\\!(-frac{(x-mu)^2}{2sigma^2})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$mu_{jc}$",
        "$p(y=c)$",
        "$sigma_{jc}^2$",
        "$x_j$",
        "$y$"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\pi_c",
        "d",
        "mu_{cj}",
        "n_c",
        "sigma_{cj}^2",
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
        "10.1109/ijcnn.2001.938407",
        "10.5555/645530.657790",
        "anempiricalstudyofthenaivebayesclassifier",
        "authors",
        "doi",
        "https://dl.acm.org/doi/10.5555/645530.657790",
        "https://ieeexplore.ieee.org/document/938407",
        "naivebayestextclassification",
        "rishi.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-0-387-84858-7",
        "10.2307/3315487",
        "authors",
        "c.m.bishop",
        "d.j.handandk.yu",
        "doi",
        "https://doi.org/10.1007/978-0-387-84858-7",
        "https://doi.org/10.2307/3315487",
        "https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/",
        "idiot'sbayes:notsostupidafterall?",
        "patternrecognitionandmachinelearning",
        "t.hastier.tibshiranij.friedman",
        "theelementsofstatisticallearning(2nded.)",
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
      "qwen/qwen3.7-flash": "Class predicted as Spam. The distance from the mean in the low-variance 'Not Spam' class is huge, driving probability to near zero.",
      "anthropic/claude-haiku-5.5": "Class A wins by a margin of 6.0 nats; predicted class A with posterior ~ 0.9975."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 161 — Multilayer Perceptron (feedforward neural network) with backpropagation

- Family: `MATH_CALCULATION`
- Category: Machine Learning
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\mathbf{h}^{(0)}=\mathbf{x},\quad \mathbf{a}^{(\ell)}=\mathbf{W}^{(\ell)}\mathbf{h}^{(\ell-1)}+\mathbf{b}^{(\ell)},\quad \mathbf{h}^{(\ell)}=\phi^{(\ell)}(\mathbf{a}^{(\ell)}),\quad \ell=1,\dots,L,\qquad \hat{\mathbf{y}}=\mathbf{h}^{(L)}
\qquad \mathcal{J}(\theta)=\frac{1}{N}\sum_{i=1}^{N}\ell\big(\hat{\mathbf{y}}_i,\mathbf{y}_i\big)+\lambda\,\Omega(\theta)
\qquad \theta_{t+1}=\theta_t-\eta\,\nabla_\theta\mathcal{J}(\theta_t)
$$

## Derivation

Backpropagation applies the chain rule to the composition of affine maps and activations. Define the error signal \boldsymbol{\delta}^{(\ell)}=\partial\mathcal{L}/\partial\mathbf{a}^{(\ell)}. At the output, \boldsymbol{\delta}^{(L)}=\nabla_{\hat{\mathbf y}}\ell\odot\phi'^{(L)}(\mathbf{a}^{(L)}). Recursively, \boldsymbol{\delta}^{(\ell)}=\big(\mathbf{W}^{(\ell+1)\top}\boldsymbol{\delta}^{(\ell+1)}\big)\odot\phi'^{(\ell)}(\mathbf{a}^{(\ell)}). Then \partial\mathcal{L}/\partial\mathbf{W}^{(\ell)}=\boldsymbol{\delta}^{(\ell)}\mathbf{h}^{(\ell-1)\top} and \partial\mathcal{L}/\partial\mathbf{b}^{(\ell)}=\boldsymbol{\delta}^{(\ell)}. Universal approximation (Hornik, Stinchcombe & White 1989) guarantees that a single hidden layer with non-polynomial activation can approximate any continuous function on a compact set to arbitrary accuracy.

## Variables

```json
[
  {
    "name": "x",
    "meaning": "input feature vector",
    "unit": "dimensionless or feature-specific"
  },
  {
    "name": "W^(l), b^(l)",
    "meaning": "weight matrix and bias vector of layer l",
    "unit": "dimensionless (parameters)"
  },
  {
    "name": "phi^(l)",
    "meaning": "elementwise activation function",
    "unit": "dimensionless"
  },
  {
    "name": "J(theta)",
    "meaning": "regularised empirical risk",
    "unit": "loss units"
  },
  {
    "name": "lambda",
    "meaning": "regularisation strength",
    "unit": "dimensionless"
  },
  {
    "name": "eta",
    "meaning": "learning rate",
    "unit": "dimensionless"
  },
  {
    "name": "N",
    "meaning": "number of training examples",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Initialise weights with variance-scaled random draws and zero biases.
- 2. Forward pass: compute a^(l) and h^(l) for l = 1..L.
- 3. Evaluate the loss and its gradient at the output layer.
- 4. Backward pass: compute delta^(l) recursively and the parameter gradients.
- 5. Update parameters by gradient descent (or an adaptive variant) with step eta.
- 6. Repeat over mini-batches until a stopping criterion on validation loss is met.

## Numeric examples

```json
[
  {
    "setup": "Single hidden layer, 2 inputs, 2 hidden tanh units, linear output, squared loss on one sample x=(1,0), y=0.5, with W1=[[0.5,-0.2],[0.1,0.4]], b1=0, W2=[0.3,-0.6], b2=0.",
    "steps": "a1 = W1 x = (0.5, 0.1); h1 = tanh(a1) = (0.4621, 0.0997); y_hat = W2 h1 = 0.3*0.4621 - 0.6*0.0997 = 0.0826; loss = (0.0826-0.5)^2/2 = 0.0871; delta_out = y_hat - y = -0.4174.",
    "expected": "Predicted output approximately 0.083, loss approximately 0.087, output error signal -0.417; one gradient step with eta=0.1 moves y_hat upward."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Deep Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Goodfellow, I., Bengio, Y., & Courville, A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-94463-8", "doi": "10.1007/978-3-319-94463-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.deeplearningbook.org/", "doi": "", "status": "pending_verification"}
- {"title": "Understanding the difficulty of training deep feedforward neural networks", "doi": "", "status": "pending_verification"}
- {"title": "Xavier, G., & Bengio, Y.", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/2999134.2999257", "doi": "10.5555/2999134.2999257", "status": "pending_verification"}
- {"title": "http://proceedings.mlr.press/v9/xavier10a.html", "doi": "", "status": "pending_verification"}
- {"title": "Learning representations by back-propagating errors", "authors": "Rumelhart, Hinton, Williams", "year": 1986, "doi": "10.1038/323533a0", "url": "https://doi.org/10.1038/323533a0", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Multilayer feedforward networks are universal approximators", "authors": "Hornik, Stinchcombe, White", "year": 1989, "doi": "10.1016/0893-6080(89)90020-8", "url": "https://doi.org/10.1016/0893-6080(89)90020-8", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\mathbf{h}^{(0)}=\\mathbf{x},\\quad \\mathbf{a}^{(\\ell)}=\\mathbf{W}^{(\\ell)}\\mathbf{h}^{(\\ell-1)}+\\mathbf{b}^{(\\ell)},\\quad \\mathbf{h}^{(\\ell)}=\\phi^{(\\ell)}(\\mathbf{a}^{(\\ell)}),\\quad \\ell=1,\\dots,L,\\qquad \\hat{\\mathbf{y}}=\\mathbf{h}^{(L)}\n\\qquad \\mathcal{J}(\\theta)=\\frac{1}{N}\\sum_{i=1}^{N}\\ell\\big(\\hat{\\mathbf{y}}_i,\\mathbf{y}_i\\big)+\\lambda\\,\\Omega(\\theta)\n\\qquad \\theta_{t+1}=\\theta_t-\\eta\\,\\nabla_\\theta\\mathcal{J}(\\theta_t)",
    "formula_name": "Multilayer Perceptron (feedforward neural network) with backpropagation"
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
      "qwen/qwen3.7-flash": "\\mathbf{h}^{(l)}=sigma^{(l)}(\\mathbf{w}^{(l)}\\mathbf{h}^{(l-1)}+\\mathbf{b}^{(l)})\\quad\\hat{\\mathbf{y}}=\\text{softmax}(\\mathbf{w}^{(l)}\\mathbf{h}^{(l-1)}+\\mathbf{b}^{(l)))",
      "anthropic/claude-haiku-5.5": "\\mathbf{h}^{(0)}=\\mathbf{x}\\quad\\mathbf{a}^{(\\ell)}=\\mathbf{w}^{(\\ell)}\\mathbf{h}^{(\\ell-1)}+\\mathbf{b}^{(\\ell)}\\quad\\mathbf{h}^{(\\ell)}=\\phi^{(\\ell)}(\\mathbf{a}^{(\\ell)})\\quad\\ell=1\\dotsl\\qquad\\hat{\\mathbf{y}}=\\mathbf{h}^{(l)}\\qquad\\mathcal{j}(\\theta)=frac{1}{n}sum_{i=1}^{n}\\ell\\big(\\hat{\\mathbf{y}}_i\\mathbf{y}_i\\big)+lambda\\\\omega(\\theta)\\qquad\\theta_{t+1}=\\theta_t-\\eta\\\\nabla_\\theta\\mathcal{j}(\\theta_t)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathbf{b}^{(l)}$",
        "$\\mathbf{h}^{(l)}$",
        "$\\mathbf{w}^{(l)}$",
        "$\\mathcal{l}$",
        "$sigma^{(l)}$"
      ],
      "anthropic/claude-haiku-5.5": [
        "eta",
        "j(theta)",
        "lambda",
        "n",
        "phi^(l)",
        "w^(l)b^(l)",
        "x"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-319-94463-8",
        "10.5555/2999134.2999257",
        "authors",
        "deeplearning",
        "doi",
        "goodfellowi.bengioy.&courvillea.",
        "http://proceedings.mlr.press/v9/xavier10a.html",
        "https://www.deeplearningbook.org/",
        "title",
        "understandingthedifficultyoftrainingdeepfeedforwardneuralnetworks",
        "url",
        "xavierg.&bengioy.",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1016/0893-6080(89)90020-8",
        "10.1038/323533a0",
        "deeplearning"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Gradient w.r.t $w_2$ is approx 0.073",
      "anthropic/claude-haiku-5.5": "Predicted output approximately 0.083, loss approximately 0.087, output error signal -0.417; one gradient step with eta=0.1 moves y_hat upward."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


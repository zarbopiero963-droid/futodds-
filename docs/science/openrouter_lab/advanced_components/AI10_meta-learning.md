# AI10 — Meta-Learning

- Family: `SCIENTIFIC_COMPONENT`
- Category: Advanced Artificial Intelligence
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\min_{\phi} \sum_{\mathcal{T}_i \sim p(\mathcal{T})} \mathcal{L}_{test}(\theta_i^*(\phi), \mathcal{D}_{test}^i)
$$

## Derivation

Meta-learning, or 'learning to learn', aims to train models that can quickly adapt to new tasks with limited data. Instead of learning a specific task, a meta-learner learns a general learning algorithm or initialization that can be rapidly fine-tuned for a new, unseen task. The core idea is to optimize a set of meta-parameters ($\phi$) such that a model initialized with these parameters can achieve good performance on a new task after only a few gradient updates.

Consider a distribution of tasks $p(\mathcal{T})$. Each task $\mathcal{T}_i$ consists of a training dataset $\mathcal{D}_{train}^i$ and a test dataset $\mathcal{D}_{test}^i$. The goal is to find meta-parameters $\phi$ that, when used to initialize a model, allow that model to perform well on $\mathcal{D}_{test}^i$ after being trained on $\mathcal{D}_{train}^i$.

1.  **Inner Loop (Task-Specific Adaptation):** For a given task $\mathcal{T}_i$ sampled from $p(\mathcal{T})$, a model with parameters $\theta$ is initialized with the meta-parameters $\phi$. This model is then trained on the task's training data $\mathcal{D}_{train}^i$ for a few gradient steps. Let $K$ be the number of gradient steps. The updated parameters for task $i$ are denoted as $\theta_i^*(\phi)$.
    $$ \theta_i^*(\phi) = \text{Update}(\phi, \mathcal{D}_{train}^i) $$
    A common update rule is a single or few steps of gradient descent:
    $$ \theta_i^{(k+1)} = \theta_i^{(k)} - \alpha \nabla_{\theta_i^{(k)}} \mathcal{L}_{train}(\theta_i^{(k)}, \mathcal{D}_{train}^i) $$
    where $\theta_i^{(0)} = \phi$.

2.  **Outer Loop (Meta-Optimization):** The meta-parameters $\phi$ are updated based on the performance of the adapted models $\theta_i^*(\phi)$ on the test data $\mathcal{D}_{test}^i$ across multiple tasks. The meta-objective is to minimize the expected loss on the test sets of new tasks.
    $$ \min_{\phi} \mathbb{E}_{\mathcal{T}_i \sim p(\mathcal{T})} [\mathcal{L}_{test}(\theta_i^*(\phi), \mathcal{D}_{test}^i)] $$
    The equation provided is the empirical approximation of this expectation, summing over a batch of sampled tasks. The gradient of this meta-objective with respect to $\phi$ requires backpropagating through the inner-loop optimization process, which can be computationally intensive.

## Variables

```json
[
  {
    "name": "$\\phi$",
    "meaning": "Meta-parameters (e.g., initial weights of a neural network, parameters of an optimizer, or parameters of a metric space)",
    "unit": "dimensionless (vector/matrix)"
  },
  {
    "name": "$\\mathcal{T}_i$",
    "meaning": "The $i$-th task sampled from the task distribution $p(\\mathcal{T})$",
    "unit": "dimensionless (task instance)"
  },
  {
    "name": "$p(\\mathcal{T})$",
    "meaning": "Distribution over tasks",
    "unit": "dimensionless (probability distribution)"
  },
  {
    "name": "$\\mathcal{L}_{test}(\\cdot, \\cdot)$",
    "meaning": "Loss function evaluated on the test set of a task",
    "unit": "dimensionless (scalar)"
  },
  {
    "name": "$\\theta_i^*(\\phi)$",
    "meaning": "Task-specific parameters obtained after adapting the model (initialized with $\\phi$) on the training data of task $\\mathcal{T}_i$",
    "unit": "dimensionless (vector/matrix)"
  },
  {
    "name": "$\\mathcal{D}_{test}^i$",
    "meaning": "Test dataset for task $\\mathcal{T}_i$",
    "unit": "dimensionless (set)"
  },
  {
    "name": "$\\mathcal{D}_{train}^i$",
    "meaning": "Training dataset for task $\\mathcal{T}_i$ (used in the inner loop to derive $\\theta_i^*(\\phi)$)",
    "unit": "dimensionless (set)"
  }
]
```

## Theoretical algorithm

- 1. **Define Task Distribution:** Specify how tasks $\mathcal{T}_i$ are generated or sampled. Each task consists of a support set (training data) $\mathcal{D}_{train}^i$ and a query set (test data) $\mathcal{D}_{test}^i$. For few-shot learning, these sets are typically very small.
- 2. **Initialize Meta-Parameters:** Initialize the meta-parameters $\phi$ (e.g., the initial weights of a neural network) randomly.
- 3. **Meta-Training Loop:** Repeat for a specified number of meta-iterations:
-     a. **Sample a Batch of Tasks:** Sample a batch of $N$ tasks, $\{\mathcal{T}_1, \dots, \mathcal{T}_N\}$, from the task distribution $p(\mathcal{T})$.
-     b. **Inner Loop (Task Adaptation):** For each task $\mathcal{T}_i$ in the batch:
-         i. Initialize model parameters $\theta_i$ with the current meta-parameters $\phi$ (i.e., $\theta_i^{(0)} = \phi$).
-         ii. Perform $K$ gradient descent steps on $\mathcal{D}_{train}^i$ to update $\theta_i$. This yields task-specific parameters $\theta_i^*(\phi)$.
-     c. **Outer Loop (Meta-Parameter Update):** Compute the meta-gradient by evaluating the loss on the query sets $\mathcal{D}_{test}^i$ for all adapted models $\theta_i^*(\phi)$ in the batch. This requires backpropagating through the inner-loop optimization process.
-         $$ \nabla_{\phi} \sum_{i=1}^N \mathcal{L}_{test}(\theta_i^*(\phi), \mathcal{D}_{test}^i) $$
-     d. Update the meta-parameters $\phi$ using an outer-loop optimizer (e.g., Adam) and the computed meta-gradient.
- 4. **Meta-Testing:** After meta-training, evaluate the learned meta-parameters $\phi$ on a set of *unseen* tasks from $p(\mathcal{T})$. For each new task, perform the inner-loop adaptation (step 3.b) and evaluate performance on its query set.

## Numeric examples

```json
[
  {
    "setup": "Consider a few-shot image classification problem where we want to classify new animal species with only 5 examples per species (5-shot classification). We have a meta-training dataset of many different animal species, each providing tasks like 'classify between cat and dog' (2-way, 5-shot). A task $\\mathcal{T}_i$ consists of 5 images per class for training (support set) and 15 images per class for testing (query set).",
    "steps": "1. **Meta-Initialization:** Start with a randomly initialized neural network (e.g., a small CNN) as the base model, whose weights are the meta-parameters $\\phi$.\n2. **Sample Task:** Sample a task, e.g., 'classify between zebra and giraffe'.\n3. **Inner Loop:**\n   - Initialize the CNN weights $\\theta$ with $\\phi$.\n   - Train the CNN for $K=1$ gradient step on the 5 zebra images and 5 giraffe images (support set) using cross-entropy loss and inner-loop learning rate $\\alpha$. This updates $\\theta$ to $\\theta^*(\\phi)$.\n   - For example, if the initial loss on the support set is 1.5, after one step, it might reduce to 0.8.\n4. **Outer Loop:**\n   - Evaluate the adapted model $\\theta^*(\\phi)$ on the 15 zebra and 15 giraffe images (query set). Let's say the loss is 0.7.\n   - Compute the gradient of this query loss with respect to $\\phi$ (backpropagating through the inner-loop update).\n   - Update $\\phi$ using an outer-loop optimizer and a meta-learning rate (e.g., 1e-3).\n5. **Repeat:** Sample another task (e.g., 'classify between lion and tiger'), repeat steps 3-4. This process is repeated for many tasks.\n\nAfter meta-training, if a new task 'classify between panda and koala' is presented:\n1. Initialize the CNN with the learned $\\phi$.\n2. Train for $K=1$ step on 5 panda and 5 koala images.\n3. Evaluate on 15 panda and 15 koala images.",
    "expected": "The meta-learned initialization $\\phi$ allows the model to achieve high accuracy (e.g., 70-80%) on the new 'panda vs. koala' task after just one gradient update, significantly better than a randomly initialized model or a standard transfer learning approach that might require more data or fine-tuning steps."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Model-Agnostic Meta-Learning for Fast Adaptation of Deep Networks", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Finn, C.", "doi": "", "status": "pending_verification"}
- {"title": "Abbeel, P.", "doi": "", "status": "pending_verification"}
- {"title": "Levine, S.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.1703.03400", "doi": "10.48550/arXiv.1703.03400", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1703.03400", "doi": "", "status": "pending_verification"}
- {"title": "Optimization as a Model for Few-Shot Learning", "authors": "Sachin Ravi, Hugo Larochelle", "year": 2017, "doi": "10.48550/arXiv.1606.04080", "url": "https://arxiv.org/abs/1606.04080", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Closer Look at Few-Shot Classification", "authors": "Wei-Yu Chen, Yen-Cheng Liu, Zsolt Kira, Yu-Chiang Frank Wang, Jia-Bin Huang", "year": 2019, "doi": "10.48550/arXiv.1904.04232", "url": "https://arxiv.org/abs/1904.04232", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\min_{\\phi} \\sum_{\\mathcal{T}_i \\sim p(\\mathcal{T})} \\mathcal{L}_{test}(\\theta_i^*(\\phi), \\mathcal{D}_{test}^i)",
    "formula_name": "Meta-Learning"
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
      "qwen/qwen3.7-flash": "\\theta^*=\\arg\\min_{\\theta}sum_{t_i\\simp(t)}[\\underbrace{\\mathcal{l}_i(f_{\\theta-\\alpha\\nabla_\\theta\\mathcal{l}_i(f_\\theta)})}_{\\text{taskperformanceafteradaptation}}]",
      "google/gemini-2.5-flash": "\\min_{\\phi}sum_{\\mathcal{t}_i\\simp(\\mathcal{t})}\\mathcal{l}_{test}(\\theta_i^*(\\phi)\\mathcal{d}_{test}^i)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha",
        "\\mathcal{l}_i",
        "\\theta",
        "\\theta'_i",
        "p(t)"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathcal{d}_{test}^i$",
        "$\\mathcal{d}_{train}^i$",
        "$\\mathcal{l}_{test}(\\cdot\\cdot)$",
        "$\\mathcal{t}_i$",
        "$\\phi$",
        "$\\theta_i^*(\\phi)$",
        "$p(\\mathcal{t})$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.48550/arxiv.1703.03400",
        "abbeelp.",
        "authors",
        "doi",
        "finnc.",
        "https://arxiv.org/abs/1703.03400",
        "levines.",
        "model-agnosticmeta-learningforfastadaptationofdeepnetworks",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.48550/arxiv.1606.04080",
        "10.48550/arxiv.1703.03400",
        "10.48550/arxiv.1904.04232"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "After meta-training, a single gradient step on a new line-fitting task yields a model with low error.",
      "google/gemini-2.5-flash": "The meta-learned initialization $\\phi$ allows the model to achieve high accuracy (e.g., 70-80%) on the new 'panda vs. koala' task after just one gradient update, significantly better than a randomly initialized model or a standard transfer learning approach that might require more data or fine-tuning steps."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


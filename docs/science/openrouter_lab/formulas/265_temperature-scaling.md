# 265 — Temperature Scaling (Platt Scaling)

- Family: `MATH_CALCULATION`
- Category: Calibrazione delle probabilità
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\begin{aligned} & \text{Let } s_i \in \mathbb{R} \text{ be the raw logit score for sample } i. \\ & \text{Calibrated probability: } p_i = \sigma\left(\frac{s_i}{T}\right) = \frac{1}{1 + \exp\left(-\frac{s_i}{T}\right)} \\ & \text{Loss function (Negative Log-Likelihood): } L(T) = -\frac{1}{N} \sum_{i=1}^{N} \left[ y_i \log\left(\frac{1}{1 + e^{-s_i/T}}\right) + (1-y_i) \log\left(1 - \frac{1}{1 + e^{-s_i/T}}\right) \right] \\ & \text{Optimization: } T^* = \arg\min_{T > 0} L(T) \end{aligned}
$$

## Derivation

\begin{aligned} & \textbf{Step 1: Model Assumption.} We assume the model outputs logits $s_i$ which are linearly related to the true log-odds of the class label, but scaled by a temperature parameter $T$. \\ & \textbf{Step 2: Sigmoid Transformation.} The probability is modeled via the logistic sigmoid function applied to the scaled logit: $p(s_i, T) = \frac{1}{1+e^{-s_i/T}}$. This maps $s_i \in (-\infty, \infty)$ to $p \in (0, 1)$. \\ & \textbf{Step 3: Likelihood Construction.} Assuming independent Bernoulli trials for binary classification, the likelihood of observing labels $y_i$ given scores $s_i$ and temperature $T$ is: \\ & \mathcal{L}(T) = \prod_{i=1}^N p(s_i, T)^{y_i} (1-p(s_i, T))^{1-y_i} \\ & \textbf{Step 4: Negative Log-Likelihood (NLL).} Maximizing likelihood is equivalent to minimizing NLL: \\ & L(T) = -\log \mathcal{L}(T) = -\sum_{i=1}^N \left[ y_i \log(p_i) + (1-y_i) \log(1-p_i) \right] \\ & \textbf{Step 5: Gradient Derivation.} To find $T^*$, we compute the gradient $\frac{dL}{dT}$: \\ & \frac{dp_i}{dT} = p_i(1-p_i) \frac{s_i}{T^2} \\ & \frac{dL}{dT} = -\sum_{i=1}^N \left[ \frac{y_i}{p_i} - \frac{1-y_i}{1-p_i} \right] \frac{dp_i}{dT} = \sum_{i=1}^N (p_i - y_i) \frac{s_i}{T^2} \\ & \text{Setting $\frac{dL}{dT}=0$ yields the fixed-point equation for optimization.} \end{aligned}

## Variables

```json
[
  {
    "name": "s_i",
    "meaning": "Raw logit output from the neural network or classifier before softmax/sigmoid",
    "unit": "dimensionless (log-odds scale)"
  },
  {
    "name": "y_i",
    "meaning": "True binary label (0 or 1)",
    "unit": "dimensionless"
  },
  {
    "name": "T",
    "meaning": "Temperature scaling parameter controlling the sharpness of the probability distribution",
    "unit": "dimensionless"
  },
  {
    "name": "p_i",
    "meaning": "Calibrated probability estimate for class 1",
    "unit": "probability [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Collect a held-out validation dataset $D_{val} = \{(s_i, y_i)\}_{i=1}^N$ consisting of raw model logits and ground truth labels.
- 2. Define the negative log-likelihood loss function $L(T)$ as shown above.
- 3. Initialize $T$ to 1.0 (no scaling).
- 4. Use a numerical optimizer (e.g., L-BFGS or Newton-Raphson) to minimize $L(T)$ with respect to $T > 0$. Note that $L(T)$ is convex in $T$ for binary cross-entropy.
- 5. Store the optimal $T^*$.
- 6. For any new prediction with logit $s$, compute calibrated probability $p = \sigma(s/T^*)$.

## Numeric examples

```json
[
  {
    "setup": "Validation set size N=3. Labels y=[1, 0, 1]. Raw logits s=[2.0, -1.0, 3.0].",
    "steps": "Calculate initial probabilities at T=1: p=[0.88, 0.27, 0.95]. Compute NLL. Adjust T to reduce penalty on misconfident predictions. Suppose optimization converges to T*=1.5. New probs: p_new = sigma([2/1.5, -1/1.5, 3/1.5]) = sigma([1.33, -0.67, 2.0]) = [0.79, 0.34, 0.88]. Probabilities are pulled closer to 0.5 (sharpened less), reducing overconfidence.",
    "expected": "Calibrated probabilities closer to empirical frequencies in the validation set."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "On Calibration of Modern Neural Networks", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Chuan Guo, Geoff Pleiss, Yu Sun, Kilian Q. Weinberger", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.48550/arXiv.1705.02377", "doi": "10.48550/arXiv.1705.02377", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1705.02377", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


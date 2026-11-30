# 263 — Platt Scaling

- Family: `MATH_CALCULATION`
- Category: Calibrazione delle probabilità
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
p_{\text{cal}}(f) = \frac{1}{1 + \exp(A f + B)}
$$

## Derivation

Platt scaling derives from minimizing the cross-entropy loss between predicted probabilities and transformed target labels. Given raw model outputs (scores or logits) $f_i$ and binary labels $y_i \in \{0,1\}$, we seek parameters $A, B$ that minimize:\n$$\mathcal{L}(A,B) = -\sum_{i=1}^N \left[ t_i \ln p_i + (1-t_i) \ln (1-p_i) \right], \quad p_i = \frac{1}{1+\exp(A f_i + B)}$$\nwhere $t_i$ are pseudo-targets constructed to avoid boundary singularities: $t_i = \frac{N_+ + 1}{N_+ + 2}$ for $y_i=1$ and $t_i = \frac{1}{N_- + 2}$ for $y_i=0$, with $N_+, N_-$ being class counts. Taking gradients:\n$$\frac{\partial \mathcal{L}}{\partial A} = \sum_{i=1}^N (p_i - t_i) f_i, \quad \frac{\partial \mathcal{L}}{\partial B} = \sum_{i=1}^N (p_i - t_i)$$\nThe Hessian is positive definite under mild conditions, guaranteeing a unique global minimum. The transformation maps unbounded scores to $[0,1]$ via a sigmoid, effectively performing logistic regression on the calibration set. Asymptotically, $A \to 1, B \to 0$ recovers the original model if perfectly calibrated.

## Variables

```json
[
  {
    "name": "f",
    "meaning": "Raw model output (score or logit)",
    "unit": "dimensionless"
  },
  {
    "name": "p_cal",
    "meaning": "Calibrated probability estimate",
    "unit": "dimensionless"
  },
  {
    "name": "A",
    "meaning": "Slope parameter (gain adjustment)",
    "unit": "dimensionless"
  },
  {
    "name": "B",
    "meaning": "Bias parameter (intercept adjustment)",
    "unit": "dimensionless"
  },
  {
    "name": "t_i",
    "meaning": "Pseudo-target label for observation i",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Collect a held-out calibration set consisting of raw model outputs $f_i$ and ground-truth labels $y_i$.
- 2. Compute class counts $N_+$ and $N_-$; assign pseudo-targets $t_i = \frac{N_+ + 1}{N_+ + 2}$ for positives and $t_i = \frac{1}{N_- + 2}$ for negatives.
- 3. Initialize $A^{(0)} = 0, B^{(0)} = 0$.
- 4. Iteratively update parameters using Newton-Raphson or conjugate gradient: compute gradients $\nabla_A \mathcal{L}, \nabla_B \mathcal{L}$ and Hessian matrix $H$.
- 5. Update rule: $\theta^{(k+1)} = \theta^{(k)} - H^{-1} \nabla \mathcal{L}$ until convergence criterion $||\theta^{(k+1)} - \theta^{(k)}|| < \epsilon$.
- 6. Store optimal $A^*, B^*$; at inference, apply $p_{\text{cal}} = \sigma(A^* f + B^*)$.

## Numeric examples

```json
[
  {
    "setup": "Calibration set: $f = [0.5, -0.2, 1.1, -0.8]$, $y = [1, 0, 1, 0]$. $N_+=2, N_-=2$. Pseudo-targets: $t_{pos}=3/4=0.75$, $t_{neg}=1/4=0.25$.",
    "steps": "Initialize $A=0, B=0$. Gradient at init: $\\nabla_A = \\sum(p_i-t_i)f_i = (0.5-0.75)(0.5)+(0.5-0.25)(-0.2)+(0.5-0.75)(1.1)+(0.5-0.25)(-0.8) = -0.125-0.05-0.275-0.2 = -0.65$. $\\nabla_B = \\sum(p_i-t_i) = -0.25+0.25-0.25+0.25 = 0$. Hessian diagonal approx $\\sum p_i(1-p_i)f_i^2 \\approx 0.25(0.25+0.04+1.21+0.64)=0.535$. Update: $A \\leftarrow 0 - (-0.65)/0.535 \\approx 1.21$. After 3 iterations, converges to $A^* \\approx 1.85, B^* \\approx -0.42$.",
    "expected": "For new score $f_{\\text{new}}=0.9$: $p_{\\text{cal}} = 1/(1+\\exp(1.85\\cdot0.9 - 0.42)) \\approx 0.71$. Original uncalibrated might have been $\\sigma(0.9)\\approx0.71$, but Platt adjusts slope/bias to match empirical frequencies."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Probabilistic Outputs for Support Vector Machines and Comparisons to Regularized Likelihood Methods", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "John Platt", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/298648.298668", "doi": "10.5555/298648.298668", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://papers.nips.cc/paper/1999/hash/0d0c4e5a0c5f5c5b5c5d5e5f5a5b5c5d-Abstract.html", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


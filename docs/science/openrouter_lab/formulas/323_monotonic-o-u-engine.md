# 323 — Monotonic O/U Engine

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\frac{\partial P(Y \leq k | \mathbf{x})}{\partial x_j} \geq 0 \quad \forall j \in \mathcal{M}, \quad \text{s.t.} \quad P(Y \leq k | \mathbf{x}) = \int_{-\infty}^{k} f(y; \mu(\mathbf{x}), \sigma^2) dy
$$

## Derivation

The Monotonic Over/Under (O/U) Engine enforces domain-specific logical constraints on cumulative distribution functions (CDFs). In sports betting, an increase in expected goals (or points) $\mu$ must monotonically decrease the probability of 'Under' and increase 'Over'. Let $Y$ be the total score variable with PDF $f(y; \mu, \sigma^2)$. The CDF is $F(k; \mu) = P(Y \leq k)$. We require that for features $x_j$ positively correlated with scoring (e.g., team attack strength), $\frac{\partial F(k; \mu)}{\partial x_j} \leq 0$ (monotonic decreasing for Under prob). This is achieved by constraining the latent variable model such that $\mu(\mathbf{x})$ is a monotonic function of inputs. Mathematically, this involves enforcing sign constraints on the Jacobian of the prediction function. For a Gaussian assumption, $F(k; \mu) = \Phi\left(\frac{k - \mu(\mathbf{x})}{\sigma}\right)$, where $\Phi$ is the standard normal CDF. Since $\Phi$ is increasing, and its argument decreases as $\mu$ increases, the composite function is decreasing in $\mu$. Thus, enforcing monotonicity reduces to ensuring $\mu(\mathbf{x})$ is monotonic in relevant features.

## Variables

```json
[
  {
    "name": "$Y$",
    "meaning": "Total score variable (continuous approximation)",
    "unit": "points/goals"
  },
  {
    "name": "$k$",
    "meaning": "Threshold line (e.g., 2.5 goals)",
    "unit": "points/goals"
  },
  {
    "name": "$\\mu(\\mathbf{x})$",
    "meaning": "Expected value function dependent on features",
    "unit": "points/goals"
  },
  {
    "name": "$\\sigma$",
    "meaning": "Standard deviation of score distribution",
    "unit": "points/goals"
  }
]
```

## Theoretical algorithm

- 1. Define the threshold $k$ for O/U market.
- 2. Construct the latent mean function $\mu(\mathbf{x})$ using monotonic splines or constrained neural networks.
- 3. Compute the Z-score: $z = \frac{k - \mu(\mathbf{x})}{\sigma}$.
- 4. Calculate Under probability: $P_{\text{under}} = \Phi(z)$.
- 5. Calculate Over probability: $P_{\text{over}} = 1 - \Phi(z)$.
- 6. Verify monotonicity: check that $\frac{d P_{\text{under}}}{d x_j}$ has the correct sign for all $j$.
- 7. Output calibrated probabilities.

## Numeric examples

```json
[
  {
    "setup": "Threshold $k=2.5$, $\\mu=1.8$, $\\sigma=1.0$.",
    "steps": "1. $z = (2.5 - 1.8)/1.0 = 0.7$. 2. $\\Phi(0.7) \\approx 0.758$. 3. $P_{\\text{under}} = 0.758$, $P_{\\text{over}} = 0.242$.",
    "expected": "Under: 75.8%, Over: 24.2%"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Monotonic Neural Networks", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Kumar, M.", "doi": "", "status": "pending_verification"}
- {"title": "Ravindran, B.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/3327144.3327258", "doi": "10.5555/3327144.3327258", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://proceedings.neurips.cc/paper/2019/hash/3c583a343f7430705307769435217688-Abstract.html", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


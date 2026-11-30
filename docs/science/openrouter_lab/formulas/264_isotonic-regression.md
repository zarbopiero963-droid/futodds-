# 264 — Isotonic Regression

- Family: `MATH_CALCULATION`
- Category: Calibrazione delle probabilità
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\hat{y} = \underset{g \in \mathcal{I}}{\operatorname{argmin}} \sum_{i=1}^N w_i \bigl(y_i - g(x_i)\bigr)^2, \quad \mathcal{I} = \{ g : x_1 \leq x_2 \Rightarrow g(x_1) \leq g(x_2) \}
$$

## Derivation

Isotonic regression solves a constrained least-squares problem over the convex cone of non-decreasing functions. Given paired observations $(x_i, y_i)$ with weights $w_i > 0$, the objective is strictly convex in the block averages. By the Karush-Kuhn-Tucker conditions, the solution must satisfy the pool adjacent violators principle (PAVA): whenever two adjacent blocks violate monotonicity ($\bar{y}_j > \bar{y}_{j+1}$), they are merged and replaced by their weighted average. Formally, let $\mathcal{B} = \{B_1, \dots, B_k\}$ be a partition of indices sorted by $x_i$. Define block mean $\mu_j = \frac{\sum_{i \in B_j} w_i y_i}{\sum_{i \in B_j} w_i}$. The algorithm iteratively finds $j$ such that $\mu_j > \mu_{j+1}$, replaces $B_j \cup B_{j+1}$ with a single block having weight $W = W_j + W_{j+1}$ and value $\mu = (W_j \mu_j + W_{j+1} \mu_{j+1})/W$, and repeats until $\mu_1 \leq \mu_2 \leq \dots \leq \mu_k$. This yields the unique projection of $y$ onto $\mathcal{I}$ under the weighted $\ell_2$ norm.

## Variables

```json
[
  {
    "name": "x_i",
    "meaning": "Raw model score or feature for observation i",
    "unit": "dimensionless"
  },
  {
    "name": "y_i",
    "meaning": "Observed outcome (binary or smoothed probability)",
    "unit": "dimensionless"
  },
  {
    "name": "w_i",
    "meaning": "Observation weight (often 1 or inverse variance)",
    "unit": "dimensionless"
  },
  {
    "name": "\\hat{y}_i",
    "meaning": "Calibrated probability output",
    "unit": "dimensionless"
  },
  {
    "name": "\\mu_j",
    "meaning": "Weighted mean of block j",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Sort calibration pairs $(x_i, y_i)$ in non-decreasing order of $x_i$.
- 2. Initialize $k=N$ blocks, each containing one observation with weight $w_i$ and value $y_i$.
- 3. Scan left-to-right to locate adjacent blocks $j, j+1$ where $\mu_j > \mu_{j+1}$.
- 4. If found, merge blocks: new weight $W_{\text{new}} = W_j + W_{j+1}$, new value $\mu_{\text{new}} = (W_j \mu_j + W_{j+1} \mu_{j+1})/W_{\text{new}}$.
- 5. Replace blocks $j, j+1$ with the merged block; decrement $k$ by 1.
- 6. Repeat steps 3–5 until no violations exist or $k=1$.
- 7. Assign $\hat{y}_i = \mu_j$ for all $i$ belonging to block $j$.

## Numeric examples

```json
[
  {
    "setup": "Sorted pairs: $(x,y) = [(0.1,1), (0.3,1), (0.2,0), (0.5,1)]$ → reorder by $x$: $[(0.1,1), (0.2,0), (0.3,1), (0.5,1)]$. Uniform weights $w_i=1$.",
    "steps": "Init blocks: $B_1=(0.1,1), B_2=(0.2,0), B_3=(0.3,1), B_4=(0.5,1)$. Check $B_1>B_2$? $1>0$ yes. Merge: $W=2, \\mu=0.5$. Blocks: $[(0.15,0.5), (0.3,1), (0.5,1)]$. Check $0.5>1$? No. Check $1>1$? No. Converged.",
    "expected": "Calibrated outputs: $\\hat{y}(0.1)=0.5, \\hat{y}(0.2)=0.5, \\hat{y}(0.3)=1.0, \\hat{y}(0.5)=1.0$. Step function preserves monotonicity while smoothing local noise."
  }
]
```

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


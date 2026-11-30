# 266 — Isotonic Regression (Pool Adjacent Violators Algorithm)

- Family: `MATH_CALCULATION`
- Category: Calibrazione delle probabilità
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\begin{aligned} & \text{Given pairs } (x_i, y_i)_{i=1}^N \text{ where } x_i \text{ are predicted probabilities and } y_i \in \{0,1\}. \\ & \text{Find non-decreasing step function } f: [0,1] \to [0,1] \text{ minimizing:} \\ & \min_{f} \sum_{i=1}^N w_i (f(x_i) - y_i)^2 \\ & \text{Subject to: } f(x_1) \leq f(x_2) \leq \dots \leq f(x_N) \quad \text{if } x_1 \leq x_2 \leq \dots \leq x_N \\ & \text{Solution via PAVA: Group adjacent indices into blocks where monotonicity holds.} \end{aligned}
$$

## Derivation

\begin{aligned} & \textbf{Step 1: Problem Formulation.} Isotonic regression seeks the best-fitting non-decreasing function to data points $(x_i, y_i)$. In calibration, $x_i$ are raw predicted probabilities and $y_i$ are actual outcomes (0 or 1). \\ & \textbf{Step 2: Weighted Least Squares.} We minimize the weighted sum of squared errors: $J(f) = \sum w_i (f(x_i) - y_i)^2$. For binary labels, weights are often uniform or based on sample frequency. \\ & \textbf{Step 3: Pool Adjacent Violators Algorithm (PAVA).} \\ & \quad \text{a. Sort data by } x_i. \\ & \quad \text{b. Initialize each point as its own block with value } y_i. \\ & \quad \text{c. Scan for violations: if block } j \text{ has mean } \bar{y}_j > \bar{y}_{j+1}, \text{ merge blocks } j \text{ and } j+1. \\ & \quad \text{d. The new block's value is the weighted average of merged values. \\ & \quad \text{e. Repeat until no violations exist.} \\ & \textbf{Step 4: Convex Hull Interpretation.} The solution corresponds to the greatest convex minorant of the cumulative sum diagram of the data. \\ & \textbf{Step 5: Interpolation.} For any query } x, f(x) \text{ is the value of the block containing } x \text{ (or interpolated between blocks if using continuous extension).} \end{aligned}

## Variables

```json
[
  {
    "name": "x_i",
    "meaning": "Predicted probability from the base model for sample i",
    "unit": "probability [0,1]"
  },
  {
    "name": "y_i",
    "meaning": "Actual outcome (1 if event occurred, 0 otherwise)",
    "unit": "dimensionless"
  },
  {
    "name": "w_i",
    "meaning": "Weight for sample i (often 1/N)",
    "unit": "inverse count"
  },
  {
    "name": "f(x)",
    "meaning": "Calibrated probability mapping function",
    "unit": "probability [0,1]"
  }
]
```

## Theoretical algorithm

- 1. Obtain a calibration dataset with pairs $(\hat{p}_i, y_i)$ where $\hat{p}_i$ are raw predictions.
- 2. Sort the dataset such that $\hat{p}_1 \leq \hat{p}_2 \leq \dots \leq \hat{p}_N$.
- 3. Initialize blocks $B_k = \{k\}$ with value $v_k = y_k$ and weight $w_k = 1$.
- 4. Iterate through the sorted list. If $v_j > v_{j+1}$ (violation of monotonicity), merge block $j$ and $j+1$.
- 5. Update the merged block's value to the weighted average: $v_{new} = \frac{w_j v_j + w_{j+1} v_{j+1}}{w_j + w_{j+1}}$ and weight $w_{new} = w_j + w_{j+1}$.
- 6. Backtrack to check if merging created a violation with the previous block; repeat merges if necessary.
- 7. Continue until the sequence of block values is non-decreasing.
- 8. Construct the step function $f(\hat{p})$ where $f(\hat{p}) = v_k$ for $\hat{p}$ in block $k$.

## Numeric examples

```json
[
  {
    "setup": "Sorted predictions x=[0.1, 0.4, 0.6, 0.9], Outcomes y=[0, 1, 0, 1].",
    "steps": "Initial blocks: [(0.1,0), (0.4,1), (0.6,0), (0.9,1)]. Check monotonicity: 0<=1 (ok), 1>0 (violation at index 2-3). Merge (0.4,1) and (0.6,0). New block value = (1+0)/2 = 0.5. Sequence: [(0.1,0), (0.5,0.5), (0.9,1)]. Check: 0<=0.5 (ok), 0.5<=1 (ok). Final mapping: p<0.4 -> 0.0; 0.4<=p<0.6 -> 0.5; p>=0.6 -> 1.0.",
    "expected": "Calibrated probabilities: [0.0, 0.5, 0.5, 1.0]."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Least Absolute Deviations Best-Fitting Monotone Functions", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Robert G. Dykstra, Stephen C. Choi", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/03610919608831786", "doi": "10.1080/03610919608831786", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Isotonic Regression by Dynamic Programming", "doi": "", "status": "pending_verification"}
- {"title": "J.A. Brunk", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/aoms/1177728413", "doi": "10.1214/aoms/1177728413", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/journals/annals-of-mathematical-statistics/volume-26/issue-2/Isotonic-Regression-by-Dynamic-Programming/10.1214/aoms/1177728413.full", "doi": "10.1214/aoms/1177728413.full", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 303 — Shapley Value Model Contribution Analysis

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\phi_i(f, \mathcal{X}) = \sum_{S \subseteq \mathcal{F} \setminus \{i\}} \frac{|S|! (|\mathcal{F}| - |S| - 1)!}{|\mathcal{F}|!} \left[ f_S(x_S, x_{\bar{S}}) - f_{S \cup \{i\}}(x_{S \cup \{i\}}, x_{\bar{S}}) \right]
$$

## Derivation

Let $\mathcal{F}$ be the set of $d$ input features. For a fixed instance $x$, define a cooperative game $(\mathcal{F}, v)$ where the characteristic function $v(S) = f_S(x_S, x_{\bar{S}})$ denotes the model output when features in coalition $S$ are replaced by their conditional expectations (or sampled baselines) while $\bar{S}$ retains original values. The Shapley value $\phi_i$ is the unique allocation satisfying four axioms: (1) Efficiency: $\sum_i \phi_i = f(x) - \mathbb{E}[f(x')]$; (2) Symmetry: identical marginal contributors receive equal credit; (3) Dummy: features with zero marginal impact contribute nothing; (4) Additivity: contributions decompose linearly across model components. By averaging marginal contributions over all $|\mathcal{F}|!$ permutations weighted by combinatorial coalition probabilities, we obtain the closed-form expression above. This guarantees a fair, model-agnostic decomposition of prediction variance attributable to each feature.

## Variables

```json
[
  {
    "name": "$\\phi_i$",
    "meaning": "Contribution score for feature $i$",
    "unit": "prediction units"
  },
  {
    "name": "$f$",
    "meaning": "Trained predictive function",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathcal{F}$",
    "meaning": "Set of all input features",
    "unit": "count"
  },
  {
    "name": "$S$",
    "meaning": "Subset coalition of features",
    "unit": "set"
  },
  {
    "name": "$x_S, x_{\\bar{S}}$",
    "meaning": "Feature values in/out of coalition",
    "unit": "data units"
  }
]
```

## Theoretical algorithm

- 1. Fix prediction instance $x$ and select baseline reference $x'$ from training distribution.
- 2. Enumerate all subsets $S \subseteq \mathcal{F} \setminus \{i\}$ or draw $K$ random permutations.
- 3. For each subset, evaluate $f$ with features in $S$ at original values and $\bar{S}$ at baseline.
- 4. Compute marginal contribution $\Delta_i(S) = f_S - f_{S \cup \{i\}}$.
- 5. Weight each marginal by combinatorial factor $\frac{|S|!(d-|S|-1)!}{d!}$.
- 6. Sum weighted marginals to obtain $\phi_i$. Normalize if desired by total prediction range.

## Numeric examples

```json
[
  {
    "setup": "Binary classifier predicting churn with two features: $x_1$ (tenure), $x_2$ (support tickets). Baseline $x'=(0,0)$. Model outputs: $f(0,0)=0.2$, $f(1,0)=0.5$, $f(0,1)=0.3$, $f(1,1)=0.7$.",
    "steps": "Compute marginals for $x_1$: $\\Delta_1(\\emptyset)=0.2-0.5=-0.3$, $\\Delta_1(\\{2\\})=0.3-0.7=-0.4$. Weights: $w_\\emptyset=1/2$, $w_{\\{2\\}}=1/2$. $\\phi_1 = 0.5(-0.3)+0.5(-0.4)=-0.35$. Similarly $\\phi_2=-0.25$. Sum $=-0.6$, matching total deviation from baseline.",
    "expected": "$\\phi_1=-0.35$, $\\phi_2=-0.25$, residual attributed to interaction/intercept"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Value of Games with Many Players", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Shapley, L.S.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0097-2924(08)23196-6", "doi": "10.1016/S0097-2924(08)23196-6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Unified Approach to Interpreting Model Predictions", "doi": "", "status": "pending_verification"}
- {"title": "Lundberg, S.M., Lee, S.-I.", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/3295222.3295249", "doi": "10.5555/3295222.3295249", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


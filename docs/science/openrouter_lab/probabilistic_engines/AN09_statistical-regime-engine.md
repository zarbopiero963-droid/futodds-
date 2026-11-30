# AN09 — Markov-Switching Model (MSM)

- Family: `PROBABILISTIC_ENGINE`
- Category: 12 advanced analytical systems
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`, `deepseek/deepseek-r1-0528`

## Equation

$$
\begin{aligned} & \text{Transition:} \quad P(S_t = j | S_{t-1} = i) = p_{ij} \\ & \text{Emission:} \quad y_t | S_t = i \sim f_i(y_t; \theta_i) \\ & \text{Likelihood:} \quad \mathcal{L}(\Theta) = \prod_{t=1}^T \left( \sum_{i=1}^K \xi_{it} f_i(y_t; \theta_i) \right) \\ & \text{where} \quad \xi_{it} = P(S_t = i | y_{1:t-1}) \text{ (predicted state probability)} \end{aligned}
$$

## Derivation

\textbf{Likelihood Derivation:} \\ The marginal likelihood integrates over hidden states: \\ \[ \mathcal{L}(\Theta) = \sum_{s_1=1}^K \cdots \sum_{s_T=1}^K \left[ \prod_{t=1}^T f_{s_t}(y_t; \theta_{s_t}) \cdot P(s_1) \prod_{t=2}^T p_{s_{t-1}s_t} \right] \] \\ \textbf{EM Algorithm:} \\ 1. \textit{E-step:} Compute smoothed state probabilities $\gamma_{it} = P(S_t=i | y_{1:T})$ and transition counts $\zeta_{ijt} = P(S_{t-1}=i, S_t=j | y_{1:T})$ via forward-backward algorithm: \\ - Forward pass: $\alpha_{it} = f_i(y_t; \theta_i) \sum_j \alpha_{j,t-1} p_{ji}$ \\ - Backward pass: $\beta_{it} = \sum_j p_{ij} f_j(y_{t+1}; \theta_j) \beta_{j,t+1}$ \\ - $\gamma_{it} \propto \alpha_{it} \beta_{it}$, \; $\zeta_{ijt} \propto \alpha_{i,t-1} p_{ij} f_j(y_t; \theta_j) \beta_{jt}$ \\ 2. \textit{M-step:} Update parameters: \\ - $p_{ij} = \frac{\sum_{t=2}^T \zeta_{ijt}}{\sum_{t=2}^T \gamma_{i,t-1}}$ \\ - $\theta_i = \arg \max_{\theta} \sum_{t=1}^T \gamma_{it} \log f_i(y_t; \theta)$

## Variables

```json
[
  {
    "name": "S_t",
    "meaning": "Hidden state at time t",
    "unit": "dimensionless (categorical index)"
  },
  {
    "name": "y_t",
    "meaning": "Observed outcome at time t",
    "unit": "context-dependent (e.g., goals)"
  },
  {
    "name": "p_{ij}",
    "meaning": "Transition probability from state i to j",
    "unit": "dimensionless [0,1]"
  },
  {
    "name": "\\theta_i",
    "meaning": "Emission distribution parameters for state i",
    "unit": "varies by distribution"
  },
  {
    "name": "K",
    "meaning": "Number of hidden states",
    "unit": "dimensionless"
  },
  {
    "name": "T",
    "meaning": "Number of time points",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Initialize: Set initial parameters $\Theta^{(0)} = (P^{(0)}, \theta^{(0)})$ and $K$
- 2. Forward pass: Compute $\alpha_{it}$ for $t=1$ to $T$ via recursion: $\alpha_{it} = f_i(y_t; \theta_i) \sum_j \alpha_{j,t-1} p_{ji}$ with $\alpha_{i1} = P(S_1=i) f_i(y_1; \theta_i)$
- 3. Backward pass: Compute $\beta_{it}$ for $t=T$ to $1$: $\beta_{it} = \sum_j p_{ij} f_j(y_{t+1}; \theta_j) \beta_{j,t+1}$ with $\beta_{iT}=1$
- 4. Smoothed probabilities: $\gamma_{it} = \frac{\alpha_{it} \beta_{it}}{\sum_j \alpha_{jt} \beta_{jt}}$, $\zeta_{ijt} = \frac{\alpha_{i,t-1} p_{ij} f_j(y_t; \theta_j) \beta_{jt}}{\sum_{i,j} \alpha_{i,t-1} p_{ij} f_j(y_t; \theta_j) \beta_{jt}}$
- 5. M-step: Update $p_{ij} = \frac{\sum_{t=2}^T \zeta_{ijt}}{\sum_{t=2}^T \gamma_{i,t-1}}$, $\theta_i = \arg \max_{\theta} \sum_{t=1}^T \gamma_{it} \log f_i(y_t; \theta)$
- 6. Check convergence: If $|\mathcal{L}^{(k)} - \mathcal{L}^{(k-1)}| < \epsilon$, stop; else repeat from Step 2

## Numeric examples

```json
[
  {
    "setup": "Two states (K=2). Data: y = [0, 2, 3, 1, 0] (goals in 5 matches). Initial: $\\lambda_1=0.5$, $\\lambda_2=2.0$, $P = \\begin{bmatrix} 0.8 & 0.2 \\\\ 0.3 & 0.7 \\end{bmatrix}$, $P(S_1=1)=0.6$",
    "steps": "1. Forward pass (t=1): $\\alpha_{11} = 0.6 \\times \\text{Poisson}(0;0.5) = 0.6 \\times 0.6065 = 0.3639$, $\\alpha_{21} = 0.4 \\times \\text{Poisson}(0;2.0) = 0.4 \\times 0.1353 = 0.0541$ → Normalize $\\gamma_{11}=0.8706$, $\\gamma_{21}=0.1294$. \\\\ 2. t=2: $\\alpha_{12} = \\text{Poisson}(2;0.5) \\times (0.8\\times0.8706 + 0.3\\times0.1294) = 0.0758\\times0.724 = 0.0549$, $\\alpha_{22} = \\text{Poisson}(2;2.0)\\times(0.2\\times0.8706 + 0.7\\times0.1294)=0.2707\\times0.289=0.0782$ → $\\gamma_{12}=0.412$, $\\gamma_{22}=0.588$ \\\\ (Continuing, then backward pass and M-step omitted for brevity)",
    "expected": "After 10 EM iterations (example): $\\lambda_1 \\approx 0.3$, $\\lambda_2 \\approx 1.8$, $P \\approx \\begin{bmatrix} 0.9 & 0.1 \\\\ 0.2 & 0.8 \\end{bmatrix}$. Smoothed $\\gamma_{t1}$: [0.95, 0.7, 0.1, 0.6, 0.98] → low-scoring state dominates matches 1,5."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Online Changepoint Detection", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Matthew J. Daniels", "doi": "", "status": "pending_verification"}
- {"title": "Robert E. Kass", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/01621459.2012.664083", "doi": "10.1080/01621459.2012.664083", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A New Approach to the Economic Analysis of Nonstationary Time Series and the Business Cycle", "authors": "Hamilton, J. D.", "year": 1989, "doi": "10.2307/1912559", "url": "https://doi.org/10.2307/1912559", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Tutorial on Hidden Markov Models and Selected Applications in Speech Recognition", "authors": "Rabiner, L. R.", "year": 1989, "doi": "10.1109/5.18626", "url": "https://doi.org/10.1109/5.18626", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Finite Mixture and Markov Switching Models", "authors": "Frühwirth-Schnatter, S.", "year": 2006, "doi": "10.1007/978-0-387-35768-3", "url": "https://doi.org/10.1007/978-0-387-35768-3", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Time-varying transition probabilities for Markov regime switching models", "authors": "Diebold, F. X., Lee, J.-H., Weinbach, G. C.", "year": 1994, "doi": "10.1016/0304-4076(94)90092-2", "url": "https://doi.org/10.1016/0304-4076(94)90092-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A New Approach to the Economic Analysis of Nonstationary Time Series and the Business Cycle", "doi": "", "status": "pending_verification"}
- {"title": "Hamilton, J.D.", "doi": "", "status": "pending_verification"}
- {"title": "Regime Switching Models in Sports", "doi": "", "status": "pending_verification"}
- {"title": "Angelini, G.; De Angelis, L.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-71815-6_9", "doi": "10.1007/978-3-319-71815-6_9", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Unresolved: the catalogue entry gives only the name 'Statistical Regime Engine' and the family label PROBABILISTIC\\_ENGINE. No documentary original formula, vendor specification, or canonical definition is supplied. The following is a generic, standard-science reference card for what the name most plausibly denotes, NOT an attributed Futodds formula. Generic Markov regime-switching model: } S_t \\in \\{1,\\dots,K\\},\\quad P(S_t=j\\mid S_{t-1}=i)=p_{ij},\\quad y_t \\mid S_t=k \\sim f_k(y_t\\mid \\theta_k,\\mathcal{F}_{t-1}).",
    "formula_name": "Statistical Regime Engine (generic regime-switching probabilistic framework)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\begin{aligned} & \\text{Transition:} \\quad P(S_t = j | S_{t-1} = i) = p_{ij} \\\\ & \\text{Emission:} \\quad y_t | S_t = i \\sim f_i(y_t; \\theta_i) \\\\ & \\text{Likelihood:} \\quad \\mathcal{L}(\\Theta) = \\prod_{t=1}^T \\left( \\sum_{i=1}^K \\xi_{it} f_i(y_t; \\theta_i) \\right) \\\\ & \\text{where} \\quad \\xi_{it} = P(S_t = i | y_{1:t-1}) \\text{ (predicted state probability)} \\end{aligned}",
    "formula_name": "Markov-Switching Model (MSM)"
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
      "qwen/qwen3.7-flash": "lambda_t=frac{p(d_{1:t}|h_1)}{p(d_{1:t}|h_0)}=frac{intp(d_{1:t}|\\theta_1)p(\\theta_1)d\\theta_1}{intp(d_{1:t}|\\theta_0)p(\\theta_0)d\\theta_0}",
      "anthropic/claude-haiku-5.5": "\\text{unresolved:thecatalogueentrygivesonlythename'statisticalregimeengine'andthefamilylabelprobabilistic\\_engine.nodocumentaryoriginalformulavendorspecificationorcanonicaldefinitionissupplied.thefollowingisagenericstandard-sciencereferencecardforwhatthenamemostplausiblydenotesnotanattributedfutoddsformula.genericmarkovregime-switchingmodel:}s_t\\in\\{1\\dotsk\\}\\quadp(s_t=j\\mids_{t-1}=i)=p_{ij}\\quady_t\\mids_t=k\\simf_k(y_t\\mid\\theta_k\\mathcal{f}_{t-1}).",
      "deepseek/deepseek-r1-0528": "\\begin{aligned}&\\text{transition:}\\quadp(s_t=j|s_{t-1}=i)=p_{ij}\\\\&\\text{emission:}\\quady_t|s_t=i\\simf_i(y_t\\theta_i)\\\\&\\text{likelihood:}\\quad\\mathcal{l}(\\theta)=\\prod_{t=1}^t(sum_{i=1}^k\\xi_{it}f_i(y_t\\theta_i))\\\\&\\text{where}\\quad\\xi_{it}=p(s_t=i|y_{1:t-1})\\text{(predictedstateprobability)}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\theta_0\\theta_1$",
        "$d_{1:t}$",
        "$lambda_t$",
        "$p(h_i)$"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\theta_k",
        "\\xi_{t|t}",
        "k",
        "p_{ij}",
        "s_t",
        "y_t"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\theta_i",
        "k",
        "p_{ij}",
        "s_t",
        "t",
        "y_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/01621459.2012.664083",
        "authors",
        "bayesianonlinechangepointdetection",
        "doi",
        "https://www.tandfonline.com/doi/abs/10.1080/01621459.2012.664083",
        "matthewj.daniels",
        "roberte.kass",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-0-387-35768-3",
        "10.1016/0304-4076(94)90092-2",
        "10.1109/5.18626",
        "10.2307/1912559"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/978-3-319-71815-6_9",
        "10.2307/1912559",
        "anewapproachtotheeconomicanalysisofnonstationarytimeseriesandthebusinesscycle",
        "angelinig.deangelisl.",
        "authors",
        "doi",
        "hamiltonj.d.",
        "https://doi.org/10.1007/978-3-319-71815-6_9",
        "https://doi.org/10.2307/1912559",
        "regimeswitchingmodelsinsports",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "STANDARD_SCIENTIFIC",
      "anthropic/claude-haiku-5.5": "STILL_UNRESOLVED",
      "deepseek/deepseek-r1-0528": "STANDARD_SCIENTIFIC"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Strong evidence for regime change. Posterior prob > 97%.",
      "anthropic/claude-haiku-5.5": "Filtered probability of the high-volatility regime rises from 0.30 to 0.78 after the observation, a plausible Bayesian update; prediction for t+1: \\xi_{t+1|t}=P^\\top\\xi_{t|t} = (0.95\\cdot0.217+0.10\\cdot0.783, 0.05\\cdot0.217+0.90\\cdot0.783) \\approx (0.284, 0.716).",
      "deepseek/deepseek-r1-0528": "After 10 EM iterations (example): $\\lambda_1 \\approx 0.3$, $\\lambda_2 \\approx 1.8$, $P \\approx \\begin{bmatrix} 0.9 & 0.1 \\\\ 0.2 & 0.8 \\end{bmatrix}$. Smoothed $\\gamma_{t1}$: [0.95, 0.7, 0.1, 0.6, 0.98] → low-scoring state dominates matches 1,5."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


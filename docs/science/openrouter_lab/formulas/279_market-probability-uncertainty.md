# 279 — Market-Implied Probability with Uncertainty (Bayesian Calibration of Implied Probabilities)

- Family: `MATH_CALCULATION`
- Category: Incertezza matematica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\begin{aligned}
&\text{Observed market odds (decimal) for outcome }i:\quad o_i \\ 
&\text{Implied market probability (raw): }\quad p^{(m)}_i = \frac{1}{o_i},\\
&\text{Normalized implied probability (market-implied): }\quad \tilde p^{(m)}_i = \frac{p^{(m)}_i}{\sum_j p^{(m)}_j},\\
&\text{Bayesian posterior for true probability vector }\mathbf{p}=(p_1,\dots,p_K):\\
&\quad p(\mathbf{p}\mid\tilde{\mathbf{p}}^{(m)},\alpha) = \mathrm{Dirichlet}\left(\mathbf{p};\,\boldsymbol{\alpha}'\right),\\
&\quad \boldsymbol{\alpha}' = \alpha_0\,\tilde{\mathbf{p}}^{(m)} + \boldsymbol{\alpha}^{(0)},\\
&\text{Posterior mean (point estimate): }\quad \mathbb{E}[p_i\mid\cdot]=\frac{\alpha'_i}{\sum_j\alpha'_j}.\\
\end{aligned}
$$

## Derivation

\textbf{Derivation and theoretical justification:}\\
1) Market provides decimal odds o_i for mutually exclusive outcomes i=1..K. Simple inversion yields raw implied probabilities p^{(m)}_i = 1/o_i. Because of bookmaker margin/vig, raw probabilities usually sum to greater than 1; normalize by total mass to obtain \tilde p^{(m)}_i = p^{(m)}_i / \sum_j p^{(m)}_j. This yields a categorical probability vector on the simplex.\\
2) Treat \tilde{\mathbf{p}}^{(m)} as noisy observations of the true unknown probability vector \mathbf{p}. Use a conjugate Bayesian model: categorical likelihood (if we had observed counts) with Dirichlet prior. In the absence of counts, interpret market implied probabilities as center of an empirical Dirichlet pseudo-count vector. Let prior be Dirichlet(\boldsymbol{\alpha}^{(0)}) (common choices: uniform alpha^{(0)}_i=1 or a small symmetric prior). Represent market information as pseudo-counts proportional to \tilde{\mathbf{p}}^{(m)} scaled by an information strength hyperparameter \alpha_0 >=0. Then posterior Dirichlet parameters are \boldsymbol{\alpha}' = \boldsymbol{\alpha}^{(0)} + \alpha_0\,\tilde{\mathbf{p}}^{(m)}.\\
3) Posterior mean is standard for Dirichlet: E[p_i]=\alpha'_i / \sum_j\alpha'_j. Posterior covariance: Cov[p_i,p_j]=\frac{\alpha'_i(\delta_{ij}(S-\alpha'_i)-\alpha'_j)}{S^2(S+1)} where S=\sum_k\alpha'_k.\\
4) Uncertainty quantification: credible intervals for p_i obtained from marginal Beta distributions when K=2 or via Monte Carlo draws from Dirichlet(\alpha'). The strength \alpha_0 controls posterior concentration: as \alpha_0\to0 the posterior equals prior; as \alpha_0\to\infty the posterior concentrates at \tilde{\mathbf{p}}^{(m)}.\\

## Variables

```json
[
  {
    "name": "o_i",
    "meaning": "observed decimal market odds for outcome i",
    "unit": "dimensionless"
  },
  {
    "name": "p^{(m)}_i",
    "meaning": "raw implied market probability 1/o_i",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "\\tilde p^{(m)}_i",
    "meaning": "normalized market-implied probability after removing margin",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "\\mathbf{p}=(p_1,...,p_K)",
    "meaning": "true (unknown) probabilities for each mutually exclusive outcome",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "\\boldsymbol{\\alpha}^{(0)}",
    "meaning": "Dirichlet prior pseudo-count parameters",
    "unit": "counts (dimensionless)"
  },
  {
    "name": "\\alpha_0",
    "meaning": "market information strength hyperparameter (pseudo-count scale)",
    "unit": "counts (dimensionless)"
  },
  {
    "name": "\\boldsymbol{\\alpha}'",
    "meaning": "posterior Dirichlet parameters = \\boldsymbol{\\alpha}^{(0)} + \\alpha_0 \\tilde{\\mathbf{p}}^{(m)}",
    "unit": "counts (dimensionless)"
  },
  {
    "name": "S",
    "meaning": "sum of Dirichlet parameters S=\\sum_j\\alpha'_j",
    "unit": "counts (dimensionless)"
  }
]
```

## Theoretical algorithm

- 1. Collect decimal odds o_i for all K mutually exclusive outcomes (ensure completeness).
- 2. Compute raw implied probabilities p^{(m)}_i = 1/o_i and normalize to remove the bookmaker margin: \tilde p^{(m)}_i = p^{(m)}_i / \sum_j p^{(m)}_j.
- 3. Choose a Dirichlet prior \boldsymbol{\alpha}^{(0)} reflecting prior belief; choose market strength hyperparameter \alpha_0 reflecting how much weight to assign to market-implied information.
- 4. Compute posterior Dirichlet parameters \alpha'_i = \alpha^{(0)}_i + \alpha_0\,\tilde p^{(m)}_i and S=\sum_i\alpha'_i.
- 5. Compute posterior mean estimates \hat p_i = \alpha'_i / S and posterior covariance matrix with elements Cov[p_i,p_j]=\frac{\alpha'_i(\delta_{ij}(S-\alpha'_i)-\alpha'_j)}{S^2(S+1)}.
- 6. For interval uncertainty, either use closed-form marginal distributions (when K=2 marginal Beta) or draw Monte Carlo samples from Dirichlet(\alpha') to compute credible intervals and tails.
- 7. Optionally, if time series of market snapshots are available, treat each snapshot as additional pseudo-counts (sum pseudo-counts across time or model temporally with hierarchical Dirichlet).

## Numeric examples

```json
[
  {
    "setup": "Three-way market (K=3): decimal odds o = [2.0, 3.5, 4.0] for outcomes A,B,C. Choose symmetric prior alpha^{(0)}_i=1 (uniform) and market strength alpha_0=20.",
    "steps": "1) Compute p^{(m)} = [0.5, 0.285714, 0.25]; sum=1.035714. 2) Normalize: \\tilde p^{(m)} = p^{(m)}/1.035714 = [0.48276, 0.27586, 0.24138]. 3) Posterior alphas: alpha' = 1 + 20*\\tilde p^{(m)} = [1+9.6552, 1+5.5172, 1+4.8276] = [10.6552,6.5172,5.8276]. 4) S = 22.999999 ~23. 5) Posterior mean p_hat = alpha'/S = [0.46327,0.28335,0.25338]. 6) Approx marginal variance for p_1: Var[p_1]=alpha'_1( S- alpha'_1)/(S^2(S+1)) = 10.6552*(12.3448)/(23^2*24) ≈ (131.58)/(529*24)≈131.58/12696≈0.01036. 1-sigma ≈0.1018.",
    "expected": "Posterior point estimates ~[0.463,0.283,0.253] with appreciable uncertainty (~0.10 SD for first component)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Andrew Gelman, John B. Carlin, Hal S. Stern, David B. Dunson, Aki Vehtari, Donald B. Rubin", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b16018", "doi": "10.1201/b16018", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.taylorfrancis.com/books/mono/10.1201/b16018/bayesian-data-analysis-gelman-carlin-stern-dunson-vehtari-rubin", "doi": "10.1201/b16018/bayesian-data-analysis-gelman-carlin-stern-dunson-vehtari-rubin", "status": "pending_verification"}
- {"title": "Aitchison geometry of compositional data", "doi": "", "status": "pending_verification"}
- {"title": "John Aitchison", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF00573315", "doi": "10.1007/BF00573315", "status": "pending_verification"}
- {"title": "On the Interpretation of Betting Odds", "doi": "", "status": "pending_verification"}
- {"title": "David J. Daley, G. S. Chamblee", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n&\\text{Observed market odds (decimal) for outcome }i:\\quad o_i \\\\ \n&\\text{Implied market probability (raw): }\\quad p^{(m)}_i = \\frac{1}{o_i},\\\\\n&\\text{Normalized implied probability (market-implied): }\\quad \\tilde p^{(m)}_i = \\frac{p^{(m)}_i}{\\sum_j p^{(m)}_j},\\\\\n&\\text{Bayesian posterior for true probability vector }\\mathbf{p}=(p_1,\\dots,p_K):\\\\\n&\\quad p(\\mathbf{p}\\mid\\tilde{\\mathbf{p}}^{(m)},\\alpha) = \\mathrm{Dirichlet}\\left(\\mathbf{p};\\,\\boldsymbol{\\alpha}'\\right),\\\\\n&\\quad \\boldsymbol{\\alpha}' = \\alpha_0\\,\\tilde{\\mathbf{p}}^{(m)} + \\boldsymbol{\\alpha}^{(0)},\\\\\n&\\text{Posterior mean (point estimate): }\\quad \\mathbb{E}[p_i\\mid\\cdot]=\\frac{\\alpha'_i}{\\sum_j\\alpha'_j}.\\\\\n\\end{aligned}",
    "formula_name": "Market-Implied Probability with Uncertainty (Bayesian Calibration of Implied Probabilities)"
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
      "qwen/qwen3.7-flash": "\\text{var}(p_k\\midq_k)=p_k(1-p_k)(1+frac{1}{n_{\\text{eff}}})",
      "openai/gpt-5-mini": "\\begin{aligned}&\\text{observedmarketodds(decimal)foroutcome}i:\\quado_i\\\\&\\text{impliedmarketprobability(raw):}\\quadp^{(m)}_i=frac{1}{o_i}\\\\&\\text{normalizedimpliedprobability(market-implied):}\\quad\\tildep^{(m)}_i=frac{p^{(m)}_i}{sum_jp^{(m)}_j}\\\\&\\text{bayesianposteriorfortrueprobabilityvector}\\mathbf{p}=(p_1\\dotsp_k):\\\\&\\quadp(\\mathbf{p}\\mid\\tilde{\\mathbf{p}}^{(m)}\\alpha)=\\mathrm{dirichlet}(\\mathbf{p}\\\\boldsymbol{\\alpha}')\\\\&\\quad\\boldsymbol{\\alpha}'=\\alpha_0\\\\tilde{\\mathbf{p}}^{(m)}+\\boldsymbol{\\alpha}^{(0)}\\\\&\\text{posteriormean(pointestimate):}\\quad\\mathbb{e}[p_i\\mid\\cdot]=frac{\\alpha'_i}{sum_j\\alpha'_j}.\\\\\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "n_eff",
        "pk",
        "qk",
        "z"
      ],
      "openai/gpt-5-mini": [
        "\\alpha_0",
        "\\boldsymbol{\\alpha}'",
        "\\boldsymbol{\\alpha}^{(0)}",
        "\\mathbf{p}=(p_1...p_k)",
        "\\tildep^{(m)}_i",
        "o_i",
        "p^{(m)}_i",
        "s"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "openai/gpt-5-mini": [
        "10.1007/bf00573315",
        "10.1201/b16018",
        "aitchisongeometryofcompositionaldata",
        "andrewgelmanjohnb.carlinhals.sterndavidb.dunsonakivehtaridonaldb.rubin",
        "authors",
        "bayesiandataanalysis",
        "davidj.daleyg.s.chamblee",
        "doi",
        "https://doi.org/10.1007/bf00573315",
        "https://www.taylorfrancis.com/books/mono/10.1201/b16018/bayesian-data-analysis-gelman-carlin-stern-dunson-vehtari-rubin",
        "johnaitchison",
        "ontheinterpretationofbettingodds",
        "title",
        "url",
        "year"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# AN05 — Bayesian Nonparametric Pattern Mining

- Family: `PROBABILISTIC_ENGINE`
- Category: 12 advanced analytical systems
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(\text{pattern } \phi | \mathcal{D}) \propto P(\mathcal{D} | \phi) P(\phi) \\
\text{where } P(\phi) \sim \text{DP}(\alpha, G_0)
$$

## Derivation

1. Define base distribution $G_0$ over patterns (e.g., Dirichlet for multinomial)\\ 
2. Set concentration parameter $\alpha$\\ 
3. For observed sequence $\mathbf{x} = (x_1, \dots, x_T)$:\\ 
\quad \text{a. Assign latent cluster } z_t \sim \text{CRP}(\alpha) \\ 
\quad \text{b. Emit } x_t \sim F(\theta_{z_t}) \\ 
4. Infer posterior via MCMC/Gibbs sampling:\\ 
\quad P(z_t=k | \mathbf{z}_{-t}, \mathbf{x}) \propto \frac{n_{k,-t}}{T-1+\alpha} F(x_t|\theta_k) + \frac{\alpha}{T-1+\alpha} G_0(x_t)

## Variables

```json
[
  {
    "name": "$\\phi$",
    "meaning": "Discovered pattern (e.g., goal sequence)",
    "unit": "Dimensionless (pattern class)"
  },
  {
    "name": "$\\alpha$",
    "meaning": "Concentration parameter",
    "unit": "Dimensionless"
  },
  {
    "name": "$G_0$",
    "meaning": "Base probability distribution",
    "unit": "Probability measure"
  }
]
```

## Theoretical algorithm

- 1. Preprocess match sequences into discrete events (e.g., shot locations)
- 2. Initialize Chinese Restaurant Process (CRP) with concentration α
- 3. For each event in dataset:
-    a. Assign to existing pattern cluster with probability ∝ cluster size
-    b. Or create new pattern with probability ∝ α
- 4. Update pattern parameters given assigned events
- 5. Repeat assignments via Gibbs sampling until convergence
- 6. Extract high-probability patterns (e.g., '70% of Team X goals occur within 10 mins of corners')

## Numeric examples

```json
[
  {
    "setup": "Analyze 500 matches: Detect goal sequences. α=1.5, G_0=Dirichlet(1,1,1) for {open play, set piece, penalty}",
    "steps": "Gibbs sampling: After 2000 iterations, cluster 1: 120 goals, 85% set pieces; cluster 2: 350 goals, 92% open play",
    "expected": "P(Cluster1)≈0.24, P(goal_type|Cluster1) = [0.07, 0.85, 0.08]"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Fast Algorithms for Mining Association Rules in Large Databases", "authors": "Rakesh Agrawal, Ramakrishnan Srikant", "year": 1994, "doi": "", "url": "https://www.vldb.org/conf/1994/P487.PDF", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Mining Frequent Patterns without Candidate Generation", "authors": "Jiawei Han, Jian Pei, Yiwen Yin", "year": 2000, "doi": "10.1145/342009.335372", "url": "https://doi.org/10.1145/342009.335372", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing", "authors": "Yoav Benjamini, Yosef Hochberg", "year": 1995, "doi": "10.1111/j.2517-6161.1995.tb02031.x", "url": "https://doi.org/10.1111/j.2517-6161.1995.tb02031.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Introduction to Data Mining (2nd ed.)", "authors": "Pang-Ning Tan, Michael Steinbach, Anuj Karpatne, Vipin Kumar", "year": 2018, "doi": "", "url": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Nonparametric Models for Multi-way Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Teh, Y.W., Jordan, M.I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/MSP.2010.33", "doi": "10.1109/MSP.2010.33", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\mathrm{supp}(X)=\\frac{|\\{t\\in D: X\\subseteq t\\}|}{|D|},\\qquad \\mathrm{conf}(X\\Rightarrow Y)=\\frac{\\mathrm{supp}(X\\cup Y)}{\\mathrm{supp}(X)},\\\\ \\mathrm{lift}(X\\Rightarrow Y)=\\frac{\\mathrm{conf}(X\\Rightarrow Y)}{\\mathrm{supp}(Y)}.\\\\ \\text{Interest test: } \\chi^2 = \\sum_{i,j}\\frac{(O_{ij}-E_{ij})^2}{E_{ij}},\\quad E_{ij}=\\frac{R_i C_j}{N}.",
    "formula_name": "Pattern Discovery Engine (unsupervised pattern mining via frequent itemsets and sequential pattern statistics)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(\\text{pattern } \\phi | \\mathcal{D}) \\propto P(\\mathcal{D} | \\phi) P(\\phi) \\\\\n\\text{where } P(\\phi) \\sim \\text{DP}(\\alpha, G_0)",
    "formula_name": "Bayesian Nonparametric Pattern Mining"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}p(o_{1:t}|lambda)&=sum_{q_{1:t}}\\pi_{q_1}b_{q_1}(o_1)\\prod_{t=2}^ta_{q_{t-1}q_t}b_{q_t}(o_t)\\\\\\alpha_t(i)&=[sum_{j=1}^n\\alpha_{t-1}(j)a_{ji}]b_i(o_t)\\quad\\alpha_1(i)=\\pi_ib_i(o_1)\\\\\\hat{q}_{1:t}&=\\arg\\max_{q_{1:t}}p(q_{1:t}|o_{1:t}lambda)\\\\\\gamma_t(i)&=frac{\\alpha_t(i)\\beta_t(i)}{sum_{j=1}^n\\alpha_t(j)\\beta_t(j)}\\quad\\xi_t(ij)=frac{\\alpha_t(i)a_{ij}b_j(o_{t+1})\\beta_{t+1}(j)}{p(o_{1:t}|lambda)}\\end{aligned}",
      "anthropic/claude-haiku-5.5": "\\mathrm{supp}(x)=frac{|\\{t\\ind:x\\subseteqt\\}|}{|d|}\\qquad\\mathrm{conf}(xarrowy)=frac{\\mathrm{supp}(x\\cupy)}{\\mathrm{supp}(x)}\\\\\\mathrm{lift}(xarrowy)=frac{\\mathrm{conf}(xarrowy)}{\\mathrm{supp}(y)}.\\\\\\text{interesttest:}\\chi^2=sum_{ij}frac{(o_{ij}-e_{ij})^2}{e_{ij}}\\quade_{ij}=frac{r_ic_j}{n}.",
      "deepseek/deepseek-r1-0528": "p(\\text{pattern}\\phi|\\mathcal{d})\\proptop(\\mathcal{d}|\\phi)p(\\phi)\\\\\\text{where}p(\\phi)\\sim\\text{dp}(\\alphag_0)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "a_ij",
        "b_j(k)",
        "lambda",
        "o_t",
        "q_t",
        "t",
        "π_i"
      ],
      "anthropic/claude-haiku-5.5": [
        "conf(x=>y)",
        "d",
        "lift(x=>y)",
        "n",
        "o_ije_ij",
        "supp(x)"
      ],
      "deepseek/deepseek-r1-0528": [
        "$\\alpha$",
        "$\\phi$",
        "$g_0$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "anthropic/claude-haiku-5.5": [
        "10.1111/j.2517-6161.1995.tb02031.x",
        "10.1145/342009.335372",
        "fastalgorithmsforminingassociationrulesinlargedatabases",
        "introductiontodatamining(2nded.)"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1109/msp.2010.33",
        "authors",
        "bayesiannonparametricmodelsformulti-waydataanalysis",
        "doi",
        "https://doi.org/10.1109/msp.2010.33",
        "tehy.w.jordanm.i.",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Forward sum $P(O|\\lambda) \\approx 0.0187$. Viterbi path yields $Q=[1,2,2,2]$ with highest joint probability, identifying a shift from state 1 to state 2 after observation 2.",
      "anthropic/claude-haiku-5.5": "Lift 1.0 and tiny count: rule is rejected by min_support and min_lift filters; illustrates why absolute count floors are needed.",
      "deepseek/deepseek-r1-0528": "P(Cluster1)≈0.24, P(goal_type|Cluster1) = [0.07, 0.85, 0.08]"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


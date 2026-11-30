# PB14 — Markov Chain State-Transition for Conditional Probabilities

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(X_{t+\Delta} = y \mid X_t = x) = Q_{x,y}(t, \Delta) \\ P(\text{Target} \mid \text{State}_t) = \sum_{\text{paths}} P(\text{path}) \cdot \mathbf{1}_{\text{path} \in \text{Target}}
$$

## Derivation

From Markov property: Future state depends only on current state. \\ For finite state space, define transition matrix \mathbf{Q}(t) = [q_{ij}(t)] where q_{ij}(t) = P(X_{t+1} = j \mid X_t = i). \\ Target probability is the sum of probabilities of all paths from current state to target states.

## Variables

```json
[
  {
    "name": "X_t",
    "meaning": "State at time t (e.g., score, cards, time)",
    "unit": "dimensionless (categorical)"
  },
  {
    "name": "Q_{x,y}(t, \\Delta)",
    "meaning": "Transition probability from state x to y in time \\Delta",
    "unit": "probability"
  },
  {
    "name": "\\Delta",
    "meaning": "Time step size",
    "unit": "minutes"
  }
]
```

## Theoretical algorithm

- 1. Define state space S (e.g., score differential, time, red cards)
- 2. Estimate transition matrix \mathbf{Q} from historical data: q_{ij} = \frac{n_{ij}}{\sum_k n_{ik}}
- 3. For current state s_t at time t, compute P(target | s_t) by: \\ (a) Backward induction: Solve Bellman equations from match end \\ (b) Monte Carlo: Simulate N paths to final whistle, count target outcomes
- 4. Marginalize over unobserved variables (e.g., team fatigue) if needed

## Numeric examples

```json
[
  {
    "setup": "State = goal difference. Current: Home leads 1-0 at t=60. Target: Home win. \\Delta = 1 min. Q: \\\\ P(goal_{home}) = 0.01, P(goal_{away}) = 0.008, P(no goal) = 0.982",
    "steps": "Simulate 10,000 paths: \\\\ - 7,100 end with home win (GD>0) \\\\ - 2,200 draw (GD=0) \\\\ - 700 away win (GD<0) \\\\ P(home win) = 7100/10000",
    "expected": "71.0%"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Andrew Gelman", "doi": "", "status": "pending_verification"}
- {"title": "John B. Carlin", "doi": "", "status": "pending_verification"}
- {"title": "Hal S. Stern", "doi": "", "status": "pending_verification"}
- {"title": "David B. Dunson", "doi": "", "status": "pending_verification"}
- {"title": "Aki Vehtari", "doi": "", "status": "pending_verification"}
- {"title": "Donald B. Rubin", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b17140", "doi": "10.1201/b17140", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.routledge.com/Bayesian-Data-Analysis/Gelman-Carlin-Stern-Dunson-Vehtari-Rubin/p/book/9781439840955", "doi": "", "status": "pending_verification"}
- {"title": "Inference for Discrete Dynamic Systems", "doi": "", "status": "pending_verification"}
- {"title": "S. L. Scott", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/ss/1040292633", "doi": "10.1214/ss/1040292633", "status": "pending_verification"}
- {"title": "https://projecteuclid.org/journals/statistical-science/volume-17/issue-3/Inference-for-Discrete-Dynamic-Systems/10.1214/ss/1040292633.full", "doi": "10.1214/ss/1040292633.full", "status": "pending_verification"}
- {"title": "Bayes' Theorem for Conditional Probability and its Uses", "authors": "T. Bayes (modern treatments) & standard texts", "year": 1774, "doi": "", "url": "https://en.wikipedia.org/wiki/Bayes%27_theorem (historical)", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Bayesian Data Analysis", "authors": "A. Gelman, J.B. Carlin, H.S. Stern, D.B. Dunson, A. Vehtari, D.B. Rubin", "year": 2013, "doi": "10.1201/b16018", "url": "https://doi.org/10.1201/b16018", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Approximate Bayesian Computation (ABC) in practice", "authors": "C. S. Beaumont, W. Zhang, D. J. Balding", "year": 2002, "doi": "10.1093/bioinformatics/btn341", "url": "https://doi.org/10.1093/bioinformatics/btn341", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Markov Chain Model for Association Football Matches", "doi": "", "status": "pending_verification"}
- {"title": "Barnett, T.; Brown, A.; Clarke, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664760500163565", "doi": "10.1080/02664760500163565", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{CPE: }\\quad P(A\\mid B) = \\frac{P(B\\mid A)P(A)}{P(B)} = \\frac{\\int_{\\Theta} P(B\\mid A,\\theta)P(A\\mid\\theta)\\pi(\\theta)\\,d\\theta}{\\int_{\\Theta} P(B\\mid\\theta)\\pi(\\theta)\\,d\\theta},\\\\\n\\text{where } P(B)=\\int_{\\Theta} P(B\\mid\\theta)\\pi(\\theta)\\,d\\theta,\\quad P(B\\mid\\theta)=\\sum_{a\\in\\{A,\\neg A\\}} P(B\\mid a,\\theta)P(a\\mid\\theta).",
    "formula_name": "Conditional Probability Engine (CPE): Bayesian Conditional Inference for Event Probabilities"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(X_{t+\\Delta} = y \\mid X_t = x) = Q_{x,y}(t, \\Delta) \\\\ P(\\text{Target} \\mid \\text{State}_t) = \\sum_{\\text{paths}} P(\\text{path}) \\cdot \\mathbf{1}_{\\text{path} \\in \\text{Target}}",
    "formula_name": "Markov Chain State-Transition for Conditional Probabilities"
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
      "qwen/qwen3.7-flash": "p(h|e)=frac{p(e|h)p(h)}{p(e)}=frac{p(e|h)p(h)}{sum_{i}p(e|h_i)p(h_i)}",
      "openai/gpt-5-mini": "\\text{cpe:}\\quadp(a\\midb)=frac{p(b\\mida)p(a)}{p(b)}=frac{int_{\\theta}p(b\\mida\\theta)p(a\\mid\\theta)\\pi(\\theta)\\d\\theta}{int_{\\theta}p(b\\mid\\theta)\\pi(\\theta)\\d\\theta}\\\\\\text{where}p(b)=int_{\\theta}p(b\\mid\\theta)\\pi(\\theta)\\d\\theta\\quadp(b\\mid\\theta)=sum_{a\\in\\{a\\nega\\}}p(b\\mida\\theta)p(a\\mid\\theta).",
      "deepseek/deepseek-r1-0528": "p(x_{t+\\delta}=y\\midx_t=x)=q_{xy}(t\\delta)\\\\p(\\text{target}\\mid\\text{state}_t)=sum_{\\text{paths}}p(\\text{path})\\cdot\\mathbf{1}_{\\text{path}\\in\\text{target}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$e$",
        "$h$",
        "$p(e|h)$",
        "$p(h)$"
      ],
      "openai/gpt-5-mini": [
        "\\pi(\\theta)",
        "\\theta",
        "a",
        "b",
        "p(a|\\theta)",
        "p(b|a\\theta)"
      ],
      "deepseek/deepseek-r1-0528": [
        "\\delta",
        "q_{xy}(t\\delta)",
        "x_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1201/b17140",
        "10.1214/ss/1040292633",
        "akivehtari",
        "andrewgelman",
        "authors",
        "bayesiandataanalysis",
        "davidb.dunson",
        "doi",
        "donaldb.rubin",
        "hals.stern",
        "https://projecteuclid.org/journals/statistical-science/volume-17/issue-3/inference-for-discrete-dynamic-systems/10.1214/ss/1040292633.full",
        "https://www.routledge.com/bayesian-data-analysis/gelman-carlin-stern-dunson-vehtari-rubin/p/book/9781439840955",
        "inferencefordiscretedynamicsystems",
        "johnb.carlin",
        "s.l.scott",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1093/bioinformatics/btn341",
        "10.1201/b16018",
        "bayes'theoremforconditionalprobabilityanditsuses"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1080/02664760500163565",
        "amarkovchainmodelforassociationfootballmatches",
        "authors",
        "barnettt.browna.clarkej.",
        "doi",
        "https://doi.org/10.1080/02664760500163565",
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
      "qwen/qwen3.7-flash": "Posterior probabilities updated to H: 65.2%, D: 26.1%, A: 8.7%.",
      "openai/gpt-5-mini": "Posterior mean ≈0.32 with credible interval reflecting uncertainty in test characteristics.",
      "deepseek/deepseek-r1-0528": "71.0%"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


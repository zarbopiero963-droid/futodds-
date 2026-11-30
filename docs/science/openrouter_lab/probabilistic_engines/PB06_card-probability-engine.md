# PB06 — Hypergeometric Card Probability Model

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(X = k) = \frac{\binom{K}{k} \binom{N - K}{n - k}}{\binom{N}{n}}
$$

## Derivation

The model derives from combinatorial probability. The numerator counts favorable outcomes: \binom{K}{k} ways to choose k successes from K available, multiplied by \binom{N-K}{n-k} ways to choose failures. The denominator \binom{N}{n} is the total ways to draw n cards from N. This follows the definition of discrete probability under uniform sampling without replacement.

## Variables

```json
[
  {
    "name": "N",
    "meaning": "Total cards in deck",
    "unit": "count"
  },
  {
    "name": "K",
    "meaning": "Number of target cards in deck",
    "unit": "count"
  },
  {
    "name": "n",
    "meaning": "Number of cards drawn",
    "unit": "count"
  },
  {
    "name": "k",
    "meaning": "Number of target cards drawn",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Verify 0 ≤ k ≤ K and 0 ≤ n-k ≤ N-K (else P=0)
- 2. Compute binomial coefficients: C(K,k) = K! / (k!(K-k)!)
- 3. Compute C(N-K, n-k) = (N-K)! / ((n-k)!(N-K-n+k)!)
- 4. Compute C(N,n) = N! / (n!(N-n)!)
- 5. Calculate P(X=k) = [C(K,k) × C(N-K, n-k)] / C(N,n)

## Numeric examples

```json
[
  {
    "setup": "Standard poker deck: N=52, K=4 aces. Draw n=5 cards. Find P(exactly k=2 aces).",
    "steps": "C(4,2)=6, C(48,3)=17,296, C(52,5)=2,598,960 → P= (6 × 17,296) / 2,598,960",
    "expected": "0.03993 (3.993%)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Probability and Statistics for Engineering and the Sciences", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Jay L. Devore", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-319-12717-7", "doi": "10.1007/978-3-319-12717-7", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis", "authors": "Gelman, A.; Carlin, J. B.; Stern, H. S.; Dunson, D. B.; Vehtari, A.; Rubin, D. B.", "year": 2013, "doi": "10.1201/b16018", "url": "https://www.routledge.com/Bayesian-Data-Analysis-Third-Edition/Gelman-Carlin-Stern-Dunson-Vehtari-Rubin/p/book/9781439840955", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Dirichlet-multinomial distribution and extensions: a Bayesian treatment", "authors": "Mosimann, J. E.", "year": 1962, "doi": "", "url": "https://www.jstor.org/stable/2238041", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "On Estimating Dirichlet Distribution Parameters", "authors": "Minka, T. P.", "year": 2003, "doi": "10.1145/944919.944920", "url": "https://web.archive.org/web/20160304033111/http://research.microsoft.com/pubs/67086/dirichlet.pdf", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Copula Methods in Finance", "authors": "Patton, A. J.", "year": 2012, "doi": "10.1142/9789814363869_0003", "url": "https://doi.org/10.1142/9789814363869_0003", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The logistic normal distribution for compositional data", "authors": "Aitchison, J.", "year": 1986, "doi": "10.1093/biomet/73.3.431", "url": "https://doi.org/10.1093/biomet/73.3.431", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Univariate Discrete Distributions", "doi": "", "status": "pending_verification"}
- {"title": "Johnson, N.L.; Kotz, S.; Kemp, A.W.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/0471715816", "doi": "10.1002/0471715816", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "qwen/qwen3.7-flash",
    "equation_latex": "\\mathcal{P}(\\text{Card} \\mid \\mathcal{H}_t) = \\frac{N_{\\text{valid}}(\\mathcal{H}_t)}{N_{\\text{total}}(\\mathcal{H}_t)} \\times \\Psi(\\lambda, t)",
    "formula_name": "Card Probability Engine (CPE)"
  },
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n&\\text{Model (likelihood + prior):}\\quad P(\\mathbf{n}\\mid N, \\boldsymbol{\\theta}) = \\operatorname{Multinomial}\\big(N;\\,\\theta_1,\\dots,\\theta_K\\big)=\\frac{N!}{\\prod_{k=1}^K n_k!}\\prod_{k=1}^K\\theta_k^{n_k},\\\\[6pt]\n&\\text{Prior (Dirichlet):}\\quad p(\\boldsymbol{\\theta}\\mid\\boldsymbol{\\alpha}) = \\operatorname{Dirichlet}(\\boldsymbol{\\alpha}) = \\frac{1}{B(\\boldsymbol{\\alpha})}\\prod_{k=1}^K\\theta_k^{\\alpha_k-1},\\\\[6pt]\n&\\text{Posterior (conjugate):}\\quad p(\\boldsymbol{\\theta}\\mid \\mathbf{n},\\boldsymbol{\\alpha}) = \\operatorname{Dirichlet}(\\boldsymbol{\\alpha}+\\mathbf{n}),\\\\[6pt]\n&\\text{Posterior predictive for future counts }\\mathbf{m}\\text{ of size }M:\\quad P(\\mathbf{m}\\mid\\mathbf{n})=\\frac{M!}{\\prod_{k=1}^K m_k!}\\frac{B(\\boldsymbol{\\alpha}+\\mathbf{n}+\\mathbf{m})}{B(\\boldsymbol{\\alpha}+\\mathbf{n})},\\\\[6pt]\n&\\text{Copula-adjusted marginal probabilities (to model dependence between card-event groups): }\\\\\n&p_k^{(adj)} = \\int_{[0,1]^K} \\mathbb{I}[u_k<\\theta_k]\\,c_{\\mathbf{U}}(u_1,\\ldots,u_K)\\,du_1\\cdots du_K\\quad\\text{with }\\mathbf{U}=F_{\\boldsymbol{\\theta}}(\\boldsymbol{\\theta}),\\\\[6pt]\n&\\text{Operationally, using Gaussian copula }C_{\\Sigma}:\\quad\\theta_k=F_k^{-1}\\big(\\Phi(z_k)\\big),\\;\\mathbf{z}\\sim N(0,\\Sigma).\\\\\n\\end{aligned}",
    "formula_name": "Card Probability Engine — Bayesian Multinomial + Copula-Adjusted Posterior"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(X = k) = \\frac{\\binom{K}{k} \\binom{N - K}{n - k}}{\\binom{N}{n}}",
    "formula_name": "Hypergeometric Card Probability Model"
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
      "qwen/qwen3.7-flash": "\\mathcal{p}(\\text{card}\\mid\\mathcal{h}_t)=frac{n_{\\text{valid}}(\\mathcal{h}_t)}{n_{\\text{total}}(\\mathcal{h}_t)}\\times\\psi(lambdat)",
      "openai/gpt-5-mini": "\\begin{aligned}&\\text{model(likelihood+prior):}\\quadp(\\mathbf{n}\\midn\\boldsymbol{\\theta})=\\operatorname{multinomial}\\big(n\\\\theta_1\\dots\\theta_k\\big)=frac{n!}{\\prod_{k=1}^kn_k!}\\prod_{k=1}^k\\theta_k^{n_k}\\\\[6pt]&\\text{prior(dirichlet):}\\quadp(\\boldsymbol{\\theta}\\mid\\boldsymbol{\\alpha})=\\operatorname{dirichlet}(\\boldsymbol{\\alpha})=frac{1}{b(\\boldsymbol{\\alpha})}\\prod_{k=1}^k\\theta_k^{\\alpha_k-1}\\\\[6pt]&\\text{posterior(conjugate):}\\quadp(\\boldsymbol{\\theta}\\mid\\mathbf{n}\\boldsymbol{\\alpha})=\\operatorname{dirichlet}(\\boldsymbol{\\alpha}+\\mathbf{n})\\\\[6pt]&\\text{posteriorpredictiveforfuturecounts}\\mathbf{m}\\text{ofsize}m:\\quadp(\\mathbf{m}\\mid\\mathbf{n})=frac{m!}{\\prod_{k=1}^km_k!}frac{b(\\boldsymbol{\\alpha}+\\mathbf{n}+\\mathbf{m})}{b(\\boldsymbol{\\alpha}+\\mathbf{n})}\\\\[6pt]&\\text{copula-adjustedmarginalprobabilities(tomodeldependencebetweencard-eventgroups):}\\\\&p_k^{(adj)}=int_{[01]^k}\\mathbb{i}[u_k<\\theta_k]\\c_{\\mathbf{u}}(u_1\\ldotsu_k)\\du_1\\cdotsdu_k\\quad\\text{with}\\mathbf{u}=f_{\\boldsymbol{\\theta}}(\\boldsymbol{\\theta})\\\\[6pt]&\\text{operationallyusinggaussiancopula}c_{sigma}:\\quad\\theta_k=f_k^{-1}\\big(\\phi(z_k)\\big)\\\\mathbf{z}\\simn(0sigma).\\\\\\end{aligned}",
      "deepseek/deepseek-r1-0528": "p(x=k)=frac{\\binom{k}{k}\\binom{n-k}{n-k}}{\\binom{n}{n}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathcal{h}_t$",
        "$\\mathcal{p}$",
        "$\\psi$",
        "$n_{\\text{total}}$",
        "$n_{\\text{valid}}$"
      ],
      "openai/gpt-5-mini": [
        "\\boldsymbol{\\alpha}=(\\alpha_1\\dots\\alpha_k)",
        "\\theta_k",
        "b(\\cdot)",
        "k",
        "m",
        "m_k",
        "n",
        "n_k",
        "sigma"
      ],
      "deepseek/deepseek-r1-0528": [
        "k",
        "n"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-319-12717-7",
        "authors",
        "doi",
        "https://link.springer.com/book/10.1007/978-3-319-12717-7",
        "jayl.devore",
        "probabilityandstatisticsforengineeringandthesciences",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1093/biomet/73.3.431",
        "10.1142/9789814363869_0003",
        "10.1145/944919.944920",
        "10.1201/b16018",
        "thedirichlet-multinomialdistributionandextensions:abayesiantreatment"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1002/0471715816",
        "authors",
        "doi",
        "https://doi.org/10.1002/0471715816",
        "johnsonn.l.kotzs.kempa.w.",
        "title",
        "univariatediscretedistributions",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "0.0588 (approx 5.88%)",
      "openai/gpt-5-mini": "Numeric intermediate: factorial term = 120/(2)=60. Sum a_k = 15+14+13+14 = 56. Sum m_k=5. Using values: \\prod_k\\Gamma(a_k+m_k)=\\Gamma(17)\\Gamma(15)\\Gamma(14)\\Gamma(15); \\prod_k\\Gamma(a_k)=\\Gamma(15)\\Gamma(14)\\Gamma(13)\\Gamma(14). The ratio simplifies to (\\Gamma(17)/\\Gamma(15))*(\\Gamma(15)/\\Gamma(14))*(\\Gamma(14)/\\Gamma(13))*(\\Gamma(15)/\\Gamma(14)) * (\\Gamma(56)/\\Gamma(61)). Compute gamma ratios via (n)! approximations: e.g. \\Gamma(17)/\\Gamma(15)=16*15, etc. Expected numeric P~ compute approx: factorial term 60 * [ (16*15)*(14)*(13)*(15) /(56*57*58*59*60) ] ~ 60 * ( ? ) -> rough expected probability on the order of 0.1 to 0.2 (detailed arithmetic left to high-precision calc).",
      "deepseek/deepseek-r1-0528": "0.03993 (3.993%)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


# 302 — Mutual Information (Shannon mutual information and its continuous/estimator forms)

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
I(X;Y)=\sum_{x\in\mathcal{X}}\sum_{y\in\mathcal{Y}} p(x,y)\log\frac{p(x,y)}{p(x)p(y)} = D_{\mathrm{KL}}\big(p_{XY}\,\|\,p_X\otimes p_Y\big) = H(Y)-H(Y\mid X)
$$

## Derivation

Start from the Kullback–Leibler divergence between the joint law and the product of marginals, which is zero iff X and Y are independent (Gibbs inequality). Expanding the logarithm of the ratio and using p(x,y)/p(x)=p(y|x) gives I = H(Y) - H(Y|X), where H(Y)=-\sum p(y)\log p(y) and H(Y|X)=\sum_x p(x)H(Y|X=x). Symmetry I(X;Y)=I(Y;X) follows from the symmetry of the joint. For continuous variables the analogous expression is I=\iint p(x,y)\log\frac{p(x,y)}{p(x)p(y)}\,dx\,dy, which is invariant under smooth invertible reparameterisations of X and Y. Nonnegativity I\ge 0 follows from Jensen's inequality applied to -\log. Normalised forms such as I/\min(H(X),H(Y)) map to [0,1].

## Variables

```json
[
  {
    "name": "X, Y",
    "meaning": "random variables (discrete or continuous)",
    "unit": "dimensionless or variable-specific"
  },
  {
    "name": "p(x,y)",
    "meaning": "joint probability mass or density",
    "unit": "probability or 1/(units of X)(units of Y)"
  },
  {
    "name": "p(x), p(y)",
    "meaning": "marginal distributions",
    "unit": "same as above"
  },
  {
    "name": "I(X;Y)",
    "meaning": "mutual information",
    "unit": "nats (natural log) or bits (log base 2)"
  },
  {
    "name": "H(\\cdot)",
    "meaning": "Shannon entropy",
    "unit": "nats or bits"
  },
  {
    "name": "D_KL",
    "meaning": "Kullback–Leibler divergence",
    "unit": "nats or bits"
  }
]
```

## Theoretical algorithm

- 1. Choose the variable type (discrete, continuous, or mixed) and the logarithm base.
- 2. For discrete variables, estimate joint and marginal probabilities by empirical frequencies.
- 3. Compute I = sum p_hat(x,y) log(p_hat(x,y)/(p_hat(x)p_hat(y))).
- 4. For continuous variables, select an estimator family (binning, KDE, or k-NN/KSG).
- 5. For KSG, for each sample compute the distance to its k-th nearest neighbour in joint space, count neighbours within that radius in each marginal, and apply the digamma-based formula I = psi(k) + psi(N) - <psi(n_x+1)+psi(n_y+1)>.
- 6. Assess uncertainty by bootstrap or permutation testing under independence.
- 7. Optionally normalise and report with units.

## Numeric examples

```json
[
  {
    "setup": "Binary X and Y with joint counts n_00=40, n_01=10, n_10=10, n_11=40 (N=100), natural logarithm",
    "steps": "p(0,0)=0.4, p(0,1)=0.1, p(1,0)=0.1, p(1,1)=0.4; p(x)=p(y)=0.5. I = 2*0.4*ln(0.4/0.25) + 2*0.1*ln(0.1/0.25) = 0.8*ln1.6 + 0.2*ln0.4 = 0.8*0.4700 + 0.2*(-0.9163) = 0.3760 - 0.1833 = 0.1927 nats.",
    "expected": "I approximately 0.193 nats (about 0.278 bits), indicating moderate dependence; H(Y)=ln2=0.693 nats, so H(Y|X)=0.500 nats."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Elements of Information Theory", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Cover, T. M., & Thomas, J. A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/047174882X", "doi": "10.1002/047174882X", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Estimation of Information Measures: A Survey", "doi": "", "status": "pending_verification"}
- {"title": "Gao, W., Kannan, S., Vishwanathan, S., & Oh, S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/JPROC.2014.2317824", "doi": "10.1109/JPROC.2014.2317824", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/6795056", "doi": "", "status": "pending_verification"}
- {"title": "A mathematical theory of communication", "authors": "Shannon, C. E.", "year": 1948, "doi": "10.1002/j.1538-7305.1948.tb01338.x", "url": "https://doi.org/10.1002/j.1538-7305.1948.tb01338.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Estimating mutual information", "authors": "Kraskov, A.; Stögbauer, H.; Grassberger, P.", "year": 2004, "doi": "10.1103/PhysRevE.69.066138", "url": "https://doi.org/10.1103/PhysRevE.69.066138", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Mutual information and the kernel density estimate of mutual information", "authors": "Moon, Y.-I.; Rajagopalan, B.; Lall, U.", "year": 1995, "doi": "10.1103/PhysRevE.52.2318", "url": "https://doi.org/10.1103/PhysRevE.52.2318", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Feature selection based on mutual information: criteria of max-dependency, max-relevance, and min-redundancy", "authors": "Peng, H.; Long, F.; Ding, C.", "year": 2005, "doi": "10.1109/TPAMI.2005.159", "url": "https://doi.org/10.1109/TPAMI.2005.159", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "I(X;Y)=\\sum_{x\\in\\mathcal{X}}\\sum_{y\\in\\mathcal{Y}} p(x,y)\\log\\frac{p(x,y)}{p(x)p(y)} = D_{\\mathrm{KL}}\\big(p_{XY}\\,\\|\\,p_X\\otimes p_Y\\big) = H(Y)-H(Y\\mid X)",
    "formula_name": "Mutual Information (Shannon mutual information and its continuous/estimator forms)"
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
      "qwen/qwen3.7-flash": "i(xy)=sum_{y\\iny}sum_{x\\inx}p(xy)\\log(frac{p(xy)}{p(x)p(y)})",
      "anthropic/claude-haiku-5.5": "i(xy)=sum_{x\\in\\mathcal{x}}sum_{y\\in\\mathcal{y}}p(xy)\\logfrac{p(xy)}{p(x)p(y)}=d_{\\mathrm{kl}}\\big(p_{xy}\\\\|\\p_x\\otimesp_y\\big)=h(y)-h(y\\midx)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "p(x)",
        "p(xy)",
        "p(y)",
        "x",
        "y"
      ],
      "anthropic/claude-haiku-5.5": [
        "d_kl",
        "h(\\cdot)",
        "i(xy)",
        "p(x)p(y)",
        "p(xy)",
        "xy"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/047174882x",
        "10.1109/jproc.2014.2317824",
        "authors",
        "covert.m.&thomasj.a.",
        "doi",
        "elementsofinformationtheory",
        "estimationofinformationmeasures:asurvey",
        "gaow.kannans.vishwanathans.&ohs.",
        "https://ieeexplore.ieee.org/document/6795056",
        "https://onlinelibrary.wiley.com/book/10.1002/047174882x",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1002/047174882x",
        "10.1002/j.1538-7305.1948.tb01338.x",
        "10.1103/physreve.52.2318",
        "10.1103/physreve.69.066138",
        "10.1109/tpami.2005.159"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "I(X;Y) > 0 (Positive dependence)",
      "anthropic/claude-haiku-5.5": "I approximately 0.193 nats (about 0.278 bits), indicating moderate dependence; H(Y)=ln2=0.693 nats, so H(Y|X)=0.500 nats."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


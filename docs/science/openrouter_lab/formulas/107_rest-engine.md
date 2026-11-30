# 107 — Rest Engine — cumulative fatigue-recovery differential model with discrete match impulses

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\begin{aligned}
\text{Player fatigue state: }&F_i(t)\\
\text{Continuous recovery / decay ODE: }&\frac{dF_i(t)}{dt} = -\kappa_i\big(F_i(t)-F_{0,i}\big) + \sum_{m\in M_i} I_{i,m}(t)\\
\text{Discrete match impulse (approx. Dirac) : }&I_{i,m}(t) = \Delta F_{i,m}\,\delta(t - t_{m})\\
\text{Match impulse magnitude: }&\Delta F_{i,m} = \alpha_i\,L_{i,m}\,e^{-\beta_i R_{i,m}}\\
\text{Effective readiness index: }&R_i(t) = 1 - \frac{F_i(t)-F_{0,i}}{F_{\max,i}-F_{0,i}}\\
\text{Selection probability (soft): }&P_{i,select}(t) = \frac{\exp\big(\gamma R_i(t) + \eta S_i(t)\big)}{\sum_{j\in\mathcal{S}}\exp\big(\gamma R_j(t)+\eta S_j(t)\big)}\end{aligned}
$$

## Derivation

\begin{aligned}
\text{Start with the assumption that fatigue is a state variable evolving under recovery and event-driven load.}
\\
\text{1. Recovery dynamics: physiological processes (glycogen resynthesis, neuromuscular recovery) are well-modeled by first-order linear relaxation toward a baseline }F_{0,i}.
\\
\quad \Rightarrow \frac{dF_i}{dt} = -\kappa_i\big(F_i - F_{0,i}\big) + \text{(external inputs)}.
\\
\text{2. Match events produce rapid increases in fatigue: idealize each match }m\text{ at time }t_m\text{ as an instantaneous impulse }\Delta F_{i,m}.\text{ Represent via Dirac delta }\delta(t-t_m).\newline
\quad \Rightarrow I_{i,m}(t)=\Delta F_{i,m}\,\delta(t-t_m).
\\
\text{3. The impulse magnitude depends on observed match load }L_{i,m}\text{ (e.g. minutes, distance, sprints), player susceptibility }\alpha_i\text{, and prior rest since last match }R_{i,m}.\text{ A parsimonious separable form: }
\\
\quad \Delta F_{i,m} = \alpha_i\,L_{i,m}\,g(R_{i,m}).
\\
\text{Choose }g(R)=e^{-\beta_i R}\text{ to express that greater pre-match readiness reduces incremental damage.}
\\
\text{4. Combine continuous dynamics and impulses:}
\\
\quad \frac{dF_i(t)}{dt} = -\kappa_i\big(F_i(t)-F_{0,i}\big) + \sum_m \Delta F_{i,m}\,\delta(t - t_m).
\\
\text{5. Define an interpretable readiness index scaling fatigue to [0,1]:}
\\\quad R_i(t) = 1 - \frac{F_i(t)-F_{0,i}}{F_{\max,i}-F_{0,i}},\quad\text{so }R_i=1\text{ (fully ready) when }F_i=F_{0,i}; R_i=0\text{ when }F_i=F_{\max,i}.\newline
\text{6. For selection decisions use a softmax combining readiness and other signals }S_i\text{ (tactical importance, form):}
\\\quad P_{i,select} = \frac{\exp(\gamma R_i + \eta S_i)}{\sum_j \exp(\gamma R_j + \eta S_j)}.
\\
\text{This yields the system above.}
\end{aligned}

## Variables

```json
[
  "name",
  "F_i(t)",
  "meaning",
  "fatigue state of player i at time t (higher = more fatigued)",
  "unit",
  "arbitrary fatigue units (AFU)",
  "name",
  "F_{0,i}",
  "meaning",
  "baseline minimal fatigue (rested level) for player i",
  "unit",
  "AFU",
  "name",
  "F_{\\max,i}",
  "meaning",
  "maximum fatigue threshold for player i (incapacitation)",
  "unit",
  "AFU",
  "name",
  "\\kappa_i",
  "meaning",
  "recovery rate constant for player i",
  "unit",
  "1/day",
  "},\n        {",
  "name",
  "I_{i,m}(t)",
  "meaning",
  "time-domain input from match m to player i",
  "unit",
  "AFU/day (impulse-integral AFU)",
  "name",
  "Delta F_{i,m}",
  "meaning",
  "integrated fatigue increment from match m for player i",
  "unit",
  "AFU",
  "name",
  "t_m",
  "meaning",
  "calendar time of match m",
  "unit",
  "days since epoch",
  "name",
  "L_{i,m}",
  "meaning",
  "quantified match load for player i in match m (minutes, distance, sprints composite)",
  "unit",
  "dimensionless normalized load or minutes/meters",
  "name",
  "alpha_i",
  "meaning",
  "player-specific load susceptibility coefficient",
  "unit",
  "AFU per unit L",
  "name",
  "beta_i",
  "meaning",
  "attenuation coefficient representing protection from prior readiness",
  "unit",
  "1/(unit of R)",
  "name",
  "R_{i,m}",
  "meaning",
  "pre-match readiness before match m (often equal to R_i(t_m^-))",
  "unit",
  "dimensionless [",
  "name",
  "P_{i,select}(t)",
  "meaning",
  "probability player i is selected/starts at time t",
  "unit",
  "probability [0,1]",
  "name",
  "S_i(t)",
  "meaning",
  "auxiliary selection score (form, tactics, rotation plan)",
  "unit",
  "dimensionless",
  "name",
  "gamma",
  "meaning",
  "weight on readiness in selection softmax",
  "unit",
  "dimensionless",
  "name",
  "eta",
  "meaning",
  "weight on auxiliary score S in softmax",
  "unit",
  "dimensionless"
]
```

## Theoretical algorithm

- 1. Initialize each player i with F_i(t_0) = F_{0,i} (or observed baseline).
- 2. For continuous intervals without matches, integrate recovery ODE: F_i(t+Delta t) = F_{0,i} + (F_i(t)-F_{0,i})e^{-kappa_iDelta t}.
- 3. At each match time t_m where player i participates, compute pre-match readiness R_{i,m} = 1 - (F_i(t_m^-)-F_{0,i})/(F_{max,i}-F_{0,i}).
- 4. Compute impulse magnitude: Delta F_{i,m} = alpha_i L_{i,m} e^{-beta_i R_{i,m}} (or chosen g(R)).
- 5. Update fatigue immediately after match: F_i(t_m^+) = minbig(F_{max,i},; F_i(t_m^-)+Delta F_{i,m}big).
- 6. Continue step 2 until next event; repeat.
- 7. For selection decisions at time t, compute R_i(t) and auxiliary S_i(t); compute selection probabilities P_{i,select} via softmax.
- 8. If planning rotation, simulate expected matches and compute projected F_i across schedule; optimize rotations subject to constraints (e.g., minimal starting XI).

## Numeric examples

```json
[
  {
    "setup": "Single player i with F_{0}=0 AFU, F_{max}=50 AFU, kappa=0.5 day^{-1} (half-life ~1.386 days), alpha=0.05 AFU per minute, beta=1.0. Two matches: day 0 (match1) 90 min, day 3 (match2) 90 min.",
    "steps": "1) t0^- assume F=0. Pre-match R=1. Delta F_1 = 0.05*90*e^{-1*1}=4.5*e^{-1}=4.5*0.3679=1.6555 AFU. F(t0^+)=1.6555. 2) Recovery over 3 days: F(t3^-)=F_0+(F1-F0)e^{-kappa*3}=0+1.6555*e^{-1.5}=1.6555*0.2231=0.3694 AFU. Pre-match Rapprox1 - 0.3694/50 = 0.9926. Delta F_2=0.05*90*e^{-1*0.9926}=4.5*e^{-0.9926}=4.5*0.3703=1.6665 AFU. Post-match F=0.3694+1.6665=2.0359 AFU. Readiness after match2 R=1 - 2.0359/50=0.9593.",
    "expected": "After two matches in 3 days, fatigue ~2.04 AFU; readiness ~95.9% — shows small cumulative fatigue with moderate recovery rate and low susceptibility."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Impairment of physical performance during a simulated international football tournament", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Helgerud J, et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s00421-001-0446-8", "doi": "10.1007/s00421-001-0446-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Monitoring athlete training loads: consensus statement", "doi": "", "status": "pending_verification"}
- {"title": "Gabbett TJ, et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1136/bjsports-2016-096279", "doi": "10.1136/bjsports-2016-096279", "status": "pending_verification"}
- {"title": "Modeling the fatigue effect in athletic performance: A dynamical systems approach", "doi": "", "status": "pending_verification"}
- {"title": "Busso, T.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0306-4530(02)00151-3", "doi": "10.1016/S0306-4530(02)00151-3", "status": "pending_verification"}
- {"title": "A dynamical systems approach to training: planning and control", "doi": "", "status": "pending_verification"}
- {"title": "Morton, R. H.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02640410500228501", "doi": "10.1080/02640410500228501", "status": "pending_verification"}
- {"title": "Bourdon, P.C. et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1136/bjsports-2016-097310", "doi": "10.1136/bjsports-2016-097310", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n\\text{Player fatigue state: }&F_i(t)\\\\\n\\text{Continuous recovery / decay ODE: }&\\frac{dF_i(t)}{dt} = -\\kappa_i\\big(F_i(t)-F_{0,i}\\big) + \\sum_{m\\in M_i} I_{i,m}(t)\\\\\n\\text{Discrete match impulse (approx. Dirac) : }&I_{i,m}(t) = \\Delta F_{i,m}\\,\\delta(t - t_{m})\\\\\n\\text{Match impulse magnitude: }&\\Delta F_{i,m} = \\alpha_i\\,L_{i,m}\\,e^{-\\beta_i R_{i,m}}\\\\\n\\text{Effective readiness index: }&R_i(t) = 1 - \\frac{F_i(t)-F_{0,i}}{F_{\\max,i}-F_{0,i}}\\\\\n\\text{Selection probability (soft): }&P_{i,select}(t) = \\frac{\\exp\\big(\\gamma R_i(t) + \\eta S_i(t)\\big)}{\\sum_{j\\in\\mathcal{S}}\\exp\\big(\\gamma R_j(t)+\\eta S_j(t)\\big)}\\end{aligned}",
    "formula_name": "Rest Engine — cumulative fatigue-recovery differential model with discrete match impulses"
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
      "qwen/qwen3.7-flash": "f(t)=sum_{k=1}^{n}l_k\\cdot\\exp(-frac{t-t_k}{\\tau})",
      "openai/gpt-5-mini": "\\begin{aligned}\\text{playerfatiguestate:}&f_i(t)\\\\\\text{continuousrecovery/decayode:}&frac{df_i(t)}{dt}=-\\kappa_i\\big(f_i(t)-f_{0i}\\big)+sum_{m\\inm_i}i_{im}(t)\\\\\\text{discretematchimpulse(approx.dirac):}&i_{im}(t)=\\deltaf_{im}\\\\delta(t-t_{m})\\\\\\text{matchimpulsemagnitude:}&\\deltaf_{im}=\\alpha_i\\l_{im}\\e^{-\\beta_ir_{im}}\\\\\\text{effectivereadinessindex:}&r_i(t)=1-frac{f_i(t)-f_{0i}}{f_{\\maxi}-f_{0i}}\\\\\\text{selectionprobability(soft):}&p_{iselect}(t)=frac{\\exp\\big(\\gammar_i(t)+\\etas_i(t)\\big)}{sum_{j\\in\\mathcal{s}}\\exp\\big(\\gammar_j(t)+\\etas_j(t)\\big)}\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\tau",
        "f(t)",
        "l_k",
        "t",
        "t_k"
      ],
      "openai/gpt-5-mini": [
        "1/(unitofr)",
        "1/day",
        "\\kappa_i",
        "afu",
        "afu/day(impulse-integralafu)",
        "afuperunitl",
        "alpha_i",
        "arbitraryfatigueunits(afu)",
        "attenuationcoefficientrepresentingprotectionfrompriorreadiness",
        "auxiliaryselectionscore(formtacticsrotationplan)",
        "baselineminimalfatigue(restedlevel)forplayeri",
        "beta_i",
        "calendartimeofmatchm",
        "dayssinceepoch",
        "deltaf_{im}",
        "dimensionless",
        "dimensionless[",
        "dimensionlessnormalizedloadorminutes/meters",
        "eta",
        "f_i(t)",
        "f_{0i}",
        "f_{\\maxi}",
        "fatiguestateofplayeriattimet(higher=morefatigued)",
        "gamma",
        "i_{im}(t)",
        "integratedfatigueincrementfrommatchmforplayeri",
        "l_{im}",
        "maximumfatiguethresholdforplayeri(incapacitation)",
        "meaning",
        "name",
        "p_{iselect}(t)",
        "player-specificloadsusceptibilitycoefficient",
        "pre-matchreadinessbeforematchm(oftenequaltor_i(t_m^-))",
        "probability[01]",
        "probabilityplayeriisselected/startsattimet",
        "quantifiedmatchloadforplayeriinmatchm(minutesdistancesprintscomposite)",
        "r_{im}",
        "recoveryrateconstantforplayeri",
        "s_i(t)",
        "t_m",
        "time-domaininputfrommatchmtoplayeri",
        "unit",
        "weightonauxiliaryscoresinsoftmax",
        "weightonreadinessinselectionsoftmax",
        "}{"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s00421-001-0446-8",
        "10.1136/bjsports-2016-096279",
        "authors",
        "doi",
        "gabbetttjetal.",
        "helgerudjetal.",
        "https://doi.org/10.1007/s00421-001-0446-8",
        "https://doi.org/10.1136/bjsports-2016-096279",
        "impairmentofphysicalperformanceduringasimulatedinternationalfootballtournament",
        "monitoringathletetrainingloads:consensusstatement",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1016/s0306-4530(02)00151-3",
        "10.1080/02640410500228501",
        "10.1136/bjsports-2016-097310",
        "adynamicalsystemsapproachtotraining:planningandcontrol",
        "authors",
        "bourdonp.c.etal.",
        "bussot.",
        "doi",
        "https://doi.org/10.1016/s0306-4530(02)00151-3",
        "https://doi.org/10.1080/02640410500228501",
        "https://doi.org/10.1136/bjsports-2016-097310",
        "modelingthefatigueeffectinathleticperformance:adynamicalsystemsapproach",
        "monitoringathletetrainingloads:consensusstatement",
        "mortonr.h.",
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
      "qwen/qwen3.7-flash": "Fatigue index F(0) ≈ 0.37. Readiness R ≈ 0.63 assuming F_thresh=1.0.",
      "openai/gpt-5-mini": "After two matches in 3 days, fatigue ~2.04 AFU; readiness ~95.9% — shows small cumulative fatigue with moderate recovery rate and low susceptibility."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


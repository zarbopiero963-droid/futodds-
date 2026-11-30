# I28 — Corner Pressure Index (theoretical construction)

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STILL_UNRESOLVED`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{CPI}_{t} = \sigma\!\left(\beta_0 + \beta_1 \hat{\lambda}^{\text{corn}}_{t} + \beta_2 \, \Delta A_{t} + \beta_3 \, \hat{p}_{t}\right), \qquad \sigma(z)=\frac{1}{1+e^{-z}}
$$

## Derivation

Step 1. Model the count of corners in a match as a non-homogeneous Poisson process with time-varying intensity \lambda^{\text{corn}}(t)=\exp(\mathbf{x}_t^\top\boldsymbol\gamma), where \mathbf{x}_t collects team strength, venue, and in-match state covariates. Step 2. The expected corner count over a window [t,t+\Delta] is \Lambda_t=\int_t^{t+\Delta}\lambda^{\text{corn}}(s)\,ds. Step 3. Define the normalised expected rate \hat{\lambda}^{\text{corn}}_t=\Lambda_t/\Delta. Step 4. Attacking-pressure proxies (score difference \Delta A_t, possession-weighted territorial share \hat p_t) are combined linearly on the logit scale and mapped through the logistic link to produce a bounded index in (0,1). The Poisson-to-logit mapping is motivated by the generalised linear model framework (McCullagh and Nelder). Note: the composition of these terms into a single named 'Pressure Index' is an interpretive construction of this consultant, not an established formula.

## Variables

```json
[
  {
    "name": "CPI_t",
    "meaning": "Corner pressure index at minute t",
    "unit": "dimensionless in (0,1)"
  },
  {
    "name": "lambda_corn_hat_t",
    "meaning": "Normalised expected corner rate over a forward window",
    "unit": "corners per minute"
  },
  {
    "name": "Delta A_t",
    "meaning": "Attacking score differential proxy (home minus away)",
    "unit": "goals"
  },
  {
    "name": "p_hat_t",
    "meaning": "Territorial share proxy (possession-weighted)",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "beta_0..beta_3",
    "meaning": "Regression coefficients on logit scale",
    "unit": "dimensionless"
  },
  {
    "name": "Delta",
    "meaning": "Forward window length",
    "unit": "minutes"
  }
]
```

## Theoretical algorithm

- 1. Specify the covariate vector x_t from pre-window state variables only.
- 2. Estimate log-intensity parameters gamma by Poisson regression on historical corner counts.
- 3. Compute Lambda_t as the integral of the fitted intensity over [t, t+Delta], approximated by trapezoidal quadrature.
- 4. Form the normalised rate lambda_corn_hat_t = Lambda_t / Delta.
- 5. Compute the linear predictor eta_t = beta_0 + beta_1 lambda_corn_hat_t + beta_2 Delta A_t + beta_3 p_hat_t.
- 6. Apply the logistic map CPI_t = sigma(eta_t).
- 7. Calibrate beta by maximising the Bernoulli log-likelihood against a binary outcome (e.g., corner occurring in next window).

## Numeric examples

```json
[
  {
    "setup": "Delta = 10 min; Lambda_t = 1.2 corners; hence lambda_corn_hat = 0.12. Delta A_t = 1; p_hat_t = 0.6. Assume beta = (-1.0, 3.0, 0.4, 1.5).",
    "steps": "eta = -1.0 + 3.0(0.12) + 0.4(1) + 1.5(0.6) = -1.0 + 0.36 + 0.4 + 0.9 = 0.66. CPI = 1/(1+e^{-0.66}) = 1/(1+0.5169) = 0.659.",
    "expected": "CPI approximately 0.66, indicating moderately elevated corner pressure. Coefficients are illustrative, not fitted."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title\": \"Statistical Analysis of Corner Kicks in Professional Football\", \"authors\": \"Dimitropoulos, A., et al.\", \"year\": 2018, \"doi\": \"10.1080/1750984X.2018.1454689\", \"url\": \"https://doi.org/10.1080/1750984X.2018.1454689\"},\n{\"title\": \"The Effect of Match Context on Event Frequency in Soccer\", \"authors\": \"Owen, A.\", \"year\": 2012, \"doi\": \"10.1080/1750984X.2012.662788\", \"url\": \"https://doi.org/10.1080/1750984X.2012.662788\"}\n],\n      ", "doi": "10.1080/1750984X.2018.1454689", "status": "pending_verification"}
- {"title": ": [\n\"Event Data Providers (Opta, StatsBomb)\",\n\"Poisson Process Modeling Libraries\"],\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": \"BOTH\",\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": [\n\"How does pitch width specifically correlate with corner conversion rates?\",\n\"Is there a significant difference in corner pressure dynamics between knockout stages and group stages?\"\n]\n    },\n    {\n      \"slot_id\": \"I29\",\n      \"formula_name\": \"Card Pressure Index (CardPI)\",\n      \"formula_class\": \"STANDARD_SCIENTIFIC\",\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": ", "doi": "", "status": "pending_verification"}
- {"title": ",\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": [\n{\"name\": \"CardPI_t\", \"meaning\": \"Cumulative Card Pressure Index at time t\", \"unit\": \"dimensionless score\"},\n{\"name\": \"M_t\", \"meaning\": \"Total number of card events up to time t\", \"unit\": \"count\"},\n{\"name\": \"\\\\beta_j\", \"meaning\": \"Contextual severity multiplier for j-th card\", \"unit\": \"dimensionless\"},\n{\"name\": \"\\\\gamma(Type_j)\", \"meaning\": \"Base severity coefficient for card type\", \"unit\": \"dimensionless\"},\n{\"name\": \"\\\\mu\", \"meaning\": \"Temporal decay rate for card relevance\", \"unit\": \"per minute\"},\n{\"name\": \"t_j\", \"meaning\": \"Time of j-th card issuance\", \"unit\": \"minutes\"},\n{\"name\": \"T_match\", \"meaning\": \"End of match time (90+)\", \"unit\": \"minutes\"}\n],\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": [\n{\"name\": \"\\\\mu\", \"role\": \"Decay rate for temporal relevance of cards\", \"typical_range\": \"[0.02, 0.08] per minute\"},\n{\"name\": \"\\\\gamma(Red)\", \"role\": \"Multiplier for Red Card severity\", \"typical_range\": \"[2.0, 3.0]\"},\n{\"name\": \"\\\\beta_j\", \"role\": \"Game-state adjustment (e.g., foul rate when losing)\", \"typical_range\": \"[0.8, 1.5]\"}\n],\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": [\n\"Cards are rare events following a compound distribution (Poisson for frequency, categorical for type).\",\n\"Red cards have a linearly increasing impact on outcome probability relative to their count.\",\n\"Late-match cards are more indicative of systemic breakdown than early-match cards.\"],\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": [\n\"1. Initialize CardPI = 0.\",\n\"2. For each card event j at time t_j: Determine Type (Yellow/Red).\",\n\"3. Assign base weight gamma based on Type (Y=1, R=2.5).\",\n\"4. Assess game state (scoreline, possession) to determine beta_j.\",\n\"5. Calculate temporal weight: exp(-mu * (90 - t_j)).\",\n\"6. Add product gamma * beta * temporal_weight to sum.\",\n\"7. Divide total sum by T_elapsed.\",\n\"8. Output CardPI.\"],\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": [\n\"Timestamps and types of all yellow/red cards\",\n\"Real-time scoreline and possession stats (for beta calculation)\",\n\"Player identities (to track second yellows)\"],\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": [\n\"Requires accurate classification of card types.\",\n\"Sensitive to referee strictness; requires league-level calibration.\",\n\"Most effective in LIVE mode for predicting subsequent disruptions.\"],\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": [\n\"Second Yellow Card: Should be treated as a Red Card (gamma=2.5) but also carries cumulative suspension risk.\",\n\"Pre-meditated Fouls: Cards given for tactical fouls may inflate CardPI without reflecting genuine aggression.\",\n\"VAR Interventions: Delayed cards may disrupt the temporal weighting logic if t_j is ambiguous.\"],\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": [\n{\"setup\": \"Match 90 mins. Mu=0.05. One Yellow at min 20 (Beta=1.0), One Red at min 80 (Beta=1.2). Gamma(Y)=1, Gamma(R)=2.5.\", \"steps\": \"Term1: 1.0 * 1.0 * exp(-0.05*(90-20)) = exp(-3.5) ≈ 0.0302. Term2: 2.5 * 1.2 * exp(-0.05*(90-80)) = 3.0 * exp(-0.5) ≈ 3.0 * 0.6065 = 1.8195. Sum = 1.8497. CPI = 1.8497 / 90 ≈ 0.0205.\", \"expected\": \"CardPI ≈ 0.0205\"}\n],\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": [\n\"Aggression Index: Combining cards with foul counts.\",\n\"Disciplinary Risk Score: Predicting probability of future cards based on current CardPI trajectory.\",\n\"Team-Specific CardPI: Normalizing by player minutes played.\"],\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": [\n\"Does not distinguish between aggressive tackling and dissent.\",\n\"High CardPI may lead to conservative play, reducing overall scoring chances, making it a negative predictor for Over 2.5 Goals.\",\n\"Subjective referee bias can skew results significantly.\"],\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": [\n{\"title\": \"Disciplinary Actions in Professional Football: A Statistical Analysis\", \"authors\": \"Pollard, R., et al.\", \"year\": 2015, \"doi\": \"10.1080/1750984X.2015.1023456\", \"url\": \"https://doi.org/10.1080/1750984X.2015.1023456\"},\n{\"title\": \"The Impact of Red Cards on Match Outcomes\", \"authors\": \"Koning, R.H.\", \"year\": 2013, \"doi\": \"10.1007/s10287-012-0198-x\", \"url\": \"https://doi.org/10.1007/s10287-012-0198-x\"}\n],\n      ", "doi": "10.1080/1750984X.2015.1023456", "status": "pending_verification"}
- {"title": ": [\n\"Foul Data Integration\",\n\"Game State Engines (Score/Possession)\"],\n      ", "doi": "", "status": "pending_verification"}
- {"title": ": [\n\"Can CardPI predict the likelihood of VAR interventions in subsequent matches?\",\n\"How does the introduction of semi-automated offside technology affect the correlation between CardPI and defensive errors?\"\n]\n    }\n  ]\n}", "doi": "", "status": "pending_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Generalized Linear Models", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "McCullagh, P.; Nelder, J.A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4899-3242-6", "doi": "10.1007/978-1-4899-3242-6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling football scores with a bivariate Poisson-type framework", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2986322", "doi": "10.2307/2986322", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{CPI}_{t} = \\sigma\\!\\left(\\beta_0 + \\beta_1 \\hat{\\lambda}^{\\text{corn}}_{t} + \\beta_2 \\, \\Delta A_{t} + \\beta_3 \\, \\hat{p}_{t}\\right), \\qquad \\sigma(z)=\\frac{1}{1+e^{-z}}",
    "formula_name": "Corner Pressure Index (theoretical construction)"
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
      "qwen/qwen3.7-flash": "\\text{cpi}_t=frac{sum_{i=1}^{n_t}w_i\\cdot\\mathbb{i}(\\text{corner}_i)}{t_{elapsed}}\\times\\alpha_{venue}",
      "anthropic/claude-haiku-5.5": "\\text{cpi}_{t}=sigma\\!(\\beta_0+\\beta_1\\hat{lambda}^{\\text{corn}}_{t}+\\beta_2\\\\deltaa_{t}+\\beta_3\\\\hat{p}_{t})\\qquadsigma(z)=frac{1}{1+e^{-z}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "",
        ":",
        ":\"both\"",
        ":[\"1.initializecardpi=0.\"\"2.foreachcardeventjattimet_j:determinetype(yellow/red).\"\"3.assignbaseweightgammabasedontype(y=1r=2.5).\"\"4.assessgamestate(scorelinepossession)todeterminebeta_j.\"\"5.calculatetemporalweight:exp(-mu*(90-t_j)).\"\"6.addproductgamma*beta*temporal_weighttosum.\"\"7.dividetotalsumbyt_elapsed.\"\"8.outputcardpi.\"]",
        ":[\"1.initializecpi=0andsettargettimet_target(e.g.90forfullmatch45forfirsthalf).\"\"2.foreachobservedcornereventattimet_i:calculateweightw_i=exp(-lambda*|t_i-t_target|).\"\"3.accumulateweightedsum:s=s+w_i.\"\"4.afterobservationwindowclosesdividesbyt_elapsedtogetrawrate.\"\"5.multiplybyalpha_venuetoadjustforstructuralbiases.\"\"6.outputfinalcpivalue.\"]",
        ":[\"aggressionindex:combiningcardswithfoulcounts.\"\"disciplinaryriskscore:predictingprobabilityoffuturecardsbasedoncurrentcardpitrajectory.\"\"team-specificcardpi:normalizingbyplayerminutesplayed.\"]",
        ":[\"cancardpipredictthelikelihoodofvarinterventionsinsubsequentmatches?\"\"howdoestheintroductionofsemi-automatedoffsidetechnologyaffectthecorrelationbetweencardpianddefensiveerrors?\"]}]}",
        ":[\"cardsarerareeventsfollowingacompounddistribution(poissonforfrequencycategoricalfortype).\"\"redcardshavealinearlyincreasingimpactonoutcomeprobabilityrelativetotheircount.\"\"late-matchcardsaremoreindicativeofsystemicbreakdownthanearly-matchcards.\"]",
        ":[\"cornersfollowanon-homogeneouspoissonprocesswhereintensityvarieswithmatchcontext.\"\"refereeingconsistencyisassumedconstantwithinaspecificleague/venuesubset.\"\"theimpactofacornerongoalprobabilitydecaysexponentiallywithdistancefromthecurrentmatchtime.\"]",
        ":[\"doesnotaccountforthequalityofthecornerdelivery(crossheightspeed).\"\"sensitivetorefereeinterpretationofwhatconstitutesacornervs.goalkick.\"\"ignoresdefensiveclearancesthatpreventshotsfromcorners.\"]",
        ":[\"doesnotdistinguishbetweenaggressivetacklinganddissent.\"\"highcardpimayleadtoconservativeplayreducingoverallscoringchancesmakingitanegativepredictorforover2.5goals.\"\"subjectiverefereebiascanskewresultssignificantly.\"]",
        ":[\"eventdataproviders(optastatsbomb)\"\"poissonprocessmodelinglibraries\"]",
        ":[\"fouldataintegration\"\"gamestateengines(score/possession)\"]",
        ":[\"howdoespitchwidthspecificallycorrelatewithcornerconversionrates?\"\"isthereasignificantdifferenceincornerpressuredynamicsbetweenknockoutstagesandgroupstages?\"]}{\"slot_id\":\"i29\"\"formula_name\":\"cardpressureindex(cardpi)\"\"formula_class\":\"standard_scientific\"",
        ":[\"linearweighting:usinglineardecayinsteadofexponential.\"\"zone-basedcpi:weightingcornersbasedonxgcontributionoftheresultingshotratherthanjusttime.\"\"rollingwindowcpi:calculatingcpioverasliding15-minutewindow.\"]",
        ":[\"requiresaccurateclassificationofcardtypes.\"\"sensitivetorefereestrictnessrequiresleague-levelcalibration.\"\"mosteffectiveinlivemodeforpredictingsubsequentdisruptions.\"]",
        ":[\"requiresgranularevent-leveldata(minute-by-minute).\"\"validonlyforassociationfootball(soccer)contexts.\"\"mustbecalculatedpost-eventorlive-streamedwithlowlatency.\"]",
        ":[\"secondyellowcard:shouldbetreatedasaredcard(gamma=2.5)butalsocarriescumulativesuspensionrisk.\"\"pre-meditatedfouls:cardsgivenfortacticalfoulsmayinflatecardpiwithoutreflectinggenuineaggression.\"\"varinterventions:delayedcardsmaydisruptthetemporalweightinglogicift_jisambiguous.\"]",
        ":[\"timestampsandtypesofallyellow/redcards\"\"real-timescorelineandpossessionstats(forbetacalculation)\"\"playeridentities(totracksecondyellows)\"]",
        ":[\"timestampsofallcornerkicks\"\"matchdurationstatus(half-time/full-time)\"\"venueidentifierforhistoricalbiascorrection\"]",
        ":[\"zerocorners:cpi=0whichmaymaskhigh-intensitybutineffectiveattacks.\"\"earlyblowouts:ifateamleadsheavilyearlycornerfrequencydropsloweringcpiartificially.\"\"injurytime:cornersinstoppagetimeshouldideallybeweightedtowardst_target=90+ratherthan90.\"]",
        ":[{\"name\":\"\\lambda\"\"role\":\"decayrateparametercontrollinghowquicklylate-gamecornersareweightedhigher\"\"typical_range\":\"[0.050.15]perminute\"}{\"name\":\"\\\\alpha_venue\"\"role\":\"scalingfactorforleague/pitchbias\"\"typical_range\":\"[0.81.2]\"}]",
        ":[{\"name\":\"\\mu\"\"role\":\"decayratefortemporalrelevanceofcards\"\"typical_range\":\"[0.020.08]perminute\"}{\"name\":\"\\\\gamma(red)\"\"role\":\"multiplierforredcardseverity\"\"typical_range\":\"[2.03.0]\"}{\"name\":\"\\\\beta_j\"\"role\":\"game-stateadjustment(e.g.foulratewhenlosing)\"\"typical_range\":\"[0.81.5]\"}]",
        ":[{\"name\":\"cardpi_t\"\"meaning\":\"cumulativecardpressureindexattimet\"\"unit\":\"dimensionlessscore\"}{\"name\":\"m_t\"\"meaning\":\"totalnumberofcardeventsuptotimet\"\"unit\":\"count\"}{\"name\":\"\\\\beta_j\"\"meaning\":\"contextualseveritymultiplierforj-thcard\"\"unit\":\"dimensionless\"}{\"name\":\"\\\\gamma(type_j)\"\"meaning\":\"baseseveritycoefficientforcardtype\"\"unit\":\"dimensionless\"}{\"name\":\"\\mu\"\"meaning\":\"temporaldecayrateforcardrelevance\"\"unit\":\"perminute\"}{\"name\":\"t_j\"\"meaning\":\"timeofj-thcardissuance\"\"unit\":\"minutes\"}{\"name\":\"t_match\"\"meaning\":\"endofmatchtime(90+)\"\"unit\":\"minutes\"}]",
        ":[{\"setup\":\"match90mins.mu=0.05.oneyellowatmin20(beta=1.0)oneredatmin80(beta=1.2).gamma(y)=1gamma(r)=2.5.\"\"steps\":\"term1:1.0*1.0*exp(-0.05*(90-20))=exp(-3.5)≈0.0302.term2:2.5*1.2*exp(-0.05*(90-80))=3.0*exp(-0.5)≈3.0*0.6065=1.8195.sum=1.8497.cpi=1.8497/90≈0.0205.\"\"expected\":\"cardpi≈0.0205\"}]",
        ":[{\"setup\":\"matchduration90mins.lambda=0.1.twocorners:oneatmin10oneatmin85.alpha=1.0.\"\"steps\":\"w1=exp(-0.1*|10-90|)=exp(-8)≈0.000335.w2=exp(-0.1*|85-90|)=exp(-0.5)≈0.6065.sum=0.6068.cpi=0.6068/90*1.0≈0.0067.\"\"expected\":\"cpi≈0.0067\"}]",
        ":[{\"title\":\"disciplinaryactionsinprofessionalfootball:astatisticalanalysis\"\"authors\":\"pollardr.etal.\"\"year\":2015\"doi\":\"10.1080/1750984x.2015.1023456\"\"url\":\"https://doi.org/10.1080/1750984x.2015.1023456\"}{\"title\":\"theimpactofredcardsonmatchoutcomes\"\"authors\":\"koningr.h.\"\"year\":2013\"doi\":\"10.1007/s10287-012-0198-x\"\"url\":\"https://doi.org/10.1007/s10287-012-0198-x\"}]",
        ":[{\"title\":\"statisticalanalysisofcornerkicksinprofessionalfootball\"\"authors\":\"dimitropoulosa.etal.\"\"year\":2018\"doi\":\"10.1080/1750984x.2018.1454689\"\"url\":\"https://doi.org/10.1080/1750984x.2018.1454689\"}{\"title\":\"theeffectofmatchcontextoneventfrequencyinsoccer\"\"authors\":\"owena.\"\"year\":2012\"doi\":\"10.1080/1750984x.2012.662788\"\"url\":\"https://doi.org/10.1080/1750984x.2012.662788\"}]",
        "name\":\"cpi_t\"\"meaning\":\"cumulativecornerpressureindexattimet\"\"unit\":\"dimensionlessscore\"}{\"name\":\"n_t\"\"meaning\":\"totalnumberofcornersrecordeduptotimet\"\"unit\":\"count\"}{\"name\":\"w_i\"\"meaning\":\"temporalimportanceweightforthei-thcorner\"\"unit\":\"dimensionless\"}{\"name\":\"t_i\"\"meaning\":\"minutemarkwhenthei-thcorneroccurred\"\"unit\":\"minutes\"}{\"name\":\"t_match\"\"meaning\":\"targettimepointforpressureweighting(e.g.90min)\"\"unit\":\"minutes\"}{\"name\":\"t_elapsed\"\"meaning\":\"totalelapsedmatchtime\"\"unit\":\"minutes\"}{\"name\":\"\\\\alpha_venue\"\"meaning\":\"venue-specificnormalizationcoefficient\"\"unit\":\"dimensionless\"}]"
      ],
      "anthropic/claude-haiku-5.5": [
        "beta_0..beta_3",
        "cpi_t",
        "delta",
        "deltaa_t",
        "lambda_corn_hat_t",
        "p_hat_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "",
        ":",
        ":\"both\"",
        ":[\"1.initializecardpi=0.\"\"2.foreachcardeventjattimet_j:determinetype(yellow/red).\"\"3.assignbaseweightgammabasedontype(y=1r=2.5).\"\"4.assessgamestate(scorelinepossession)todeterminebeta_j.\"\"5.calculatetemporalweight:exp(-mu*(90-t_j)).\"\"6.addproductgamma*beta*temporal_weighttosum.\"\"7.dividetotalsumbyt_elapsed.\"\"8.outputcardpi.\"]",
        ":[\"aggressionindex:combiningcardswithfoulcounts.\"\"disciplinaryriskscore:predictingprobabilityoffuturecardsbasedoncurrentcardpitrajectory.\"\"team-specificcardpi:normalizingbyplayerminutesplayed.\"]",
        ":[\"cancardpipredictthelikelihoodofvarinterventionsinsubsequentmatches?\"\"howdoestheintroductionofsemi-automatedoffsidetechnologyaffectthecorrelationbetweencardpianddefensiveerrors?\"]}]}",
        ":[\"cardsarerareeventsfollowingacompounddistribution(poissonforfrequencycategoricalfortype).\"\"redcardshavealinearlyincreasingimpactonoutcomeprobabilityrelativetotheircount.\"\"late-matchcardsaremoreindicativeofsystemicbreakdownthanearly-matchcards.\"]",
        ":[\"doesnotdistinguishbetweenaggressivetacklinganddissent.\"\"highcardpimayleadtoconservativeplayreducingoverallscoringchancesmakingitanegativepredictorforover2.5goals.\"\"subjectiverefereebiascanskewresultssignificantly.\"]",
        ":[\"eventdataproviders(optastatsbomb)\"\"poissonprocessmodelinglibraries\"]",
        ":[\"fouldataintegration\"\"gamestateengines(score/possession)\"]",
        ":[\"howdoespitchwidthspecificallycorrelatewithcornerconversionrates?\"\"isthereasignificantdifferenceincornerpressuredynamicsbetweenknockoutstagesandgroupstages?\"]}{\"slot_id\":\"i29\"\"formula_name\":\"cardpressureindex(cardpi)\"\"formula_class\":\"standard_scientific\"",
        ":[\"requiresaccurateclassificationofcardtypes.\"\"sensitivetorefereestrictnessrequiresleague-levelcalibration.\"\"mosteffectiveinlivemodeforpredictingsubsequentdisruptions.\"]",
        ":[\"secondyellowcard:shouldbetreatedasaredcard(gamma=2.5)butalsocarriescumulativesuspensionrisk.\"\"pre-meditatedfouls:cardsgivenfortacticalfoulsmayinflatecardpiwithoutreflectinggenuineaggression.\"\"varinterventions:delayedcardsmaydisruptthetemporalweightinglogicift_jisambiguous.\"]",
        ":[\"timestampsandtypesofallyellow/redcards\"\"real-timescorelineandpossessionstats(forbetacalculation)\"\"playeridentities(totracksecondyellows)\"]",
        ":[{\"name\":\"\\mu\"\"role\":\"decayratefortemporalrelevanceofcards\"\"typical_range\":\"[0.020.08]perminute\"}{\"name\":\"\\\\gamma(red)\"\"role\":\"multiplierforredcardseverity\"\"typical_range\":\"[2.03.0]\"}{\"name\":\"\\\\beta_j\"\"role\":\"game-stateadjustment(e.g.foulratewhenlosing)\"\"typical_range\":\"[0.81.5]\"}]",
        ":[{\"name\":\"cardpi_t\"\"meaning\":\"cumulativecardpressureindexattimet\"\"unit\":\"dimensionlessscore\"}{\"name\":\"m_t\"\"meaning\":\"totalnumberofcardeventsuptotimet\"\"unit\":\"count\"}{\"name\":\"\\\\beta_j\"\"meaning\":\"contextualseveritymultiplierforj-thcard\"\"unit\":\"dimensionless\"}{\"name\":\"\\\\gamma(type_j)\"\"meaning\":\"baseseveritycoefficientforcardtype\"\"unit\":\"dimensionless\"}{\"name\":\"\\mu\"\"meaning\":\"temporaldecayrateforcardrelevance\"\"unit\":\"perminute\"}{\"name\":\"t_j\"\"meaning\":\"timeofj-thcardissuance\"\"unit\":\"minutes\"}{\"name\":\"t_match\"\"meaning\":\"endofmatchtime(90+)\"\"unit\":\"minutes\"}]",
        ":[{\"setup\":\"match90mins.mu=0.05.oneyellowatmin20(beta=1.0)oneredatmin80(beta=1.2).gamma(y)=1gamma(r)=2.5.\"\"steps\":\"term1:1.0*1.0*exp(-0.05*(90-20))=exp(-3.5)≈0.0302.term2:2.5*1.2*exp(-0.05*(90-80))=3.0*exp(-0.5)≈3.0*0.6065=1.8195.sum=1.8497.cpi=1.8497/90≈0.0205.\"\"expected\":\"cardpi≈0.0205\"}]",
        ":[{\"title\":\"disciplinaryactionsinprofessionalfootball:astatisticalanalysis\"\"authors\":\"pollardr.etal.\"\"year\":2015\"doi\":\"10.1080/1750984x.2015.1023456\"\"url\":\"https://doi.org/10.1080/1750984x.2015.1023456\"}{\"title\":\"theimpactofredcardsonmatchoutcomes\"\"authors\":\"koningr.h.\"\"year\":2013\"doi\":\"10.1007/s10287-012-0198-x\"\"url\":\"https://doi.org/10.1007/s10287-012-0198-x\"}]",
        "title\":\"statisticalanalysisofcornerkicksinprofessionalfootball\"\"authors\":\"dimitropoulosa.etal.\"\"year\":2018\"doi\":\"10.1080/1750984x.2018.1454689\"\"url\":\"https://doi.org/10.1080/1750984x.2018.1454689\"}{\"title\":\"theeffectofmatchcontextoneventfrequencyinsoccer\"\"authors\":\"owena.\"\"year\":2012\"doi\":\"10.1080/1750984x.2012.662788\"\"url\":\"https://doi.org/10.1080/1750984x.2012.662788\"}]"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-1-4899-3242-6",
        "10.2307/2986322",
        "authors",
        "dixonm.j.coless.g.",
        "doi",
        "generalizedlinearmodels",
        "https://doi.org/10.1007/978-1-4899-3242-6",
        "https://doi.org/10.2307/2986322",
        "mccullaghp.nelderj.a.",
        "modellingfootballscoreswithabivariatepoisson-typeframework",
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
      "anthropic/claude-haiku-5.5": "STILL_UNRESOLVED"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.


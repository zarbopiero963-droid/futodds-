# PRE-MATCH, cinque livelli e primo pilot su CSV

[Issue #35](https://github.com/zarbopiero963-droid/futodds-/issues/35).
Codice V6 di partenza: `ae86708e16c6f2129f392b443efd0da9327fbc68`.
Gli artefatti [511 componenti](SCIENCE_FIVE_STAGES.csv) e
[50 unità V6](V6_UNITS_EVIDENCE.csv) preservano gli identificativi della
baseline ed espongono separatamente matematica, codice e test, dati reali,
capacità predittiva e funzionamento operativo. Le evidenze già registrate
non sono certificate in retroattivo dalla generazione della matrice.
I conteggi di `mathematics_verified` nella tracciabilità e di
`VERIFIED_INDEPENDENT` nel prospetto Batch 3 misurano criteri diversi;
non sono stati sostituiti l'uno all'altro. L'operatività LIVE resta rinviata.

## Riconciliazione E01 → E02

La colonna `e01_reference` collega 23 riscontri sintetici distinti al
[manifest E01](../science/verification/E01_SYNTHETIC_EVIDENCE.json). È
separata da `math_evidence`: i 144 riscontri concordanti restano invariati;
gli 89 da corroborare e i 33 non eseguiti restano nella roadmap. La
rigenerazione fallisce se gli identificativi non coincidono con il catalogo
o se la sola evidenza E01 viene promossa a verifica matematica. Non sommare
i 23 al totale certificato.

## Pilot: 1X2, Serie A, senza attendere i Parquet residui

Usato il candidato PL-10 ricostruito dal CSV verificato, con manifest di
provenienza e SHA-256 del Parquet preparato verificati, e il registro delle
anomalie, la cui copia letta coincide con quella di controllo. Nessun input
proprietario o identificativo Drive pubblicato. Il pilot non modifica il
MASTER. Il cantiere Parquet resta indipendente. Per rieseguire sullo stesso
input, passare gli SHA-256 del manifest privato, senza derogarvi:

```sh
PYTHONPATH=src python scripts/run_prematch_csv_pilot.py \
  --prepared /percorso/privato/matches_prepared.parquet --prepared-sha256 "$PL10_SHA" \
  --anomalies /percorso/privato/csv_anomaly_reconciliation.parquet --anomalies-sha256 "$ANOMALIES_SHA" \
  --country Italy --competition 'Serie A' --report /percorso/qa/aggregate.json
```

659 record di ingresso, 645 ammissibili a storia/valutazione dopo le
regole V2; 357 pronostici fuori campione nella fase precedente e 81 nel
campione finale separato temporalmente. I quattro modelli sono
confrontati sugli stessi 81 esiti del dataset; il campione non viene
usato per scegliere retroattivamente un vincitore. I modelli utilizzano
solo i risultati storici disponibili al cutoff secondo una regola
prudenziale dichiarata (giorno UTC seguente e lag minimo; l'ora di
pubblicazione del risultato non è verificata). Nessuna quota o probabilità
esterna in input. Un replay con risultati successivi perturbati ha lasciato
identici 358 pronostici precedenti e cambiato 80 pronostici successivi:
prova mirata, non certificazione generale contro il leakage.

| Modello | Accuratezza | Brier | Log loss | ECE |
|---|---:|---:|---:|---:|
| Frequenze storiche (baseline) | 48,15% | 0,6415 | 1,0601 | 0,0732 |
| Poisson | 58,02% | 0,5963 | 1,0000 | 0,1064 |
| Dixon-Coles | 58,02% | 0,5968 | 1,0008 | 0,1137 |
| Elo dinamico | 55,56% | 0,5591 | 0,9486 | 0,1162 |

Brier multiclass sommato per esito, logaritmo naturale; accuratezza
top-1. ECE è una misura descrittiva di calibrazione, non un nuovo fit.
Il pilot non prova superiorità generalizzata: un solo campionato, un
mercato, 81 esiti del dataset nel campione finale, nessun intervallo di
incertezza pubblicato e nessuna convalida esterna per tutti i risultati.
Confronto Futodds non eseguito: manca prova che le probabilità siano
disponibili al medesimo cutoff. Livello operativo non eseguito. Nessun
pronostico è stato pubblicato prima di un incontro; tutti sono replay.

I prossimi lotti estendono l'analisi alle competizioni e ai mercati con
supporto sufficiente, con test scientifici, calibrazione sul passato,
previsioni e report point-in-time. Gli esiti a bassa numerosità non vanno
presentati come identificazione del miglior modello di un campionato.

## Estensione: Serie A e Serie B, cinque mercati

[Report aggregato e intervalli bootstrap](CSV_EXPANSION_AGGREGATE.json).
Sono stati rieseguiti 6 modelli singoli (baseline empirica, Poisson,
Dixon-Coles, Elo dinamico, Gamma-Poisson ed empirical Bayes gerarchico).
La selezione mensile con calibrazione e l'ensemble log-lineare sono
riportati separatamente. Le relative stime sono rifatte sul passato
disponibile, mai sul blocco da predire. Per confrontare i modelli singoli
la classifica usa soltanto righe presenti per tutti, con soglia minima
50. I risultati sotto sono descrittivi del campione, non decisioni di
promozione o dimostrazioni di superiorità.

| Mercato | Serie A, 81 incontri holdout | Serie B, 89 incontri holdout |
|---|---|---|
| 1X2 | Elo dinamico | Elo dinamico |
| Over/Under 2,5 FT | Baseline empirica | Empirical Bayes gerarchico |
| Goal/No Goal FT | Empirical Bayes gerarchico | Baseline empirica |
| Correct Score FT | Gamma-Poisson | Elo dinamico |
| Over/Under 0,5 primo tempo | Elo dinamico | Elo dinamico |

Il report riporta accuratezza, Brier, Log Loss ed ECE con intervalli
bootstrap descrittivi al 95% da 200 ricampionamenti per blocco-giorno UTC.
Non sono intervalli per confronti multipli; non dimostrano che il modello
in cima sia realmente migliore nei prossimi campioni. Esempio: nella
Serie A 1X2, Log Loss Elo 0,949 (0,872–1,024), ensemble 0,935
(0,823–1,048). L'ensemble non è automaticamente preferibile. Le 850
coppie incontro/mercato sono 170 incontri distinti, non 850 partite.
Le probabilità e i risultati a livello di incontro restano in
un file di prova privato e non sono pubblicati nel repository.

Il mercato **Over/Under 0,5 primo tempo non è il risultato 1X2 del primo
tempo**. Risultato primo tempo, Asian Handicap, corner e cartellini non
sono ancora certificati: servono supporto dati, schema esito e baseline
applicabile (per handicap: anche push e linee spezzate). Futodds
comparatore ancora non eseguito per assenza di prova di allineamento al
cutoff. Il nuovo runner `scripts/run_prematch_csv_expansion.py` accetta
`--league 'Italy|Serie A' --league 'Italy|Serie B'` e gli stessi input
privati con SHA-256. Usa `--private-records` soltanto in una directory QA
protetta fuori repository. Niente promozione dei livelli predittivo e
operativo o modifica del catalogo ufficiale.

## Confronti abbinati fra modelli e motori

[Tabella dei confronti abbinati](CSV_PAIRED_HOLDOUT.json). Per ogni mercato,
la nuova tabella interseca il campione finale dei sei modelli e, quando
addestrabili, della selezione mensile e dell'ensemble. Nessun candidato
può beneficiare di un insieme di incontri diverso. Le metriche delle
due tabelle storiche restano disponibili e possono avere denominatori
diversi: non confrontare direttamente i loro ranghi con la tabella unificata.

I delta sono la perdita del candidato meno quella della baseline empirica:
un delta negativo è favorevole. Si ricampionano, con lo stesso seed e gli
stessi blocchi UTC per entrambi, le differenze osservate sugli stessi
incontri. Gli intervalli al 95% sono descrittivi e non corretti per confronti
multipli. Meno di 50 incontri o meno di otto giornate condivise non produce
una stima comparativa. Una probabilità parziale, non finita o non
normalizzata viene respinta, non trasformata in una previsione utilizzabile.

Sono tracciati il confronto dei modelli (RM-PR-20) e la validazione fuori
campione del motore (RM-PR-39), senza chiudere quelle unità né promuovere
i componenti individuali. L'export privato opzionale contiene anche
probabilità dei motori, cutoff e giornata UTC; il JSON pubblicato contiene
solo aggregati, senza identificativi delle partite. La disponibilità degli
esiti resta stimata; nessun confronto Futodds finché non è verificato il cutoff
del fornitore e nessuna validazione operativa.

Riproduzione: aggiungere `--paired-report percorso.json` al comando
dell'estensione Serie A/Serie B. La prova privata controlla 170 incontri
unici, 850 coppie incontro/mercato senza duplicati e lo stesso cutoff per
tutti i mercati di ciascun incontro. Ricalcolati separatamente con
aritmetica Python i 140 delta puntuali Log Loss e Brier. Due esecuzioni
degli stessi input producono lo stesso report aggregato.

Esempio descrittivo: nell'1X2 di Serie A l'ensemble risulta a −0,1255
Log Loss rispetto alla baseline (intervallo appaiato −0,2225 a −0,0268,
81 incontri). In Serie B il delta è −0,0287 (−0,0874 a +0,0239, 89
incontri): l'intervallo include zero. Non è selezione del modello per la
produzione. Il benchmark non amplia la copertura dei campionati in questo
lotto.

## Champion/Challenger fuori campione

Il modulo `futodds.engines.champion_challenger` valuta **una coppia
preregistrata** per campionato e mercato, senza cambiare modelli operativi.
Il pilot Serie A/B e l'espansione già letta Championship/MLS non costituiscono
una nuova finestra di conferma. Nessun candidato reale è stato promosso.

1. Congelare prima degli esiti: artefatti, regola di ammissibilità, ordine delle
   classi, finestra, cutoff di selezione e ultima data già esaminata, famiglia
   dei confronti e soglie. Il fingerprint del protocollo deve essere quello
   attestato fuori dal valutatore. Anche l'elenco completo degli incontri
   attesi e la provenienza dei timestamp devono essere attestati a parte.
2. Una riga rappresenta due previsioni con lo stesso incontro, mercato,
   esito e cutoff. Il codice respinge duplicati, modelli difformi, input
   disponibili dopo il cutoff, risultati mancanti e cohort incompleto.
   Il runner è per artefatti fissi: un futuro adapter walk-forward dovrà
   attestare i singoli fit per fold, non sostituire i digest di nascosto.
3. Primaria: Log Loss appaiata. Controlli: Brier multiclass sommato, ECE
   macro a dieci bin, tre finestre temporali e accuratezza descrittiva.
   L'intervallo usa ricampionamento appaiato di blocchi settimana UTC e
   soglia a una coda corretta per tre metriche e numero di confronti
   dichiarati. Le soglie conservative qui sono un protocollo pilota,
   non un ottimo appreso dai dati. L'uso di differenze appaiate è
   coerente con [Diebold e Mariano](https://www.nber.org/system/files/working_papers/t0169/t0169.pdf);
   questa implementazione **non** esegue il loro test.
4. Si verifica la proiezione della stessa distribuzione score congiunta
   per 1X2, O/U 2,5, Goal/No Goal e Correct Score con `OTHER`. Nessuna
   rinormalizzazione di massa mancante. Per combinare modelli per mercato
   occorre anche la verifica `coherent_bundle` sul candidato completo.
   Mercati del primo tempo e distribuzioni con code non rappresentate
   richiedono un adapter distinto: nessun PASS per analogia.
5. Il gate restituisce `KEEP_CHAMPION`, `INCONCLUSIVE` o
   `REVIEW_CHALLENGER`. Anche l'ultimo è un'indicazione di revisione,
   non un'autorizzazione o una promozione operativa. Niente confronto
   Futodds finché non c'è prova di pari partita, mercato e cutoff.

Collega RM-PR-20/39 e i controlli di convergenza di Roadmap V6 come
evidenza software; non chiude unità né promuove i 511 componenti.
I test sono sintetici con perdite calcolabili indipendentemente.

### Riconciliazione delle etichette matematiche

La CI pubblica `V6_MATH_EVIDENCE_CROSSWALK.csv` (511 ID) e il riepilogo
JSON con SHA del checkout e delle tre tabelle di origine. Nel confronto
iniziale sullo SHA `95664b5dcafb2648e0e02ce87bccafa7d896c0d5`, il
registro scientifico riporta 266 etichette `VERIFIED_INDEPENDENT` e la
matrice operativa ne riporta 144. L'incrocio trova 144 concordanze, 89
dichiarazioni storiche con un metodo registrato da riesaminare e 33 con
riferimento ancora indicato come non eseguito. Restano 201 specifiche
documentate e 44 slot irrisolti. I riferimenti ai file sono piste di
verifica, non risultati di esecuzione. Nessuna certificazione viene
promossa dal confronto; i dati reali, il training e l'OOS restano distinti.

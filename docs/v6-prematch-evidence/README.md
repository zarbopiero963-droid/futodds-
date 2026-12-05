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

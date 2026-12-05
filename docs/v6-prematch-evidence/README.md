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

# E12 · Snapshot di profilo PRE-MATCH per sede, isolato

Un prototipo separato dal join generico E12 e dagli indicatori E09. Con identità di competizione e squadra fornite dal chiamante, aggrega le ultime N partite ammissibili separatamente **casa** e **trasferta**, con gol segnati/subiti, regola generica 3/1/0 e medie su partite effettivamente disponibili. Non incorpora penalizzazioni o regole particolari; una sede senza storico ha medie nulle nel senso JSON `null`, non zero. Il profilo non assegna una previsione né usa quote.

Confine temporale: pubblicazione dichiarata strettamente precedente al cutoff, e cutoff strettamente precedente al kickoff di destinazione. La pubblicazione deve seguire il kickoff storico; non implica di per sé che sia un risultato finale, che sia quello ufficiale o che la data sia autentica. L'ultima revisione eleggibile vince a identità immutata; revisioni simultanee, conflitti di identità nella competizione eleggibile e partite simultanee della squadra bloccano. L'input è limitato a 2.000 righe e la finestra a 20 per sede; il chiamante è responsabile della completezza del campione e della stabilità degli ID. Il profilo non è una pipeline E12 di produzione.

Per impostazione predefinita righe inferite e ignote non entrano nel profilo; una marcatura `VERIFIED` è fornita dal chiamante, non attestata dal codice. L'opt-in ricerca rimane esplicitamente marcato e non certifica la pubblicazione del provider.

Controlli sintetici: finestra/casa/trasferta e revisioni con oracolo manuale, perturbazione del futuro, parità con il cutoff esclusa, provenienza bloccata o esplicitamente inferita, doppioni, identità, score e limiti. Riproduzione:

```bash
PYTHONPATH=audit/v6_parallel_prep/e12 python3 -B -m unittest -v test_e12_asof test_e12_venue_profile
```

Per eseguire il probe separato autorizzato si usa il Parquet privato PL-10 già qualificato e lo SHA-256 atteso dal manifest in custodia. Il probe opzionale legge uno snapshot in memoria limitato, controlla il digest degli stessi byte, proietta soltanto sette campi di identità/giorno/esiti, limita il campione a 700 righe e stampa soltanto il riepilogo redatto. Richiede PyArrow nell'ambiente locale; non appartiene alla suite pubblica. Il clock è una **convenzione del giorno sorgente**: usa giorni precedenti, non orari autentici; non si devono usare tali orari in produzione.

```bash
PYTHONPATH=audit/v6_parallel_prep/e12 python3 -B \
  audit/v6_parallel_prep/e12/e12_venue_profile_real_probe.py \
  --parquet PERCORSO_PRIVATO --sha256 SHA_ATTESO_DAL_MANIFEST
```

Riscontro storico limitato a Serie A: 645 partite valide, 14 escluse per esito mancante/non valido, 1.290 profili squadra/cutoff e 2.580 verifiche di sede, 2.498 non vuote. Quattordici profili sono rimasti invariati mutando esiti dal giorno sorgente in avanti. La verifica confronta contatori e rapporti esatti con un calcolo storico indipendente. Zero modelli addestrati; nessuna attestazione PIT del provider, nessun accesso LIVE, nessuna pubblicazione di partite o esiti.

Prima del merge: dipendenze E06/E09, ID e revisioni autentiche auditabili, disponibilità per campo/lega, HARD REAL DATA con timestamp verificati, evidenze sullo SHA esatto e revisione indipendente.

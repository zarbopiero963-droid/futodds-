# FUTODDS TRAINING CENTER · Estensione della Roadmap V6

**Ambiente di rilascio V6 (decisione del 7 dicembre 2026): Linux**, su cloud o VPS. Windows è fuori dal perimetro di qualifica e non blocca merge, certificazione o release. Restano obbligatori su Linux FAST, HARD, REGRESSION, REAL DATA/FULL STRICT_DATA, integrazione e revisione indipendente, secondo applicabilità. La decisione riguarda V6 e Training Center, non lo scompattatore Parquet, MASTER o altri progetti.

Mandato del 5 dicembre 2026, coordinato nella Issue #35. Aggiunge lavoro alle
unità RM-PR-37/38 (training e calibrazione), 39–43 (fuori campione e confronto)
e 49/50 (automazione e qualificazione). Nessuna promozione delle 50 unità o
dei 511 componenti; lavoro indipendente dallo scompattatore (#31).

| Backend | Stato iniziale |
| --- | --- |
| CPU locale | Runner del laboratorio V6, senza servizio esterno. |
| Colab CPU/GPU | Notebook con pilot CPU esplicito; GPU non ancora implementata nel motore attuale. |
| Vast.ai | Contratto documentato; nessun provisioning abilitato. |
| RunPod | Contratto documentato; nessun provisioning abilitato. |

Il codice applicativo è su GitHub. I dati, i modelli, gli artefatti per partita
e i checkpoint non vanno pubblicati. Il filesystem di runtime Colab è
temporaneo e le risorse non sono garantite
([FAQ ufficiale](https://research.google.com/colaboratory/intl/it/faq.html)).
Non usare sessioni Colab gratuite come worker distribuiti o supervisore H24.

## PR e gate rimanenti per il Training Center

1. **TC-01, sviluppo:** runner CPU da CLI e notebook Colab, piano costo/durata,
   checkpoint atomico per campionato, massimo due worker locali. Due input
   Parquet qualificati con SHA-256, checkout pulito, stesso motore V6,
   stessi cutoff, metriche aggregate. No ripresa a metà del fit: riparte
   soltanto il campionato non concluso. Compatibilità notebook reale e
   il collaudo target è su Linux cloud o VPS. Nessun impatto su main/MASTER, VPS o PR #16.
2. **TC-02, integrazione:** quotazioni di sola lettura Vast.ai e RunPod;
   salvare fonte, valuta, data/scadenza, GPU/VRAM, disponibilità, benchmark
   del modello e costi accessori. Se manca un dato necessario, l'offerta
   non è eleggibile. Stima totale, non garanzia di fattura; modalità manuale
   e automatica selezionano una proposta, mai un acquisto.
3. **TC-03, sviluppo e recovery:** worker indipendente da Colab, immagine CPU/GPU
   riproducibile, accesso privato a Drive con permessi minimi, SHA-256
   degli artefatti, read-back e ripristino in ambiente nuovo. Non usare SQLite
   direttamente su mount Drive. Modelli, parametri, metriche e checkpoint
   con manifest e separazione per job. Test interruzione, concorrenza e ripresa.
4. **TC-04, integrazione e sicurezza:** adattatori di ciclo vita isolati per
   Vast.ai e RunPod, su contratti pubblici
   ([Vast.ai](https://docs.vast.ai/api-reference/instances/create-instance),
   [RunPod](https://docs.runpod.io/api-reference-v2/overview)).
   Test offline FAST/HARD/REGRESSION: autorizzazione singola legata alla
   proposta, budget cumulativo, limiti di concorrenza, timeout, riconciliazione
   prima di riprovare, supervisore indipendente, cancellazione e conferma
   di fatturazione residua. Nessuna istanza senza consenso esplicito.
5. **TC-05, certificazione matematica e collaudi reali:** stesso dataset
   verificato, stessi split temporali e benchmark per ogni provider;
   verificare equivalenza numerica entro tolleranze dichiarate, Brier,
   Log Loss, calibrazione, accuratezza e incertezza sulla stessa popolazione
   fuori campione. Confronto Futodds solo con dati temporalmente comparabili.
   Distinguere calcolo eseguito, modello addestrato, validazione predittiva
   e prova autentica del provider. Non dare per scontato che una GPU
   convenga ai modelli statistici CPU.

La pianificazione scientifica V6 conserva tutte le 50 unità e continua
separatamente: prima riferimenti indipendenti e formule documentate, poi
collaudi reali, integrazione e gate PRE-MATCH. Per i componenti ancora senza
definizione verificabile si ricercano fonti accademiche; le specifiche
proprietarie nuove restano proposte fino all'approvazione del proprietario.
L'accesso diretto ai Parquet è ammesso solo per dati e aggregati validati;
nessun dato in-play diventa input PRE-MATCH della stessa partita.

## Avvio CPU

Eseguire da un checkout pulito dello SHA pubblicato, con Python 3.12:

```bash
python -m pip install .
python -m scripts.futodds_training_center --backend local-cpu \
  --prepared /path/qualified-pl10.parquet --prepared-sha256 SHA256 \
  --anomalies /path/anomalies.parquet --anomalies-sha256 SHA256 \
  --league 'Italy|Serie A' --checkpoints /path/private-checkpoints \
  --report /path/private-report.json
```

Per riprendere utilizzare gli stessi input e checkpoint, e un nuovo percorso
del report. Se un input o lo SHA cambia il checkpoint non viene riutilizzato.
Il notebook è in `notebooks/FUTODDS_TRAINING_CENTER.ipynb`: su Colab è un
pilot interattivo, non un servizio persistente. Nessun dato/credenziale nel
notebook versionato.

### TC-02 · quotazioni senza provisioning

`scripts/futodds_training_quotes.py` espone due operazioni read-only:
[ricerca offerte Vast.ai](https://docs.vast.ai/api-reference/search/search-offers)
per singola GPU on-demand e
[catalogo secure cloud di RunPod](https://docs.runpod.io/sdks/graphql/manage-pods)
per singolo modello GPU. Entrambe usano POST per una ricerca, senza
operazioni create/deploy. I metodi `vast_quotes` / `runpod_quotes` richiedono
una credenziale esplicita, non la leggono dal notebook e non la salvano nelle
offerte. RunPod documenta l'uso di `api_key` nella query: non loggare l'URL.
Nessun redirect, proxy ereditato, retry o dump delle risposte. Test di
contratto su fixture; richiesta autenticata a provider reali non eseguita.

Il planner CLI legge solo file locali e non fa richieste. Salvare le
istantanee delle quotazioni come `{"quotes":[...snapshot()]}`. Per ogni
workload e GPU specificare in `{"costs":[...]}` campi `provider`, `gpu`,
`workload_sha256`, `benchmark_sha256`, `cost_evidence_sha256`, `minutes`,
`storage_usd`, `transfer_usd`, `other_usd`. Gli SHA identificano evidenze
locali: non attestano da soli veridicità o rappresentatività. Includere nei
costi accessori solo quanto non già compreso nella tariffa oraria; indicare
anche eventuali costi dopo stop e fino alla rimozione dello storage. Mai
assumere zero in mancanza di informazioni. Il confronto manuale/automatico
richiede VRAM sufficiente, stock, benchmark pertinente e tariffa fresca;
la scadenza locale è al massimo 10 minuti, non una garanzia del provider.
Importi in USD, solo stime, sempre `provisioning=DISABLED`. Il confronto col budget e la classifica usano importi razionali esatti; il valore mostrato è arrotondato per eccesso al massimo a 12 decimali. Il contesto numerico del runtime non può ridurre artificialmente un preventivo.

```bash
python -m scripts.futodds_training_quotes --quotes quotes.json --costs costs.json \
  --budget 1.00 --min-vram-mb 16000 --workload-sha256 WORKLOAD_SHA256
```

Per una scelta manuale aggiungere `--manual vast OFFER_ID` oppure
`--manual runpod "GPU ID"`. L'assegnazione GPU o l'acquisto non fanno parte
di TC-02.

### TC-03 · checkpoint CPU portabile (tranche offline)

Il runner CLI non dipende da Colab. I checkpoint v2 sono legati allo SHA
del checkout, ai due hash dei dati, al campionato, al backend CPU e
all'impronta di Python, sistema/architettura e librerie. I checkpoint
v1 restano intatti ma non si riutilizzano implicitamente come v2.

Aggiungere `--export-checkpoint /percorso/privato/bundle.json` al comando
CPU. Per salvare **solo** le leghe già concluse, eseguire con gli stessi
input e `--snapshot-only --export-checkpoint ...`, senza `--report`.
Conservare il valore `bundle_sha256` separatamente. Per riprendere in un
nuovo ambiente locale equivalente con gli stessi input, aggiungere
`--restore-checkpoint /copia/locale/bundle.json --checkpoint-sha256 HASH`
e specificare una nuova directory locale per `--checkpoints`.
Il notebook espone gli stessi parametri; non carica automaticamente nulla.

Il bundle è JSON verifica-integrità, non un'immagine del database, né
un modello serializzato o il dataset. Esporta solo aggregati di leghe già
committate, senza dati per partita. Un ripristino parziale è ripetibile e
non sovrascrive i risultati locali. Non tenere database SQLite su mount
Drive. Se si usa un archivio privato autorizzato per il bundle, ricopiarlo
prima su disco locale e verificare lo SHA-256 indipendentemente dal file.
Il materiale non va su GitHub e, se privato, va conservato con permessi
adeguati; il bundle non è cifrato.

Il test di ripresa usa due processi distinti e una copia locale
verificata. **Drive autenticato, collaudo Colab reale e GPU non qualificati**.
Si riprende dalla lega conclusa, non da metà di un fit o da uno stato
dell'ottimizzatore. Worker GPU, immagine distribuita, scrittura/rilettura
remota autorizzata e integrazione scientifica Champion/Challenger restano
fuori da questa tranche.

### TC-03 · preflight del worker CPU indipendente

Su un checkout pulito, il worker CPU può essere avviato da un secondo
processo senza Colab. Aggiungere `--expected-commit SHA_GITHUB` per legare
l'esecuzione al candidato scelto e `--check-only` per verificare checkout,
input locali, impronta delle librerie e percorso checkpoint senza
addestrare, creare file, iniziare un ripristino o contattare servizi.
Il controllo non dimostra l'idoneità scientifica dei dati. Senza
`--check-only` valgono gli stessi controlli prima del fitting: report e
bundle devono essere percorsi nuovi e distinti, con directory padre già
esistenti. Non passare credenziali o dati proprietari a una piattaforma
esterna; prova su altro host, immagine distribuita e Drive restano gate
separati.

La CI attuale avvia la CLI reale in un sottoprocesso Linux separato; eventuali esiti Windows storici non sono gate.
Con input sintetici, verifica lo SHA candidato, la risposta al preflight
e il rifiuto di un digest errato. Deve risultare nessuna creazione di
checkpoint o report. Questo controllo non legge Parquet scientifici, non
avvia il fitting e non certifica ripristino cross-host, Colab o GPU.

La prova CPU usa un ambiente Python 3.12 pulito: dipendenze esterne
binarie da `requirements.lock`, pacchetto FUTODDS dal checkout fissato
e confronto esatto delle versioni installate prima del preflight.
Il report conserva lo SHA-256 del lock. Non è un attestato delle impronte
dei singoli wheel, del compilatore o dell'immagine di base; un runtime
distribuito firmato, Colab/Drive e GPU restano gate separati.

## Smoke Linux · fit CPU sintetico e ripresa locale

Un job CPU limitato fa realmente il fit del calibratore temperature del motore
su 60 righe generate, senza provider. Verifica 20 previsioni dell’ultimo periodo,
la conservazione della massa, l’invarianza al cambio dei risultati futuri di
quel periodo e la rilettura del checkpoint SQLite senza ripetere il fit. Il
report espone gli SHA di fixture, checkout e predizioni senza pubblicare righe reali.
Il marker `CPU_SYNTHETIC_FIT_REUSED_PASS` attesta solo questo collaudo software,
non prestazioni predittive, training su partite reali, Colab, Drive o GPU.

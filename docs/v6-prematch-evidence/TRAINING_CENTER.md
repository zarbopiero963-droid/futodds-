# FUTODDS TRAINING CENTER · Estensione della Roadmap V6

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
   Windows da collaudare. Nessun impatto su main/MASTER, VPS o PR #16.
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

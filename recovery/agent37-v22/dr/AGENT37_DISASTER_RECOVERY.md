# Ripristino Agent37 su Linux pulito (candidato, non avvio)

Per lo staging FUTODDS del worker fissato a `565ee5d3dfb4c200eada0279590f457abece22d2`. La #37 è una bozza; il suo head non sostituisce automaticamente lo SHA in produzione. Questa procedura **non** installa un servizio, non lancia lo scompattatore, non promuove MASTER, non genera ricevute e non scrive cursor/checkpoint. Non suppone la disattivazione del vecchio writer.

## 1. Preparazione offline

Su Linux x86_64 con CPython 3.11 o 3.12, usa un checkout esistente che contenga il commit attestato e un wheelhouse già verificato per quella ABI. Il manifest delle wheel è un oggetto JSON nome file → SHA-256, copre l'intero wheelhouse e ha un digest esterno già approvato. Non scaricare wheel o credenziali durante il ripristino. Usa un prefisso nuovo dedicato, mai una directory di produzione/staging esistente.

```bash
python3 -I -B disaster_recovery.py prepare \
  --repo /percorso/checkout \
  --wheelhouse /percorso/wheelhouse \
  --wheels-manifest /percorso/wheels.json --wheels-sha SHA256_WHEELS \
  --prefix /percorso/privato/agent37-dr-nuovo
```

L'installer estrae solo gli alberi worker e il lock del commit esatto, confronta il digest del lock, copia e verifica le wheel con hash, crea un nuovo venv e usa pip isolato, offline e senza risoluzione di dipendenze, poi esegue pip check. Il marker e il suo digest attestano un'installazione locale del candidato, non una release né una piattaforma pronta. Conserva il digest riportato dal comando separatamente. Una preparazione incompleta non ha un marker completo e non viene riutilizzata automaticamente. Non viene rimosso alcun percorso preesistente.

## 2. Snapshot privato esatto e piano

Lo snapshot deve provenire da uno stato stabile e attestato fuori dalla macchina persa. Conserva in area privata, separatamente:

- Inventario originale completo 437 nel formato del worker, con SHA-256 indipendentemente registrato.
- Il TAR privato sigillato dall'esportatore in formato FUTODDS_STAGED_DR_SNAPSHOT_V1: profilo esatto, inventario, cursor, originali receipt.json, copie esatte manifest.readback.json e indice; non estrae file e non carica i journal. Il digest dell'intero TAR e quello del cursor devono essere accertati da un descrittore di pubblicazione corrente, non dall'indice contenuto nel TAR.
- Alternativa diagnostica: backup piatto 0700, una cartella per data contenente solo receipt.json. Fornisci `--index`, `--index-sha`, `--inventory` e `--receipts` al posto delle opzioni TAR. JSON dell'indice: schema FUTODDS_DR_RECEIPTS_V1, worker_commit, inventory_sha256, queue_profile_sha256, originals (ID cartella), destination (ID staging), historic_previous_sha256 e receipts (sequenza di oggetti {"day":"YYYY-MM-DD","sha256":"..."}). Questa modalità non verifica il cursor originario del TAR.
- Giorno ultimo verificato, SHA-256 della ricevuta **e** del manifest di punta, SHA-256 della prima ricevuta di staging (seed) e hash esatto del profilo originale confermato, tutti da un controllo operativo indipendente dal backup. Nessuno va dedotto dall'ultimo file sopravvissuto. L'esportatore deve fissare nuovamente tutti i riferimenti a ogni append completato, dopo verifica e sincronizzazione dei byte, senza sovrascrivere l'ultimo snapshot noto finché il nuovo non è integro; un osservatore deve rifiutare giorni mancanti, regressione della punta o hash divergenti.

Le ricevute originali includono certified_at e i quattro flag di certificazione. I manifest remoti non sono ricevute: **niente ricostruzione delle ricevute da Drive**. Se manca una ricevuta, è presente un giorno inatteso, il digest cambia, una parte cambia o la catena non è contigua, il piano si ferma.

Avvia l'audit solo con un access token Drive autentico, temporaneo, autorizzato in sola lettura e iniettato dal gestore segreti nel processo come FUTODDS_DR_READONLY_TOKEN, mai copiato in chat/file del progetto. Il processo non sposta/crea OAuth, non stampa token o ID e non fa refresh. Fornisci uno scratch vuoto in cartella 0700 distinta da installazione/backup.

```bash
/percorso/privato/agent37-dr-nuovo/venv/bin/python -I -B \
  /percorso/privato/agent37-dr-nuovo/disaster_recovery.py audit \
  --install-sha SHA256_INSTALLAZIONE \
  --snapshot /privato/backup-sigillato.tar --snapshot-sha SHA256_TAR \
  --expected-cursor-sha SHA256_CURSOR --inventory-sha SHA256_INVENTARIO \
  --scratch /privato/scratch-vuoto \
  --expected-profile-sha SHA256_PROFILO_ESATTO \
  --seed-receipt-sha SHA256_SEED --known-through YYYY-MM-DD \
  --expected-tip-receipt-sha SHA256_RICEVUTA_PUNTA \
  --expected-tip-manifest-sha SHA256_MANIFEST_PUNTA
```

Il piano usa il lettore nativo e la verifica del worker fissato: rilettura autentica dei byte del manifest e SHA-256, binding di fonte/destinazione, controlli delle ricevute e metadati remoti di ogni parte, sequenza/offset, assenza di part ID duplicati. I flag di rilettura integrale documentano il collaudo storico; **non** si scaricano o rielaborano i Parquet né si certifica una nuova lettura integrale dei segmenti. Il primo senza evidenza valida non è necessariamente non pubblicato. Il cursor restituito è solo un calcolo privato sul binding originale, non un file installabile. I percorsi assoluti partecipano al profilo: non cambiare hash, inventario o binding per aggirare un trasferimento. Un nuovo profilo richiede una procedura distinta e controllata di handover/rebind. L'avvio automatico sul sostituto richiede almeno: fonte e destinazione nuovamente identificate, ultimo snapshot/indici acquisiti senza regressione e riletti anche dopo riavvio, prova separata di esclusione del vecchio writer, identità/permessi OAuth dedicati e rinnovabili senza esportare segreti, storage e scratch qualificati, supervisor persistente verificato, collaudo di recovery e decisione di attivazione secondo le regole del progetto. MASTER e worker restano intatti. Un audit non costituisce un lease o un'autorizzazione di lancio.

## 3. Coda parziale, perdita totale, rollback

Se la macchina è persa dopo scrittura su Drive ma prima dell'archiviazione della ricevuta, l'audit conserva solo il prefisso sigillato. Non lanciare il giorno seguente automaticamente: una parte o un manifest potrebbero già esistere. I nomi remoti dipendono da generazione e hash, non identificano il giorno in modo sufficiente. Se un osservatore indipendente fornisce un pin per il manifest sospetto in un JSON {drive_id,size,sha256,source_day}, aggiungi --pending-reference FILE --pending-reference-sha SHA256_JSON. Il planner lo legge senza mutarlo, verifica giorno, destinazione, fonte, predecessore, byte del manifest e i gate dichiarati. Lo lascia in quarantena logica, senza rinominarlo/trasferirlo/cancellarlo, senza sintetizzare la ricevuta e senza avanzare il cursor. Non tenta di recuperare parti scollegate prive di un manifest e di una catena sufficiente.

Un'eventuale **nuova attestazione**, distinta dall'originale e fuori da questo strumento, richiederebbe una rilettura indipendente di tutti i prodotti/segmenti, SHA-256 e ordini/offset, schema, tipi, valori/LOSSLESS e controlli scientifici sul candidato esatto, fonte/cutoff e predecessore autenticati, nessuna duplicazione e autorizzazione registrata. Non è un PASS automatico. Se questi elementi mancano, mantenere il tail non attestato e il worker fermo sul sostituto.

Se il backup nuovo è danneggiato, conserva il rapporto del rifiuto. Non cercare un backup più vecchio per data/listing. Verifica **separatamente** il TAR precedente con i suoi pin storici autorizzati, e indica il digest atteso del backup respinto e il giorno noto più recente con --fallback-after-damage-sha HASH --damaged-newest-known-through GIORNO. Il piano segnala esplicitamente rollback e possibile coda non attestata; l'etichetta non sostituisce la prova del danno prodotta nel primo audit.

| Scenario | Risposta del candidato | Evidenza attuale |
|---|---|---|
| Prima dell'avvio, nessuna ricevuta sigillata | Non inventare seed; usare il bootstrap storico separato solo dopo gate. | Test sintetico rifiuta input vuoto; avvio reale non eseguito. |
| Normalizzazione parziale | Conserva il prefisso sigillato e blocca il tail. Su host perso, checkpoint non esportato non può essere ripreso da questo TAR. | Prefisso/tail testati in sintetico; ripresa reale a metà non eseguita. |
| Upload interrotto / orfani | Non indovinare un ID, non re-uploadare e non lanciare un secondo writer; servono journal di upload e prova separata. | Tail non attestato testato in sintetico; upload/recovery non eseguiti. |
| Remoto completo, nessuna ricevuta | Con pin indipendente può riconoscere manifest e catena in quarantena; nessuna ricevuta sintetica né reattestazione. | Test sintetico del reader, Drive/LOSSLESS integrale non eseguiti. |
| Ricevuta locale non esportata | Non conta come copia sopravvissuta. Mantiene l'ultima punta sigillata e segnala il tail. | Test sintetici per gap, stale tip e prefisso; perdita reale non eseguita. |
| Backup esatto sigillato | TAR e cursor originali verificabili contro i pin; calcola il primo senza evidenza e mantiene il piano senza avviare. | TAR compatibile/sintetico e smoke Linux superati; restore reale e ruote dipendenze non collaudati qui. |
| Ultimo backup danneggiato, precedente integro | Respinge il nuovo e accetta solo un tentativo esplicito, separato, sui pin precedenti; mostra rollback e tail possibile. | Corruzione/fallback testati in sintetico; ripristino reale non eseguito. |

## 4. Smoke locale, senza dati o autorizzazioni

```bash
python3 -I -B disaster_recovery.py demo
PYTHONPATH=recovery/agent37-v22/packaging python3 -B \
  -m unittest discover -s recovery/agent37-v22/tests/unit \
  -p 'test_disaster_recovery.py'
```

Il demo usa dati inventati, non contatta Drive, e non scrive file. Non dimostra disponibilità del wheelhouse, accesso Docker/VPS, attivazione, sola scrittura esclusiva, ripartenza da un arresto reale o certificazione del deployment.

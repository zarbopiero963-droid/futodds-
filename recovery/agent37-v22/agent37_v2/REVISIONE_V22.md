# FUTODDS Agent37 V2.2

L'hotfix si applica al pacchetto ufficiale V2.1 verificato. Riutilizza la release installata e le dipendenze disponibili localmente. Il comando di installazione non effettua chiamate ai servizi e lascia sospeso il batch.

## Box sul runtime esistente

Il client nativo si inizializza come in V1 con la configurazione esistente, incluso il file `/home/node/.config/futodds-box/credentials.json`. V2.2 riusa `get_token(force_refresh=...)`, `get_file_info(file_id)`, link firmati e purga. Poiché `upload_file(local_path, *, remote_name=None)` non accetta un folder ID, l'adattatore invia il parent esplicitamente all'API Box con il token nativo. Il parent restituito dai metadati, l'ID del file, il nome, la dimensione e lo SHA-1 devono coincidere prima del trasferimento. La root Box (`0`) è esclusa come staging per il client Agent37. Usare l'ID della cartella dedicata esistente.

## Collaudo Composio dopo l'installazione

Mantenere sospeso il batch. L'unica lettura diagnostica richiede `diagnostic_approved: true`, la configurazione nativa già rivista e un JSON del consuntivo effettivo del provider con campi interi `calls` e `micros_spent`. Prima di eseguirla confermare che rientri nei costi già autorizzati. Se i totali effettivi non coincidono con il registro locale la lettura non parte.

```bash
./v2-current/agent37_v2/run.sh mcp-check agent37-v21.json provider-prima.json
./v2-current/agent37_v2/run.sh mcp-reconcile agent37-v21.json provider-dopo.json
```

La prima operazione legge al massimo un elemento dalla cartella Drive isolata e riserva il costo prima della richiesta. La seconda confronta il consuntivo del provider con l'incremento di una chiamata e con il tetto registrato. È una verifica locale senza chiamata MCP. Entrambe preservano l'intero contatore. La ricevuta diagnostica è persistente. Se la risposta è ambigua o il costo non coincide, conservare l'evidenza e riconciliare il provider prima di un nuovo tentativo.

Dopo `RECONCILED`, usare `run.sh probe agent37-v21.json` con l'autorizzazione canary già prevista in V2.1. Il nuovo profilo verifica in ordine segmenti da 1, 5, 10, 15 e 20 MB, ciascuno con read-back e SHA-256. Un limite di dimensione esplicito ferma la scala al precedente valore verificato. Nessun test remoto parte durante l'installazione.

Successivamente usare `discover-inventory` e `discover-predecessor` secondo `REVISIONE_V21.md`. Entrambi sono in sola lettura rispetto a Drive e richiedono approvazione del costo. La procedura blocca inventario parziale, SHA-256 mancanti o predecessore ambiguo. Solo dopo ottenere le evidenze per ricertificare i tre archivi V1, provare il 5 ottobre e collaudare il recovery. Il batch resta sospeso.

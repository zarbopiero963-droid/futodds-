# Recovery 02 · Predecessore DW-2 collegato al worker

Il worker accetta un riferimento di tipo `DW2_DIRECTORY` separato dai
precedenti manifest ZIP; il formato ZIP resta disponibile e non viene
reinterpretato. In configurazione privata specificare la cartella
esatta (`folder`), le tre schede verificate
(`reconciliation`, `partition_manifest`, `checksums`, ognuna con
`drive_id`, `size`, `sha256`) e usare l'originale dall'inventario già
pinnato. Per la discovery dell'inventario serve `originals_folder`
esplicito. Non vengono distribuiti identificativi o accessi reali.

Il worker riconcilia la partizione logica, risolve un solo oggetto
fisico per nome nella cartella prevista, scarica e verifica
integralmente ogni byte e rilegge l'originale. I file incompleti o
non conformi non sono promossi. Alla ripartenza verifica i byte locali
e la mappa degli identificativi, senza riscaricare file già validi.
L'evidenza generata è `BYTES_ONLY`, non eredita PASS dal report storico.
Gli input verificati vengono consegnati al gate scientifico
cross-file esistente, senza sostituirlo.

## Riconciliazione overlay operativo

Verifica AST sul confronto tra `d31f3fce` e la V2.2 operativa
archiviata, con queste destinazioni:

| Delta nell'overlay | Destinazione |
| --- | --- |
| `discovery.recover_inventory` | Cartella esplicita, controllo metadata e unicità mantenuti; data impossibile rifiutata. |
| `worker.process` | L'interruzione controllata resta oggetto di prove di recovery; non inserire nel percorso di produzione un arresto basato sul nome del file. |
| `worker.command` | Il nuovo predecessore è collegato. Modalità canary, percorso cronologico, recupero ricevute e formati legacy restano da qualificare con dati autorizzati. |
| `native.NativeRemote/action` e `mcp_diagnostic.execute` | Non trasferire al trasporto Drive nativo il preaddebito Composio. Una stima dei costi rimane una stima, non riconciliazione provider. |
| `supervisor.supervise` | Intervalli e controllo risorse vanno rivalidati nel supervisore autonomo, non importati come prova H24. |
| `operational.py` non importato | Riesaminare orchestrazione, idempotenza e prove di riavvio nei test della nuova CLI; non incorporare wrapper o installatori Agent37. |
| Test stima dei costi | Richiesto come regressione per l'eventuale adattatore opzionale; non applicabile all'autenticazione Drive. |

I casi aggiunti verificano la chiamata dal worker, il recupero separato
dei file, la rilettura su ripartenza, gli oggetti duplicati e la corruzione,
tramite trasporto simulato. Non è stato eseguito il collaudo Drive nativo,
Windows, uno stress su originali o l'avvio di un processo sulla VPS.

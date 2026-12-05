# FUTODDS Agent37 V2.1

Usare la directory già configurata per il batch V1 e lo stesso interprete Python. Il runtime V1 deve rendere accessibili `futodds.parquet_master.mcp_drive.ManagedMcpTransport` e `futodds.parquet_master.box_staging.BoxStagingClient`. V2.1 ricerca prima nel package, nel sito dell'interprete e nei percorsi Python già configurati. Se il runtime li conserva in un checkout separato, impostare `legacy_module_dir` sul percorso già esistente che contiene i due moduli. Non copiare segreti in questa configurazione. Il trasporto di produzione usa `ManagedMcpTransport.call` e non accetta un endpoint REST Composio alternativo.

Usare `batch/agent37-v21.json` per la diagnostica dell'installatore. In aggiunta a inventario, selezione, destinazioni e riferimenti descritti nelle istruzioni operative V2, includere questi campi:

| Chiave | Funzione |
|---|---|
| `drive_folder`, `box_folder` | ID delle destinazioni isolate già autorizzate. |
| `legacy_module_dir` | Percorso dei moduli V1, solo se non visibili all'interprete. |
| `billing_reviewed`, `max_micros_per_execute` | Conferma e massimo verificato per chiamata gestita. Riconciliare il consuntivo del provider con il contatore precedente prima di far partire azioni MCP. |
| `box_cleanup_enabled` | Impostare `true` dopo avere provato autenticazione, metadati e permesso di purga sulla cartella dedicata. L'impostazione predefinita conserva lo staging. |
| `diagnose_box_read` | Se `true`, diagnostica della cartella Box con una GET autenticata e senza scritture, col batch sospeso e la configurazione disponibile. |
| `discovery_reviewed` | Conferma che le eventuali azioni MCP di recupero sono state approvate e verificate dal punto di vista economico. |
| `chronological_manifest_folder`, `chronological_manifest_name` | Cartella Drive con evidenze cronologiche e, facoltativamente, nome esatto del manifest. Per impostazione predefinita si esaminano al massimo otto candidati. |

La V2.1 usa `BoxStagingClient` per il link firmato e la purga. Dove il client espone ricerca e metadati compatibili, usa anche questi metodi. In alternativa usa le API Box di ricerca indiretta per nome univoco e confronto del conflitto, con il token del client quando esposto o l'ambiente CCG esistente. Una verifica di cartella o di identità fallita blocca il trasferimento. La purga richiede una ricevuta definitiva, il manifest effettivamente riletto e metadati Box coerenti con ID, nome, cartella, dimensione e SHA-1 registrati durante lo staging. Le evidenze locali e gli oggetti Drive restano disponibili. In caso di purga con risultato incerto, preservare il journal e riconciliare il cestino Box prima di riprendere. Gli oggetti legacy, i probe, gli staging di tentativi incompleti e le vecchie ricevute senza SHA-1 di staging non sono candidati alla purga automatica.

## Recupero delle evidenze

Con il batch sospeso e dopo verifica dei costi della connessione gestita:

1. `v2-current/agent37_v2/run.sh discover-inventory CONFIG.json` legge soltanto la cartella ufficiale degli originali dichiarata in `docs/drive-map.json`. Produce `v2-data/inventory-candidate.json` se trova 437 date e ID unici con dimensioni e SHA-256 già presenti nei metadati dei blob Drive. Il digest mostrato identifica l'inventario locale. Dopo revisione, fissarlo in `inventory_sha256`. Un SHA assente blocca il recupero e richiede evidenza indipendente sui byte dell'originale.
2. `v2-current/agent37_v2/run.sh discover-predecessor CONFIG.json` determina il file immediatamente precedente al 2 ottobre dall'inventario fissato. Scarica i manifest candidati in sola lettura e richiede un solo manifest V2 compatibile con identità, gate e hash validi. Scrive `v2-data/predecessor-candidate.json`. Un documento ufficiale di formato diverso va riconciliato con un adattatore documentato e con evidenze indipendenti prima di poter essere usato. Il comando non genera una certificazione quando manca il predecessore.
3. Per il 2 ottobre usare inventario e manifest approvati nella specifica legacy. Usare il manifest del 2 per il 3 e quello del 3 per il 4. La ricertificazione effettiva riesegue i gate e verifica tutti i file. L'11/437 del repository è contesto storico e non sostituisce le evidenze.

L'installatore esegue FAST e HARD locali e la diagnostica del runtime effettivo. Il report registra le classi V1 disponibili, il limite cgroup, lo spazio libero e la presenza delle variabili CCG senza mostrarne i valori. La diagnostica non esegue azioni MCP. Chiudere la prova autentica del trasporto e del costo sulla connessione esistente prima di riattivare il batch. La V2.1 esige un nuovo profilo di segmentazione per il trasporto nativo. Il comando di rollback continua a preservare contatore e checkpoint.

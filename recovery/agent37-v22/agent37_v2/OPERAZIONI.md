# FUTODDS Agent37 V2.1

Candidata per revisione indipendente. L'installatore locale copia una release affiancata in `batch/v2-releases` e pubblica il puntatore `v2-current` a test conclusi. La sospensione V2 è persistente. Le automazioni V1 devono restare sospese sul provider durante tutta la transizione.

## Configurazione per il collaudo operativo

Usare una cartella Drive e una cartella Box isolate e autorizzate. Procurarsi l'inventario autorevole dei 437 originali in ordine cronologico e calcolarne SHA-256 prima del collaudo. Formato dell'inventario e delle selezioni:

```json
{"files":[{"file_id":"DRIVE_ID","name":"2025-10-05.parquet","size":12345,"expected_sha256":"SHA256_ATTESO"}]}
```

Gli hash attesi devono provenire da una fonte indipendente dal download che si sta certificando. Creare un JSON locale fuori dalla release con questi campi:

| Chiave | Valore |
|---|---|
| `drive_folder`, `box_folder` | ID delle destinazioni isolate |
| `billing_reviewed`, `max_micros_per_execute` | Conferma dopo confronto col contatore del provider e limite superiore verificato in milionesimi di USD per esecuzione, comprese eventuali operazioni interne |
| `inventory`, `inventory_sha256`, `selection` | Percorsi locali e SHA-256 autorevole come sopra |
| `predecessor_manifest` | Oggetto con `drive_id`, `size`, `sha256` del manifest V2 immediatamente precedente. Ammesso ometterlo soltanto all'inizio dell'intero inventario |
| `legacy_inventory` | Inventario indipendente di uno dei vecchi prodotti, per il comando `recertify` |

L'inventario legacy specifica `source` nel formato selezione, `legacy_folder`, `archive`, `members`, `detached` (facoltativo), `predecessor_source` (identità con `drive_id`, `name`, `size`, `sha256`) e `previous` (riferimento manifest). `archive` e ogni `detached` hanno `size`, `sha256` e `segments`. Ogni segmento ha `index` a partire da zero, `offset`, `size`, `sha256`, `name` e `drive_id`. `members` elenca tutti i membri effettivamente nello ZIP, ciascuno con `name`, `size` e `sha256`. Un detached ha anche `name` relativo a `contents/`. I dati vanno ricavati dalle evidenze V1 attendibili e dall'inventario Drive. L'assenza di un digest indipendente impedisce la certificazione di quella copia. La sequenza legacy deve avere come ancoraggio il manifest del predecessore ufficiale del 2 ottobre. Questa evidenza non era negli allegati.

La V2.1 riusa la connessione Composio gestita e lo staging CCG già configurati per la V1. Consultare [Revisione V2.1](REVISIONE_V21.md) per configurazione, diagnostica e recupero delle evidenze. Verificare che il connettore gestito esponga gli action richiesti entro il limite economico esistente.

## Sequenza canary, dopo l'autorizzazione

Il file persistente `FUTODDS_V2_SUSPENDED` resta presente. Per abilitare soltanto la canary, l'operatore crea nel batch `FUTODDS_V2_CANARY_AUTHORIZED.json` con i due ID di destinazione (`drive_folder` e `box_folder`). Conservare il contatore precedente. Prima di ogni prova misurare valori cgroup, CPU, RSS e disco e verificare la disponibilità della quota Box. Archiviare log e checkpoint, tenendo riservati i riferimenti Drive.

| Passo | Comando o evidenza richiesta |
|---|---|
| Trasferimento progressivo | `v2-current/agent37_v2/run.sh probe CONFIG.json`. Segmenti da 1/5/10/15/20 MB inviati e riletti. Si arresta al primo limite di dimensione strutturato e usa la soglia già riletta. Timeout, autorizzazione, URL scaduto, rate limit ed errore non classificato hanno esiti distinti quando il provider restituisce dati strutturati. |
| Ricertificazione | `v2-current/agent37_v2/run.sh recertify CONFIG.json` per il 2, 3 e 4 ottobre. Riconcilia nomi e ID, ricostruisce ZIP e prodotti esterni e riesegue i gate. I soli nuovi upload sono i manifest V2, dopo i gate. |
| File in blocco | `v2-current/agent37_v2/run.sh canary CONFIG.json` con il solo 5 ottobre e come predecessore il manifest ricertificato del 4 ottobre. |
| Tre consecutivi | Stesso comando con il 6, 7 e 8 ottobre e come predecessore il manifest del 5. Documentare l'esito di ciascuno. |
| Interruzioni | In finestra approvata interrompere il processo con SIGTERM. Controllare che riparta dallo stesso checkpoint e che i nomi remoti siano univoci. Eseguire SIGKILL e reboot del provider solo nella finestra autorizzata. |
| Ripristino | Da un secondo host Linux con sola lettura Drive eseguire il comando sotto per ogni manifest. Confrontare i digesti con i riferimenti autorevoli. |
| Costi e risorse | Confrontare addebiti del provider, contatore persistente e differenza prima/dopo. Registrare spazio di picco, memoria cgroup e ritmo per i file maggiori. Esito aperto se mancano misurazioni o il limite economico effettivo non è dimostrato. |
| H24 | Solo dopo autorizzazione, configurare il ripristino mediante il meccanismo ufficiale disponibile sul piano Agent37. Registrare tempi e cause quando il provider sospende l'istanza. |

Un `DRIVE_WRITE_UNRESOLVED` richiede riconciliazione del provider. Conservare checkpoint e oggetti. Se l'oggetto diventa visibile con il nome previsto, il riavvio verifica ID e byte. Se rimane assente e il provider conferma la mancata creazione, serve una procedura di riconciliazione specifica prima di riemettere l'upload. Il codice non ripete automaticamente una mutazione ambigua.

Per la produzione, rimuovere la sospensione solo dopo l'autorizzazione finale. L'avvio del supervisore è `v2-current/agent37_v2/run.sh supervisor CONFIG.json`. Il dashboard HTML statico e `V2_STATUS.json` sono nella directory batch. Da usare tramite accesso privato al filesystem. SIGTERM al supervisore rende persistente la sospensione. Un contatore retry esaurito resta bloccato alla ripartenza e va riconciliato dopo la correzione della causa.

## Ripristino standalone da Drive

Estrarre i sorgenti su un host Linux. In modalità con hash indipendente, preparare il riferimento del manifest con `drive_id`, `size`, `sha256` come da ricevuta. In modalità solo Drive, indicare il suo ID e il comando recupera SHA-256 e dimensione dai metadati Drive. Il token OAuth con sola lettura si passa in `FUTODDS_DRIVE_ACCESS_TOKEN`.

```bash
PYTHONPATH=.:src:vendor python -m agent37_v2.restore_drive --manifest-id ID --output ./recupero
```

Il ripristino conserva in output i membri ricostruiti, inclusi originale e prodotti esterni. Accetta `--reference riferimento.json` al posto di `--manifest-id` quando si dispone del digest indipendente. Richiede Python 3.11+ e `httpx`. Usa un percorso di output diverso per ogni manifest.

## Rollback

L'installazione scrive un ID nel report `FUTODDS_V2_*.log`. Da una copia estratta e verificata del pacchetto, eseguire `bash install.sh --rollback ID`. L'installatore ripristina il precedente puntatore V2 o lo rimuove al primo rilascio, valida nuovamente i sorgenti della release precedente, conserva copie V1 e mantiene la sospensione. I backup non vengono riversati sul contatore, perché sostituirlo con una versione precedente potrebbe azzerare spesa già sostenuta.

### Qualifica Windows limitata al checkpoint

Il test Windows in CI effettua il checkout del solo sottoalbero recuperato.
Prova lock esclusivo fra processi, conservazione dell'ultima ricevuta dopo
terminazione forzata e sostituzione del file di stato con file temporaneo
nella stessa directory. Il confronto non avvia servizi, non usa Drive,
non scrive dati MASTER e non simula un riavvio del sistema.

Su Windows vengono usati il [lock a intervallo di byte di Python](https://docs.python.org/3/library/msvcrt.html)
e [MoveFileExW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-movefileexw)
con replace e write-through; Linux conserva flock e sincronizzazione
della directory. Il worker completo (albero processi, limiti memoria,
OAuth ACL, gate scientifici e installatore) non è qualificato da questo
test: funzioni che richiedono sync di directory, cgroup e prctl non
sono sostituite da no-op o PASS su Windows.

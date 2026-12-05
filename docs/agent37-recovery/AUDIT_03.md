# Recovery 03 · Trasporto Drive v3 senza Agent37

La modalità `drive-v3` è separata dai trasporti storici. Usa esclusivamente
API blob Google Drive e un grant OAuth utente già approvato. Non effettua
login, non crea autorizzazioni e non cerca credenziali ambientali. Il grant
vive fuori da GitHub; la sessione riprendibile è un segreto e fa parte del
checkpoint locale protetto. L'access token viene rinnovato prima della
scadenza via endpoint Google fisso. Un refresh token ruotato richiede
riprovisionamento controllato: il programma non riscrive il file dei grant.

- La lettura riprendibile è vincolata a ID, cartella, versione, dimensione e
  SHA-256; controlla la risposta Range e rilegge metadata prima di pubblicare.
- La creazione salva un ID generato da Drive prima del primo upload. Il PUT
  riprendibile verifica l'offset server dopo interruzioni. Anche se la sessione
  scade, una ripresa usa lo stesso ID, non crea un duplicato. Il riconoscimento
  dei metadata non equivale a verifica media: il worker deve scaricare
  integralmente, ricalcolare l'hash e applicare i gate.
- La modalità nativa accetta solo discovery, restore e QA isolata
  (probe/canary). Il comando di produzione `run` è negato. La sequenza
  canary è 29–30 settembre e 1 ottobre, con predecessore DW-2 del 28
  settembre. La cartella scrivibile deve essere distinta dalle sorgenti,
  vincolata a un'autorizzazione operatore QA e non è fornita dal repository.
- L'adattatore nativo non usa Box, Composio, Agent37 o quote AI. Gli adattatori
  storici restano intatti per confronto; il supervisore autonomo e Windows
  rimangono da qualificare.

### Configurazione per un futuro collaudo autorizzato

In un file privato, usare `transport=drive-v3`, percorso assoluto
`drive_oauth_file` (JSON OAuth `authorized_user` con i campi
`client_id`, `client_secret`, `refresh_token`, permessi locali restrittivi),
`originals_folder`, `predecessor_read_folder`, `drive_folder` riservata
al QA e le voci per inventario e manifest descritte in
[AUDIT_02.md](AUDIT_02.md). Un file locale
`FUTODDS_NATIVE_QA_AUTHORIZED.json` deve legare esattamente il
`drive_folder` a `scope=QA_ONLY`. Non usare il MASTER per prove.
Nessun file con credenziali o URI di upload va copiato in report o log.

Le prove di questa PR usano esclusivamente credenziali e risposte simulate.
Non sono stati verificati con un account reale: OAuth, listing, upload
riprendibile e read-back; non è stata approvata la release. Lo stress
end-to-end dei tre Parquet più pesanti sotto 2 vCPU/4 GiB rimane obbligatorio,
con default seriale a blocchi adattivi e senza rimuovere gate scientifici.

Riferimenti ufficiali: [download e Range](https://developers.google.com/workspace/drive/api/guides/manage-downloads),
[upload riprendibile](https://developers.google.com/workspace/drive/api/guides/manage-uploads),
[ID pre-generati](https://developers.google.com/workspace/drive/api/reference/rest/v3/files/generateIds).

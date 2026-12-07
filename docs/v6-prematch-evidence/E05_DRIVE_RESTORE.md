# E05: restore verificato per gli input PRE-MATCH

Il recupero usa lo stesso inventario della decisione di ripresa. Ogni
sorgente deve avere una dimensione e una SHA-256 esplicite; nomi duplicati
o rimozioni da un inventario già acquisito richiedono riconciliazione.
ZIP e Parquet locali non inventariati bloccano la sincronizzazione.
Il download rimane temporaneo finché dimensione e SHA-256 non coincidono,
poi sostituisce il file locale con una rinomina atomica. Il manifesto
avanza solo dopo la verifica di tutte le sorgenti. Un download interrotto
non sostituisce il file precedente; alla ripresa si riusano soltanto copie
con dimensione e hash verificati. Non è una transazione multi-file e non
è un protocollo di scrittura su Drive.

## Evidenze iniziali

- Linux: casi di bytes errati della stessa dimensione, riparazione dopo
  corruzione locale, inventario unico, metadati insufficienti, duplicati e input locali non inventariati.
  Il set mirato include anche le prove esistenti di lock locale e ripresa.
- Input reale privato PRE-MATCH: ripristino Linux da copia locale già
  riletta storicamente da Drive, 92.056.835 byte e 272.119 righe scansionate,
  576 colonne. SHA-256 confrontata con il riferimento della qualificazione
  precedente: `220cacece6a590d0b39e01d222a892aad09b71dba462dcbf7fb9127d1b88ebea`.
  La seconda richiesta riusa la copia verificata. Nessun dato pubblicato.
- È una prova sui byte reali già recuperati, non una nuova chiamata Drive
  dal candidato, non dimostra l'esclusione di altri scrittori né esegue
  FULL STRICT_DATA. Il collaudo del candidato al merge resta da allegare.

RM-PR-03/04/07 rimangono aperte nei rispettivi perimetri. L'inventario
MASTER certificato, la prova nativa con grant isolato e la continuità
LOSSLESS ufficiale restano separati da questo incremento PRE-MATCH.
Nessuna modifica a worker, credenziali, PR #16 o MASTER.

## Nuova osservazione Drive e ambiente Linux

- Nuovo recupero autenticato tramite connettore del dataset reale sopra
  riportato e controllo SHA-256 indipendente. La copia appena recuperata
  è passata attraverso il restore E05: l'intera lettura Parquet ha prodotto
  272.119 righe, 576 colonne, senza riutilizzare i byte del collaudo
  storico.
- Upload con connettore in cartella QA proprietario-only, fuori dal MASTER:
  file sintetico di 71 byte, rilettura autenticata e SHA-256 identica
  `f719a5064bc1ce7b8ab163cb6b53f785b961d2001e9f784090f3599a897d7b46`.
  Trasferimenti separati, non una certificazione del writer nativo o della
  concorrenza su Drive.
- I collaudi reali possono selezionare PL-9 e PL-10 in un runner Linux
  con `FUTODDS_PL9_OUTPUT`, `FUTODDS_SCIENCE_OUTPUTS` e
  `FUTODDS_PREPARED_MATCHES`. Restano obbligatori gli stessi file e i
  controlli strict. Il tentativo integrale non è un PASS: il processo è
  stato terminato con exit 137; proseguire per gruppi isolati, registrando
  anche gli errori effettivi. Nessun aggiornamento del MASTER.

Il controllo AN08 sui dati autentici ha isolato una regressione nella
preparazione del test: lo storico fornitore usava percentuali, che erano
trattate come probabilità unitarie e quasi tutte saturavano a 0,9999.
Il test verifica somma e scala coerenti su tutte le terne, divide per
100 solo se l'intero campione è in percentuale e rifiuta unità miste.
Non cambia il modello, le soglie o le partite; non è una certificazione
delle probabilità del fornitore o della loro disponibilità temporale.

## Verifica su archivio largo senza ridurre il campione

Gli shard reali precedenti hanno completato 38 prove; il solo benchmark
V2 ha terminato con exit 137, senza report conclusivo. Il riconciliatore
non duplicava soltanto le righe, ma anche tutte le colonne grezze in più
liste di dizionari. Ora le fasi interne leggono esclusivamente i campi
che consumano, mantenendo completo il DataFrame restituito. Non sono
state tagliate righe, colonne di output o asserzioni del benchmark.

Con il cambiamento, i tre test strict del benchmark V2, incluso il
collaudo reale integrale, e quattro test di riconciliazione sono passati.
Confronto separato con la funzione precedente: 8.192 righe reali con
colonne di controllo aggiunte (130 colonne complessive in input),
DataFrame di output e report esattamente equivalenti. Prima di
attribuire il gate sull'intero candidato, ripetere gli shard e legare
l'esito all'albero esatto. Non è una qualificazione del MASTER LIVE.

## Scrittura esclusiva locale su Linux

Il registro JSON è diagnostico, non sufficiente per arbitrare due avvii
simultanei. Sullo stesso disco Linux il candidato usa un lock di kernel
su un inode stabile per tutta la durata del worker PRE-MATCH, senza
riutilizzare il file MASTER o cancellare l'inode tra i passaggi. Un
collaudo a due processi osserva un solo titolare, poi lo termina con
SIGKILL e verifica il recupero del record al riavvio. È una prova locale:
non autorizza scrittori di release diverse nella stessa directory,
esecuzioni cross-host né alcuna modifica al worker Parquet.

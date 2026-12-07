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

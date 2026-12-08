# FUTODDS · Checklist di passaggio al MASTER operativo

**Stato: proposta verificabile, non eseguita.** Il worker in esecuzione scrive soltanto nella destinazione privata di staging. File verificato in staging non significa MASTER PASS. Questa checklist non conferisce accesso né modifica lock, autorizzazioni, processo attivo o dati originali.

## 1. Conservare lo storico e riusare i risultati verificati

1. Rileggere con grant read-only ultimo checkpoint, record di handover e manifest storico, vincolandoli a digest e revisioni osservati indipendentemente. Conservare i 13 PASS nello stesso ordine; non riacquisire il lock legacy né riscrivere gli originali.
2. Rileggere per ogni nuovo giorno il manifest remoto, ricevuta e digest legati alla coda. Validare data, precedenza, originale, SHA-256, confronto scientifico integrale, ripristino binario e read-back; una ricevuta senza le prove effettive non è sufficiente. Fermarsi alla prima lacuna, divergenza o operazione remota incerta.
3. Preparare separatamente il catalogo candidato versionato senza ricalcolare i prodotti già verificati. Il candidato deve legare ogni append al digest del predecessore e al pin della base storica; registrare separatamente quanto proviene dallo staging e quanto è già sul MASTER. La prova in memoria già svolta dimostra compatibilità del formato, non un commit ufficiale.

## 2. Qualificare scrittura esclusiva e rollback

- Identificare writer e grant storici, origine e perimetro, verificare l'arresto e la prova tecnica di esclusione. Una direttiva di stop, un ACL letto, il solo ETag non modificato o un vecchio PID spento non dimostrano che il writer storico non possa scrivere.
- Usare un catalogo candidato separato, con grant minimo e controllo atomico sul record effettivo. Legare claim e scrittore all'esatta versione e usare CAS con una sola scrittura consentita. Testare rifiuto del secondo writer/replay, arresto dopo esito ambiguo e recupero dopo riapertura dello stato persistente, in un perimetro isolato. La prova di CAS su un record QA non chiude il confine legacy.
- Se il writer precedente non si può delimitare, mantenere il MASTER storico intatto: un nuovo catalogo resta **candidato privato**. Un eventuale cambio del riferimento autorevole è un'operazione distinta e richiede prova del confine e gate di cutover applicabili. Non elevare in automatico una ricevuta o un nuovo file a riferimento MASTER.
- Verificare quota Drive e margini del volume locale prima di ammettere ogni append; nessuna sovrascrittura/cancellazione dei prodotti già certificati né nuovi costi per aggirare un blocco.

## 3. Ammissione, primo incremento e prova finale

Solo dopo prova di custodia, release ammessa, recovery operativo e autorizzazioni effettive: effettuare una prima aggiunta idempotente e rileggerla in un processo indipendente. Dichiarare **14/437** solo quando il catalogo autorevole mostra il primo nuovo PASS con SHA, predecessore integro e code senza duplicati. Continuare gli append sequenziali senza saltare date. Se il primo append è incerto, non ritentare prima della riconciliazione byte-per-byte dello stato remoto.

Evidenze richieste: SHA del worker e release, CI, prova di titolarità della scrittura, digest di base/manifest/ricevute, log sanificati per l'operazione effettiva, identificatore del processo attivo e checkpoint durevole. Non pubblicare credenziali, indirizzi di archivi privati o dati sorgente. Nessun restart o modifica alla coda di staging è richiesto per redigere o revisionare questa proposta.

# Audit 01 · Provenienza, ZIP e manifest predecessore

Traccia: [MASTER ISSUE #31](https://github.com/zarbopiero963-droid/futodds-/issues/31).
Base immutabile `d31f3fce567a7d865fe68e0f9c8c7136c9a14467`. Nessun file
privato, indirizzo di download, credenziale, checkpoint o Parquet viene
pubblicato. GitHub è la fonte del codice; i pacchetti Drive sono evidenza
di provenienza, non pacchetti approvati per l'esecuzione.

## Riscontri indipendenti

- 37/37 blob del commit coincidono byte per byte con il manifest di
  importazione acquisito privatamente. Confrontando i percorsi equivalenti
  dentro gli archivi: 29 corrispondono alla V2.1, 4 al solo hotfix V2.2 e 4
  a entrambi gli overlay V2.2.
- I tre SHA-256 dei pacchetti archiviati coincidono con
  [HANDOVER.md](HANDOVER.md). Il worker Git è il **hotfix da 25.888 byte**,
  non quello operativo da 26.354 byte. Quest'ultimo differisce anche per
  moduli operativi e diagnostica; non copiare script di installazione o
  scorciatoie di certificazione senza revisione.
- Il backup contiene l'effettivo worker troncato da **5.656 byte**. La
  comparazione AST mostra **14 definizioni di funzione di primo livello
  presenti nei due worker completi ma assenti in quello troncato**, non
  13 con questo criterio. Mancano tra l'altro elaborazione, verifica
  scientifica, ripristino, pulizia e avvio. Il troncato non viene importato.
- Manifest del 28/09 letto in sola lettura: riconcilia 115.443 righe
  dichiarate e 13 prodotti logici. Il prodotto annidato ha **6 Parquet
  fisici autonomi**, con intervalli di righe consecutivi e propri SHA-256.
  Il nuovo adattatore offline genera 18 oggetti attesi per rilettura
  (12 prodotti non partizionati + 6 partizioni), oltre all'originale.
  Non concatena i Parquet come segmenti binari di ZIP.
- Il rapporto storico dichiara `MASTER_PASS`; la riconciliazione DW-2
  riporta `drive_verified=NOT_STARTED`. Il parser non eredita PASS né
  deduce prova remota: restano da scaricare e verificare integralmente
  gli oggetti, il Parquet originale e la ricostruzione semantica. Il
  MASTER e le certificazioni esistenti non vengono alterati.

## Correzione del primo lotto

Il pack ZIP usa metadati deterministici per lo stesso input e runtime
di compressione fissato. I byte effettivamente scritti vengono
verificati durante la lettura; un membro con SHA-256 errato non
sostituisce un prodotto già esistente. La certificazione continua
a richiedere l'intero set dei membri e le prove scientifiche.

Prove locali: 54 esecuzioni dei test di recupero unitari e HARD,
incluse 8 nuove regressioni. Sono test software su fixture (alcune
realmente codificate come Parquet); **non** sono il collaudo con i
tre Parquet originali, la prova nativa Google Drive, Windows, i limiti
2 vCPU/4 GB o una release certificata. Primo tentativo nella shell
locale: 10 errori di configurazione dovuti a proxy SOCKS ambiente e
dipendenza opzionale assente; esecuzione ripetuta senza proxy
ambientali per le prove simulate (54 PASS). Nessuna scrittura Drive.

## Da risolvere

Integrare l'adattatore DW-2 nella selezione cronologica, leggere
autenticamente i file del predecessore e convalidare l'intera
sequenza di 437 originali; rimuovere dipendenze vincolanti da
Agent37/Box/Composio mediante API Drive native; portare lock,
monitor e installazione a Linux/Windows; provare autenticamente
read-back, recovery e risorse; consegnare solo dopo revisione
indipendente. Nessuna installazione o elaborazione sulla VPS.

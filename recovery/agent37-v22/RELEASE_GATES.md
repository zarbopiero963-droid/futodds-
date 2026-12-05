# FUTODDS-SCOMPATTATORE-MASTER: criteri della release

Percorso di consegna indipendente da Roadmap V6 e Training Center. Una release
in preparazione non è una release certificata. Non installare né avviare produzione
e non promuovere i Parquet al MASTER senza autorizzazione del proprietario.

## Prove distinte

| Gate | Evidenza necessaria |
| --- | --- |
| Stress locale (tre file maggiori) | Normalizzazione e verifica scientifica integrale, archivio ricostruito e confronto di tutti i prodotti, SHA-256, 2 CPU / 4 GiB |
| Sequenza autentica Drive QA | 29–30 settembre e 1 ottobre 2025, predecessore del 28 verificato su manifest indipendente, input immutati, destinazione QA esplicita, upload e read-back completi |
| Restore indipendente | Secondo ambiente, credenziali di sola lettura, digest atteso da fonte indipendente; ricostruire archivi e verificare ogni membro |
| Recovery | Interruzione forzata e riavvio controllato, nessun invio duplicato, nessun salto di checkpoint; recupero dall'ultimo checkpoint verificato |
| Esecuzione nativa H24 | Unico scrittore, ripartenza da checkpoint, arresto sicuro e prova di autonomia; niente Agent37, OpenClaw, Box o Composio richiesti |
| Installazione e rollback | Pacchetto riproducibile con dipendenze fissate, SHA-256, installazione da ambiente pulito senza autostart, comando separato di avvio e rollback |
| Accettazione | PASS sui gate applicabili e revisione indipendente del commit e del pacchetto esatto |

Il trasporto Google Drive v3 attuale abilita solo discovery, probe, canary e
restore. Il supervisore legacy non qualifica il futuro supervisore Drive v3
autonomo: non riusare i suoi indicatori di fatturazione Composio o la sua
abilitazione come prova di readiness nativa. Il profilo QA rimane separato
dalla futura produzione e non può avviarla.

## Misurazione ed ETA

Misurare separatamente: download e verifica SHA-256 dell'originale,
normalizzazione, gate scientifici, compressione, upload, read-back,
ricostruzione e ricevuta finale. Annotare insieme allo SHA esatto: classe di
dimensione, righe e struttura, CPU/RSS/disco di picco, durata cumulativa,
tempo e motivo delle attese, e flag ripresa. Non usare il tempo del solo
tentativo riavviato come durata di tutto il file. Conservare log e
identificativi privati; pubblicare solo misure aggregate e digest.

L'ETA dei 424 deve indicare ambiente, copertura del campione, metodo e
variabilità. Una prova locale non stima Drive; i tre maggiori misurano il
comportamento sotto stress, non un file medio. Quando saranno disponibili
tempi completi su file rappresentativi e la distribuzione dell'inventario,
stimare per ciascuna fascia `numero residuo × durata tipica misurata`, quindi
sommare. Riportare anche uno scenario prudente con attese/retry osservati.
Prima di tali misure, lasciare `ETA_PRODUZIONE_NON_MISURATA`.

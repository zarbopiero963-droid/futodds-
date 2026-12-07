# FUTODDS V6 · Gate documentale di rilascio (E21)

**Stato: APPROVATO COME REQUISITO, NON ESEGUITO.** E21 è una PR di documentazione e dei relativi controlli automatici; non altera formule, motori, qualifiche scientifiche o criteri di rilascio. Si apre dopo il completamento delle PR funzionali e dopo l’audit tecnico del candidato E20. La release e la chiusura della Issue #35 richiedono E21 integrata e il gate superato sullo SHA effettivo della release. E21 non crea una 51ª unità: presidia la chiusura di RM-PR-50.

## README: copertina e indice ufficiali

- Presentazione, architettura software/scientifica, diagramma del flusso dati e funzioni effettivamente disponibili.
- Catalogo indicizzato di tutti i **511 ID**, navigabile per categoria: **327 calcoli, 97 indicatori, 18 famiglie probabilistiche, 12 componenti analitiche e 57 di ricerca**. Nel catalogo storico il gruppo da 30 comprende 18+12: riconciliare gli ID senza duplicarli né cambiare le definizioni per far quadrare i conteggi.
- Motori per campionato e mercato, Training Center, backtest, calibrazione, validazione predittiva, differenza tra collaudi software e scientifici; motore PRE-MATCH, componenti LIVE documentati e disattivati.
- API/MCP, installazione Linux su cloud o VPS, riproducibilità, evidenze, dati minimi e limiti. Licenze, proprietà intellettuale e condizioni d'uso dei dati.
- Rimandi a un **manuale scientifico canonico** e alle schede, senza copiare formule o dichiarazioni di certificazione in più fonti. Le formule non divulgabili restano nel manuale ad accesso autorizzato: l’indice pubblico espone solo metadati/referenze approvati, mai formule in attesa di classificazione, segreti o dati proprietari.

## Schede per ID e criteri editoriali

Per ogni ID, ove applicabile: denominazione, finalità, formula o algoritmo realmente implementato (LaTeX per la matematica), spiegazione, variabili, parametri, unità, dominio, ipotesi e fonti; input/output, esempio riproducibile, riferimento a simbolo Python e test, stato di certificazione e limitazioni. Identificare `ORIGINAL_RECOVERED` e `REPLACEMENT_APPROVED` senza confondere provenienza con verifica. Esplicitare e motivare `NOT_APPLICABLE`, blocchi e verifiche mancanti; non attribuire al fornitore formule sostitutive e non trattare un test sintetico come prova su dati reali.

## Gate permanente e evidenze di merge

1. Generare o verificare l'indice README dal catalogo canonico; conteggi per categoria e corrispondenza 1:1, ID univoci e nessun elemento omesso.
2. Verificare su CI Linux link e destinazioni, risoluzione dei simboli e dei test citati, campi obbligatori, esempi riproducibili, provenienza e compatibilità tra implementazione, schede, stati e matrici. Controllare che la documentazione pubblica non includa contenuti non autorizzati; la revisione indipendente verifica licenze e visibilità. Le prove private rimangono nel loro perimetro.
3. Il controllo deve fallire su ID mancante/duplicato, collegamento rotto, scheda o evidenza obsoleta, dichiarazione di certificazione senza riscontro o contenuti riservati rilevati. Testare i casi negativi e rendere il controllo obbligatorio per i candidati alla release e per future modifiche pertinenti.
4. Registrare SHA del candidato e del catalogo, manifest delle schede, run GitHub Actions e firma o verbale della revisione indipendente. Rieseguire i gate applicabili sull'esatto candidato comprensivo di E21. Vietato chiudere #35 o pubblicare una release PRE-MATCH prima della riconciliazione verificata.

Lo scompattatore e MASTER restano fuori ambito. Nessuna nuova spesa o pubblicazione di formule riservate è implicita.

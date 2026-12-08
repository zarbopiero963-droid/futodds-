# Lettura selettiva dei prodotti FUTODDS senza promozione MASTER

L'accesso è di sola lettura su Drive. Usare un grant nativo autorizzato
soltanto per leggere gli artefatti di staging. Il chiamante verifica i
digest della ricevuta sigillata, del manifest e le rispettive identità
prima di fornire la descrizione e i nomi a
`archive_query.extract_verified_products`. Accetta solo prodotti Parquet non nascosti sotto `warehouse/normalized/`,
non i membri RAW né i duplicati nascosti `.unpartitioned`.
La vista seek/read riproduce il ZIP partizionato: legge il catalogo ZIP,
richiede solo i segmenti intersecati, verifica lunghezza e SHA-256 prima
di servirli allo stesso file descriptor, confronta l'inventario dei
membri e controlla CRC e SHA/size di ciascun prodotto selezionato. Limiti
separati per I/O, cache temporanea e output. Inserire output sotto una
directory nuova e privata. Cache eliminata a fine operazione; l'output
viene pubblicato soltanto a verifica completa. Questa prova selettiva
non ripete la normalizzazione né certifica l'hash dell'intero archivio.

`iter_fixture_rows` consulta un file fixture già verificato per ID partita,
squadra, lega e data kickoff UTC. `iter_match_rows` applica lo stesso
tipo di ID alle tabelle degli snapshot, statistiche o quote e legge per
batch; il chiamante coordina partizioni e join con snapshot_id e
source_row_index. Non sostituisce un indice globale di giornate o prove
sulla completezza del feed. I dati restituiti restano privati.

Il primo riscontro Drive reale è [registrato nella Issue #31](https://github.com/zarbopiero963-droid/futodds-/issues/31#issuecomment-7514456750):
segmenti e membri verificati da un'implementazione indipendente. Questo
modulo rende il metodo riutilizzabile; i suoi test unitari esercitano
trasporto simulato, verifica e fallimento chiuso. Non è stato eseguito
sul worker o sulla cartella MASTER.

## Replay di ricerca

`archive_replay.replay_halftime` assume due Poisson indipendenti in
due tempi nominali uguali. Con la prior di Jeffreys per il tasso Poisson,
per ciascuna squadra si stima la distribuzione Gamma–Poisson
delle reti rimanenti condizionando solo sui gol osservati all'intervallo.
Per conteggio g e k gol rimanenti, la NB ha forma g+1/2 e parametro 1/2:
p(0)=2^(-g-1/2), p(k+1)=p(k)(k+g+1/2)/(2(k+1)).
Si sommano gli esiti 1X2 sulla griglia, con coda esplicita, senza
rinormalizzare. Il calcolo non legge automaticamente risultati futuri.
Il chiamante deve attestare uno snapshot contemporaneo di intervallo e
separare l'esito finale dalla costruzione delle previsioni.
È una baseline descrittiva di ricerca in-play, non un motore calibrato,
un segnale LIVE operativo o un pronostico PRE-MATCH.

## Private research inventory

`archive_research_index.refresh` accepts independently pinned staging receipts
and manifest bytes, requires the staging folder, the sealed checks and matching
source/manifest identities, then inventories only metadata in a separate
private SQLite database. Identical refreshes are no-ops; conflicting days,
reused source or manifest identities, corrupt pins, or broken segment offsets
cannot advance the index. `coverage` reports day gaps and product counts; it
does not count distinct matches or establish that a remote segment is currently
downloadable. No use of the original Parquet, MASTER index, or running worker
as a database destination. No raw records or private identifiers are exported
to GitHub. Auto-refresh needs the verified receipt feed; the library itself
does not start a timer. The selection API reports zero-based segment indexes.

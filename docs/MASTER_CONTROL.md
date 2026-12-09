# MASTER CONTROL — FUTODDS & MATCHPILOT PRO
[Issue #60](https://github.com/zarbopiero963-droid/futodds-/issues/60) — unico punto di ingresso. Le fonti storiche non vengono sostituite. Inventario iniziale verificato su GitHub: **14 Issue originarie aperte e collegate**, 15 con #60; **16 PR aperte** (15 bozze), 14 residue V6 e 2 infrastrutturali. Main osservato `3d002e961d9004e39002d60457c148fca3f3bfa9`, **7/21 fasi integrate**, non 33% dei componenti certificati. Una sola PR attiva: #43.

- [Coda](PR_QUEUE.md) · [Schede esecutive](PR_EXECUTION_CARDS.md) · [Handover](AGENT_HANDOVER.md) · [Protocollo HARD REAL](HARD_REAL_PROTOCOL.md).
- [511 assegnazioni uniche](COMPONENT_OWNERSHIP.csv), rigenerate da due registri al candidato `1bf69fc3`: 327 calcoli, 97 indicatori, 18 motori, 12 sistemi, 57 componenti di ricerca. 135 ID E08 inclusi, non aggiuntivi. Una sola responsabilità di verifica per riga; i consumatori non aumentano il conteggio. Le assegnazioni dal piano RM legacy restano da confermare col requisito: questa è copertura amministrativa **511/511**, non certificazione.
- Gli stati sotto sono riferiti alla portata esplicita: **DONE_VERIFIED** non chiude l’intera Issue; **PARTIAL** o **IMPLEMENTED_UNVERIFIED** non superano un gate; **TODO**, **BLOCKED_EXTERNAL** e **NOT_APPLICABLE** richiedono motivo/evidenza. Ogni aggiornamento deve conservare fonte, SHA, prova, prossimo passo e responsabilità unica. Nessuna chiusura per mera duplicazione.
- È la prima riconciliazione verificata di corpi e riferimenti per tutte le 14 Issue; la chiusura requisito per requisito resta da fare. Riconciliare nuove Issue in #60; non aprire bozze per coprire lo stesso obiettivo.

| ID stabile e fonte | Obbligo e responsabile | Stato / riscontro / prossima prova |
|---|---|---|
| I01-CAT · #1 | Conservare il catalogo dei 327 calcoli · #56 | PARTIAL. Rigenerato l’inventario; distinguere le formule recuperate o sostituite dalle certificazioni |
| I01-MATH · #1 | Oracolo indipendente e prove per ID · #43 | PARTIAL. E08 135 riferimenti; proseguire calcolo reale, proprietà, mutazioni, revisione |
| I02-CROSS · #2 | Riconciliare il piano V5 con V6 · #10 storico | DONE_VERIFIED per il collegamento storico, merge 0e8594f; il lavoro residuo resta nei responsabili indicati |
| I02-PIT · #2 | Identità e disponibilità prima del cutoff · #50 | PARTIAL. Contratti e alias storici, non timestamp del fornitore; collaudo con identità autentiche |
| I02-FEED · #2 | Parità archivio e alimentazione autorizzata · #55 | PARTIAL. Raccolta contrattuale; nessuna API reale/Premium, verificare solo quando autorizzata |
| I03-IND · #3 | 97 indicatori, disponibilità e versioni · #45 | PARTIAL. E09 offline; I82/I83 restano in quarantena finché si chiarisce lo scope |
| I04-DIST · #4 | Distribuzioni discrete e coda · #47 | PARTIAL. Prove mirate, non qualifica operativa generale; proiezioni e payoff indipendente |
| I04-TIME · #4 | Timing, gol, corner e cartellini · #49 | PARTIAL. Primo gol software, non tutti i mercati; prove reali con feed qualificato per ogni mercato |
| I04-TRAIN · #4 | Training CPU e modello riproducibile · #51 | PARTIAL. Coda offline; PIT osservato e ID canonici necessari al campione predittivo |
| I04-CAL · #4 | Ensemble e calibrazione · #53 | PARTIAL. Contratti cronologici; verificare baseline/metriche su campione indipendente |
| I04-OOS · #4 | Validazione confermativa · #54 | PARTIAL. Custodia sintetica; holdout genuino non riutilizzato per tuning |
| I05-LAB · #5 | 57 componenti ricerca; prove o eccezioni tracciate · #56 | PARTIAL. Alcune prove QR/SP in #43, non trasferire PASS aggregate agli ID non eseguiti |
| I06-RAW · #6 | Originali, normalizzazione e custodia · #37 | PARTIAL. Inventario 437 e ricevute staging, non prova dell’intero MASTER |
| I06-DEDUP · #6 | Consolidamento e revisione cross-day · #16 | PARTIAL. Candidato isolato; mancano 3 giorni reali completi e ripristino pertinente |
| I06-INTAKE · #6 | Schede, lacune e primo intervallo · #56 | PARTIAL. PL‑10 272.119 righe, non univocità né validità predittiva |
| I06-QUERY · #6 | Lettura scheda e MCP, soli dati qualificati · #46 | PARTIAL. Prove locali di schede; completare collegamento e accesso reale |
| I06-NEW · #6 | Ripresa incrementale e nuovi arrivi · #55 | PARTIAL. Code offline; autentico nuovo arrivo, riavvio e duplicati da verificare |
| I07-INIT · #7 | Handover storico e inventario · #9 storico | DONE_VERIFIED per bootstrap 7e2a835 (25 ZIP, 742 date sorgente); non autonomia odierna |
| I07-RESTORE · #7 | Ripristino su Linux pulito · #37 | PARTIAL. Copie QA verificate; restore operativo completo e single writer ancora da provare |
| I08-BET · #8 | Audit Betwatch esclusivamente separato · #8 | BLOCKED_EXTERNAL entro la corsia Betwatch, non gate V6; nessuna PR FUTODDS attribuita |
| I26-RND · #26 | Ricerca esplorativa con risultati negativi preservati · #56 | PARTIAL. Solo esperimenti assegnati; niente attivazione GPU/API o requisiti fittizi |
| I31-STAGE · #31 | Scompattatore e checkpoint LOSSLESS · #37 | PARTIAL. 164 ricevute staging protette in QA e worker unico osservato; MASTER 13/437 |
| I31-DR · #31 | Backup per evento, recovery 7/7, lettura indipendente · #37 | PARTIAL. Ancora QA riletta, non backup H24/evento, non prova scrittore esclusivo |
| I31-MERGE · #31 | Consolidatore e transazione protetta · #16 | PARTIAL. Nessuna promozione prima di tre giorni reali e dei gate |
| I35-QUEUE · #35 | 21 integrazioni, verifica main e README · #57 per indice finale | PARTIAL. 7/21; per i gate individuali usare scheda della PR responsabile |
| I44-STORAGE · #44 | Valutazione Wasabi, non migrare o acquistare · #44 | BLOCKED_EXTERNAL per adozione reale (decisione proprietario); non gate V6 |
| I58-CHRONO · #58 | Elaborazione cronologica e 8 giorni assenti · #56 | PARTIAL. 25/25 ZIP allineati; non riempire giorni assenti o inferire PIT |
| I58-FREEZE · #58 | Previsione immutabile e esito aggiunto separatamente · #46 | PARTIAL. Schede descrittive locali; percorso predittivo intero da eseguire con input qualificati |
| I58-REAL · #58 | Verifica automatizzata su record reali · #43 | PARTIAL. CPU e recupero verificati su lotti; gate individuali non chiusi |
| I58-LEARN · #58 | Apprendimento cronologico CPU e registro modelli · #51 | PARTIAL. Campagna reale bloccata solo per input causali se assenti |
| I59-CHOICE · #59 | Hybrid Pro base preliminare, Android/visuale · #48 | PARTIAL. Tre anteprime private; niente aggiornamento produzione prima di approvazione |
| I59-REPLAY · #59 | Replay, quote e simulazione con provenienza · #48 | PARTIAL. 213 snapshot nel pilota; niente liquidità attestata o join universale |
| I59-ASSIST · #59 | Risposte sincronizzate e gate di ripristino · #46 | PARTIAL. Descrittivo locale; nessuna probabilità inventata; ripresa solo a dati riconciliati |
| I59-SYNC · #59 | Sincronizzazione e monitor privato · #55 | PARTIAL. Nessun feed LIVE reale/H24 certificato; distinguere OFF da zero |
| I59-ADMIN · #59 | Separare CSV/JSON tecnici da sito e PDF · #48 | PARTIAL. Browser locale ha esportato 113 righe da admin; non pubblicato |
| I59-MANUAL · #59 | Manuale prodotto e passaggio tra agenti · #57 | TODO per release definitiva |

Prove: [gate E08](https://github.com/zarbopiero963-droid/futodds-/pull/43#issuecomment-7545852420), [aritmetica agosto/settembre](https://github.com/zarbopiero963-droid/futodds-/issues/35#issuecomment-7548914153), [PRE-MATCH originale](https://github.com/zarbopiero963-droid/futodds-/issues/58#issuecomment-7546854625), [164 ricevute QA](https://github.com/zarbopiero963-droid/futodds-/issues/31#issuecomment-7548934449), [anteprime e scoping](https://github.com/zarbopiero963-droid/futodds-/issues/59#issuecomment-7548885696).

# Criteri di accettazione — ROADMAP MASTER V6 PRE-MATCH ONLY

**Ambiente di rilascio V6 (decisione del 7 dicembre 2026): Linux**, su cloud o VPS. Windows è fuori dal perimetro di qualifica e non blocca merge, certificazione o release. Restano obbligatori su Linux FAST, HARD, REGRESSION, REAL DATA/FULL STRICT_DATA, integrazione e revisione indipendente, secondo applicabilità. La decisione riguarda V6 e Training Center, non lo scompattatore Parquet, MASTER o altri progetti.

## Decisioni operative del 7 dicembre 2026

1. **Fornitore FUTODDS:** [decisione del proprietario](https://github.com/zarbopiero963-droid/futodds-/issues/35#issuecomment-7483939689). Il confronto con le probabilità del fornitore è facoltativo e informativo; né il confronto né il suo esito costituiscono gate di merge, certificazione, release o chiusura. Se non svolto si registra `OPTIONAL_NOT_RUN`, senza eccezione o waiver. Se svolto, confronto solo con partite, mercati e cutoff allineati e fonte verificata. Restano obbligatori baseline scientifiche appropriate, validazione indipendente, dati reali applicabili, backtest temporale, calibrazione e riproducibilità.
2. **44 slot di RM-PR-18:** [decisione del proprietario](https://github.com/zarbopiero963-droid/futodds-/issues/35#issuecomment-7483998627). Cercare prima le definizioni originali nella Issue #1 e in MatchPilot #94 (sola lettura). Per ogni ID: definizione verificata → `ORIGINAL_RECOVERED`; quando irrecuperabile dopo ricerca documentata → `REPLACEMENT_APPROVED`, un nuovo calcolo della stessa categoria, senza duplicati e mai attribuito al fornitore. Conservare ID, origine, storico, fonti, dati, applicabilità PRE-MATCH/LIVE e test indipendenti. L'autorizzazione non promuove nessuno slot: oggi gli ID ancora privi di evidenza restano `UNRESOLVED`.

Questo documento fissa i gate globali, per milestone e di release. Nessun merge e nessuna promozione scientifica possono ignorarli. Il bypass amministrativo è vietato (autorizzazione permanente t428u).

## Gate globali (ogni PR GitHub concreta)

Una pull request GitHub può essere mergiata su `main` con squash/merge normale soltanto se:

1. Tutti i test obbligatori della PR sono verdi (`make test-fast` come minimo; i marker `hard`/`real_data`/`full` quando dichiarati).
2. Nessuna credenziale, API key, token o dataset proprietario è presente nel diff, nei log o nei commenti.
3. Nessuna perdita informativa sulle fonti originali (ZIP, Parquet, risposte API archiviate).
4. Nessuna formula inventata attribuita a Futodds. Per risolvere i 44 slot si applicano i due percorsi documentati di RM-PR-18. Nessuna promozione senza implementazione ed evidenze.
5. Nessuno slot è dichiarato `SCIENTIFICALLY_VALIDATED`, `TRAINED` o `CALIBRATED` senza evidenze corrispondenti.
6. Il DAG in `docs/DEPENDENCY_GRAPH.json` resta aciclico e allineato a `docs/PR_MATRIX.json`.
7. `docs/SCIENTIFIC_TRACEABILITY.csv` resta allineato 1:1 a `catalog_511.json` (511 righe e stati verificabili; 44 UNRESOLVED alla baseline).
8. Nessun conflitto con `main`.
9. Nessuna scrittura sui checkpoint o su `MASTER_LOCK.json` del MASTER Parquet di Codex.
10. Nessun motore LIVE è introdotto.
11. BETWATCH, TXODDS, MatchPilot e Pickfair restano intatti e isolati.
12. Non si apre una PR GitHub vuota: servono artefatti concreti.

Identificativi: `RM-PR-NN` è l'ID di piano; `#N` è il numero GitHub reale. Non vanno confusi.

## Anti-leakage (obbligatorio da RM-PR-17/36 in poi, già vincolante per ogni feature)

- Ogni feature usata per prevedere una partita deve essere disponibile **prima del kickoff** di quella partita.
- I risultati e le statistiche finali della partita target non sono input. Possono essere solo target o storia di incontri **precedenti**.
- I Parquet LIVE si usano esclusivamente come patrimonio storico precedente al cutoff.
- I test in `tests/leakage` devono far fallire deliberatamente: spostamento del cutoff, inclusione di esiti futuri, età negative, shuffle temporale illegale.
- Le probabilità storiche Futodds sono benchmark temporalmente verificati **solo** se si dimostra che non sono state ricalcolate dopo il kickoff; altrimenti `NOT_VERIFIED`.
- Split train / calibrazione / test cronologici e distinti. Vietato calibrare o pesare l'ensemble sul test finale.
- Walk-forward e report fuori campione sono obbligatori prima di qualsiasi promozione a `SCIENTIFICALLY_VALIDATED`.

## Sicurezza e segreti

- Chiave API solo da cassaforte o `FUTODDS_API_KEY`. Mai in GitHub, Drive pubblico, log, issue, PR o report.
- Contatore persistente delle richieste API. Nessuna chiamata senza motivazione tecnica precisa.
- Nessun acquisto, GPU a pagamento, provisioning o deploy pubblico senza autorizzazione owner e budget.
- Nessuna operazione con denaro reale e nessun pulsante di scommessa.
- I template CI in `docs/ci-workflows/` non devono contenere segreti. FAST CI non inietta `FUTODDS_API_KEY`.

## Isolamento lock Codex / Grok

- Codex: unica scrittura sul MASTER Parquet e sui relativi checkpoint/lock (`RM-PR-07`).
- Grok: CSV_MASTER, dizionario, warehouse PRE-MATCH, scienza, motori PRE-MATCH, documentazione. Destinazioni e lock propri.
- Grok può documentare anomalie Parquet in sola lettura e preparare un piano di riconciliazione. La correzione del MASTER avviene solo con lock esclusivo, quando Codex non sta scrivendo, e dopo verifica dei prodotti referenziati.
- L'assenza di duplicazione fisica non è automaticamente un fallimento MASTER.

## Gate per milestone

| Milestone | Gate sintetico |
|---|---|
| 1 Infrastruttura | Package riproducibile, segreti fuori repo, Drive mappato, lock isolati, tassonomia test e piano CI presenti. |
| 2 Audit | CSV 25/25 già PASS; Parquet in avanzamento Codex; API documentata senza spreco di quota; dizionario senza equivalenze non dimostrate; anomalie tracciate. |
| 3 Warehouse | Registry popolati distinguendo righe da partite univoche; 1.591 campionati e 21.492 etichette squadra trattati senza identità presunte; query PIT. |
| 4 Laboratorio | 511 tracciati; 44 UNRESOLVED gestiti senza invenzioni; formule implementate con test, non validate di nascosto. |
| 5 Indicatori | 97/97 con decisione KEEP/MERGE/REJECT/BLOCKED/LIVE_DEFERRED; integrazione tecnica ≠ validazione OOS. |
| 6 Motori | Motori PRE-MATCH coerenti; nessun engine LIVE; mercati non valutabili dichiarati. |
| 7 Intelligenza | Profili e feature PIT; training con seed e split; stato TRAINED distinto da VALIDATED. |
| 8 Validazione | Walk-forward, calibrazione e baseline scientifiche; promozione solo con OOS per campionato/mercato/modello. Futodds facoltativo. |
| 9 Piattaforma | Previsioni idempotenti, consultazione autentica, stati visibili, nessun sito pubblico non autorizzato. |
| 10 Produzione | Recupero gap distinto esiti/feature; scheduler incrementale; restore e sicurezza. |

## Gate di release `PRE-MATCH 1.0` (RM-PR-50)

Tutti i punti seguenti devono essere PASS, oppure oggetto di **waiver scritto dell'owner**:

- Pipeline PRE-MATCH verificata, riproducibile e ripristinabile da GitHub + Drive (nessuna dipendenza da una VPS personale).
- CI FAST verde; HARD e FULL eseguiti o esplicitamente waivati con motivo.
- 511 slot tracciati; ogni slot risolto ha PR di implementazione e di validazione; i 44 ID inizialmente UNRESOLVED sono risolti e verificati via ORIGINAL_RECOVERED o REPLACEMENT_APPROVED.
- I componenti dichiarati in produzione hanno i quattro livelli di avanzamento e, se addestrabili, gli stati di training/calibrazione onesti.
- Backtesting walk-forward indipendente, calibrazione su set distinto e baseline scientifiche appropriate. Confronto Futodds facoltativo, non-gate.
- Nessuna dichiarazione di superiorità rispetto a Futodds senza evidenza OOS.
- Aggiornamento incrementale e monitoraggio documentati.
- MASTER Parquet completato **oppure** waiver owner se Gate A dimostra che non è fonte essenziale.
- Zero segreti nel repository, isolation Codex rispettata, motori LIVE assenti, progetti terzi intatti.
- Gate documentale obbligatorio [E21](v6-prematch-evidence/README_RELEASE_RECONCILIATION.md) dopo E20 e prima della release: riconciliazione verificata di README/manuale, 511 ID, formule, codice, stati e prove; controllo CI Linux permanente sullo SHA di rilascio. Nessuna diffusione di contenuti riservati senza autorizzazione.
- Approvazione esplicita dell'owner alla release. Solo dopo si potrà definire una roadmap LIVE separata.

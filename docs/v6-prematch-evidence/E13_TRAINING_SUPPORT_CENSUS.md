# E13 · Supporto storico per campionato e mercato

Censimento aggregato del PL-10 verificato, **257.901 risultati FT primari ammissibili prima delle esclusioni per il disegno temporale**. Le chiavi sono etichette paese×competizione normalizzate, non identificativi canonici del fornitore (1.880 etichette distinte nel corpus).

| Mercato | Combinazioni con supporto storico |
| --- | ---: |
| 1X2 | 165 |
| Over/Under 2,5 | 166 |
| BTTS | 166 |
| **Totale** | **497** |

Sono **166** etichette con supporto in almeno un mercato e **165** con supporto in tutti e tre: 495 combinazioni del nucleo comune, più due dell'ulteriore etichetta (Over/Under 2,5 e BTTS). Non sono esecuzioni di training, modelli addestrati o certificazioni.

Soglie fissate prima del censimento: almeno 200/50/50 partite distinte per fit, calibrazione diagnostica e valutazione temporale; almeno 20/5/5 esempi per ciascun esito in ogni fase. Intervalli UTC semiaperti sul cutoff kickoff meno 60 secondi: 2024-11-11→2026-03-01, 2026-03-08→2026-08-25, 2026-09-01→2026-12-01; sette giorni di separazione, 157.849/61.214/32.403 righe. Tre casi con stessi nomi casa/trasferta e 6.432 righe fuori periodo o in embargo esclusi. Le tre finestre non implicano che la valutazione sia ancora intatta.

[Rapporto aggregato e pin dello scanner](https://github.com/zarbopiero963-droid/futodds-/pull/51#issuecomment-7524206344).

I gate successivi sono riconciliazione verificata di ID e stagioni, disponibilità pre-cutoff attestata, supporto delle feature per coorte, walk-forward e holdout indipendente, confronto e calibrazione, registro/checkpoint. Nessun numero di mercati ulteriori, compatibilità del fornitore o promozione viene inferito da questo inventario. Nessun dato di partita pubblicato.

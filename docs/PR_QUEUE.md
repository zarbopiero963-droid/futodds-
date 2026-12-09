# Coda sequenziale MASTER CONTROL #60
Una sola PR scientifica/funzionale in esecuzione. Le altre sono backlog, non lane di lavoro contemporanee. La riconciliazione in lettura non sblocca merge. Un eventuale blocco deve avere prova, perimetro, requisito e condizione di ripresa; scegliere una sola successiva realmente indipendente e aggiornare qui prima di iniziare. #16/#37 e normalizzatore autonomo restano separati.

| Ordine | PR | Stato | Dipendenza di integrazione da verificare |
|---|---|---|---|
| 1 | #43 E08 | ATTIVA, bozza | E07 integrata e verifica indipendente/HARD REAL sul candidato |
| 2 | #45 E09 | Coda | Contratti indicatori, esclusioni e scope PRE/LIVE; prove E08 quando richieste |
| 3 | #47 E10 | Coda | E08 e contratti dati/probabilità applicabili |
| 4 | #49 E11 | Coda | Feed autentico degli eventi/mercati selezionati |
| 5 | #50 E12 | Coda | Identità canoniche e disponibilità a cutoff per feature operative |
| 6 | #51 E13 | Coda | Feature e profili causali, risultati disponibili a cutoff |
| 7 | #52 E14 | Coda | Backend e coda CPU riproducibili; GPU/cloud non obbligatori |
| 8 | #53 E15 | Coda | Probabilità storiche versionate e campioni distinti |
| 9 | #54 E16 | Coda | Holdout genuino, protocolli e soglie congelati |
| 10 | #46 E17 | Coda | Schede, MCP e modelli qualificati solo dove applicabili |
| 11 | #48 E18 | Coda | #46 base reale della PR; Hybrid Pro provvisorio, Android e dati effettivi |
| 12 | #55 E19 | Coda | Aggiornamenti senza dipendenze operative da agenti; API solo se autorizzata |
| 13 | #56 E20 | Coda | Evidenze esatte, riproducibilità e indipendenza |
| 14 | #57 E21 | Coda | Indice, manuale, soglie di consegna e README dopo tutti i gate pertinenti |

Ordine confermato dall’Issue #60; le dipendenze tecniche reali, non il numero della PR, decidono ammissibilità. Vedere [schede](PR_EXECUTION_CARDS.md). Un merge non promuove automaticamente tutte le prove di una famiglia.

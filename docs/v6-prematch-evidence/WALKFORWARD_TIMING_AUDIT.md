# Audit temporale PRE-MATCH: cutoff prima del calcio d'inizio

Il benchmark V2 conserva il cutoff storico (uguale al kickoff) per le chiamate
esistenti. Il nuovo modo opzionale sceglie un lead esplicito, registra il kickoff
originale e l'ultimo timestamp di un risultato passato allo stato del modello.
L'audit usa un lead di **60 secondi** e confronta i conteggi e il limite superiore
osservati con un indice costruito separatamente dai tempi dei risultati
utilizzabili. Anche le parità sono esplicite: un risultato precedente disponibile
esattamente al cutoff entra nel modello, mentre il kickoff della partita
prevista deve avvenire strettamente dopo la decisione.

Su PL-10 già verificato per SHA e quattro campionati già esaminati: **2.288**
previsioni a livello partita (4 famiglie per partita). Alterando i risultati
disponibili dopo il 15 ottobre 2026 UTC: **2.058** previsioni anteriori identiche
byte per byte; **225** previsioni posteriori cambiate, quindi la perturbazione ha
avuto effetto. Sono incluse tutte le previsioni del replay in finestra e non
soltanto le 450 partite dei report comparativi.

Non si tratta di certificazione predittiva: la disponibilità dei risultati
storici è ricostruita con la regola del giorno successivo UTC; l'orario reale di
pubblicazione del fornitore non è verificato. Questa prova non attesta un modello
calibrato, un artefatto addestrato riproducibile, la coerenza congiunta di tutti i
mercati, o una nuova coorte mai osservata. Nessuna classifica o promozione.
Per una prova confermativa servono artefatti/modelli congelati, dati puntuali
verificati, coorte futura e non ancora letta, e un PMF congiunto coerente.

Pubblicati solo [risultati aggregati](WALKFORWARD_TIMING_AUDIT.json), senza
fixture, quote, probabilità o identificativi di partita. Per riprodurre da un
checkout di questa PR con i file privati autorizzati:

```sh
PYTHONPATH=src python scripts/audit_v6_walkforward_timing.py \
  --prepared "$PREPARED" --prepared-sha256 "$PREPARED_SHA256" \
  --anomalies "$ANOMALIES" --anomalies-sha256 "$ANOMALIES_SHA256" \
  --league 'Italy|Serie A' --league 'Italy|Serie B' \
  --league 'England|Championship' --league 'United States|Major League Soccer'
```

[Registro dei 511 componenti](SCIENCE_FIVE_STAGES.csv) e
[stato delle 50 unità](V6_UNITS_EVIDENCE.csv) non vengono promossi da questo
singolo audit: 467 implementati, 144 con riscontro indipendente storico,
97 esercitati su dati reali, 0 certificati predittivamente fuori campione,
44 ancora senza implementazione. Roadmap: 7 completate, 32 parziali, 1 in
lavorazione, 10 da iniziare. Questo audit non sostituisce i relativi gate.

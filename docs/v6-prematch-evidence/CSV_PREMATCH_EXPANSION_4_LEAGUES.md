# Estensione esplorativa a quattro campionati PRE-MATCH

Il perimetro è stato [fissato nella Issue #35 prima di leggere le metriche](https://github.com/zarbopiero963-droid/futodds-/issues/35#issuecomment-7446970120).
Le quattro competizioni erano scelte in anticipo e non sono state sostituite.
Cinque mercati con **otto candidati** appaiati per mercato, giorno UTC e
stessa partita: 1X2 FT, Over/Under 2,5 FT, BTTS FT, Correct Score FT e
Over/Under 0,5 HT. Periodo comparativo storico fisso dal 1 settembre al
26 novembre 2026; cutoff 60 secondi prima del calcio d'inizio. Questa prova
riusa dati storici e non è il futuro campione confermativo.

| Coorte | Partite comparabili | 1X2: minore Log Loss osservato | Log Loss | Baseline |
|---|---:|---|---:|---:|
| La Liga, Spagna | 81 | Ensemble log-lineare | 0,9978 | 1,0872 |
| Bundesliga, Germania | 63 | Ensemble log-lineare | 0,9976 | 1,0650 |
| Ligue 1, Francia | 64 | Elo dinamico | 0,9886 | 1,0310 |
| Série A, Brasile | 97 | Ensemble log-lineare | 0,9528 | 1,0242 |

**305 partite, 1.525 righe appaiate partita × mercato, 320 riscontri
indipendenti di Log Loss e Brier**. I risultati numerici sono nel
[report aggregato](CSV_PREMATCH_EXPANSION_4_LEAGUES.json), inclusi i
delta abbinati con intervalli bootstrap a blocchi per giorno.
L'orario di pubblicazione dei risultati resta stimato. I risultati del
fornitore allo stesso cutoff non sono verificati. Non si scelgono modelli per
il rilascio, non si attestano stabilità temporale futura o redditività e non si
promuovono unità della Roadmap con questo campione.

Da un checkout della PR #36 e con i file privati autorizzati:

```sh
PYTHONPATH=src python scripts/audit_v6_league_expansion.py \
  --prepared "$PREPARED" --prepared-sha256 "$PREPARED_SHA256" \
  --anomalies "$ANOMALIES" --anomalies-sha256 "$ANOMALIES_SHA256"
```

I file PL-10 e delle anomalie sono fissati nei digest già dichiarati nell'audit
temporale precedente. Il runner non scrive forecast riga per riga: usa
un buffer solo in memoria per convalidare gli aggregati.

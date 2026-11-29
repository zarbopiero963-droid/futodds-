# Istruzioni operative per agenti FUTODDS

1. Leggere README.md e docs/drive-map.json. Usare gli ID Drive diretti, non percorsi locali presunti. Verificare accesso e metadati; la mappa non concede permessi.
2. Originali immutabili: ZIP CSV annuali in PREMATCH_CSV_ORIGINALS/anno; Parquet nella cartella originale sotto 01_RAW_DATA. Non cancellare, sovrascrivere o alterare le fonti. Registrare SHA-256, schema, righe, provenienza e ID.
3. Per riprendere il lavoro leggere i checkpoint, manifest e lock/lease MASTER sotto PREMATCH_INTELLIGENCE/MASTER. Verificare stato reale e impedire scritture concorrenti. Non avviare pipeline concorrenti alle automazioni esistenti.
4. Distinguere MASTER PASS da NORMALIZED e DERIVED_NOT_MASTER. Richiedere lettura integrale, round-trip lossless, tipi/null/precisione, tracciabilità, integrità referenziale, zero perdite e zero discrepanze irrisolte; verifica remota e ripristino. Non sostituire controlli integrali con campioni.
5. CSV e Parquet hanno granularità e schemi distinti. Audit CSV separato prima di collegare eventi/squadre/campionati; non inventare join o quote mancanti. Quote storiche CSV dichiarate medie sportsbook, ultima quota disponibile, mercati principali, BACK; non assumere LAY, opening o serie temporali.
6. PRE-MATCH: tutte le feature devono essere disponibili prima del kickoff; risultati e statistiche finali soltanto come storia di incontri precedenti o target. Validare temporalmente fuori campione, modelli NOT_TRAINED finché non addestrati e verificati.
7. Catalogo scientifico: 327 slot calcoli (44 non identificati secondo inventario precedente), 97 indicatori, 30 motori, 57 componenti scientifici. Verificare issue e catalogo; nessuna formula inventata. Versionare specifiche, implementazioni e test in GitHub.
8. Nessun LIVE operativo, acquisto, deploy o integrazione di Betwatch/TXODDS senza mandato esplicito. Non accedere o modificare checkpoint dei progetti separati.
9. Credenziali soltanto in secret manager o variabili d'ambiente; mai in Git, log o report. Nessuna modifica dei permessi Drive.
10. Aggiornare docs/drive-map.json dopo ogni riorganizzazione verificata, preservando gli ID. Segnalare sempre blocchi, verifiche mancanti e stato effettivo. Nessun dato o modello va dichiarato completo sulla sola base di una cartella esistente.

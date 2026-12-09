# E11 · Sviluppo parallelo

Preparazione isolata; Issue #35.

- **Da sviluppare:** Adattare profilazione e fonti evento per mercato; hard test con timestamp, corner e cartellini reali dove ammessi.
- **Implementato:** Prototipo sintetico per competing risk, periodi, osservazione, censura ed esiti mancanti; ricevute sintetiche per corner e cartellini, senza feed verificato.
- **Collaudato:** 6 test sintetici per il primo gol e 6 per le ricevute corner/cartellini. Il wrapper `tests/test_v6_e11_permanent_preparation.py` esegue entrambe le suite nei controlli permanenti HARD e REGRESSION; gli esiti CI sono da verificare sul candidato esatto.
- **Certificato:** no, nessuna prova autentica su feed o in produzione.
- **Integrato:** no.

**Gate prima del merge:** E06/E08/E09, test di censura, HARD REAL DATA, walk-forward PIT e revisione.

Nessun deploy, fonte privata, costo, LIVE operativo o ordine.

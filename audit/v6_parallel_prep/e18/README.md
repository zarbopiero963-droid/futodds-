# E18 · Sviluppo parallelo

Preparazione isolata; Issue #35.

- **Da sviluppare:** Interfaccia, navigazione/aggregazioni, autorizzazioni e prova privata API→UI con dati reali.
- **Implementato:** Adattatore deterministico su record sintetici E17; provenienza, timestamp, dati mancanti e non certificati visibili senza ID privati.
- **Collaudato:** 8 test sintetici locali; CI isolata richiesta.
- **Certificato:** no. Nessuna prova del motore operativo, su dati reali o in produzione.
- **Integrato:** no.

**Gate prima del merge:** Bozza impilata sulla #46 E17 per verificare il contratto. Nessun merge nella #46: dopo integrazione qualificata di E17, retarget a main e riqualificare. Gate E17, dati autorizzati, UI/API Linux, accessi negativi e revisione.

Nessun deploy, fonte privata, costo, LIVE operativo o ordine.

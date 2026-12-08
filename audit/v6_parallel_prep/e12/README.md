# E12 · Sviluppo parallelo

Preparazione isolata; Issue #35.

- **Da sviluppare:** Integrare profili e feature autorizzate con disponibilità autentica per ogni campo/lega, senza leakage.
- **Implementato:** Prototipo sintetico: vincola digest del manifest, tempi evento/pubblicazione, scarta timestamp stimati o ignoti e verifica invarianti al mutare del futuro.
- **Collaudato:** 9 test sintetici locali; CI isolata richiesta.
- **Certificato:** no, nessuna prova autentica su feed o in produzione.
- **Integrato:** no.

**Gate prima del merge:** E06/E09, identità, HARD REAL DATA, cutoff autentici, prove di perturbazione e review.

Nessun deploy, fonte privata, costo, LIVE operativo o ordine.

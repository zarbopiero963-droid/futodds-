# E12 · Sviluppo parallelo

Preparazione isolata; Issue #35.

- **Da sviluppare:** Integrare profili e feature autorizzate con disponibilità autentica per ogni campo/lega, senza leakage.
- **Implementato:** Prototipo sintetico: vincola digest del manifest, tempi evento/pubblicazione, scarta timestamp stimati o ignoti e verifica invarianti al mutare del futuro.
- **Collaudo locale:** suite sintetiche as-of e venue, raccolte da HARD/REGRESSION.
- **Contratto draft2:** la base di disponibilità deve essere esplicita e coerente:
  `VERIFIED/OBSERVED_PUBLICATION`, `INFERRED/SOURCE_DAY_INFERRED`,
  `UNKNOWN/UNAVAILABLE`. Sia evento sia pubblicazione osservata devono essere
  strettamente anteriori al cutoff, che a sua volta precede il kickoff.
  I manifest draft1 non sono promossi automaticamente. I metadati delle fixture
  non certificano la disponibilità reale presso il provider.
- **Certificato:** no, nessuna prova autentica su feed o in produzione.
- **Integrato:** no.

**Gate prima del merge:** E06/E09, identità, HARD REAL DATA, cutoff autentici, prove di perturbazione e review.

Nessun deploy, fonte privata, costo, LIVE operativo o ordine.

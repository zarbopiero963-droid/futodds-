# E09 preparazione · contratti degli indicatori

**Da sviluppare:** cablaggio nel motore, provenienza PIT per feature e i collaudi reali.  
**Implementato:** inventario vincolato a catalogo/piano della base, controlli per namespace, cutoff e assenza di claim di produzione. La roadmap ha 67 PRE e 30 differiti; I82/I83 restano in quarantena per discrepanza fra codice e perimetro, senza riclassificazione automatica.  
**Collaudato:** 9 test sintetici a livello di contratto. Nessun input reale o integrazione runtime.  
**Certificato:** no.  
**Integrato:** no; questa bozza non si fonde prima dei prerequisiti E06/E08, review e gate per slot.

Il pin del catalogo riguarda la base di questa bozza. Se E08 modifica il catalogo, riesaminare e ripinnare lo SHA esatto prima della qualifica E09. Il LIVE è solo perimetro di laboratorio isolato; questo codice non invoca indicatori, feed, account o ordini.

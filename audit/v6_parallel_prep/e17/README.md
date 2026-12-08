# E17 preparazione · contratto PRE-MATCH read-only

**Da sviluppare:** persistore di previsioni, integrazione generatori e backend/MCP con policy read-only, evidenze PIT e collaudo E2E.  
**Implementato:** piccolo validatore di record tecnico PRE-MATCH per 1X2_FT e BTTS, cutoff e indisponibilità esplicita, sintassi digest e provenienza dichiarata.  
**Collaudato:** 9 test sintetici, inclusi rifiuti LIVE, record fuori cutoff, probabilità invalide e falsa promozione.  
**Certificato:** no. Convalida del formato del digest non verifica un dataset né un cutoff del provider; i fixture non certificano la non mutabilità del futuro server.  
**Integrato:** no; prerequisiti di integrazione E10/E11/E12/E15 più relativi gate RM-PR, E2E e revisione.

Prototipo isolato, nessun accesso all'account, chiamata provider, feed LIVE, deploy, ordine o modifica di produzione.

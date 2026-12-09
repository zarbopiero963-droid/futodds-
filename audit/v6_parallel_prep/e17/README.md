# E17 · Contratto e replay PRE-MATCH in sola lettura

Preparazione isolata delle unità RM-PR-44/45. Non è un servizio operativo né una certificazione predittiva.

- `e17_contract.py`: validazione dei record tecnici PRE-MATCH per 1X2_FT e BTTS, timestamp/cutoff, disponibilità e sintassi dei digest.
- `e17_replay.py`: apre una copia sintetica del contratto, vincolata allo SHA-256 esatto, e rende disponibile una ricerca per **partita, mercato e cutoff esatto**. L'API restituisce copie senza modificare lo snapshot. Non ricostruisce un cutoff, non genera pronostici al volo e non interroga il provider. `MISSING` (record presente, dato mancante) e `NOT_FOUND` (chiave assente) restano distinti.
- Subset locale MCP/STDIO per revisione 2025-11-25: inizializzazione, discovery e invocazione di un unico strumento `futodds_prematch_replay_lookup`, senza capability di mutazione. Nessuna porta o trasporto remoto. Lo strumento non può scegliere file o percorsi; lo snapshot si apre all'avvio come parametro dell'operatore.
- `tools/list` espone uno `outputSchema` chiuso per gli stati `TECHNICAL`, `MISSING` e `NOT_FOUND`, con provenienza sintetica e `provider_pit_verified: false`. Il risultato mantiene `structuredContent` e la stessa rappresentazione JSON nel contenuto di testo. Lo schema descrive la forma: i controlli cronologici e la somma delle probabilità restano responsabilità del validatore.
- Limiti: 500.000 byte/600 record per snapshot, 1.536 byte per record serializzato, al massimo 6 cifre per segmento della versione, 4.096 byte per frame in ingresso o uscita (newline inclusa), massimo 500 frame in ingresso. Il chiamante impone il timeout al sottoprocesso; non c'è ancora un supervisore del servizio.

## Prove riproducibili

```bash
PYTHONPATH=audit/v6_parallel_prep/e17 python3 -B -m unittest -v test_e17_contract test_e17_replay
python3 -B audit/v6_parallel_prep/e17/e17_replay.py \
  --demo --lookup SYNTHETIC-DEMO 1X2_FT 2025-01-03T14:59:00Z
```

Per l'avvio locale con protocollo STDIO: usare lo stesso comando, senza `--lookup`. Per leggere un proprio file **sintetico**, sostituire `--demo` con `--snapshot percorso.json --sha256 digest_atteso`. Formato chiuso: `{"schema":"futodds.e17.synthetic-replay-snapshot.draft1","records":[...]}`, con i record del contratto E17. Su Linux il file dell'operatore dev'essere un file regolare e di dimensione ammessa: il controllo è sul descrittore aperto. Non è un sistema di confinamento per percorsi ostili. L'origine è dichiarata sintetica e gli identificativi devono iniziare con `SYNTHETIC-`; non è un controllo di privacy o di autenticità della fonte. La distinzione tra forecast tecnico, valore mancante e PIT non dimostrato rimane visibile.

**Prima del merge:** E10/E11/E12/E15 e relativi gate RM-PR; collegare la pipeline generatore/feature/persistenza all'envelope, senza promuovere gli output preesistenti sprovvisti di provenienza; validare i timestamp point-in-time e la custodia degli SHA su dati autorizzati; completare le prove E2E, storage/recovery, compatibilità client, timeout, policy di accesso ed evidenze di sola lettura in ambiente qualificato. Il formato del digest non verifica i byte dei dati o del modello. Nessun LIVE, ordine, provider, credenziale, deploy o file privato ammesso.

Riferimenti di protocollo: [lifecycle MCP 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle), [strumenti MCP](https://modelcontextprotocol.io/specification/2025-11-25/server/tools).

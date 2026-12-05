# Pacchetto Linux QA (CPython 3.12, x86-64)

Questo pacchetto contiene solo il profilo di collaudo nativo Drive. Non è una
release certificata, non abilita la produzione e non installa servizi di sistema.
Controllare l'hash SHA-256 esterno del tar indicato dall'evidenza GitHub Actions
prima di estrarlo, e controllare che RELEASE_COMMIT sia il candidato atteso.
Dopo l'estrazione, da FUTODDS-LINUX-QA:

```sh
bash packaging/install-linux-qa.sh --prefix "$HOME/futodds-qa"
```

L'installazione verifica il manifest interno e usa le wheel già incluse,
senza rete e senza privilegi. Richiede un percorso nuovo. Il comando separato di
avvio è `"$HOME/futodds-qa/start-qa.sh" /percorso/qa /percorso/qa.json`.
Non avviarlo prima di disporre di autorizzazione, profilo segmenti e grant
Drive esaminati. Il pacchetto non contiene credenziali, origini o dati QA.

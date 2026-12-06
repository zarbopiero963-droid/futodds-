# Pacchetto Linux QA (CPython 3.11 e 3.12, x86-64)

Questo pacchetto contiene solo il profilo di collaudo nativo Drive. Non è una
release certificata, non abilita la produzione e non installa servizi di sistema.
Controllare l'hash SHA-256 esterno del tar indicato dall'evidenza GitHub Actions
prima di estrarlo, e controllare che RELEASE_COMMIT sia il candidato atteso.
Dopo l'estrazione, da FUTODDS-LINUX-QA:

```sh
FUTODDS_INSTALL_PYTHON=python3.11 bash packaging/install-linux-qa.sh --prefix "$HOME/futodds-qa"
```

Scegliere l'artefatto per la propria versione Python; il comando sopra è per
CPython 3.11, su CPython 3.12 usare il pacchetto corrispondente e
`FUTODDS_INSTALL_PYTHON=python3.12`. `RELEASE_RUNTIME` è incluso nel
manifest e il programma rifiuta un runtime diverso prima di creare il prefisso.
Un'installazione QA non dimostra l'avvio automatico dopo reboot di Agent37.

L'installazione verifica il manifest interno e usa le wheel già incluse,
senza rete e senza privilegi. Richiede un percorso nuovo. Il comando separato di
avvio è `"$HOME/futodds-qa/start-qa.sh" /percorso/qa /percorso/qa.json`.
Non avviarlo prima di disporre di autorizzazione, profilo segmenti e grant
Drive esaminati. Il pacchetto non contiene credenziali, origini o dati QA.

Prima del collaudo con invii, usare il controllo nativo dei soli metadati:

```sh
"$HOME/futodds-qa/start-qa.sh" --preflight /percorso/qa /percorso/qa.json
```

Serve un grant OAuth Google rinnovabile già approvato e configurato localmente,
non la sessione del connettore ChatGPT. Conservare il file privato fuori dal
pacchetto e dal repository; su Linux deve essere leggibile solo dal proprietario.
Il preflight verifica cartella QA privata, inventario selezionato e riferimenti
del predecessore. Non scrive sul Drive e non certifica upload o LOSSLESS.

Il bootstrap facoltativo `packaging/google_drive_oauth_setup.py` accetta un
client Desktop Google e salva una nuova credenziale locale a permessi 0600.
Usa un listener esclusivamente su 127.0.0.1:8765; nessuna porta pubblica.
Il default richiede lettura Drive; `--qa-write` aggiunge solo `drive.file`,
non lo scope Drive completo. Con `drive.file` una cartella esistente può
richiedere apertura/selezione esplicita da quella stessa app. Se Google
nega l'accesso, non ampliare lo scope in automatico. Il consenso non esegue
trasferimenti, non installa lo scompattatore e non avvia il batch.

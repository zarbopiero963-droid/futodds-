# Supervisore del collaudo Drive nativo

Solo Linux e solo canary QA cronologica. Usa lo stesso worker, lock, profilo
segmenti, autorizzazione di destinazione e checkpoint già richiesti dal
collaudo Drive. Il profilo QA non può elaborare il batch di produzione.

Dall'ambiente di collaudo autorizzato, con configurazione privata e OAuth
preparato fuori dal repository:

```sh
python -m agent37_v2.native_qa_supervisor /percorso/qa --config /percorso/config-qa.json
```

Il supervisore conserva un massimo di quattro tentativi nel workspace.
Un errore non transitorio ferma i lanci; non azzerare il contatore per aggirare
un esito remoto ambiguo. Il worker resta l'unico titolare di ripresa e verifica
LOSSLESS. Il supervisore non sostituisce le ricevute e non promuove MASTER.
Il file `FUTODDS_NATIVE_QA_SUSPENDED` sospende intenzionalmente la QA anche
alla riapertura del processo; deve essere rimosso consapevolmente per riprendere.
Nessun servizio viene installato o abilitato. Test attuali offline; la prova
autentica Drive, il riavvio VPS, il supervisore di produzione e il packaging
rimangono gate distinti.

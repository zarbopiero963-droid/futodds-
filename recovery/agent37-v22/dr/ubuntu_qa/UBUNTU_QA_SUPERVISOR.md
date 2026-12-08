# FUTODDS · Supervisor Ubuntu QA (non attivato)

Candidato isolato per la PR #37, base `538ebdd001069c1f96a6773c8aa2509ea6f65e39`. Il worker di riferimento è fissato al commit `565ee5d3dfb4c200eada0279590f457abece22d2`. Non installa o esegue un worker reale, non tocca Agent37, Drive o MASTER, non recupera credenziali e non usa agenti IA.

## Cosa c'è e cosa manca

- `futodds-ubuntu-qa.service`: unità systemd **statica**, senza sezione di abilitazione, rete disattivata, account dedicato, stato locale riservato, limiti cgroup, stop dell'intero cgroup e tentativi limitati. L'entry point `gate` non contiene un percorso di lancio.
- `qa_service_supervisor.py`: controllo di configurazione/attestazioni e digest, locking locale esclusivo e stato atomico redatto; fixture locale Python con stop verificabile, classificazione errore temporaneo/permanente, controllo riserva disco e timestamp/risorse. Nessun comando operatore arbitrario viene eseguito. Il file health non contiene percorsi, output del processo, dati o segreti.
- Il piano DR corrente segnala `safe_to_start=false`, non è un'autorizzazione. Anche JSON di test che dichiara pronto un piano non sblocca il gate quando manca un contratto di handover implementato e verificato. Non far accettare un contratto aggiungendo semplicemente una stringa alla lista: serve un adapter qualificato. Il lock locale non è un fence globale del vecchio writer.
- Il supervisore nativo QA esistente ha già un limite persistente di quattro tentativi; **non** sommare a quello in futuro nuovi retry dello stesso job, né resettare il budget all'aggiornamento. Questa unità copre solo i riavvii del processo di servizio ed esclude il blocco deterministico (77/78); fixture 75 mappa l'errore temporaneo. Riavvio vero, start-limit, cgroup e persistenza Ubuntu restano da collaudare con init reale.

## Prova locale indipendente

```bash
PYTHONPATH=recovery/agent37-v22/packaging python3 -B -m unittest discover \
  -s recovery/agent37-v22/tests/unit -p 'test_ubuntu_qa_lifecycle.py'
qa_state="$(mktemp -d)"
chmod 700 "$qa_state"
python3 -I -B recovery/agent37-v22/packaging/qa_service_supervisor.py fixture \
  --state "$qa_state" --seconds 0.6
python3 -I -B recovery/agent37-v22/packaging/qa_service_supervisor.py status \
  --state "$qa_state" --max-age 30
```

La fixture usa un sottoprocesso senza rete e senza ambiente o credenziali del genitore. La riserva disco della fixture serve soltanto a dimostrare la guardia; non dimensiona il worker. Il comando status rende espliciti età e staleness (exit 75 se stale). Una risposta corrente non certifica che il worker sia operativo. Per la produzione serviranno anche inventario/stato remoto, spazio quota e prova di progressione del checkpoint, senza consentire a monitor e dashboard di scrivere.

## Installazione di scaffolding, non avvio

Su una futura macchina Ubuntu QA dedicata, verificare l'SHA della release e scegliere un utente di sistema non abilitato al login (`futodds-qa`), un checkout/venv pinning compatibile e file root-owned non modificabili dal gruppo. Lo state directory di systemd è privata e assegnata all'utente QA. Percorsi previsti:

- `/opt/futodds-ubuntu-qa`: venv già qualificato e script verificato, root-owned e non scrivibile dall'utente QA.
- `/etc/futodds-ubuntu-qa/service.json`: root-owned 0640 con il gruppo QA e nessun dato sensibile inline; referenzia piano e handover root-owned, digest esatti e scope `ISOLATED_QA_ONLY`. Schema `FUTODDS_UBUNTU_QA_SERVICE_PREP_V1`, campi `schema,scope,worker_commit,plan_path,plan_sha256,handover_path,handover_sha256`.
- `/var/lib/futodds-ubuntu-qa`: solo health e lease della QA; non riusare i path del worker attivo. Per leggere lo status con la CLI serve l'identità proprietaria dello stato.
- `/etc/systemd/system/futodds-ubuntu-qa.service`: unità statica. Validarla con `systemd-analyze verify` dopo avere predisposto i percorsi effettivi. Copiare l'unità **non** è un'autorizzazione a abilitarla o avviarla.

Non mettere token in argomenti, journal, environment file o repository. Un futuro adapter autenticato richiederà riferimenti a secret file owner-only o Systemd Credentials, identità rinnovabile già approvata, e una unità separatamente revisionata per accesso rete; questa unità non carica segreti né contatta Google.

## Gate prima di qualsiasi sostituzione di Agent37

1. Recupero verificato dal TAR più recente, pin di punta/cursor/manifest e prova di assenza o quarantena del tail non attestato.
2. Contratto formale di handover/rebind che gestisce i percorsi assoluti del profilo e resta vincolato a fonte, credenziale, destinazione, tip e versione esatta.
3. Esclusione del vecchio writer dimostrata tecnicamente, non solo assenza di un PID locale; nessun avvio concorrente e nessuna modifica al MASTER.
4. Drive, risorse, checkpoint e recovery autenticati, avvio/stop e riavvio del vero host Ubuntu, prova di alert stale/disk e readback; test con più host solo dove autorizzati.
5. Revisione indipendente e decisione esplicita sul cutover. Fino ad allora lo staging Agent37 esistente non si arresta e non si migra.

Evidenze qui: codice/test sintetici e smoke Linux; nessun collaudo operativo con systemd PID 1 o produzione.

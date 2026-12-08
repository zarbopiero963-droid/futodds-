# Rehearsal of the MASTER catalog transition

This is a read-only compatibility check, not a cutover or a release. The
historical checkpoint and SQLite snapshot are pinned independently. Legacy
`MASTER_PASS` rows keep their original meaning; QA entries are routed to archive
members and are never added to the legacy count.

The actual historical checkpoint and database reconciled to 13 PASS dates
through 2025-09-28, with 215 direct artifact records covering 10 of those dates.
September 16–18 have no direct artifact rows in this SQLite. That is an index
coverage finding: it does not establish that artifacts are absent from Drive,
nor invalidate their recorded historical status. Restore through the three
original pinned manifests still needs to be checked before declaring a
complete dual-format catalog.

The three authentic chronological pilot manifest receipts projected to three
staged entries only. Cross-day reconstruction had respectively 38, 20 and 9
shared events, with the scientific gate true for all three. The projection used
a temporary in-memory representation of their staging references. Official
next date stayed at 2025-09-29; the QA cursor alone advanced to 2025-10-02.
No Drive changes or production execution were made in this rehearsal.

Production still needs a compatible transaction writer and rollback path on
the actual VPS, narrowly granted Drive writes, durable OAuth, and the remaining
install/recovery gates.

The separate empty catalog can now be rehearsed in memory. It requires the
stable, independently pinned pause pair, complete pinned inventory, the exact
historical predecessor object and bytes with its historical gates, and distinct
identities for old controls, input files, new catalog and archive destination.
The candidate retains the original checkpoint bytes and projects 13/437,
starting at 2025-09-29. It neither publishes the seed nor claims exclusive
custody. Empty provider scheduler lists are not evidence that an external
legacy writer cannot mutate MASTER.

An opt-in archive-service guard now rechecks the exact legacy pause pair
throughout a candidate session, including before native publication and
before the append attempt. A change to either ETag stops the session
even when the bytes match. This is observation of drift, not an
exclusion lease: independent legacy writer fencing and confirmation
before changing production readers are still required. No deployment
is authorized by this guard.

For a gap in the historical direct-product index, the dual-format reader can
now use an explicitly supplied official manifest pin. The manifest's Drive ID
must match the certified day in the pinned historical SQLite, and the complete
manifest bytes must match its separately supplied length and SHA-256. It must
certify the same day and identify exactly one previously read-back product for
the requested name and category. The reader downloads and hashes the entire
product again. It never uses this route to override an indexed product, to
resolve a new archive member, or to promote a day. The three historical gaps
still require authentic, independently pinned restore qualification.

Two historical variants use explicit internal route selectors rather than
assuming categories in the Drive data. `HISTORICAL_VERIFIED_PRODUCT` selects
an exact named, verified `MASTER_AUTONOMOUS_V1` product.
`HISTORICAL_VERIFIED_INDEX` selects an exact named, verified
`MASTER_UNIFIED_V2` index. Both require the old ten-gate bundle and a pinned
manifest tied to the certified SQLite day. Anonymous partitions, unpinned
reused objects and `master-1` references without product IDs remain
unsupported by these routes; they are not guessed or recertified.

The `master-1` subset can use `HISTORICAL_MASTER1_PRODUCT` with an
independently pinned, canonical product descriptor from the private
reconciliation. It must bind the exact historical role, source, name,
authorized object ID, size and digest to the corresponding manifest
product. The transport must already constrain folder access. No remote
search, name-based fallback, descriptor generation or archive promotion
is performed by this reader. Broken, duplicate and unsupported references
must remain blocked. The descriptor and its independently stored pin must
not be published.

Guarded cycles also re-read the *new* catalog and verify the active lease
before each remote publication and immediately before the final compare-
and-swap. A different ETag, even for identical bytes, stops that attempt.
The legacy guard can be constructed with two strong externally retained
ETag pins, so a restart cannot silently adopt a changed pause version.
Neither check acquires a production lease or excludes the old credentials.

### Candidato di append QA contiguo dopo il primo giorno

`append_first_staged_candidate` resta disponibile senza cambiare il
protocollo esistente. `append_next_staged_candidate` accetta il prossimo
originale in inventario soltanto con predecessore atteso, ricevuta precedente
pinnata indipendentemente, e baseline uguale ai byte e all'ETag osservati
all'append precedente. Usa lo stesso claim e catalogo QA e salva un
intento separato per posizione; dopo una risposta ambigua verifica lo stato
remoto senza inviare un secondo aggiornamento. Il chiamante deve persistere
lo Snapshot applicabile con byte e ETag e gli stessi pin per il riavvio.
La qualificazione riguarda ricostruzione e ricevute già verificate, non
scompatta o normalizza di nuovo l'originale.

Il controllo di namespace QA non sostituisce la verifica indipendente di
ID, directory, scope, ACL owner-only e natura non autorevole del target.
Usare solo il catalogo/claim già autorizzati nella prova QA, non un target
scelto dal processo. Nessuna promozione ufficiale né prova di esclusione
del vecchio writer è attribuita a questi test. Il primo append nativo QA
è documentato nella [Issue #31](https://github.com/zarbopiero963-droid/futodds-/issues/31#issuecomment-7513417259);
il successore qui è ancora un candidato con test in trasporto simulato.

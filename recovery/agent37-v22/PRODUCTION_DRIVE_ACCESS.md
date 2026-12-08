# Drive access for unattended production

This is a commissioning plan. It does not create Google credentials, grant file
access, qualify a release or start the job. Do not copy the QA token into
production.

1. Connect the actual service host and verify its identity; do not infer that a
   test instance is the production VPS. Reuse an existing host; no paid
   instance, public app, public callback, or firewall change is needed for
   this plan.
2. For a single owner, use Google's [Personal mode onboarding instructions](https://support.google.com/cloud/answer/15544987#personal-mode).
   Create a separate Personal project if the owner agrees to the Google
   setup. The current External/Testing project cannot be converted to
   Personal mode. Google says Personal mode is restricted to the creating
   account and not subject to the seven-day test refresh-token limit. That is
   not a claim that the current token or a future token is irrevocable.
3. Keep the existing OAuth for QA unchanged. Provision separate Desktop
   clients for the production reader and writer. The service reader uses
   only `drive.readonly`; the writer uses only `drive.file`. Bind the OAuth
   callback to loopback and forward it over the owner's authorized SSH
   session if necessary. Store the credential files on the host with
   private permissions, never in chat, logs, Git, screenshots or arguments.
4. Existing Drive objects need the application's grant as well as the
   account's permission. Follow Google's [Picker setup](https://developers.google.com/workspace/drive/picker/guides/web-picker)
   for a separate short-lived browser credential in the same Personal
   project, using only `drive.file`. Restrict origin and key; the browser
   must never receive a host refresh token or the broad read-only access
   token. Select only the checkpoint and writer lock by exact identity.
   Do not select the historical SQLite snapshot, all of Drive, or change
   public sharing. Qualify product destination separately.
5. Run `python -m agent37_v2.narrow_grant_probe --private-config <local-file>`
   with the exact three private pins (checkpoint, lock, historic_snapshot,
   each has id/parent/sha256) and paths (reader_grant, writer_grant).
   It uses only GET metadata after token refresh. A read-only PASS requires
   both positively identified mutable objects visible and editable for
   the app, and the historical snapshot visible to the reader but hidden
   from the writer. It refuses to certify scope if Google's refresh response
   omits or changes it.
6. Rehearse conditional writes, ambiguous-response recovery, and process
   restart on a private clone with the same permissions model. Separately
   verify product destination, complete rollback and legacy-writer
   exclusion on the real host. A Picker success, successful refresh, or
   metadata eligibility alone does not clear these gates. Only start with
   the exact qualified release and check an advancing checkpoint.

Never solve a setup issue by granting unrestricted Drive write. No file
changes, new billing or account publishing are part of this procedure.

QA evidence: the existing Testing credential was refreshed against Google.
The returned scope set matched its configured pair. The exact-writer check
correctly refused it; there was no file mutation. The separate Personal
credentials, Picker selection, and target host have not been provisioned.

### Separate disk admission (read-only)

The original preflight profile is unchanged. The opt-in `ARCHIVE_PRODUCTION_PREFLIGHT_V2` profile adds the exact `scratch_workspace` path. Both paths must be private, nonoverlapping directories on distinct devices; credential files must not be stored in scratch. The check requires 2 GiB available for scratch and initially reserves 256 MiB on the state volume. The latter is a preflight threshold, not a measured bound on production state growth. This profile does not bind scratch to the worker or admit a launch, a loss-of-scratch recovery, or a custody transfer. It does not write anything to Drive.

For the opt-in split worker, a missing scratch directory before publication
can be rebuilt from the verified original, preserving the local audit events.
Any recorded publication boundary, upload intent, or append intent blocks
that rebuild. After this boundary, loss of scratch is a hold for
reconciliation, not permission to re-upload or advance MASTER.

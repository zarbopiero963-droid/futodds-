# Windows VPS: unattended Drive authentication (D2)

This procedure is restricted to the isolated validation namespace. Do not grant the qualification principal write access to official MASTER, its lock or checkpoint. It does not configure the VPS, change Drive ACLs, authorize production, buy a subscription, or certify an API write.

## Pick an existing, owner-approved identity

- **Personal My Drive:** use a dedicated user with authorized access to the original source folder (read only) and a separate isolated target folder (write). Use a Google OAuth desktop client, Drive API enabled, and an existing authorized offline grant. Complete consent on a trusted workstation as the relevant user and securely transfer the authorized-user JSON to the VPS. Do not log in on the unattended VPS. The credential must contain `type: authorized_user`, `client_id`, `client_secret`, `refresh_token`, and the actual granted `scopes`. The client accepts Drive-only `drive.file` (when the app has been explicitly authorized for the exact existing folders/files) or the existing `drive` grant. It never requests a wider grant to make a probe pass. Prefer least privilege and a dedicated account even if `drive` was already granted. A raw OAuth client-secret download is **not** a refresh credential.
- **Existing Shared Drive:** an existing authorized service account is acceptable if organization policy permits it and storage and permissions are suitable. Use the supported Google service-account key JSON only if already authorized; avoid issuing keys just for the probe. Do not assume a folder shared from My Drive is a Shared Drive or that a successful list implies files can be created. Before using a service account, check the provider guidance and require the isolated write/readback gate below.
- An External consent screen in **Testing** can issue refresh tokens that expire after seven days with Drive scopes. Do not claim unattended 24/7 qualification with such a token. Do not alter consent status, request broader permissions, or buy Workspace storage without authorization.

Install the package and Drive libraries under the existing qualified Python (one worker):

```powershell
python -m pip install -e ".[drive]"
```

Store credential JSON outside the checkout, evidence directory, and any shared/synced directory, on an encrypted volume where available. Use a dedicated Windows nonadministrator task identity with read-only access to the file, and restrict file and directory ACLs to that identity and authorized local administrators/SYSTEM. Verify the file's ACL as well as inheritance from its parent; do not dump the file. Set exactly one explicit credential path in the launcher with a file ACL that also excludes other users. Do not register a machine-wide environment variable just to make a probe pass or put tokens in task arguments, GitHub, Drive evidence, screenshots, logs, or chat. Do not rely on an interactive administrator's environment or an attached Drive desktop account.

## Read-only refresh and metadata gate

From the same Python executable and Windows identity that will run the real scheduled task, run the preflight with the exact nonofficial target folder, both before the trial and after an authorized reboot:

```powershell
$env:FUTODDS_DRIVE_CREDENTIALS_PATH = 'C:\FUTODDS-SECRETS\authorized-user.json'
python -m futodds.parquet_master.drive_auth_probe --isolated-root-folder-id '<isolated-folder-id>'
if ($LASTEXITCODE -ne 0) { throw 'Native Drive preflight failed; do not start the trial' }
```

Use a clean task environment with no local-store or connector-bridge override. A second credential variable pointing elsewhere fails closed. The preflight forces Google token refresh, then checks source/target folder metadata and makes a read-only list request against each. For the target it checks Google's `canAddChildren`. Configured OAuth tokens on the disk are not accepted as proof of refresh. Error codes omit token details, paths, response bodies, principals and credentials. If refresh fails, check revocation, expired test grants, policy, task clock, proxy/TLS and identity. If the read-only probe fails, do not broaden permissions automatically. For per-file access scopes, ensure all inputs are actually visible; listing an empty folder is not proof of data access.

**A successful preflight is not a D2 production PASS.** From the same task identity on the VPS, prove at least one approved, nonofficial isolated file can be created, read back byte-for-byte, and found by name from a fresh process (after an authorized reboot for the reboot gate). Capture sanitized evidence with commit SHA, backend type, process start and reboot evidence, target namespace class, SHA-256 and exact stage results. Restart must refresh again and reproduce the manifest/checkpoint; always leave the official lock and checkpoint untouched. For the full release gate separately verify source inventory visibility, permission boundary, storage capacity and the real three-day isolated trial. Never proceed to production without explicit authorization.

Sources: [Drive scope guidance](https://developers.google.com/workspace/drive/api/guides/api-specific-auth), [OAuth refresh-token policy](https://developers.google.com/identity/protocols/oauth2#expiration), [Drive shared drive storage and permissions](https://developers.google.com/workspace/drive/api/guides/manage-shareddrives), and [Drive files capabilities](https://developers.google.com/workspace/drive/api/reference/rest/v3/files).

### Native Drive v3 conditional-write gate

Drive v3 removed the File JSON `etag` field. List/get/create masks must omit it; `headRevisionId`, timestamps and `version` must not be used as HTTP If-Match validators. Successful create-only/readback does not establish atomic updates. Native API conditional writes and native production use fail closed until an isolated provider contract demonstrates a real validator, accepted fresh write, stale write rejected by the server, and unchanged bytes after rejection. A multi-file trial using mutable remote checkpoints must not be certified over the native backend until that gate is resolved.

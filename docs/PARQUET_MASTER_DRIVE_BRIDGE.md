# Parquet MASTER Drive connector bridge

**Protocol version:** `parquet-master-drive-bridge/2.1.0`

This is the versioned, in-repo process that makes the Drive backend
reproducible from **GitHub + Google Drive alone**. It replaces the
temporary host helper previously used only on this box
(`/workspace/futodds-p0-resume-bridge-2/auto_fulfill.py`), which is
**not** part of the repository and must not be required to resume or
to run isolated E2E / lock-CAS tests.

No Google credentials are stored in git.

## When the bridge is used

`GoogleDriveStore` prefers, in order:

1. `GoogleApiBackend` — official Drive API v3, when
   `GOOGLE_APPLICATION_CREDENTIALS` or
   `FUTODDS_DRIVE_CREDENTIALS_PATH` points at a service-account or
   authorized-user JSON. Drive v3 exposes `headRevisionId` and
   `createdTime`, not File JSON `etag`. Native conditional writes are blocked
   pending provider qualification; see [Windows Drive gates](PARQUET_MASTER_WINDOWS_DRIVE_AUTH.md).
2. `ConnectorBridgeBackend` — when
   `FUTODDS_DRIVE_BRIDGE_DIR` is set. The pipeline writes a request
   JSON and waits (default 900s) for a matching response. A host
   agent or this versioned fulfiller services the request with the
   already-authenticated Drive connector (or the official API).
3. Unit tests may use `InMemoryDriveBackend` or `LocalDirBackend`
   only. The production CLI never silently falls back to a local
   directory.

## Spool protocol

Directory: `$FUTODDS_DRIVE_BRIDGE_DIR`

- Request: `requests/{id}.json`  
  `{ "id": "<uuid>", "op": "<op>", "args": { ... } }`  
  Written atomically (`*.tmp` then `os.replace`).
- Response: `responses/{id}.json`  
  `{ "id": "<uuid>", "ok": true, "result": ..., "error": null }`  
  or `{ "ok": false, "error": "...", "error_code": "precondition_failed" }`.

`error_code=precondition_failed` (or an error string containing
`If-Match` / `412`) is mapped to `PreconditionFailed`.

## Operations (v2.0.0)

| op | args | result |
|---|---|---|
| `list_children` | `folder_id` | list of RemoteObject dicts, **including** `created_time`, `modified_time`, `etag`, `head_revision_id` when the connector can supply them. Ticket election requires `created_time`. If `list_folder` omits it, the fulfiller must `get_file_metadata` per child. |
| `get` | `file_id` | RemoteObject dict with etag / created_time / modified_time |
| `mkdir` | `parent_id`, `name` | RemoteObject of the new or existing folder |
| `upload` | `local`, `parent_id`, `name`, optional `file_id` | RemoteObject. If `file_id` is set, update in place (do not create a second file). Markdown must be stored as `text/markdown` (`disableConversionToGoogleType` / no Docs conversion). |
| `download` | `file_id`, `dest` | path string; bytes written to `dest` |
| `create_exclusive` | `local`, `parent_id`, `name` | RemoteObject of a **new** file. Fail if a live file with that name already exists in the folder (list then create). Unique ticket names make a residual same-name race astronomically unlikely. |
| `update_if_match` | `local`, `file_id`, `etag` | RemoteObject after a conditional update. On the official API, send `If-Match`. On the connector (no If-Match header), re-read metadata, compare the weak etag (`mtime:{modifiedTime}:size:{size}` or content hash), and return `error_code=precondition_failed` on mismatch **before** writing. Documented residual TOCTOU: see `docs/PARQUET_MASTER_LOCK_LINEARIZABILITY.md`. |

`RemoteObject` fields: `file_id`, `name`, `size`, `md5`, `mime_type`,
`parent_id`, `trashed`, `etag`, `created_time`, `head_revision_id`,
`modified_time`.

## How to run (GitHub + Drive only)

```bash
# 1. Clone the PR branch (no other worktree required).
git clone https://github.com/zarbopiero963-droid/futodds-.git
git checkout fix/parquet-master-p0-production

# 2. Open a spool and start the versioned fulfiller.
export FUTODDS_DRIVE_BRIDGE_DIR=$PWD/bridge-spool
python scripts/parquet_master_drive_bridge.py fulfill \
    --spool "$FUTODDS_DRIVE_BRIDGE_DIR" \
    --mode connector   # or --mode google-api when credentials exist

# 3. In another process, run the pipeline / lock-CAS E2E as usual.
# The fulfiller logs each op. In --mode connector it prints a
# needs-manual record when an agent must execute a Drive MCP call
# and write the response JSON; in --mode google-api it fulfills
# itself, including real If-Match.
```

`--mode connector` is the path used on this box (authenticated
Cursor/Grok Drive MCP, no service-account file). `--mode google-api`
is the self-contained path for any machine that has official API
credentials.

The fulfiller must **refuse** writes whose `parent_id` (or the
file's parent) is one of the reserved official Codex folder ids
listed in `src/futodds/parquet_master/config.py`
(`CODEX_RESERVED_FOLDER_IDS`), unless
`--allow-codex-writes` is explicitly passed. The default is deny.
Read-only ops (`list_children`, `get`, `download`) against Codex
folders are allowed and are how `reconcile-codex --dry-run` is fed.

## Isolated folders used by this PR (do not confuse with Codex)

- 7-day E2E root `PL11_E2E_ISOLATED_7DAYS`: `1zOOAQOhglXhX8YNJgaDc109IV6eArL-X`
  (lock already RELEASED; do not clobber the evidence checkpoint).
- Lock/CAS E2E subfolder `PL16_LOCK_CAS_E2E`: `1ubH6n7PEqUEnIKVGKtlAt9JCeVGczH4U`


## v2.1.0 — immutability and create_exclusive

- `create_exclusive` **must always create a new file** (`files.create` /
  connector `create_file`). It must **not** claim exclusivity by a
  pre-create name check (Drive allows duplicate names). After create,
  re-list the same display name, elect `min(createdTime, id)`, and
  return an error if this writer is not the winner. Include
  `created_time` on every child (via `get_file_metadata` if `list_folder`
  omits it).
- `upload` / product fulfillment must **never** overwrite an existing
  file id. Products are content-addressed
  `{stem}__run_{run_id}__sha256_{sha256}{suffix}` and are verified by
  re-download SHA-256. `overwrite=True` is a protocol error.
- The batch op `upload_and_verify_products` must use those
  content-addressed names, create new files only, re-download each
  product, and leave official Codex folders untouched.
- `update_if_match` remains isolated-path / official-API only. The
  connector’s weak etag + overwrite TOCTOU is unchanged; production
  mode refuses this backend without a verified handover record.
- The fulfiller continues to deny writes into `CODEX_RESERVED_FOLDER_IDS`
  unless `--allow-codex-writes` is explicitly passed (default: deny).

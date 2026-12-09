# FUTODDS E08: staged, offline, portable Linux package

This packages only the reviewed #43 offline named-test supervisor. It does
not close any gate, install software, deploy H24, write to MASTER, access
Agent37 or contact a provider. Nothing downloads or executes during staging.
The package does not include credentials, source data, the scientific archive,
or a replacement for the existing Python environment.

## Stage and validate, as the authorized non-root owner

Use a **trusted exact checkout** plus a separately reviewed plan and its
independently obtained SHA-256. The four runtime pins are individual content
SHA-256 hashes, not Git blob SHA-1s. SHA checking proves bytes only, not owner
approval. Do not select arbitrary tests from an untrusted repository.
The trusted runtime must already have Python 3.11+ and the locked dependencies.
Do not install or update packages during this workflow.

```sh
"$PYTHON" -B deploy/e08-supervisor/e08_package.py stage \
  --checkout "$EXACT_CHECKOUT" --prefix "$NEW_OWNER_ONLY_PREFIX" \
  --python "$PYTHON" --plan "$APPROVED_PLAN" --plan-sha256 "$PLAN_SHA" \
  --supervisor-sha256 "$SUPERVISOR_SHA" --runner-sha256 "$RUNNER_SHA" \
  --batch-sha256 "$BATCH_SHA" --certificate-sha256 "$CERTIFICATE_SHA"

"$PYTHON" -B "$NEW_OWNER_ONLY_PREFIX/e08_package.py" check \
  --prefix "$NEW_OWNER_ONLY_PREFIX"
```

Staging requires a new prefix (absolute systemd-safe path, no spaces,
shell constructs or symlink traversal); it never overwrites an existing
prefix, modifies a Git checkout, installs a systemd user unit or runs a
test. The manifest is written last. If staging is interrupted, preserve the
incomplete directory for audit and use a new name. The staged plan/code are
read-only owner files, and `state/` is owner-only 0700. Keep it on a persistent
local filesystem supporting flock and atomic replace. No symlink state.
Do not point two separately staged bundles at copied concurrent states:
locks protect one state, not two copies on different hosts.

## Foreground, no service manager

Only after a separate decision to run the reviewed offline plan:

```sh
"$PYTHON" -B "$NEW_OWNER_ONLY_PREFIX/e08_package.py" run \
  --prefix "$NEW_OWNER_ONLY_PREFIX"
```

Run it under an existing **authorized** foreground supervisor if desired.
Use no loop on exit 2 or 75. Exit 0 means the currently pinned plan completed
or was already dry, not that #43 is ready. Restart a stopped process with
the same reviewed inputs/state for durable recovery. Deploying a new plan is
a separate review; this package never discovers or approves one.

## systemd user unit

Staging generates `futodds-e08-offline.service` in the package prefix; it never
copies it into the account service directory. On an isolated Linux host with
a functioning non-root user manager, separately review the unit, use
`systemd-analyze verify` and only then, if authorized, install it in that
account's user unit directory and start it. The unit defaults to no boot
enablement until explicitly enabled, restarts on abnormal process death,
and leaves terminal scientific failures and dry plans stopped. Cgroup stop,
user-manager behavior at host boot, socket restrictions and account linger
depend on the actual host, not this staged file. Avoid production Agent37.

## Hermetic container definition, no pulls by the installer

`Containerfile` adds no code download/install or private runtime files. Build
only with a **verified, already local** Python + locked-deps image on a
pre-existing rootless engine, and a network-disabled builder. For Podman,
use `--pull=never --network=none` and a pinned local image. With Docker, an
ordinary `--pull=false` does **not** prevent a missing/base image fetch by every
builder; use an offline builder with the base image verified present, or do
not build. Nothing in staging calls either engine.

Bind-mount the staged prefix and exact checkout read-only at the same
absolute paths recorded in `PACKAGE.json`; bind `prefix/state` separately
read/write, at the same path. Use the same non-root numeric UID/GID (Podman
keep-id or the verified Docker equivalent), `--network=none`, a read-only
container root, resource limits and a small tmpfs at /tmp if needed. If the
container interpreter differs from the staged host interpreter, pass the
explicit absolute `--python` already present in the approved image. Preserve
the same mounted paths and persistent state across restarts or move them
through a separately reviewed backup. Never bake or upload the plan,
historical data, credentials, or ledger into the image.

Local installer/CLI tests are not systemd boot, Docker/Podman execution,
independent-host recovery, 24-hour soak or a production launch.

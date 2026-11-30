# GitHub Actions templates (not yet installed)

These YAML files are **templates** for ROADMAP item `RM-PR-05`.

They are kept under `docs/ci-workflows/` rather than `.github/workflows/`
because the GitHub token currently used to push to this repository has
scopes `gist`, `read:org`, `repo` only. It does **not** include the
`workflow` scope required to create or update workflow files.

## Exact permission step (no secrets are printed or stored here)

1. The repository owner (or an admin) grants the `workflow` scope to the
   GitHub token or GitHub App used for `git push` (classic PAT: enable
   the "workflow" scope; fine-grained PAT: "Workflows: Read and write";
   GitHub App: `workflows: write`).
2. No token value is ever committed, logged, or pasted into issues.
3. After the scope is granted, a follow-up documented PR may copy these
   templates to `.github/workflows/ci-fast.yml`, `ci-hard.yml` and
   `ci-full.yml` (or a single workflow with a `tier` input).
4. Until that PR lands, run the same commands locally:

   - FAST (default CI / every PR): `make test-fast`
   - HARD (main/nightly): `make test-hard`
   - FULL (release / manual): `make test-full`

This does **not** require a personal VPS. Any authorized agent with a
clone and `requirements.lock` can run FAST.

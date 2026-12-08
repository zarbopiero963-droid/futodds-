# E13 · Bounded Linux local checkpoint recovery

Scope: synthetic fixtures in an owner-only disposable directory. This is
neither Drive recovery nor a claim about a second host, Colab, production,
power loss, or provider point-in-time provenance.

The synthetic external SHA-256 pin is
`463f4a206f9db52eba1b0ba74b57481be23c9b22adec439e7f76d2763b388122`.
The staging subprocess writes exclusively named, private bytes, fsyncs, and
publishes a content-addressed pending file before the test stops it with
SIGKILL. A different subprocess validates the pending bytes before linking
them atomically to the final name. It runs checkpoint restore with training
disabled and reproduces all 25 synthetic holdout predictions via aggregate
digest. A repeat cold resume preserves the same committed inode, mtime and
bytes. Digest, kind and permissions mismatches fail closed.

The wrapper uses a pinned expected artifact SHA, read-after-write verification,
no-overwrite hard links, and local directory fsync. Pending and committed links
are retained; no user artifact is removed. An incomplete temporary existing
only before stage publication is not accepted as a checkpoint. Supplying the
same independently pinned bytes can repeat that staging step; an orphaned
temporary is not scanned or promoted. Distributed locks and same-UID adversarial
tampering are out of scope; use an isolated directory and the real reviewed
runbook before enabling operational use.

Linux reproduce (from repo root):

```bash
PYTHONPATH=tools/v6_parallel_prep python3 -B -m unittest -v test_e13_checkpoint_recovery
```

Local test performed on tmpfs with small synthetic data only. It demonstrates
controlled process interruption and a fresh restore in that environment, not
node restart or filesystem/device retention. E13 merge still requires the
applicable E03/E12, real-input and code-SHA gates, independent review, plus
authentic Drive recovery and CPU/Colab parity where available.

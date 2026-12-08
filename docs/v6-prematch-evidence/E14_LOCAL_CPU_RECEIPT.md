# E14 local CPU subprocess qualification

This is an isolated addition proposed for draft PR #52, based on Git commit
29167156c18027cee326267bb04dd15e7495d282. Existing comparator and library
calibrator files are byte-pinned, not modified. No providers, account keys,
downloads, Colab sessions, provisioning or cost are involved. Dependencies
(NumPy and SciPy) must already be present in the selected Linux Python runtime.

Run:

~~~bash
python3 -B tools/v6_parallel_prep/e14_local_cpu_receipt.py
PYTHONPATH=tools/v6_parallel_prep python3 -B -m unittest discover \
  -s tests/unit -p 'test_e14_*.py'
~~~

One subprocess runs the actual FUTODDS temperature calibrator on 16 fixed
synthetic training rows. Its fitted parameter is checked against the analytic
optimum of identical first-class probabilities and a 3/4 class frequency.
Two unlabeled fixture predictions are checked independently. A second fresh
process loads the canonical JSON checkpoint and predicts from the saved
parameter with refitting explicitly disabled. Its model, predictions and
checkpoint digests must match the fit process. A separate negative restore
process rejects the wrong checkpoint SHA-256. Tests show that recomputing
the checkpoint digest does not bypass the expected workload/config/split pins.

The workload pin covers source bytes for the calibrator, comparator and
wrapper, as well as deterministic fixture, config and split digests. Runtime
identity records Python, NumPy/SciPy versions, architecture and thread limit;
it is not a binary, supply-chain, Git-clean or universal runtime certificate.
The subprocess is limited to 15 seconds wall-clock, 8 CPU seconds, and a
1.5 GiB virtual-memory ceiling which can only become stricter through
inherited limits. It uses isolated Python, a minimal environment, and
single-threaded BLAS/OMP. The wrapper does not load a remotely provided
checkpoint or source, and lacks network/provider code paths; it is not an
OS-egress firewall or a sandbox for arbitrary code.

The comparator's CHECKPOINT_WRITTEN step means serialization to the
bounded subprocess channel here, not a durable disk/Drive checkpoint.
There is no production deployment or restart/recovery attestation.
Colab/Vast/RunPod are not reported as executed. This is a genuine local CPU
subprocess run on synthetic data, not evidence for authentic provider parity,
real match model fitting, final calibration, or OOS validation.

Outstanding: independent review on the exact candidate; lock-pinned Linux CI
with this new test included; authenticated checkpoint transfer/recovery and
backend parity where authorized; E13 dependencies and applicable real-data
and operational gates. Do not start providers or change #52 workflow in this
isolated preparation.

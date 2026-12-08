"""E14: two genuine local CPU subprocesses, synthetic fit and JSON restore only."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import platform
import subprocess
import sys
from time import monotonic_ns
import types

ANCHOR = "29167156c18027cee326267bb04dd15e7495d282"
CAL = ("src/futodds/engines/calibration.py", "8695d48b78dcae029bf111cc2ade31cb76127b7db5ceea60f84e9c7fcc966aaf")
COMP = ("tools/v6_parallel_prep/e14_backend_qualification.py", "7a3111e5c47472721be6b1e25ea75358aa6890f91f2e96e1ac8c59260b656c23")
CONFIG = {"backend": "local-cpu", "bounds": [0.05, 20.0], "fixture": "e14-temperature-v1"}
FIXTURE = {
    "train": [[k, k+1, 0.8, int(k % 4 == 0)] for k in range(16)],
    "predict": [[100, 0.6], [101, 0.9]],
}
SPLIT = {"train_result_available_lt": 100, "predict_cutoff": [100, 101]}
MAX_BYTES = 8192
MAX_SOURCE = 65536
TIMEOUT = 15


class DigestMismatch(ValueError):
    pass


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def _decode(raw):
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError("receipt size")
    obj = json.loads(raw)
    if _json(obj) != raw:
        raise ValueError("noncanonical receipt")
    return obj


def _load(root, pin, tag):
    path = root / pin[0]
    with path.open("rb") as source:
        raw = source.read(MAX_SOURCE + 1)
    if len(raw) > MAX_SOURCE or _sha(raw) != pin[1]:
        raise ValueError("source pin mismatch")
    module = types.ModuleType(tag)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def _workload(worker_pin):
    return {"dataset_sha256": _sha(_json(FIXTURE)), "split_sha256": _sha(_json(SPLIT)),
            "config_sha256": _sha(_json(CONFIG)),
            "code_sha256": _sha(_json({"anchor": ANCHOR, "worker": worker_pin,
                                      "calibrator": CAL[1], "comparator": COMP[1]}))}


def _process_caps():
    import resource
    # Inherited hard limits are never increased.
    for key, cap in ((resource.RLIMIT_CPU, 8), (resource.RLIMIT_AS, 1536 * (1 << 20)),
                     (resource.RLIMIT_CORE, 0), (resource.RLIMIT_FSIZE, 16 * (1 << 10))):
        soft, hard = resource.getrlimit(key)
        raised = cap if soft == resource.RLIM_INFINITY else min(cap, soft)
        if hard != resource.RLIM_INFINITY:
            raised = min(raised, hard)
        resource.setrlimit(key, (raised, hard))


def _child(role, root, worker_pin, body):
    # Only the fixed workload and bounded decoder are reachable.
    _process_caps()
    import numpy as np
    import scipy
    cls = _load(root, CAL, "_e14_pinned_calibration").TemperatureCalibrator
    runtime = _sha(_json({"implementation": platform.python_implementation(),
                          "python": list(sys.version_info[:3]), "system": platform.system(),
                          "arch": platform.machine(), "numpy": np.__version__, "scipy": scipy.__version__,
                          "threads": 1}))
    pins = _workload(worker_pin)
    if not all(cutoff < available < SPLIT["train_result_available_lt"]
               for cutoff, available, _, _ in FIXTURE["train"]):
        raise ValueError("synthetic training sequence violates split")
    predicted = np.asarray([[p, 1-p] for _, p in FIXTURE["predict"]])
    model = cls(tuple(CONFIG["bounds"]))
    if role == "fit":
        if body:
            raise ValueError("fit does not accept external input")
        probs = [[p, 1-p] for _, _, p, _ in FIXTURE["train"]]
        outcomes = [y for _, _, _, y in FIXTURE["train"]]
        model.fit(probs, outcomes)
        checkpoint = {"workload": pins, "runtime_sha256": runtime,
                      "model": {"kind": "temperature", "inv_t": model.inv_t}}
    elif role == "restore":
        request = _decode(body)
        if type(request) is not dict or set(request) != {"checkpoint", "expected_sha256"}:
            raise ValueError("invalid restore envelope")
        checkpoint = request["checkpoint"]
        if _sha(_json(checkpoint)) != request["expected_sha256"]:
            raise DigestMismatch("restore digest mismatch")
        if (type(checkpoint) is not dict or set(checkpoint) != {"workload", "runtime_sha256", "model"}
                or checkpoint["workload"] != pins or checkpoint["runtime_sha256"] != runtime):
            raise ValueError("restore input pins mismatch")
        state = checkpoint["model"]
        if type(state) is not dict or set(state) != {"kind", "inv_t"} or state["kind"] != "temperature":
            raise ValueError("checkpoint model schema")
        inv_t = state["inv_t"]
        if type(inv_t) is not float or not math.isfinite(inv_t) or not 0.05 <= inv_t <= 20.0:
            raise ValueError("checkpoint parameter range")
        model.inv_t = inv_t
        def forbidden(*args, **kwargs):
            raise RuntimeError("restore must not refit")
        cls.fit = forbidden
    else:
        raise ValueError("unknown process role")
    predictions = model.predict(predicted).tolist()
    return {"role": role, "runtime_sha256": runtime, "checkpoint": checkpoint,
            "model_sha256": _sha(_json(checkpoint["model"])),
            "predictions": predictions, "predictions_sha256": _sha(_json(predictions)),
            "checkpoint_sha256": _sha(_json(checkpoint))}


def _launch(root, worker_text, role, worker_pin, body=b""):
    threads = {"OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1",
               "MKL_NUM_THREADS": "1", "BLIS_NUM_THREADS": "1"}
    result = subprocess.run(
        [sys.executable, "-I", "-B", "-c", worker_text, "_e14_child",
         role, str(root), worker_pin], cwd=root, env=threads, input=body,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=TIMEOUT, check=False,
    )
    if result.returncode == 3 and not result.stdout and not result.stderr:
        raise DigestMismatch("restore digest mismatch")
    if result.returncode or result.stderr:
        raise ValueError("local CPU subprocess refused or failed")
    return _decode(result.stdout)


class _LocalCPUMeasurement:
    """A side receipt for one fresh, serial Linux CLI invocation."""

    def __init__(self):
        import resource
        self._usage = lambda: resource.getrusage(resource.RUSAGE_CHILDREN)
        self._phases = []

    def launch(self, call, phase):
        start = monotonic_ns()
        before = self._usage()
        try:
            result = call()
        except DigestMismatch:
            self._record(phase, "DIGEST_REJECTED", start, before)
            raise
        self._record(phase, "COMPLETED", start, before)
        return result

    def _record(self, phase, outcome, start, before):
        after = self._usage()
        cpu_s = (after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime)
        self._phases.append({"phase": phase, "outcome": outcome,
                             "wall_ns": monotonic_ns() - start,
                             "child_cpu_ns": max(0, round(cpu_s * 1_000_000_000))})

    def receipt(self, runner_sha256):
        return {"schema": "e14.local-cpu.measurement.v1",
                "scope": "SYNTHETIC_OFFLINE_ONLY",
                "runner_sha256": runner_sha256,
                "phases": self._phases,
                "largest_reaped_child_rss_kib": self._usage().ru_maxrss,
                "rss_scope": "LINUX_RUSAGE_CHILDREN_LARGEST_CHILD_NOT_PER_PHASE"}


def qualify_local_cpu(root, observer=None):
    if platform.system() != "Linux":
        raise ValueError("bounded worker profile is Linux only")
    root = Path(root).resolve(strict=True)
    worker_bytes = Path(__file__).read_bytes()
    if not 0 < len(worker_bytes) <= MAX_SOURCE:
        raise ValueError("worker source size")
    worker_text = worker_bytes.decode("utf-8")
    worker_pin = _sha(worker_bytes)
    comparator = _load(root, COMP, "_e14_pinned_comparator")
    def launch(role, body=b"", phase=None):
        def call():
            return _launch(root, worker_text, role, worker_pin, body)
        return call() if observer is None else observer.launch(call, phase or role)

    first = launch("fit")
    request = {"checkpoint": first["checkpoint"], "expected_sha256": first["checkpoint_sha256"]}
    second = launch("restore", _json(request))
    try:
        launch("restore", _json({**request, "expected_sha256": "0"*64}), "bad_digest_restore")
    except DigestMismatch:
        pass
    else:
        raise ValueError("wrong checkpoint SHA-256 accepted")
    if first["role"] != "fit" or second["role"] != "restore" or any(
        first[k] != second[k] for k in ("checkpoint", "model_sha256", "predictions",
                                      "predictions_sha256", "checkpoint_sha256", "runtime_sha256")
    ):
        raise ValueError("fit and independent restore differ")
    # Independent optimum for constant p=0.8 and outcome-0 frequency 3/4.
    exact_inv_t = math.log(3) / math.log(4)
    if abs(first["checkpoint"]["model"]["inv_t"] - exact_inv_t) > 2e-6:
        raise ValueError("synthetic fit failed analytic oracle")
    for (_, p), pair in zip(FIXTURE["predict"], first["predictions"], strict=True):
        expected = 1 / (1 + ((1-p)/p)**exact_inv_t)
        if len(pair) != 2 or abs(pair[0]-expected) > 2e-6 or abs(pair[0]+pair[1]-1) > 1e-12:
            raise ValueError("synthetic predictions failed analytic oracle")
    record = {"backend": "local-cpu", "fixture": True, "provisioning": "DISABLED",
              "lifecycle": list(comparator.COMPLETE), **_workload(worker_pin),
              **{k: first[k] for k in ("model_sha256", "predictions_sha256", "checkpoint_sha256",
                                        "runtime_sha256")},
              "restored_checkpoint_sha256": second["checkpoint_sha256"]}
    return {"input_scope": "SYNTHETIC_OFFLINE_ONLY", "execution": "LOCAL_CPU_SUBPROCESSES",
            "fit_processes": 1, "restore_processes": 1, "bad_digest_refused": True, "predictions": len(first["predictions"]),
            "network_policy": "NO_PROVIDER_CODE_PATH_NOT_OS_SANDBOX",
            "checkpoint_persistence": "CANONICAL_JSON_PROCESS_HANDOFF_NOT_DURABLE_STORAGE",
            "runner_sha256": worker_pin, "receipt": record,
            "report": comparator.qualification_report([record])}


def main():
    if len(sys.argv) == 5 and sys.argv[1] == "_e14_child":
        try:
            print(_json(_child(sys.argv[2], Path(sys.argv[3]), sys.argv[4],
                              sys.stdin.buffer.read(MAX_BYTES+1))).decode(), end="")
            return 0
        except DigestMismatch:
            return 3
        except ValueError:
            return 2
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--measure", action="store_true",
                        help="emit separate local CPU measurement JSON on stderr")
    opts = parser.parse_args()
    try:
        if platform.system() != "Linux":
            raise ValueError("bounded worker profile is Linux only")
        observer = _LocalCPUMeasurement() if opts.measure else None
        result = qualify_local_cpu(opts.root, observer)
        side = _json(observer.receipt(result["runner_sha256"])).decode() if observer else None
        print(_json(result).decode())
        if side is not None:
            print(side, file=sys.stderr)
    except (ValueError, OSError, subprocess.SubprocessError, ImportError):
        print("Local CPU qualification did not complete.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

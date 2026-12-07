"""Synthetic CPU checkpoint handoff; no data, training, providers or artifact storage."""
import argparse
import base64
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile

from scripts import futodds_training_checkpoint_bundle as bundle
from scripts.futodds_training_center import checkpoint


def _fixture(sha):
    return {"sha":sha, "prepared":"b"*64, "anomalies":"c"*64, "league":"Synthetic|Handoff",
            "backend":"local-cpu", "schema":2, "runtime":{"system":platform.system(),
            "python_minor":list(sys.version_info[:2]),"fixture_only":True}}


def _result():
    return {"stage":"PREDICTIVE_PILOT_NOT_CERTIFIED","availability":"SYNTHETIC",
            "vendor":"NOT_RUN_TIMESTAMPS_NOT_VERIFIED","minimum_common_holdout_n":1,
            "bootstrap_draws":1,"bootstrap_seed":31,"unsupported_or_not_yet_tested":{},
            "leagues":[{"country":"Synthetic","competition":"Handoff","input_rows":0,"markets":{}}]}


def produce(sha, work):
    key = _fixture(sha)
    checkpoint(work/"source",key,_result)
    path = work/"synthetic.json"
    manifest = bundle.snapshot(work/"source",[key],path)
    raw = path.read_bytes()
    if len(raw)>1024:
        raise ValueError("Synthetic handoff exceeds output budget")
    return base64.b64encode(raw).decode("ascii"),manifest["bundle_sha256"]


def consume(sha, work, encoded, digest):
    if not re.fullmatch(r"[A-Za-z0-9+/=]{1,1400}", encoded or ""):
        raise ValueError("Invalid synthetic handoff envelope")
    raw = base64.b64decode(encoded, validate=True)
    if len(raw)>1024:
        raise ValueError("Synthetic handoff exceeds input budget")
    path = work/"received.json"
    path.write_bytes(raw)
    root = work/"restored"
    key = _fixture(sha)
    bad = ("0" if digest and digest.startswith("a") else "a")*64
    try:
        bundle.restore(path,bad,root,[key])
    except ValueError as exc:
        if str(exc)!="Portable bundle digest/size mismatch" or root.exists():
            raise
    else:
        raise RuntimeError("Bad digest unexpectedly admitted")
    if bundle.restore(path,digest,root,[key])["restored"]!=1:
        raise RuntimeError("Checkpoint not imported exactly once")
    if bundle.restore(path,digest,root,[key])["restored"]!=0:
        raise RuntimeError("Repeated restore was not idempotent")

    def unexpected():
        raise RuntimeError("Completed synthetic job was rerun")
    result,cached = checkpoint(root,key,unexpected)
    if cached is not True or result!=_result():
        raise RuntimeError("Completed checkpoint was not reused intact")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("produce","consume"))
    parser.add_argument("--expected-commit",required=True)
    args = parser.parse_args()
    sha=args.expected_commit
    if not re.fullmatch(r"[0-9a-f]{40}",sha) or subprocess.check_output(
        ["git","rev-parse","HEAD"],text=True,timeout=10).strip()!=sha:
        parser.error("Exact checkout required")
    with tempfile.TemporaryDirectory(prefix="futodds-handoff-") as directory:
        work=Path(directory)
        if args.mode=="produce":
            encoded,digest=produce(sha,work)
            with open(os.environ["GITHUB_OUTPUT"],"a",encoding="utf-8") as out:
                out.write(f"synthetic_bundle={encoded}\nbundle_sha256={digest}\n")
        else:
            consume(sha,work,os.environ.get("FUTODDS_SYNTHETIC_BUNDLE"),os.environ.get("FUTODDS_SYNTHETIC_SHA"))
            print("CPU_SYNTHETIC_HANDOFF_PASS fit_started=false provisioning=DISABLED")


if __name__=="__main__":
    main()

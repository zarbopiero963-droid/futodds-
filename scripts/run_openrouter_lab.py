#!/usr/bin/env python3
"""Authorized $5.00 OpenRouter Multi-AI Scientific Lab runner.

Never prints or writes OPENROUTER_API_KEY. Resume-safe via cache + ledger.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from futodds.scientific_lab.batching import PROFILE_PRODUCTION_DEEP, plan_from_csv
from futodds.scientific_lab.catalog import OpenRouterCatalog
from futodds.scientific_lab.runner import (
    HARD_CAP_USD,
    LabRun,
    run_jobs_parallel,
    run_jobs_serial,
)

LAB_ROOT = ROOT.parents[0]  # .../openrouter_scientific_lab
DEFAULT_CSV = ROOT / "tests" / "fixtures" / "SCIENTIFIC_TRACEABILITY.csv"
DEFAULT_SNAPSHOT = ROOT / "tests" / "fixtures" / "openrouter_models_snapshot.json"
DEFAULT_RUN = LAB_ROOT / "run"
DEFAULT_SCIENCE = ROOT / "docs" / "science"


def build_lab() -> LabRun:
    catalog = OpenRouterCatalog.from_json_path(DEFAULT_SNAPSHOT)
    plan = plan_from_csv(DEFAULT_CSV, profile=PROFILE_PRODUCTION_DEEP)
    return LabRun(
        root=DEFAULT_RUN,
        catalog=catalog,
        plan=plan,
        profile=PROFILE_PRODUCTION_DEEP,
        science_root=DEFAULT_SCIENCE,
        max_spend_usd=HARD_CAP_USD,
    )


def cmd_estimate() -> int:
    lab = build_lab()
    p1_p2 = lab.build_jobs()
    by_pass = Counter(j.pass_name for j in p1_p2)
    by_model = Counter(j.model_id for j in p1_p2)
    # Pass 3 estimate assuming sonnet on unresolved+engines (no divergences yet)
    p3 = lab.pass3_jobs(include_sonnet=True, divergence_batch_ids=set())
    print("PRODUCTION_DEEP batches:", len(lab.plan.batches), "slots:", lab.plan.slot_count)
    kinds = Counter(b.kind for b in lab.plan.batches)
    print("batch kinds:", dict(kinds))
    print("sizes:", {k: [b.size for b in lab.plan.batches if b.kind == k][:12] for k in kinds})
    print("pass1+2 jobs:", len(p1_p2), dict(by_pass), dict(by_model))
    print("pass1+2 estimated USD (budgeted tokens, no cache):", format(lab.estimate_jobs(p1_p2), "f"))
    print("pass3 jobs:", len(p3), Counter(j.model_id for j in p3))
    print("pass3 estimated USD:", format(lab.estimate_jobs(p3), "f"))
    print("all estimated USD:", format(lab.estimate_jobs(p1_p2 + p3), "f"))
    print("hard cap:", HARD_CAP_USD)
    snap = lab.budget.snapshot()
    print("current spent:", format(snap["spent_usd"], "f"), "available:", format(snap["available_usd"], "f"))
    return 0


def cmd_pass12() -> int:
    lab = build_lab()
    jobs = lab.build_jobs()
    print(f"Starting pass 1+2: {len(jobs)} jobs, already done={len(lab.completed_ids())}", flush=True)
    run_jobs_parallel(lab, jobs, max_workers=3)
    print("WAVE DONE spent=", format(lab.snapshot_spend(), "f"), flush=True)
    return 0



def cmd_pass2() -> int:
    lab = build_lab()
    jobs = lab.build_pass2_safe_jobs()
    worst = lab.estimate_jobs(jobs)
    by_model = Counter(j.model_id for j in jobs)
    print(
        f"Starting pass 2 safe: jobs={len(jobs)} slots={sum(j.batch.size for j in jobs)} "
        f"by_model={dict(by_model)} worst_usd={format(worst, 'f')} "
        f"already_done={len(lab.completed_ids())} spent={lab.snapshot_spend()}",
        flush=True,
    )
    if lab.snapshot_spend() + worst > HARD_CAP_USD:
        print("REFUSING: worst-case estimate would exceed hard cap $5.00", flush=True)
        return 2
    run_jobs_parallel(lab, jobs, max_workers=3)
    print("WAVE DONE spent=", format(lab.snapshot_spend(), "f"), flush=True)
    return 0


def cmd_pass3() -> int:
    from futodds.scientific_lab.runner import PASS3_PREMIUM, SOFT_STOP_USD

    lab = build_lab()
    flag_path = DEFAULT_RUN / "divergence_slots.json"
    divergence_ids: set[str] = set()
    if flag_path.exists():
        payload = json.loads(flag_path.read_text(encoding="utf-8"))
        divergence_ids = set(payload.get("slot_ids") or payload.get("batch_ids") or [])
    # Size Sonnet to remain under the soft stop on a worst-case basis.
    r1_jobs = lab.build_pass3_safe_jobs(include_sonnet=False, divergence_slot_ids=divergence_ids)
    spent = lab.snapshot_spend()
    r1_worst = lab.estimate_jobs([j for j in r1_jobs if j.job_id not in lab.completed_ids()])
    headroom = SOFT_STOP_USD - spent - r1_worst
    sonnet_all = lab.build_pass3_safe_jobs(include_sonnet=True, divergence_slot_ids=divergence_ids)
    sonnet_jobs = [j for j in sonnet_all if j.model_id == PASS3_PREMIUM]
    allowed = 0
    acc = Decimal("0")
    for job in sonnet_jobs:
        piece_cost = lab.estimate_jobs([job])
        if acc + piece_cost <= headroom and spent + r1_worst + acc + piece_cost <= SOFT_STOP_USD:
            acc += piece_cost
            allowed += 1
        else:
            break
    jobs = lab.build_pass3_safe_jobs(
        include_sonnet=allowed > 0,
        divergence_slot_ids=divergence_ids,
        max_sonnet_jobs=allowed,
    )
    worst = lab.estimate_jobs([j for j in jobs if j.job_id not in lab.completed_ids()])
    print(
        f"Starting pass 3 safe: jobs={len(jobs)} sonnet={allowed} "
        f"divergences={len(divergence_ids)} worst_usd={format(worst, 'f')} "
        f"headroom_after_r1={format(headroom, 'f')} spent={spent}",
        flush=True,
    )
    if spent + worst > HARD_CAP_USD:
        print("REFUSING: worst-case estimate would exceed hard cap $5.00", flush=True)
        return 2
    run_jobs_parallel(lab, jobs, max_workers=2)
    print("WAVE DONE spent=", format(lab.snapshot_spend(), "f"), flush=True)
    return 0


def cmd_audit() -> int:
    from futodds.scientific_lab.batching import load_slots
    from futodds.scientific_lab.completeness_audit import audit_cache_objects, coverage_from_audits

    lab = build_lab()
    slots = load_slots(DEFAULT_CSV)
    by_id = {s.slot_id: s for s in slots}
    audits = audit_cache_objects(DEFAULT_RUN / "cache", by_id)
    cov = coverage_from_audits(audits, slots)
    n_length = sum(1 for a in audits if a.finish_reason == "length")
    n_stop = sum(1 for a in audits if a.finish_reason == "stop")
    n_at_cap = sum(1 for a in audits if a.at_cap)
    report = {
        "spent_usd": format(lab.snapshot_spend(), "f"),
        "cache_batches": len(audits),
        "finish_reason_length": n_length,
        "finish_reason_stop": n_stop,
        "output_at_cap": n_at_cap,
        **{k: cov[k] for k in ("n_complete", "n_incomplete", "n_never", "n_total")},
        "incomplete_ids": cov["incomplete_ids"],
        "never_requested_ids": cov["never_requested_ids"],
    }
    out = DEFAULT_RUN / "truncation_audit_v2.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    md = DEFAULT_RUN / "TRUNCATION_AUDIT.md"
    md.write_text(
        "\n".join([
            "# Pass 1 truncation audit",
            "",
            f"- Ledger spent: ${report['spent_usd']} of $5.00",
            f"- Cached consultation batches: {len(audits)}",
            f"- finish_reason=length (truncated): {n_length}",
            f"- finish_reason=stop (natural end): {n_stop}",
            f"- output tokens at max_tokens cap: {n_at_cap}",
            f"- Complete slot cards recovered: {cov['n_complete']}/511",
            f"- Incomplete (truncated or shallow) slot cards: {cov['n_incomplete']}",
            f"- Never requested yet (remaining Pass 1 batches): {cov['n_never']}",
            "",
            "Hidden reasoning on `qwen/qwen3.7-flash` was enabled by default and consumed most of `max_tokens`,",
            "so 4–5 slot batches frequently ended with `finish_reason=length`.",
            "Complete slot cards are kept and will not be re-billed.",
            "Missing/incomplete slots will be re-requested in groups of 2 with reasoning disabled and `max_tokens=16000`.",
            "",
        ]) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({k: report[k] for k in report if k not in {"incomplete_ids", "never_requested_ids"}}, indent=2))
    print("incomplete", len(cov["incomplete_ids"]), "never", len(cov["never_requested_ids"]))
    print("wrote", out, "and", md)
    return 0


def cmd_pass1fix() -> int:
    from futodds.scientific_lab.batching import load_slots
    from futodds.scientific_lab.completeness_audit import (
        audit_cache_objects,
        coverage_from_audits,
        make_fix_batches,
    )
    from futodds.scientific_lab.runner import LabJob, PASS1_MODEL, run_jobs_parallel

    lab = build_lab()
    slots = load_slots(DEFAULT_CSV)
    by_id = {s.slot_id: s for s in slots}
    audits = audit_cache_objects(DEFAULT_RUN / "cache", by_id)
    cov = coverage_from_audits(audits, slots)
    todo = cov["incomplete_ids"] + cov["never_requested_ids"]
    batches = make_fix_batches(by_id, todo, max_size=2)
    jobs = [
        LabJob(
            job_id=f"pass1fix:{batch.batch_id}:{PASS1_MODEL}",
            pass_name="pass1fix",
            batch=batch,
            model_id=PASS1_MODEL,
            role="pass1_truncation_repair",
            research_goal=(
                "Complete the theoretical scientific card for each remaining slot. "
                "Reasoning must not crowd out the JSON. Finish EVERY slot with equation, "
                "derivation, variables, algorithm, numeric example, and sources."
            ),
        )
        for batch in batches
    ]
    print(
        f"Pass1 fix wave: complete={cov['n_complete']} incomplete={cov['n_incomplete']} "
        f"never={cov['n_never']} jobs={len(jobs)} already_done={len(lab.completed_ids())} "
        f"spent={lab.snapshot_spend()}",
        flush=True,
    )
    run_jobs_parallel(lab, jobs, max_workers=3)
    print("WAVE DONE spent=", format(lab.snapshot_spend(), "f"), flush=True)
    return 0



def cmd_reconcile(*, fetch: bool) -> int:
    import os
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from futodds.scientific_lab.spend_reconciliation import (
        collect_local_rows,
        enrich_from_openrouter,
        summarize,
        write_reconciliation,
    )

    lab = build_lab()
    run_state = {}
    if (DEFAULT_RUN / "run_state.json").exists():
        run_state = json.loads((DEFAULT_RUN / "run_state.json").read_text(encoding="utf-8"))
    rows = collect_local_rows(
        DEFAULT_RUN / "cache",
        run_state=run_state,
        consultations_root=DEFAULT_RUN / "consultations",
    )
    if fetch:
        key = os.environ.get("OPENROUTER_API_KEY") or ""
        if not key:
            print("REFUSING: --fetch requires OPENROUTER_API_KEY in the environment (source env.sh; never print it)")
            return 2
        print(f"Fetching OpenRouter generation metadata for {len(rows)} local requests...", flush=True)
        enrich_from_openrouter(rows, key)
    summary = summarize(rows)
    when = datetime.now(ZoneInfo("Europe/Rome")).strftime("%Y-%m-%d %H:%M:%S %Z")
    science_dir = DEFAULT_SCIENCE / "consultations"
    run_dir = DEFAULT_RUN / "reconciliation"
    for dest in (science_dir, run_dir):
        md, js = write_reconciliation(
            rows,
            summary,
            dest,
            ledger_spent_usd=format(lab.snapshot_spend(), "f"),
            generated_at_europe_rome=when,
        )
        print("wrote", md)
        print("wrote", js)
    print(json.dumps({k: summary[k] for k in summary if k not in {"mismatched_generation_ids", "fetch_error_generation_ids", "by_model_local", "by_model_openrouter"}}, indent=2))
    print("by_model_local", json.dumps(summary["by_model_local"], indent=2))
    return 0 if (not fetch or summary["n_fetch_errors"] == 0) else 1



def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("estimate", "pass12", "pass2", "pass3", "status", "audit", "pass1fix", "reconcile"))
    parser.add_argument("--fetch", action="store_true", help="Query OpenRouter generation metadata (requires env key)")
    args = parser.parse_args()
    if args.command == "estimate":
        return cmd_estimate()
    if args.command == "pass12":
        return cmd_pass12()
    if args.command == "pass2":
        return cmd_pass2()
    if args.command == "pass3":
        return cmd_pass3()
    if args.command == "audit":
        return cmd_audit()
    if args.command == "pass1fix":
        return cmd_pass1fix()
    if args.command == "reconcile":
        return cmd_reconcile(fetch=args.fetch)
    lab = build_lab()
    print("spent", format(lab.snapshot_spend(), "f"))
    print("completed", len(lab.completed_ids()), "results", len(lab.results))
    if lab.spend_path.exists():
        print(lab.spend_path.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

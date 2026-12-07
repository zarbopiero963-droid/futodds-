"""Resumable paid-consultation runner for the $5.00 authorized lab.

All artefacts are written immediately (cache + consultation JSON + spend
ledger) so a crash is recoverable. Secrets are never written.
"""

from __future__ import annotations

import json
import re
import threading
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from futodds.scientific_lab.batching import Batch, BatchPlan, BatchingProfile, PROFILE_PRODUCTION_DEEP
from futodds.scientific_lab.budget import BudgetExceededError, BudgetGuard
from futodds.scientific_lab.cache import ResponseCache
from futodds.scientific_lab.catalog import ModelPricing, OpenRouterCatalog
from futodds.scientific_lab.client import OpenRouterLabClient, redact_secrets
from futodds.scientific_lab.documentation import ConsultationRecord, ScienceTree, consultation_filename
from futodds.scientific_lab.parsing import parse_slot_payloads
from futodds.scientific_lab.prompts import build_messages

ROME = ZoneInfo("Europe/Rome")
SOFT_STOP_USD = Decimal("4.60")
HARD_CAP_USD = Decimal("5.00")

PASS1_MODEL = "qwen/qwen3.7-flash"
PASS2_MODELS = (
    "openai/gpt-5-mini",
    "google/gemini-2.5-flash",
    "anthropic/claude-haiku-5.5",
)
PASS2_STANDARD_SAMPLE_EVERY = 3  # also 2nd-opinion every 3rd trivial/standard batch
PASS3_REASONER = "deepseek/deepseek-r1-0528"
PASS3_PREMIUM = "anthropic/claude-sonnet-5.5"


def _now_pair() -> tuple[str, str]:
    utc = datetime.now(timezone.utc)
    rome = utc.astimezone(ROME)
    return utc.isoformat(), rome.isoformat()


def extract_assistant_text(response: dict[str, Any] | None) -> str:
    if not response:
        return ""
    choices = response.get("choices") or []
    if choices:
        message = choices[0].get("message") or {}
        content = message.get("content")
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts = []
            for item in content:
                if isinstance(item, dict) and item.get("type") in {"text", "output_text"}:
                    parts.append(str(item.get("text") or item.get("content") or ""))
                elif isinstance(item, str):
                    parts.append(item)
            return "\n".join(parts)
    # Some providers put text at the top level.
    for key in ("output_text", "text", "content"):
        if isinstance(response.get(key), str):
            return response[key]
    return ""


def extra_for_model(model_id: str, max_tokens: int) -> dict[str, Any]:
    extra: dict[str, Any] = {
        "max_tokens": int(max_tokens),
    }
    # GPT-5 family often rejects custom temperature; others stay near-deterministic.
    if not model_id.startswith("openai/gpt-5"):
        extra["temperature"] = 0.2
    # Hidden / mandatory reasoning must not consume the visible JSON budget.
    if model_id.startswith("google/gemini") or model_id.startswith("qwen/"):
        extra["reasoning"] = {"effort": "none", "exclude": True}
    elif model_id.startswith("anthropic/claude-haiku"):
        extra["reasoning"] = {"effort": "none", "exclude": True}
    elif model_id.startswith("openai/gpt-5"):
        extra["reasoning"] = {"effort": "minimal", "exclude": True}
    elif "deepseek-r1" in model_id:
        cap = min(3000, max(1024, int(max_tokens) // 4))
        extra["reasoning"] = {"max_tokens": cap, "exclude": True}
    elif model_id.startswith("anthropic/claude-sonnet"):
        extra["reasoning"] = {"effort": "low", "exclude": True}
    elif model_id.startswith("z-ai/") or "flash" in model_id:
        extra["reasoning"] = {"effort": "none", "exclude": True}
    return extra


def assign_pass2_model(batch: Batch, index: int) -> str | None:
    """Return a pass-2 model id, or None if this batch is not in pass 2."""
    include = batch.is_nontrivial or (index % PASS2_STANDARD_SAMPLE_EVERY == 0)
    if not include:
        return None
    # Deterministic family-aware split so each provider sees every major kind.
    kind_rotors = {
        "engine_batch": 0,       # prefer GPT mini for engines
        "scientific_batch": 1,   # prefer Gemini for advanced components
        "unresolved_batch": 2,   # prefer Haiku as cheap 2nd look; R1/Sonnet come in pass 3
        "standard_batch": index % 3,
    }
    rotor = kind_rotors.get(batch.kind, index % 3)
    # Mix by category so no provider is stuck on a single topic.
    twist = sum(ord(ch) for ch in batch.category) % 3
    return PASS2_MODELS[(rotor + twist) % 3]


def _split_slots(batch: Batch, max_size: int, token_budget: dict[str, int]) -> list[Batch]:
    slots = list(batch.slots)
    out: list[Batch] = []
    for start in range(0, len(slots), max_size):
        chunk = slots[start : start + max_size]
        ids = "-".join(s.slot_id for s in chunk)
        out.append(
            Batch(
                batch_id=f"{batch.kind}:{ids}",
                kind=batch.kind,
                family=batch.family,
                category=batch.category,
                slots=tuple(chunk),
                token_budget=dict(token_budget),
            )
        )
    return out


def pass2_token_budget(model_id: str) -> dict[str, int]:
    # 2-slot cards plus a small mandatory-reasoning cushion for GPT-5.
    if model_id.startswith("openai/gpt-5") or model_id.startswith("google/gemini"):
        return {"input": 3500, "output": 9000, "reasoning": 0, "max_tokens": 10000}
    return {"input": 3500, "output": 7500, "reasoning": 0, "max_tokens": 8000}


def pass3_token_budget(model_id: str) -> dict[str, int]:
    if "deepseek-r1" in model_id:
        # Mandatory reasoning is capped in extra_for_model. 8000 max_tokens keeps
        # the 79-job worst-case under the $4.60 soft stop given Pass 2 spend.
        return {"input": 4000, "output": 6000, "reasoning": 2500, "max_tokens": 8000}
    if "sonnet" in model_id:
        return {"input": 3000, "output": 4500, "reasoning": 0, "max_tokens": 5000}
    return {"input": 3500, "output": 8000, "reasoning": 0, "max_tokens": 10000}




@dataclass
class LabJob:
    job_id: str
    pass_name: str
    batch: Batch
    model_id: str
    role: str
    research_goal: str


@dataclass
class JobResult:
    job_id: str
    pass_name: str
    batch_id: str
    model_id: str
    cached: bool
    paid: bool
    tokens: dict[str, int]
    actual_usd: str
    fingerprint: str
    consultation_id: str
    parsed_slots: int
    expected_slots: int
    error: str | None = None
    finish_reason: str | None = None


class LabRun:
    def __init__(
        self,
        *,
        root: Path,
        catalog: OpenRouterCatalog,
        plan: BatchPlan,
        profile: BatchingProfile = PROFILE_PRODUCTION_DEEP,
        science_root: Path,
        max_spend_usd: Decimal = HARD_CAP_USD,
    ) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.catalog = catalog
        self.plan = plan
        self.profile = profile
        self.science = ScienceTree(science_root)
        self.science.initialize()
        self.budget = BudgetGuard(self.root / "ledger.json", max_spend_usd=max_spend_usd)
        self.cache = ResponseCache(self.root / "cache")
        self.client = OpenRouterLabClient(
            budget=self.budget,
            cache=self.cache,
            dry_run=False,
            timeout_s=240,
        )
        self.state_path = self.root / "run_state.json"
        self.spend_path = self.root / "spend_by_model.json"
        self.lock = threading.Lock()
        self.results: list[JobResult] = []
        self._load_state()

    def _load_state(self) -> None:
        if self.state_path.exists():
            payload = json.loads(self.state_path.read_text(encoding="utf-8"))
            self.results = [JobResult(**row) for row in payload.get("results", []) if "job_id" in row]
        else:
            self.results = []

    def _save_state(self) -> None:
        snap = self.budget.snapshot()
        payload = {
            "updated_at_europe_rome": _now_pair()[1],
            "spent_usd": format(snap["spent_usd"], "f"),
            "reserved_usd": format(snap["reserved_usd"], "f"),
            "available_usd": format(snap["available_usd"], "f"),
            "max_spend_usd": format(snap["max_spend_usd"], "f"),
            "results": [asdict(item) for item in self.results],
        }
        self.state_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        self._write_spend()

    def _write_spend(self) -> None:
        totals: dict[str, dict[str, Any]] = {}
        for item in self.results:
            if item.error:
                continue
            row = totals.setdefault(
                item.model_id,
                {"requests": 0, "cached": 0, "paid": 0, "input": 0, "output": 0, "reasoning": 0, "usd": Decimal("0")},
            )
            row["requests"] += 1
            row["cached"] += int(item.cached)
            row["paid"] += int(item.paid)
            row["input"] += int((item.tokens or {}).get("input") or 0)
            row["output"] += int((item.tokens or {}).get("output") or 0)
            row["reasoning"] += int((item.tokens or {}).get("reasoning") or 0)
            row["usd"] += Decimal(item.actual_usd or "0")
        snap = self.budget.snapshot()
        public = {
            "spent_usd": format(snap["spent_usd"], "f"),
            "available_usd": format(snap["available_usd"], "f"),
            "hard_cap_usd": format(HARD_CAP_USD, "f"),
            "soft_stop_usd": format(SOFT_STOP_USD, "f"),
            "by_model": {
                mid: {
                    "requests": row["requests"],
                    "cached": row["cached"],
                    "paid": row["paid"],
                    "input_tokens": row["input"],
                    "output_tokens": row["output"],
                    "reasoning_tokens": row["reasoning"],
                    "usd": format(row["usd"], "f"),
                }
                for mid, row in totals.items()
            },
        }
        self.spend_path.write_text(json.dumps(public, indent=2) + "\n", encoding="utf-8")

    def completed_ids(self) -> set[str]:
        return {item.job_id for item in self.results if not item.error}

    def snapshot_spend(self) -> Decimal:
        return self.budget.snapshot()["spent_usd"]

    def build_jobs(self) -> list[LabJob]:
        jobs: list[LabJob] = []
        # Pass 1 — all 511
        for batch in self.plan.batches:
            jobs.append(
                LabJob(
                    job_id=f"pass1:{batch.batch_id}:{PASS1_MODEL}",
                    pass_name="pass1",
                    batch=batch,
                    model_id=PASS1_MODEL,
                    role="first_pass_theory_draft",
                    research_goal="Complete theoretical draft of this family batch for the 511-slot FUTODDS scientific registry.",
                )
            )
        # Pass 2 — split 2nd opinions
        for index, batch in enumerate(self.plan.batches):
            model_id = assign_pass2_model(batch, index)
            if not model_id:
                continue
            jobs.append(
                LabJob(
                    job_id=f"pass2:{batch.batch_id}:{model_id}",
                    pass_name="pass2",
                    batch=batch,
                    model_id=model_id,
                    role="independent_second_opinion",
                    research_goal="Independent cross-family theoretical second opinion. Do not copy another model; derive the mathematics yourself.",
                )
            )
        return jobs

    def pass3_jobs(self, *, include_sonnet: bool, divergence_batch_ids: set[str]) -> list[LabJob]:
        jobs: list[LabJob] = []
        priority = []
        for batch in self.plan.batches:
            if batch.contains_unresolved or batch.kind == "engine_batch":
                priority.append((0 if batch.contains_unresolved else 1, batch))
            elif batch.kind == "scientific_batch":
                priority.append((2, batch))
            elif batch.batch_id in divergence_batch_ids:
                priority.append((1, batch))
        priority.sort(key=lambda item: (item[0], item[1].batch_id))
        for _, batch in priority:
            jobs.append(
                LabJob(
                    job_id=f"pass3:{batch.batch_id}:{PASS3_REASONER}",
                    pass_name="pass3",
                    batch=batch,
                    model_id=PASS3_REASONER,
                    role="deep_reasoner_arbiter",
                    research_goal=(
                        "Deep theoretical arbitration. If the slot is UNRESOLVED, do not invent a Futodds formula. "
                        "If prior drafts diverge, identify the mathematically standard form and document the alternatives."
                    ),
                )
            )
            # Sonnet is selective and expensive: UNRESOLVED first, then flagged divergences.
            if include_sonnet and (batch.contains_unresolved or batch.batch_id in divergence_batch_ids):
                jobs.append(
                    LabJob(
                        job_id=f"pass3:{batch.batch_id}:{PASS3_PREMIUM}",
                        pass_name="pass3",
                        batch=batch,
                        model_id=PASS3_PREMIUM,
                        role="selective_premium_review",
                        research_goal=(
                            "Premium theoretical review. Challenge weak derivations, correct unsound equations, "
                            "and insist on citable sources. Do not invent undocumented vendor formulas."
                        ),
                    )
                )
        return jobs

    def build_pass2_safe_jobs(self) -> list[LabJob]:
        """Cross-family Pass 2 in 1-2 slot batches so reasoning cannot truncate cards."""
        jobs: list[LabJob] = []
        for index, batch in enumerate(self.plan.batches):
            model_id = assign_pass2_model(batch, index)
            if not model_id:
                continue
            budget = pass2_token_budget(model_id)
            for piece in _split_slots(batch, 2, budget):
                jobs.append(
                    LabJob(
                        job_id=f"pass2safe:{piece.batch_id}:{model_id}",
                        pass_name="pass2",
                        batch=piece,
                        model_id=model_id,
                        role="independent_second_opinion",
                        research_goal=(
                            "Independent cross-family theoretical second opinion. "
                            "Do not copy another model; derive the mathematics yourself. "
                            "Return complete JSON for EVERY requested slot."
                        ),
                    )
                )
        return jobs

    def build_pass3_safe_jobs(
        self,
        *,
        include_sonnet: bool,
        divergence_slot_ids: set[str],
        max_sonnet_jobs: int | None = None,
    ) -> list[LabJob]:
        """Reasoner Pass 3: 1-2 slot batches; Sonnet only on UNRESOLVED / divergences."""
        jobs: list[LabJob] = []
        r1_budget = pass3_token_budget(PASS3_REASONER)
        sonnet_budget = pass3_token_budget(PASS3_PREMIUM)
        priority: list[tuple[int, Batch]] = []
        for batch in self.plan.batches:
            if batch.contains_unresolved:
                priority.append((0, batch))
            elif batch.kind == "engine_batch":
                priority.append((1, batch))
            elif batch.kind == "scientific_batch":
                priority.append((2, batch))
            elif any(sid in divergence_slot_ids for sid in batch.slot_ids):
                priority.append((1, batch))
        priority.sort(key=lambda item: (item[0], item[1].batch_id))
        for _, batch in priority:
            for piece in _split_slots(batch, 2, r1_budget):
                jobs.append(
                    LabJob(
                        job_id=f"pass3safe:{piece.batch_id}:{PASS3_REASONER}",
                        pass_name="pass3",
                        batch=piece,
                        model_id=PASS3_REASONER,
                        role="deep_reasoner_arbiter",
                        research_goal=(
                            "Deep theoretical arbitration. If the slot is UNRESOLVED, do not invent a Futodds formula. "
                            "If prior drafts diverge, identify the mathematically standard form and document the alternatives."
                        ),
                    )
                )
        if include_sonnet:
            sonnet_jobs: list[LabJob] = []
            seen: set[str] = set()
            for _, batch in priority:
                if not (batch.contains_unresolved or any(sid in divergence_slot_ids for sid in batch.slot_ids)):
                    continue
                # 1 slot per Sonnet call — $10/1M output.
                for piece in _split_slots(batch, 1, sonnet_budget):
                    if not (piece.contains_unresolved or any(sid in divergence_slot_ids for sid in piece.slot_ids)):
                        continue
                    key = piece.slot_ids
                    if key in seen:
                        continue
                    seen.add(key)
                    sonnet_jobs.append(
                        LabJob(
                            job_id=f"pass3safe:{piece.batch_id}:{PASS3_PREMIUM}",
                            pass_name="pass3",
                            batch=piece,
                            model_id=PASS3_PREMIUM,
                            role="selective_premium_review",
                            research_goal=(
                                "Premium theoretical review. Challenge weak derivations, correct unsound equations, "
                                "and insist on citable sources. Do not invent undocumented vendor formulas. "
                                "If UNRESOLVED, leave it explicitly unresolved."
                            ),
                        )
                    )
            if max_sonnet_jobs is not None:
                sonnet_jobs = sonnet_jobs[: max(0, int(max_sonnet_jobs))]
            jobs.extend(sonnet_jobs)
        return jobs

    def estimate_jobs(self, jobs: list[LabJob]) -> Decimal:
        total = Decimal("0")
        for job in jobs:
            model = self.catalog.get(job.model_id)
            budget = job.batch.token_budget
            reserve_out = int(budget.get("max_tokens") or budget.get("output") or 8000)
            reserve_reason = 0
            if model.internal_reasoning_usd_per_1m is not None and "google/gemini" not in job.model_id:
                reserve_reason = int(budget.get("reasoning") or 0)
            total += model.estimate_cost_usd(
                int(budget.get("input", 4000)),
                reserve_out,
                reserve_reason,
            )
        return total

    def run_job(self, job: LabJob) -> JobResult:
        if job.job_id in self.completed_ids():
            existing = next(item for item in self.results if item.job_id == job.job_id)
            return existing
        model = self.catalog.get(job.model_id)
        budget = job.batch.token_budget
        max_tokens = int(budget.get("max_tokens") or budget.get("output") or 8000)
        # Conservative reservation: budgeted input + max_tokens output (and IR if priced).
        reserve_out = max_tokens
        reserve_reason = 0
        if model.internal_reasoning_usd_per_1m is not None and "google/gemini" not in job.model_id:
            reserve_reason = int(budget.get("reasoning") or 0)
        extra = extra_for_model(job.model_id, max_tokens)
        messages = build_messages(
            job.batch,
            research_goal=job.research_goal,
            pass_name=job.pass_name,
        )
        spent = self.budget.snapshot()["spent_usd"]
        worst = model.estimate_cost_usd(int(budget.get("input", 5000)), reserve_out, reserve_reason)
        # Soft stop for premium / expensive models; never breach the hard cap.
        expensive = job.model_id in {PASS3_PREMIUM, "google/gemini-2.5-flash", "openai/gpt-5-mini"}
        if expensive and spent + worst > SOFT_STOP_USD and job.role == "selective_premium_review":
            return JobResult(
                job_id=job.job_id,
                pass_name=job.pass_name,
                batch_id=job.batch.batch_id,
                model_id=job.model_id,
                cached=False,
                paid=False,
                tokens={},
                actual_usd="0",
                fingerprint="",
                consultation_id="",
                parsed_slots=0,
                expected_slots=job.batch.size,
                error="skipped_soft_stop",
            )
        try:
            result = self.client.complete(
                model=model,
                messages=messages,
                input_tokens=int(budget.get("input", 5000)),
                output_tokens=reserve_out,
                reasoning_tokens=reserve_reason,
                purpose=f"{job.pass_name}:{job.role}:{job.batch.batch_id}",
                execute_paid=True,
                dry_run=False,
                extra=extra,
            )
        except BudgetExceededError as exc:
            return JobResult(
                job_id=job.job_id,
                pass_name=job.pass_name,
                batch_id=job.batch.batch_id,
                model_id=job.model_id,
                cached=False,
                paid=False,
                tokens={},
                actual_usd="0",
                fingerprint="",
                consultation_id="",
                parsed_slots=0,
                expected_slots=job.batch.size,
                error=f"budget_exceeded:{exc}",
            )
        except Exception as exc:
            return JobResult(
                job_id=job.job_id,
                pass_name=job.pass_name,
                batch_id=job.batch.batch_id,
                model_id=job.model_id,
                cached=False,
                paid=False,
                tokens={},
                actual_usd="0",
                fingerprint="",
                consultation_id="",
                parsed_slots=0,
                expected_slots=job.batch.size,
                error=redact_secrets(f"{type(exc).__name__}: {exc}")[:500],
            )

        text = extract_assistant_text(result.response if isinstance(result.response, dict) else None)
        parsed = parse_slot_payloads(text)
        finish_reason = None
        if isinstance(result.response, dict):
            choices = result.response.get("choices") or []
            if choices and isinstance(choices[0], dict):
                finish_reason = choices[0].get("finish_reason") or choices[0].get("native_finish_reason")
        utc, rome = _now_pair()
        consultation_id = f"{job.pass_name}__{job.batch.batch_id}__{job.model_id.replace('/', '_')}__{result.fingerprint[:16]}"
        record = ConsultationRecord(
            consultation_id=consultation_id,
            batch_id=job.batch.batch_id,
            slot_ids=list(job.batch.slot_ids),
            model_id=job.model_id,
            model_name=model.name,
            consulted_at_utc=utc,
            consulted_at_europe_rome=rome,
            prompt=messages,
            raw_response={
                "assistant_text": text,
                "parsed_slots": parsed,
                "provider_response_id": (result.response or {}).get("id") if isinstance(result.response, dict) else None,
                "provider_usage": (result.response or {}).get("usage") if isinstance(result.response, dict) else None,
            },
            tokens=dict(result.tokens or {}),
            actual_cost_usd=format(result.actual_usd, "f"),
            cache_fingerprint=result.fingerprint,
            alternative_formulas=[],
            divergences=[],
            scientific_resolution_rationale="",
            grok_corrections=[],
            dry_run=result.dry_run,
        )
        self.science.write_consultation(record)
        # Also keep a run-local copy.
        local = self.root / "consultations" / consultation_filename(consultation_id)
        local.parent.mkdir(parents=True, exist_ok=True)
        local.write_text(
            json.dumps(record.to_sanitized_dict(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        job_result = JobResult(
            job_id=job.job_id,
            pass_name=job.pass_name,
            batch_id=job.batch.batch_id,
            model_id=job.model_id,
            cached=result.cached,
            paid=result.paid,
            tokens=dict(result.tokens or {}),
            actual_usd=format(result.actual_usd, "f"),
            fingerprint=result.fingerprint,
            consultation_id=consultation_id,
            parsed_slots=len(parsed),
            expected_slots=job.batch.size,
            error=None,
            finish_reason=finish_reason,
        )
        with self.lock:
            self.results = [item for item in self.results if item.job_id != job.job_id]
            self.results.append(job_result)
            self._save_state()
        return job_result


def _log_result(lab: LabRun, job: LabJob, result: JobResult) -> None:
    spent = lab.snapshot_spend()
    status = "ERROR" if result.error else ("CACHE" if result.cached else "PAID")
    print(
        f"[{status}] spent=${spent} {job.pass_name} {job.model_id} "
        f"{job.batch.batch_id} slots={result.parsed_slots}/{result.expected_slots} "
        f"finish={result.finish_reason or '-'} "
        f"tok={result.tokens or {}} usd={result.actual_usd} {result.error or ''}".strip(),
        flush=True,
    )


def run_jobs_serial(lab: LabRun, jobs: list[LabJob]) -> list[JobResult]:
    out: list[JobResult] = []
    for job in jobs:
        if job.job_id in lab.completed_ids():
            continue
        result = lab.run_job(job)
        out.append(result)
        _log_result(lab, job, result)
        if result.error and str(result.error).startswith("budget_exceeded"):
            print("HARD CAP reached — stopping this wave.", flush=True)
            break
    return out


def run_jobs_parallel(lab: LabRun, jobs: list[LabJob], *, max_workers: int = 3) -> list[JobResult]:
    from concurrent.futures import ThreadPoolExecutor, as_completed

    pending = [job for job in jobs if job.job_id not in lab.completed_ids()]
    if not pending:
        return []
    out: list[JobResult] = []
    # Submit in order; process completions as they finish.
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        future_map = {pool.submit(lab.run_job, job): job for job in pending}
        for future in as_completed(future_map):
            job = future_map[future]
            result = future.result()
            out.append(result)
            _log_result(lab, job, result)
            if result.error and str(result.error).startswith("budget_exceeded"):
                print("HARD CAP reached — not scheduling further work in this wave.", flush=True)
    return out

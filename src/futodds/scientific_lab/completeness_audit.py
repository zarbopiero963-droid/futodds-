"""Audit cached consultations for truncation and incomplete slot cards."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from futodds.scientific_lab.batching import Batch, BatchPlan, Slot, _chunk, slot_sort_key
from futodds.scientific_lab.parsing import parse_slot_payloads
from futodds.scientific_lab.runner import extract_assistant_text

MANDATORY = ("slot_id", "formula_name", "formula_class", "equation_latex")
DEPTH = (
    "derivation_latex",
    "variables",
    "statistical_assumptions",
    "theoretical_algorithm_steps",
    "numeric_examples",
    "sources",
)


def _looks_cut_off(text: str) -> bool:
    """True when a string looks mid-token truncated, not a normal LaTeX line break."""
    value = text.strip()
    if not value:
        return True
    unfinished = tuple("\\" + name for name in ("text", "mathrm", "begin", "frac"))
    if value.endswith(unfinished) or value.endswith("{") or value.endswith("\\" + "n"):
        return True
    trailing = 0
    i = len(value)
    while i > 0 and value[i - 1] == "\\":
        trailing += 1
        i -= 1
    return trailing % 2 == 1


def _nonempty(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip()) and not _looks_cut_off(value)
    if isinstance(value, (list, dict)):
        return len(value) > 0
    return True


def slot_card_is_complete(card: dict[str, Any], *, unresolved: bool = False) -> bool:
    if not card or not card.get("slot_id"):
        return False
    formula_class = str(card.get("formula_class") or "")
    if unresolved or formula_class == "STILL_UNRESOLVED":
        # Honest UNRESOLVED cards may lack a closed-form equation.
        return bool(card.get("formula_class")) and (
            bool(card.get("open_questions") or card.get("limitations") or card.get("sources") or card.get("equation_latex"))
        )
    if any(not _nonempty(card.get(name)) for name in ("slot_id", "formula_name", "formula_class", "equation_latex")):
        return False
    depth = sum(1 for name in DEPTH if _nonempty(card.get(name)))
    return depth >= 4


@dataclass
class BatchAudit:
    source: str
    model_id: str
    finish_reason: str | None
    at_cap: bool
    max_tokens: int
    completion_tokens: int
    reasoning_tokens: int
    requested: list[str]
    complete_ids: list[str]
    incomplete_ids: list[str]
    fingerprint: str
    cost_usd: str


def audit_cache_objects(cache_root: Path, slots_by_id: dict[str, Slot]) -> list[BatchAudit]:
    rows: list[BatchAudit] = []
    for path in sorted(cache_root.rglob("*.json")):
        if "/objects/" not in str(path):
            continue
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if "response" not in doc:
            continue
        resp = doc.get("response") or {}
        choices = resp.get("choices") or []
        fr = None
        if choices and isinstance(choices[0], dict):
            fr = choices[0].get("finish_reason") or choices[0].get("native_finish_reason")
        usage = resp.get("usage") or {}
        details = usage.get("completion_tokens_details") or {}
        completion = int(usage.get("completion_tokens") or (doc.get("tokens") or {}).get("output") or 0)
        reasoning = int(usage.get("reasoning_tokens") or details.get("reasoning_tokens") or (doc.get("tokens") or {}).get("reasoning") or 0)
        extra = doc.get("extra") or {}
        max_tokens = int(extra.get("max_tokens") or 0)
        req_ids: list[str] = []
        for message in doc.get("messages") or []:
            if message.get("role") != "user":
                continue
            try:
                payload = json.loads(message.get("content") or "")
            except json.JSONDecodeError:
                continue
            req_ids = [str(s.get("slot_id")) for s in (payload.get("slots") or []) if s.get("slot_id")]
        text = extract_assistant_text(resp)
        cards = {str(c.get("slot_id")): c for c in parse_slot_payloads(text)}
        complete: list[str] = []
        incomplete: list[str] = []
        for sid in req_ids:
            slot = slots_by_id.get(sid)
            unresolved = bool(slot and slot.is_unresolved)
            if slot_card_is_complete(cards.get(sid) or {}, unresolved=unresolved):
                complete.append(sid)
            else:
                incomplete.append(sid)
        rows.append(
            BatchAudit(
                source=str(path),
                model_id=str(doc.get("model_id") or ""),
                finish_reason=fr,
                at_cap=bool(max_tokens and completion >= max_tokens),
                max_tokens=max_tokens,
                completion_tokens=completion,
                reasoning_tokens=reasoning,
                requested=req_ids,
                complete_ids=complete,
                incomplete_ids=incomplete,
                fingerprint=str(doc.get("fingerprint") or ""),
                cost_usd=str(doc.get("cost_usd") or "0"),
            )
        )
    return rows


def coverage_from_audits(audits: list[BatchAudit], all_slots: list[Slot]) -> dict[str, Any]:
    complete: dict[str, str] = {}
    incomplete: set[str] = set()
    requested: set[str] = set()
    for audit in audits:
        requested.update(audit.requested)
        for sid in audit.complete_ids:
            complete[sid] = audit.fingerprint
        incomplete.update(audit.incomplete_ids)
    # A later complete card wins over an earlier incomplete one.
    still_incomplete = {sid for sid in incomplete if sid not in complete}
    never = [slot.slot_id for slot in all_slots if slot.slot_id not in requested and slot.slot_id not in complete]
    return {
        "complete_ids": sorted(complete),
        "incomplete_ids": sorted(still_incomplete),
        "never_requested_ids": never,
        "n_complete": len(complete),
        "n_incomplete": len(still_incomplete),
        "n_never": len(never),
        "n_total": len(all_slots),
    }


def make_fix_batches(slots_by_id: dict[str, Slot], slot_ids: list[str], *, max_size: int = 2) -> list[Batch]:
    # Group by (family, category, unresolved) then chunk small.
    groups: dict[tuple[str, str, bool], list[Slot]] = {}
    for sid in slot_ids:
        slot = slots_by_id[sid]
        groups.setdefault((slot.family, slot.category, slot.is_unresolved), []).append(slot)
    batches: list[Batch] = []
    for key in sorted(groups, key=lambda k: (k[0], k[1], k[2])):
        members = groups[key]
        members.sort(key=lambda s: slot_sort_key(s.slot_id))
        family, category, unresolved = key
        kind = "unresolved_batch" if unresolved else (
            "engine_batch" if family == "PROBABILISTIC_ENGINE" else (
                "scientific_batch" if family == "SCIENTIFIC_COMPONENT" else "standard_batch"
            )
        )
        for i, chunk in enumerate(_chunk(members, max_size), start=1):
            ids = "-".join(s.slot_id for s in chunk)
            batches.append(
                Batch(
                    batch_id=f"fix:{kind}:{ids}",
                    kind=kind,
                    family=family,
                    category=category,
                    slots=tuple(chunk),
                    token_budget={"input": 3500, "output": 14000, "reasoning": 0, "max_tokens": 16000},
                )
            )
    return batches

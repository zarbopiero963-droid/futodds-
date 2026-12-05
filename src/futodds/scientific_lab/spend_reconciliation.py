"""Reconcile the local BudgetGuard ledger with OpenRouter generation records.

Independent cross-check for t454u/t455u. Never prints or writes API keys.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any

from futodds.scientific_lab.client import redact_secrets
from futodds.scientific_lab.documentation import consultation_filename
from futodds.scientific_lab.runner import extract_assistant_text

GENERATION_URL = "https://openrouter.ai/api/v1/generation"
COST_TOLERANCE = Decimal("0.00000050")  # half a microdollar
TOKEN_TOLERANCE = 0


def _dec(value: Any) -> Decimal:
    if value is None or value == "":
        return Decimal("0")
    return Decimal(str(value))


def _finish_reason(response: dict[str, Any] | None) -> str | None:
    if not response:
        return None
    choices = response.get("choices") or []
    if choices and isinstance(choices[0], dict):
        return choices[0].get("finish_reason") or choices[0].get("native_finish_reason")
    return None


def _requested_slot_ids(messages: list[dict[str, Any]] | None) -> list[str]:
    ids: list[str] = []
    for message in messages or []:
        if message.get("role") != "user":
            continue
        try:
            payload = json.loads(message.get("content") or "")
        except json.JSONDecodeError:
            continue
        ids = [str(s.get("slot_id")) for s in (payload.get("slots") or []) if s.get("slot_id")]
    return ids


@dataclass
class RequestRow:
    generation_id: str
    fingerprint: str
    model_id: str
    cached_at: str | None
    pass_name: str | None
    job_id: str | None
    consultation_id: str | None
    batch_id: str | None
    slot_ids: list[str]
    local_finish_reason: str | None
    local_input_tokens: int
    local_output_tokens: int
    local_reasoning_tokens: int
    local_cost_usd: str
    or_finish_reason: str | None = None
    or_input_tokens: int | None = None
    or_output_tokens: int | None = None
    or_reasoning_tokens: int | None = None
    or_cost_usd: str | None = None
    or_usage_usd: str | None = None
    or_fetched: bool = False
    or_error: str | None = None
    reworked: bool = False
    truncated: bool = False
    complete_local: bool | None = None
    mismatches: list[str] = field(default_factory=list)
    evidence_cache_path: str = ""
    card_paths: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _tokens_from_cache(doc: dict[str, Any]) -> tuple[int, int, int]:
    tokens = doc.get("tokens") or {}
    usage = (doc.get("response") or {}).get("usage") or {}
    details = usage.get("completion_tokens_details") or {}
    inp = int(tokens.get("input") or usage.get("prompt_tokens") or 0)
    out = int(tokens.get("output") or usage.get("completion_tokens") or 0)
    reason = int(
        tokens.get("reasoning")
        or usage.get("reasoning_tokens")
        or details.get("reasoning_tokens")
        or 0
    )
    return inp, out, reason


def collect_local_rows(
    cache_root: Path,
    *,
    run_state: dict[str, Any] | None = None,
    consultations_root: Path | None = None,
) -> list[RequestRow]:
    """Build one row per cached paid (or recorded) generation."""
    by_fp: dict[str, dict[str, Any]] = {}
    for item in (run_state or {}).get("results") or []:
        fp = str(item.get("fingerprint") or "")
        if fp:
            by_fp[fp] = item

    consult_by_fp: dict[str, dict[str, Any]] = {}
    if consultations_root and consultations_root.exists():
        for path in consultations_root.glob("*.json"):
            try:
                rec = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            fp = str(rec.get("cache_fingerprint") or "")
            if fp:
                consult_by_fp[fp] = rec

    # Track slots requested more than once (original + repair = reworked).
    slot_hits: dict[str, int] = defaultdict(int)
    prelim: list[RequestRow] = []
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
        gid = str(resp.get("id") or "")
        fp = str(doc.get("fingerprint") or "")
        slots = _requested_slot_ids(doc.get("messages"))
        for sid in slots:
            slot_hits[sid] += 1
        inp, out, reason = _tokens_from_cache(doc)
        usage = resp.get("usage") or {}
        local_cost = doc.get("cost_usd")
        if local_cost is None:
            local_cost = usage.get("cost") or 0
        fr = _finish_reason(resp)
        state = by_fp.get(fp) or {}
        consult = consult_by_fp.get(fp) or {}
        max_tokens = int((doc.get("extra") or {}).get("max_tokens") or 0)
        truncated = bool(fr == "length" or (max_tokens and out >= max_tokens))
        prelim.append(
            RequestRow(
                generation_id=gid,
                fingerprint=fp,
                model_id=str(doc.get("model_id") or state.get("model_id") or ""),
                cached_at=str(doc.get("cached_at") or "") or None,
                pass_name=state.get("pass_name"),
                job_id=state.get("job_id"),
                consultation_id=consult.get("consultation_id") or state.get("consultation_id"),
                batch_id=state.get("batch_id") or consult.get("batch_id"),
                slot_ids=slots,
                local_finish_reason=fr,
                local_input_tokens=inp,
                local_output_tokens=out,
                local_reasoning_tokens=reason,
                local_cost_usd=format(_dec(local_cost), "f"),
                reworked=False,  # filled below
                truncated=truncated,
                complete_local=None if not state else (
                    not state.get("error")
                    and int(state.get("parsed_slots") or 0) >= int(state.get("expected_slots") or 0)
                    and not truncated
                ),
                evidence_cache_path=str(path),
                card_paths=[
                    f"docs/science/formulas/{sid}.md" if True else ""
                    for sid in slots
                ],
            )
        )

    # Reworked: Pass 1 repair-wave jobs, or truncated requests whose slots were retried.
    for row in prelim:
        retried = any(slot_hits[sid] > 1 for sid in row.slot_ids)
        row.reworked = (row.pass_name or "") == "pass1fix" or (row.truncated and retried)
    return prelim


def fetch_generation(generation_id: str, api_key: str, *, timeout_s: int = 30) -> dict[str, Any]:
    if not generation_id or not generation_id.startswith("gen-"):
        raise ValueError("missing or invalid generation id")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY is not set")
    url = f"{GENERATION_URL}?{urllib.parse.urlencode({'id': generation_id})}"
    request = urllib.request.Request(
        url,
        method="GET",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_s) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(redact_secrets(f"HTTP {exc.code}: {body}")) from exc
    return payload.get("data") or payload


def apply_openrouter_record(row: RequestRow, data: dict[str, Any]) -> None:
    row.or_fetched = True
    row.or_error = None
    row.or_finish_reason = data.get("finish_reason") or data.get("native_finish_reason")
    row.or_input_tokens = int(data.get("native_tokens_prompt") or data.get("tokens_prompt") or 0)
    # Completion may include reasoning; prefer native completion + reasoning split.
    native_completion = data.get("native_tokens_completion")
    native_reasoning = data.get("native_tokens_reasoning")
    if native_completion is not None:
        row.or_output_tokens = int(native_completion)
    else:
        row.or_output_tokens = int(data.get("tokens_completion") or 0)
    row.or_reasoning_tokens = int(native_reasoning or 0)
    cost = data.get("total_cost")
    if cost is None:
        cost = data.get("usage")
    row.or_cost_usd = format(_dec(cost), "f")
    if data.get("usage") is not None:
        row.or_usage_usd = format(_dec(data.get("usage")), "f")
    _flag_mismatches(row)


def _flag_mismatches(row: RequestRow) -> None:
    flags: list[str] = []
    if not row.generation_id:
        flags.append("missing_generation_id")
    if row.or_error:
        flags.append("openrouter_fetch_error")
        row.mismatches = flags
        return
    if not row.or_fetched:
        row.mismatches = flags
        return
    if row.or_input_tokens is not None and abs(row.or_input_tokens - row.local_input_tokens) > TOKEN_TOLERANCE:
        flags.append(
            f"input_tokens local={row.local_input_tokens} openrouter={row.or_input_tokens}"
        )
    # Local "output" is usually completion_tokens, which may already include
    # reasoning on some providers. Compare against completion, and if that
    # fails, against completion+reasoning.
    if row.or_output_tokens is not None:
        or_out = row.or_output_tokens
        or_out_plus = or_out + int(row.or_reasoning_tokens or 0)
        if (
            abs(or_out - row.local_output_tokens) > TOKEN_TOLERANCE
            and abs(or_out_plus - row.local_output_tokens) > TOKEN_TOLERANCE
        ):
            flags.append(
                f"output_tokens local={row.local_output_tokens} "
                f"openrouter_completion={or_out} openrouter_reasoning={row.or_reasoning_tokens}"
            )
    if row.or_reasoning_tokens is not None and abs(int(row.or_reasoning_tokens) - row.local_reasoning_tokens) > TOKEN_TOLERANCE:
        # Only flag when local recorded a different explicit reasoning count and
        # the outputs also don't already absorb the difference.
        if row.local_reasoning_tokens or int(row.or_reasoning_tokens or 0):
            if abs(int(row.or_reasoning_tokens) - row.local_reasoning_tokens) > TOKEN_TOLERANCE:
                flags.append(
                    f"reasoning_tokens local={row.local_reasoning_tokens} openrouter={row.or_reasoning_tokens}"
                )
    if row.or_cost_usd is not None:
        delta = abs(_dec(row.or_cost_usd) - _dec(row.local_cost_usd))
        if delta > COST_TOLERANCE:
            flags.append(
                f"cost_usd local={row.local_cost_usd} openrouter={row.or_cost_usd} delta={format(delta, 'f')}"
            )
    if row.or_finish_reason and row.local_finish_reason and row.or_finish_reason != row.local_finish_reason:
        flags.append(
            f"finish_reason local={row.local_finish_reason} openrouter={row.or_finish_reason}"
        )
    if row.or_finish_reason == "length" or row.local_finish_reason == "length":
        if "truncated" not in flags:
            flags.append("truncated")
    row.mismatches = flags


def enrich_from_openrouter(
    rows: list[RequestRow],
    api_key: str,
    *,
    pause_s: float = 0.15,
    max_retries: int = 3,
) -> list[RequestRow]:
    """Fetch official generation metadata. Caller must not log the API key."""
    for row in rows:
        if not row.generation_id:
            row.or_error = "missing_generation_id"
            _flag_mismatches(row)
            continue
        last_err = None
        for attempt in range(max_retries):
            try:
                data = fetch_generation(row.generation_id, api_key)
                apply_openrouter_record(row, data)
                last_err = None
                break
            except Exception as exc:  # noqa: BLE001 — record and continue
                last_err = redact_secrets(str(exc))[:400]
                time.sleep(min(2 ** attempt, 8))
        if last_err:
            row.or_fetched = False
            row.or_error = last_err
            _flag_mismatches(row)
        if pause_s:
            time.sleep(pause_s)
    return rows


def summarize(rows: list[RequestRow]) -> dict[str, Any]:
    local_total = sum((_dec(r.local_cost_usd) for r in rows), Decimal("0"))
    or_rows = [r for r in rows if r.or_fetched and r.or_cost_usd is not None]
    or_total = sum((_dec(r.or_cost_usd) for r in or_rows), Decimal("0"))
    by_model_local: dict[str, dict[str, Any]] = {}
    by_model_or: dict[str, dict[str, Any]] = {}
    for row in rows:
        bucket = by_model_local.setdefault(
            row.model_id,
            {
                "requests": 0,
                "input_tokens": 0,
                "output_tokens": 0,
                "reasoning_tokens": 0,
                "usd": Decimal("0"),
                "truncated": 0,
                "reworked": 0,
                "complete": 0,
            },
        )
        bucket["requests"] += 1
        bucket["input_tokens"] += row.local_input_tokens
        bucket["output_tokens"] += row.local_output_tokens
        bucket["reasoning_tokens"] += row.local_reasoning_tokens
        bucket["usd"] += _dec(row.local_cost_usd)
        if row.truncated:
            bucket["truncated"] += 1
        if row.reworked:
            bucket["reworked"] += 1
        if row.complete_local:
            bucket["complete"] += 1
        if row.or_fetched and row.or_cost_usd is not None:
            ob = by_model_or.setdefault(
                row.model_id,
                {
                    "requests": 0,
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "reasoning_tokens": 0,
                    "usd": Decimal("0"),
                },
            )
            ob["requests"] += 1
            ob["input_tokens"] += int(row.or_input_tokens or 0)
            ob["output_tokens"] += int(row.or_output_tokens or 0)
            ob["reasoning_tokens"] += int(row.or_reasoning_tokens or 0)
            ob["usd"] += _dec(row.or_cost_usd)

    def _fmt_model(src: dict[str, dict[str, Any]]) -> dict[str, Any]:
        out = {}
        for mid, bucket in src.items():
            item = dict(bucket)
            item["usd"] = format(item["usd"], "f")
            out[mid] = item
        return out

    mismatched = [r for r in rows if r.mismatches]
    missing_gid = [r for r in rows if not r.generation_id]
    fetch_errors = [r for r in rows if r.or_error]
    return {
        "n_local_requests": len(rows),
        "n_openrouter_fetched": len(or_rows),
        "n_missing_generation_id": len(missing_gid),
        "n_fetch_errors": len(fetch_errors),
        "n_mismatched_requests": len(mismatched),
        "n_truncated_local": sum(1 for r in rows if r.truncated),
        "n_reworked_local": sum(1 for r in rows if r.reworked),
        "n_complete_local": sum(1 for r in rows if r.complete_local),
        "local_total_usd": format(local_total, "f"),
        "openrouter_total_usd": format(or_total, "f"),
        "delta_usd": format(or_total - local_total, "f") if or_rows else None,
        "reconciled": len(mismatched) == 0 and len(or_rows) == len(rows) and len(rows) > 0,
        "by_model_local": _fmt_model(by_model_local),
        "by_model_openrouter": _fmt_model(by_model_or),
        "mismatched_generation_ids": [r.generation_id for r in mismatched],
        "fetch_error_generation_ids": [r.generation_id for r in fetch_errors],
    }


def write_reconciliation(
    rows: list[RequestRow],
    summary: dict[str, Any],
    dest_dir: Path,
    *,
    ledger_spent_usd: str,
    hard_cap_usd: str = "5.00",
    generated_at_europe_rome: str,
) -> tuple[Path, Path]:
    dest_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at_europe_rome": generated_at_europe_rome,
        "hard_cap_usd": hard_cap_usd,
        "local_ledger_spent_usd": ledger_spent_usd,
        "summary": summary,
        "requests": [r.to_dict() for r in rows],
    }
    json_path = dest_dir / "SPEND_RECONCILIATION.json"
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = [
        "# OpenRouter spend reconciliation",
        "",
        f"Generated: {generated_at_europe_rome} (Europe/Rome).",
        "",
        "This table matches the **local BudgetGuard request ledger** against **OpenRouter-recorded usage**",
        "for each generation id (`GET /api/v1/generation?id=...`). Multi-AI agreement is never a mathematical proof;",
        "this file only reconciles *spend and token accounting*.",
        "",
        "## Totals",
        "",
        f"- Hard cap: ${hard_cap_usd}",
        f"- Local ledger spent: ${ledger_spent_usd}",
        f"- Sum of local per-request costs: ${summary['local_total_usd']}",
        f"- Sum of OpenRouter-recorded costs (fetched {summary['n_openrouter_fetched']}/{summary['n_local_requests']}): ${summary['openrouter_total_usd']}",
        f"- Delta (OpenRouter − local sum): {summary['delta_usd']}",
        f"- Mismatched requests: **{summary['n_mismatched_requests']}**",
        f"- Truncated local responses (`finish_reason=length` or output at max_tokens): {summary['n_truncated_local']}",
        f"- Reworked responses (Pass 1 repair wave or retried truncated slots): {summary['n_reworked_local']}",
        f"- Locally complete responses: {summary['n_complete_local']}",
        f"- Missing generation ids: {summary['n_missing_generation_id']}",
        f"- OpenRouter fetch errors: {summary['n_fetch_errors']}",
        f"- Fully reconciled: {'YES' if summary['reconciled'] else 'NO'}",
        "",
        "## Cost per model (local vs OpenRouter)",
        "",
        "| Model | Local req | Local in/out/reason | Local USD | OR req | OR in/out/reason | OR USD |",
        "|---|---:|---|---:|---:|---|---:|",
    ]
    models = sorted(set(summary["by_model_local"]) | set(summary["by_model_openrouter"]))
    for mid in models:
        loc = summary["by_model_local"].get(mid) or {}
        ore = summary["by_model_openrouter"].get(mid) or {}
        loc_tok = f"{loc.get('input_tokens', 0)} / {loc.get('output_tokens', 0)} / {loc.get('reasoning_tokens', 0)}"
        or_tok = (
            f"{ore.get('input_tokens', 0)} / {ore.get('output_tokens', 0)} / {ore.get('reasoning_tokens', 0)}"
            if ore
            else "—"
        )
        lines.append(
            f"| `{mid}` | {loc.get('requests', 0)} | {loc_tok} | {loc.get('usd', '0')} | "
            f"{ore.get('requests', 0) if ore else 0} | {or_tok} | {ore.get('usd', '—') if ore else '—'} |"
        )
    lines += [
        "",
        "## Per-request comparison",
        "",
        "Each row links the OpenRouter generation id to the local cache fingerprint,",
        "consultation record, and scientific card paths (once published on GitHub).",
        "",
        "| Generation id | Model | Pass | Slots | Finish (local/OR) | Local tokens in/out/reason | OR tokens in/out/reason | Local USD | OR USD | Flags | Evidence |",
        "|---|---|---|---|---|---|---|---:|---:|---|---|",
    ]
    for row in rows:
        flags = ", ".join(row.mismatches) if row.mismatches else (row.or_error or "OK")
        if not row.or_fetched and not row.or_error:
            flags = "pending_fetch"
        slots = ", ".join(row.slot_ids) or "—"
        or_tok = (
            f"{row.or_input_tokens} / {row.or_output_tokens} / {row.or_reasoning_tokens}"
            if row.or_fetched
            else "—"
        )
        ev = []
        if row.consultation_id:
            ev.append(f"../openrouter_consultations/{consultation_filename(row.consultation_id)}")
        ev.append(f"fp `{row.fingerprint[:16]}`")
        if row.card_paths:
            ev.append("; ".join(row.card_paths[:4]))
        gid = row.generation_id or "MISSING"
        lines.append(
            f"| `{gid}` | `{row.model_id}` | {row.pass_name or '—'} | {slots} | "
            f"{row.local_finish_reason or '—'} / {row.or_finish_reason or '—'} | "
            f"{row.local_input_tokens} / {row.local_output_tokens} / {row.local_reasoning_tokens} | "
            f"{or_tok} | {row.local_cost_usd} | {row.or_cost_usd or '—'} | {flags} | {'; '.join(ev)} |"
        )

    if summary["n_mismatched_requests"]:
        lines += ["", "## Explicit mismatches", ""]
        for row in rows:
            if not row.mismatches:
                continue
            lines.append(
                f"- `{row.generation_id or 'MISSING'}` (`{row.model_id}`, pass {row.pass_name or '—'}, "
                f"slots {', '.join(row.slot_ids) or '—'}): {'; '.join(row.mismatches)}"
            )
    else:
        lines += ["", "## Explicit mismatches", "", "None flagged at the configured tolerances ",
                  f"(cost ±${format(COST_TOLERANCE, 'f')}, tokens exact).", ""]

    lines += [
        "",
        "## Method",
        "",
        "- Local cost is the `usage.cost` value committed by BudgetGuard (or the conservative live-price fallback if OpenRouter omitted cost).",
        "- OpenRouter cost is `total_cost` (fallback `usage`) from `GET /api/v1/generation?id={generation_id}`.",
        "- Truncated means local `finish_reason=length` or completion tokens at the requested `max_tokens` cap.",
        "- Reworked means a Pass 1 repair-wave request, or a truncated request whose slots were paid again after the completeness audit.",
        "- Complete cached cards were not re-billed; repair jobs used a different fingerprint (reasoning disabled, smaller batches).",
        "- A fully reconciled file requires a successful OpenRouter fetch for every local generation id and zero mismatches.",
        "",
    ]
    md_path = dest_dir / "SPEND_RECONCILIATION.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return md_path, json_path

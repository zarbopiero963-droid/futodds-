"""Robust extraction of theoretical slot cards from consultant JSON."""

from __future__ import annotations

import json
import re
from typing import Any


def unwrap_markdown_fence(text: str) -> str:
    value = (text or "").strip()
    if value.startswith("```"):
        value = re.sub(r"^```(?:json|JSON)?\s*", "", value, count=1)
        value = re.sub(r"\s*```$", "", value)
    return value.strip()


def repair_json_text(s: str) -> str:
    """Fix raw newlines and invalid LaTeX backslash escapes inside JSON strings."""
    out: list[str] = []
    in_str = False
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if not in_str:
            if ch == '"':
                in_str = True
            out.append(ch)
            i += 1
            continue
        if ch == '"':
            in_str = False
            out.append(ch)
            i += 1
            continue
        if ch == "\\":
            nxt = s[i + 1] if i + 1 < n else ""
            if nxt and nxt in '"\\/bfnrt':
                out.append("\\")
                out.append(nxt)
                i += 2
                continue
            if nxt == "u" and i + 5 < n and all(c in "0123456789abcdefABCDEF" for c in s[i + 2 : i + 6]):
                out.append(s[i : i + 6])
                i += 6
                continue
            out.append("\\")
            out.append("\\")
            i += 1
            continue
        if ch == "\n":
            out.append("\\n")
            i += 1
            continue
        if ch == "\r":
            out.append("\\r")
            i += 1
            continue
        if ch == "\t":
            out.append("\\t")
            i += 1
            continue
        if ord(ch) < 32:
            out.append(f"\\u{ord(ch):04x}")
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def close_truncated_json(s: str) -> str:
    in_str = False
    escape = False
    stack: list[str] = []
    for ch in s:
        if in_str:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch in "{[":
            stack.append("}" if ch == "{" else "]")
        elif ch in "}]" and stack:
            stack.pop()
    out = s.rstrip()
    if in_str:
        out += '"'
    out = out.rstrip()
    if out.endswith(","):
        out = out[:-1]
    while stack:
        out += stack.pop()
    return out


def _as_slots(obj: Any) -> list[dict[str, Any]]:
    if isinstance(obj, dict) and isinstance(obj.get("slots"), list):
        return [row for row in obj["slots"] if isinstance(row, dict) and row.get("slot_id")]
    if isinstance(obj, list):
        return [row for row in obj if isinstance(row, dict) and row.get("slot_id")]
    if isinstance(obj, dict) and obj.get("slot_id"):
        return [obj]
    return []


def _try_load(text: str) -> list[dict[str, Any]]:
    try:
        return _as_slots(json.loads(text))
    except json.JSONDecodeError:
        return []


def extract_complete_objects(text: str) -> list[dict[str, Any]]:
    """Scan for individual complete JSON objects that look like slot cards."""
    found: list[dict[str, Any]] = []
    starts = [m.start() for m in re.finditer(r'\{\s*"slot_id"', text)]
    for start in starts:
        depth = 0
        in_str = False
        escape = False
        for i in range(start, len(text)):
            ch = text[i]
            if in_str:
                if escape:
                    escape = False
                elif ch == "\\":
                    escape = True
                elif ch == '"':
                    in_str = False
                continue
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    chunk = text[start : i + 1]
                    rows = _try_load(chunk) or _try_load(repair_json_text(chunk))
                    found.extend(rows)
                    break
    unique: dict[str, dict[str, Any]] = {}
    for row in found:
        unique.setdefault(str(row.get("slot_id")), row)
    return list(unique.values())


def fix_slot_id_quotes(s: str) -> str:
    """Repair omitted opening quotes: ``"slot_id": I46"`` or ``"slot_id": 106,``."""
    s = re.sub(r'("slot_id"\s*:\s*)([A-Za-z0-9_]+)(")', r'\1"\2"', s)
    s = re.sub(r'("slot_id"\s*:\s*)([A-Za-z0-9_]+)(?=[,}\s])', r'\1"\2"', s)
    return s


def drop_stray_backslashes(s: str) -> str:
    """Interpret or drop backslashes that appear outside JSON strings.

    Consultants often write ``\\n`` and ``\\"`` at structural positions.
    ``\\n``/``\\t``/``\\r`` become real whitespace; ``\\"`` becomes a quote.
    """
    out: list[str] = []
    in_str = False
    escape = False
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if in_str:
            out.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            i += 1
            continue
        if ch == '"':
            in_str = True
            out.append(ch)
            i += 1
            continue
        if ch == "\\":
            nxt = s[i + 1] if i + 1 < n else ""
            if nxt == "n":
                out.append("\n")
                i += 2
                continue
            if nxt == "t":
                out.append("\t")
                i += 2
                continue
            if nxt == "r":
                out.append("\r")
                i += 2
                continue
            if nxt == '"':
                out.append('"')
                i += 2
                continue
            if nxt == "\\":
                # leftover doubled slash at structural level: drop both, keep nothing
                i += 2
                continue
            if nxt == "/":
                out.append("/")
                i += 2
                continue
            # drop the stray backslash, keep the next character
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def insert_missing_commas(s: str) -> str:
    """Insert commas between adjacent JSON values/properties."""
    out: list[str] = []
    in_str = False
    escape = False
    last_sig = ""
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if in_str:
            out.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
                last_sig = '"'
            i += 1
            continue
        if ch == '"':
            if last_sig in {'"', "}", "]", "0"}:
                out.append(",")
            in_str = True
            out.append(ch)
            i += 1
            continue
        if ch in "{[":
            if last_sig in {'"', "}", "]", "0"}:
                out.append(",")
            out.append(ch)
            last_sig = ch
            i += 1
            continue
        if ch in "}]":
            out.append(ch)
            last_sig = ch
            i += 1
            continue
        if ch in ",:":
            out.append(ch)
            last_sig = ch
            i += 1
            continue
        if ch.isdigit() or (ch == "-" and i + 1 < n and s[i + 1].isdigit()):
            if last_sig in {'"', "}", "]", "0"}:
                out.append(",")
            out.append(ch)
            last_sig = "0"
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def _peek_nonspace(s: str, i: int) -> str:
    while i < len(s) and s[i].isspace():
        i += 1
    return s[i] if i < len(s) else ""


def insert_missing_closers(s: str) -> str:
    """Fix mismatched closers: typo ``]`` vs missing ``}`` before a real ``]``."""
    out: list[str] = []
    in_str = False
    escape = False
    stack: list[str] = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if in_str:
            out.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            i += 1
            continue
        if ch == '"':
            in_str = True
            out.append(ch)
            i += 1
            continue
        if ch in "{[":
            stack.append("}" if ch == "{" else "]")
            out.append(ch)
            i += 1
            continue
        if ch in "}]":
            if stack and ch != stack[-1]:
                nxt = _peek_nonspace(s, i + 1)
                # If the next token looks like another array element, the closer
                # is a typo ("]" written for "}"). Otherwise a closer is missing.
                if ch == "]" and stack[-1] == "}" and nxt == "{":
                    out.append("}")
                    stack.pop()
                    i += 1
                    continue
                out.append(stack.pop())
                continue  # reprocess the original closer
            if stack:
                stack.pop()
            out.append(ch)
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def quote_bare_prose(s: str) -> str:
    """Wrap unquoted prose that appears inside arrays (e.g. a mid-list Note)."""
    out: list[str] = []
    in_str = False
    escape = False
    stack: list[str] = []
    last_sig = ""
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if in_str:
            out.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
                last_sig = '"'
            i += 1
            continue
        if ch == '"':
            in_str = True
            out.append(ch)
            i += 1
            continue
        if ch in "{[":
            stack.append("}" if ch == "{" else "]")
            out.append(ch)
            last_sig = ch
            i += 1
            continue
        if ch in "}]":
            if stack:
                stack.pop()
            out.append(ch)
            last_sig = ch
            i += 1
            continue
        if ch in ",:":
            out.append(ch)
            last_sig = ch
            i += 1
            continue
        if ch.isspace():
            out.append(ch)
            i += 1
            continue
        if stack and stack[-1] == "]" and last_sig in {'"', "]", "}", ",", "["} and ch not in {",", "]", "}", "{", "[", ":"}:
            out.append('"')
            while i < n:
                c2 = s[i]
                if c2 == '"':
                    j = i + 1
                    while j < n and s[j].isspace():
                        j += 1
                    if j < n and s[j] in ",]":
                        i += 1
                        break
                    out.append('\\"')
                    i += 1
                    continue
                if c2 == "\n":
                    out.append("\\n")
                    i += 1
                    j = i
                    while j < n and s[j] in " \t":
                        j += 1
                    if j < n and s[j] in "]},\"":
                        break
                    continue
                if c2 == "\\":
                    out.append("\\\\")
                    i += 1
                    continue
                out.append(c2)
                i += 1
            out.append('"')
            last_sig = '"'
            continue
        out.append(ch)
        last_sig = ch
        i += 1
    return "".join(out)


_KNOWN_KEYS = (
    "slot_id",
    "formula_name",
    "formula_class",
    "equation_latex",
    "derivation_latex",
    "variables",
    "parameters",
    "statistical_assumptions",
    "theoretical_algorithm_steps",
    "required_data",
    "applicability_conditions",
    "edge_cases",
    "numeric_examples",
    "variants",
    "limitations",
    "sources",
    "dependencies",
    "prematch_live_applicability",
    "open_questions",
    "still_unresolved_rationale",
)


def skip_object_prose(s: str) -> str:
    """Drop unquoted commentary inside objects until the next known key or closer."""
    out: list[str] = []
    in_str = False
    escape = False
    stack: list[str] = []
    last_sig = ""
    i = 0
    n = len(s)
    known_re = re.compile(r'^\\s*"(' + "|".join(_KNOWN_KEYS) + r')"\s*:')
    while i < n:
        ch = s[i]
        if in_str:
            out.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
                last_sig = '"'
            i += 1
            continue
        if ch == '"':
            in_str = True
            out.append(ch)
            i += 1
            continue
        if ch in "{[":
            stack.append("}" if ch == "{" else "]")
            out.append(ch)
            last_sig = ch
            i += 1
            continue
        if ch in "}]":
            if stack:
                stack.pop()
            out.append(ch)
            last_sig = ch
            i += 1
            continue
        if ch in ",:":
            out.append(ch)
            last_sig = ch
            i += 1
            continue
        if ch.isspace():
            out.append(ch)
            i += 1
            continue
        if stack and stack[-1] == "}" and last_sig in {'"', ",", "{", "}", "]"} and ch not in {",", "}", "{", "[", "]", ":"}:
            # Skip until a known key, a closer, or end.
            while i < n:
                if s[i] in "}":
                    break
                if known_re.match(s[i:]):
                    break
                i += 1
            # If we skipped after a comma and next is a closer, drop the trailing comma already emitted.
            while out and out[-1].isspace():
                out.pop()
            if out and out[-1] == "," and (i >= n or s[i] == "}"):
                out.pop()
            continue
        out.append(ch)
        last_sig = ch
        i += 1
    return "".join(out)


def _read_json_string(s: str, i: int) -> tuple[str, int]:
    """Read a JSON string starting at ``i`` (the opening quote). Allows raw newlines."""
    if i >= len(s) or s[i] != '"':
        return "", i
    i += 1
    out: list[str] = []
    escape = False
    while i < len(s):
        ch = s[i]
        if escape:
            mapping = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", '"': '"', "\\": "\\", "/": "/"}
            out.append(mapping.get(ch, ch))
            escape = False
            i += 1
            continue
        if ch == "\\":
            escape = True
            i += 1
            continue
        if ch == '"':
            return "".join(out), i + 1
        out.append(ch)
        i += 1
    return "".join(out), i


def extract_slots_lenient(text: str) -> list[dict[str, Any]]:
    """Best-effort field extraction when the document is not valid JSON."""
    body = unwrap_markdown_fence(text or "")
    cards: list[dict[str, Any]] = []
    starts = [m.start() for m in re.finditer(r'"slot_id"\s*:', body)]
    for idx, start in enumerate(starts):
        end = starts[idx + 1] if idx + 1 < len(starts) else len(body)
        region = body[start:end]
        card: dict[str, Any] = {}
        # slot_id may lack an opening quote.
        mid = re.search(r'"slot_id"\s*:\s*"?([A-Za-z0-9_]+)"?', region)
        if mid:
            card["slot_id"] = mid.group(1)
        for key in _KNOWN_KEYS:
            if key == "slot_id":
                continue
            m = re.search(r'"' + key + r'"\s*:\s*', region)
            if not m:
                # sometimes written as \"key\"
                m = re.search(r'\\"' + key + r'\\"\s*:\s*', region)
                if not m:
                    continue
            i = m.end()
            while i < len(region) and region[i] in " \t\n\r\\":
                # skip whitespace and a single stray backslash before a quote/bracket
                if region[i] == "\\" and i + 1 < len(region) and region[i + 1] in '"[\n':
                    i += 1
                    continue
                if region[i] in " \t\n\r":
                    i += 1
                    continue
                break
            if i >= len(region):
                continue
            if region[i] == '"':
                value, _ = _read_json_string(region, i)
                if value:
                    card[key] = value
            elif region[i] == "[":
                depth = 0
                in_str = False
                escape = False
                j = i
                while j < len(region):
                    ch = region[j]
                    if in_str:
                        if escape:
                            escape = False
                        elif ch == "\\":
                            escape = True
                        elif ch == '"':
                            in_str = False
                        j += 1
                        continue
                    if ch == '"':
                        in_str = True
                    elif ch == "[":
                        depth += 1
                    elif ch == "]":
                        depth -= 1
                        if depth == 0:
                            chunk = region[i : j + 1]
                            parsed = _try_load_value(chunk)
                            if parsed is not None:
                                card[key] = parsed
                            else:
                                # fallback: collect quoted strings
                                strings = re.findall(r'"((?:[^"\\]|\\.)*)"', chunk)
                                if strings:
                                    card[key] = [json.loads(f'"{s}"') if "\\" in s else s for s in strings]
                            break
                    j += 1
        if card.get("slot_id"):
            cards.append(card)
    unique: dict[str, dict[str, Any]] = {}
    for row in cards:
        unique.setdefault(str(row.get("slot_id")), row)
    return list(unique.values())


def _try_load_value(chunk: str) -> Any | None:
    variants = [
        chunk,
        repair_json_text(chunk),
        drop_stray_backslashes(chunk),
        drop_stray_backslashes(repair_json_text(chunk)),
        close_truncated_json(repair_json_text(chunk)),
        close_truncated_json(drop_stray_backslashes(repair_json_text(chunk))),
    ]
    for candidate in variants:
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            continue
    return None


def _candidate_texts(text: str) -> list[str]:
    raw = unwrap_markdown_fence(text or "")
    if not raw:
        return []
    start = raw.find("{")
    if start == -1:
        start = raw.find("[")
    body = raw[start:] if start != -1 else raw
    quoted = fix_slot_id_quotes(body)
    repaired = repair_json_text(quoted)
    dropped = drop_stray_backslashes(repaired)
    prose = quote_bare_prose(dropped)
    skipped = skip_object_prose(prose)
    closed = insert_missing_closers(skipped)
    # Also try closers earlier, before prose, which can confuse the stack.
    early_closed = insert_missing_closers(repaired)
    early_closed_drop = insert_missing_closers(dropped)
    candidates = [
        quoted,
        repaired,
        dropped,
        prose,
        skipped,
        closed,
        early_closed,
        early_closed_drop,
        insert_missing_commas(closed),
        close_truncated_json(closed),
        close_truncated_json(early_closed),
        close_truncated_json(dropped),
        close_truncated_json(repair_json_text(body)),
        body,
    ]
    # de-dupe while preserving order
    seen: set[str] = set()
    out: list[str] = []
    for item in candidates:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def _merge_cards(*groups: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Prefer the card with more populated fields for each slot_id."""

    def _score(card: dict[str, Any]) -> int:
        score = 0
        for key, value in card.items():
            if value is None:
                continue
            if isinstance(value, str) and value.strip():
                score += 2 + min(len(value.strip()), 400) // 50
            elif isinstance(value, (list, dict)) and value:
                score += 3 + min(len(value), 10)
        return score

    best: dict[str, dict[str, Any]] = {}
    for group in groups:
        for card in group:
            sid = str(card.get("slot_id") or "")
            if not sid:
                continue
            if sid not in best or _score(card) > _score(best[sid]):
                best[sid] = card
    return list(best.values())


def parse_slot_payloads(text: str) -> list[dict[str, Any]]:
    if not (text or "").strip():
        return []
    recovered: list[list[dict[str, Any]]] = []
    for candidate in _candidate_texts(text):
        rows = _try_load(candidate)
        if rows:
            recovered.append(rows)
        extras = extract_complete_objects(candidate)
        if extras:
            recovered.append(extras)
    recovered.append(extract_slots_lenient(text))
    for candidate in _candidate_texts(text):
        recovered.append(extract_slots_lenient(candidate))
    return _merge_cards(*recovered)

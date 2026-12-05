"""Verify links among official catalog, lab cards, consultations, sources, and spend."""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from futodds.scientific_lab.batching import load_official_catalog, repo_root_from
from futodds.scientific_lab.documentation import FAMILY_DIR, consultation_filename

DOI_RE = re.compile(r"10\.\d{4,}/[^\s\"'<>]+")

# Official Crossref-verified DOIs recorded on main (PR #21 / ea3358c).
OFFICIAL_VERIFIED_DOIS = {
    "10.1111/1467-9876.00065": "Dixon–Coles 1997 JRSS C",
    "10.1111/1467-9884.00366": "Karlis & Ntzoufras 2003 JRSS D",
    "10.2307/1269547": "Lambert 1992 Technometrics (ZIP)",
    "10.2307/2234240": "Shin 1993 Economic Journal",
    "10.1016/j.ijforecast.2014.02.008": "Štrumbelj 2014 International Journal of Forecasting",
    "10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2": "Brier 1950 Monthly Weather Review",
}

# Consultant identifiers flagged on official cards / Crossref (not sources).
REJECTED_CONSULTANT_DOIS = {
    "10.2307/2532662": "Thompson 1991 Adaptive Cluster Sampling — not Lambert 1992 ZIP",
    "10.1016/j.ijforecast.2013.12.003": "Sestieri 2014 nowcasting comments — not Štrumbelj 2014",
}


def _norm_doi(value: str) -> str:
    text = (value or "").strip().rstrip(").,;")
    match = DOI_RE.search(text)
    return match.group(0).rstrip(").,;") if match else text


def _first_existing(paths: list[Path]) -> Path | None:
    for path in paths:
        if path.is_file():
            return path
    return None


def lab_card_paths(repo_root: Path, slot_id: str, family: str) -> dict[str, Path]:
    """Locate lab draft cards and official cards for one official slot id."""
    lab_root = repo_root / "docs" / "science" / "openrouter_lab"
    official_root = repo_root / "docs" / "science"
    family_dir = FAMILY_DIR.get(family, "formulas")

    lab_dirs = [lab_root / family_dir, lab_root / "unresolved"]
    hits: list[Path] = []
    for directory in lab_dirs:
        hits.extend(sorted(directory.glob(f"{slot_id}_*.json")))
        hits.extend(sorted(directory.glob(f"{slot_id}.json")))
    if not hits:
        hits = [
            p
            for p in lab_root.rglob("*.json")
            if p.stem == slot_id or p.stem.startswith(f"{slot_id}_")
            if p.name not in {"MASTER_SCIENTIFIC_FORMULA_REGISTRY.json", "OPENROUTER_LAB_REGISTRY.json"}
        ]

    official_json = _first_existing(
        [
            official_root / family_dir / f"{slot_id}.json",
            official_root / "unresolved" / f"{slot_id}.json",
        ]
    )
    official_md = official_json.with_suffix(".md") if official_json else _first_existing(
        [
            official_root / family_dir / f"{slot_id}.md",
            official_root / "unresolved" / f"{slot_id}.md",
        ]
    )
    lab_json = hits[0] if hits else None
    lab_md = lab_json.with_suffix(".md") if lab_json and lab_json.with_suffix(".md").is_file() else None
    return {
        "lab_json": lab_json,
        "lab_md": lab_md,
        "official_json": official_json,
        "official_md": official_md if official_md and official_md.is_file() else None,
    }


def audit_links(repo_root: str | Path) -> dict[str, Any]:
    root = Path(repo_root)
    slots = load_official_catalog(root)
    consult_dir = root / "docs" / "science" / "openrouter_consultations"
    spend_json = root / "docs" / "science" / "consultations" / "SPEND_RECONCILIATION.json"
    issues: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []

    # 1. Cards for every official slot
    card_by_id: dict[str, dict[str, Path | None]] = {}
    missing_lab = []
    missing_official = []
    unresolved = 0
    unresolved_certified = []
    for slot in slots:
        paths = lab_card_paths(root, slot.slot_id, slot.family)
        card_by_id[slot.slot_id] = paths
        if not (paths["lab_json"] and paths["lab_json"].is_file() and paths["lab_md"] and paths["lab_md"].is_file()):
            missing_lab.append(slot.slot_id)
        if not (paths["official_json"] and paths["official_md"]):
            missing_official.append(slot.slot_id)
        if slot.is_unresolved:
            unresolved += 1
            if paths["lab_json"] and paths["lab_json"].is_file():
                row = json.loads(paths["lab_json"].read_text(encoding="utf-8"))
                cert = str(row.get("certification_state") or "")
                if cert in {"SCIENTIFICALLY_VALIDATED", "CERTIFIED"}:
                    unresolved_certified.append(slot.slot_id)

    if missing_lab:
        issues.append({"code": "missing_lab_card", "slots": missing_lab})
    if missing_official:
        issues.append({"code": "missing_official_card", "slots": missing_official})
    if unresolved != 44:
        issues.append({"code": "unresolved_count", "found": unresolved, "expected": 44})
    if unresolved_certified:
        issues.append({"code": "unresolved_certified", "slots": unresolved_certified})

    # 2. Card -> consultation files
    missing_consult_refs = []
    dangling_slot_in_consult = []
    consult_files = {}
    for path in sorted(consult_dir.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            issues.append({"code": "corrupt_consultation", "path": str(path)})
            continue
        cid = payload.get("consultation_id") if isinstance(payload, dict) else None
        if not isinstance(cid, str) or not cid:
            issues.append({"code": "invalid_consultation_id", "path": str(path)})
            continue
        if path.name != consultation_filename(cid):
            issues.append({"code": "misnamed_consultation", "path": str(path)})
        if cid in consult_files:
            issues.append({"code": "duplicate_consultation_id", "path": str(path)})
            continue
        consult_files[cid] = (path, payload)
    for slot in slots:
        paths = card_by_id[slot.slot_id]
        if not paths["lab_json"] or not paths["lab_json"].is_file():
            continue
        row = json.loads(paths["lab_json"].read_text(encoding="utf-8"))
        for cid in row.get("original_responses") or []:
            if cid and cid not in consult_files:
                missing_consult_refs.append({"slot_id": slot.slot_id, "consultation_id": cid})

    # 3. Consultation -> official slot ids
    known = {s.slot_id for s in slots}
    for stem, (_, payload) in consult_files.items():
        for sid in payload.get("slot_ids") or []:
            if str(sid) not in known:
                dangling_slot_in_consult.append({"consultation_id": stem, "slot_id": sid})

    if missing_consult_refs:
        issues.append({"code": "card_consultation_missing", "items": missing_consult_refs[:20], "count": len(missing_consult_refs)})
    if dangling_slot_in_consult:
        issues.append({"code": "consultation_unknown_slot", "items": dangling_slot_in_consult[:20], "count": len(dangling_slot_in_consult)})

    # 4. Spend reconciliation
    spend = json.loads(spend_json.read_text(encoding="utf-8")) if spend_json.is_file() else {}
    requests = spend.get("requests") or []
    missing_spend_consult = []
    broken_card_paths = []
    broken_evidence_paths = []
    attributed = 0
    for req in requests:
        cid = req.get("consultation_id")
        if cid and cid not in consult_files:
            missing_spend_consult.append(cid)
        else:
            attributed += 1
        if cid in consult_files and req.get("evidence_consultation_path"):
            expected = consult_files[cid][0].relative_to(root).as_posix()
            if req["evidence_consultation_path"] != expected:
                broken_evidence_paths.append(req["evidence_consultation_path"])
        for rel in req.get("card_paths") or []:
            full = root / rel if not Path(rel).is_absolute() else Path(rel)
            if not full.is_file():
                broken_card_paths.append(rel)
    if missing_spend_consult:
        issues.append({"code": "spend_consultation_missing", "ids": missing_spend_consult[:20], "count": len(missing_spend_consult)})
    if broken_evidence_paths:
        issues.append({"code": "spend_broken_evidence_path", "count": len(broken_evidence_paths),
                       "paths": broken_evidence_paths[:20]})
    if broken_card_paths:
        issues.append({"code": "spend_broken_card_path", "paths": broken_card_paths[:20], "count": len(broken_card_paths)})

    cross = spend.get("account_cross_check") or {}
    unmatched_ok = bool(
        cross.get("unmatched_inflight_sonnet_usd_exact")
        or "unattributed" in json.dumps(cross).lower()
        or "unmatched" in json.dumps(cross).lower()
    )
    if not unmatched_ok:
        issues.append({"code": "missing_unattributed_spend_record"})

    # 5. Sources: official verified DOIs vs rejected consultant identifiers
    flagged_wrong = []
    unverified_kept = 0
    for slot in slots:
        paths = card_by_id[slot.slot_id]
        if not paths["lab_json"] or not paths["lab_json"].is_file():
            continue
        row = json.loads(paths["lab_json"].read_text(encoding="utf-8"))
        for src in row.get("verified_scientific_sources") or []:
            if isinstance(src, dict):
                doi = _norm_doi(str(src.get("doi") or src.get("doi_or_standard_ref") or ""))
                status = str(src.get("status") or "")
            else:
                doi = _norm_doi(str(src))
                status = ""
            if doi in REJECTED_CONSULTANT_DOIS:
                flagged_wrong.append({"slot_id": slot.slot_id, "doi": doi, "reason": REJECTED_CONSULTANT_DOIS[doi]})
            if doi not in OFFICIAL_VERIFIED_DOIS and (status.startswith("pending") or status.endswith("pending_verification") or status == "pending_verification_no_doi" or not doi):
                unverified_kept += 1
            elif doi and doi not in OFFICIAL_VERIFIED_DOIS and doi not in REJECTED_CONSULTANT_DOIS:
                if status in {"", "format_valid_pending_bibliographic_verification"} or "pending" in status:
                    unverified_kept += 1

    report = {
        "ok": not issues,
        "official_slots": len(slots),
        "unresolved_kept": unresolved,
        "lab_cards": len(slots) - len(missing_lab),
        "official_cards": len(slots) - len(missing_official),
        "consultations": len(consult_files),
        "spend_requests_linked": attributed,
        "unverified_sources_kept": unverified_kept,
        "rejected_consultant_dois_on_lab_cards": flagged_wrong,
        "official_verified_dois": OFFICIAL_VERIFIED_DOIS,
        "rejected_consultant_dois": REJECTED_CONSULTANT_DOIS,
        "issues": issues,
        "warnings": warnings,
        "scientific_certification_claimed": False,
    }
    return report


def rewrite_spend_card_paths(repo_root: str | Path) -> dict[str, int]:
    """Point spend-reconciliation evidence at lab + official cards in this repo."""
    root = Path(repo_root)
    slots = {s.slot_id: s for s in load_official_catalog(root)}
    spend_json = root / "docs" / "science" / "consultations" / "SPEND_RECONCILIATION.json"
    payload = json.loads(spend_json.read_text(encoding="utf-8"))
    replacements: dict[str, str] = {}
    updated = 0
    for req in payload.get("requests") or []:
        new_paths: list[str] = []
        for sid in req.get("slot_ids") or []:
            slot = slots.get(str(sid))
            if not slot:
                continue
            paths = lab_card_paths(root, slot.slot_id, slot.family)
            if paths["lab_md"] and paths["lab_md"].is_file():
                new_paths.append(paths["lab_md"].relative_to(root).as_posix())
            if paths["official_md"] and paths["official_md"].is_file():
                official = paths["official_md"].relative_to(root).as_posix()
                if official not in new_paths:
                    new_paths.append(official)
        old_paths = list(req.get("card_paths") or [])
        if new_paths:
            for old, new in zip(old_paths, new_paths):
                if old != new:
                    replacements[old] = new
            req["card_paths"] = new_paths
            updated += 1
        cid = req.get("consultation_id")
        if cid:
            rel = f"docs/science/openrouter_consultations/{consultation_filename(cid)}"
            req["evidence_consultation_path"] = rel
            # Keep any historic cache path but do not require it in the repo.
    spend_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md_path = root / "docs" / "science" / "consultations" / "SPEND_RECONCILIATION.md"
    md = md_path.read_text(encoding="utf-8")
    # Replace stale docs/science/formulas/{id}.md links when we know the lab path.
    for req in payload.get("requests") or []:
        cid = req.get("consultation_id") or ""
        new_list = req.get("card_paths") or []
        if not new_list:
            continue
        # evidence snippets often list old formula paths
    # Broad replace of missing numeric-only lab-less paths is handled per known map.
    # Build old stem replacements from slot ids.
    for slot_id, slot in slots.items():
        paths = lab_card_paths(root, slot.slot_id, slot.family)
        old = f"docs/science/formulas/{slot_id}.md"
        if paths["lab_md"] and paths["lab_md"].is_file():
            new = paths["lab_md"].relative_to(root).as_posix()
            md = md.replace(old, new)
        # engines / indicators / etc. that were wrongly placed under formulas/
        for fam_dir in FAMILY_DIR.values():
            old2 = f"docs/science/{fam_dir}/{slot_id}.md"
            # only replace if that official file does not exist (false path)
            official = root / old2
            if not official.is_file() and paths["lab_md"] and paths["lab_md"].is_file():
                md = md.replace(old2, paths["lab_md"].relative_to(root).as_posix())
    md_path.write_text(md, encoding="utf-8")
    return {"requests_updated": updated, "md_rewritten": 1}

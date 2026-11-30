"""Completeness validator for the Master Scientific Documentation.

The validator is blocking: an incomplete, unidentified, or UNRESOLVED
slot can never be marked SCIENTIFICALLY_VALIDATED. It checks:

* presence of all 511 cards (Markdown + JSON) in the family directories,
* mandatory registry fields,
* reference / DOI validity,
* unjustified duplicate equations,
* formula–code correspondence when an implementation index is supplied,
* that consultation artefacts contain no API keys.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping

from futodds.scientific_lab.batching import Slot, load_slots
from futodds.scientific_lab.client import _SECRET_SHAPE, redact_secrets
from futodds.scientific_lab.consensus import REGISTRY_FIELDS, validate_registry_row
from futodds.scientific_lab.documentation import (
    FAMILY_DIR,
    REGISTRY_FILENAME,
    REQUIRED_CARD_FIELDS,
    ScienceTree,
    card_stem,
)

DOI_RE = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Z0-9]+$", re.IGNORECASE)
BLOCKING_CERTIFICATIONS = {"SCIENTIFICALLY_VALIDATED", "SCIENTIFICALLY_CERTIFIED"}


@dataclass
class Issue:
    slot_id: str | None
    code: str
    severity: str  # "blocker" | "warning"
    message: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "slot_id": self.slot_id,
            "code": self.code,
            "severity": self.severity,
            "message": self.message,
        }


@dataclass
class CompletenessReport:
    expected_slots: int
    cards_found: int
    blockers: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.blockers and self.cards_found == self.expected_slots

    @property
    def blocker_count(self) -> int:
        return len(self.blockers)

    @property
    def warning_count(self) -> int:
        return len(self.warnings)

    @property
    def documentation_complete(self) -> bool:
        """True when every expected card is present and there are no blockers.

        This is a documentation-completeness gate only. It is never a scientific
        certification of any formula.
        """
        return self.ok

    @property
    def certification_allowed(self) -> bool:
        # Kept for callers that historically used this name. Always False:
        # this validator does not grant scientific certification.
        # Incomplete trees remain not-ok via ``documentation_complete`` / ``ok``.
        return False

    def to_dict(self) -> dict[str, Any]:
        return {
            "expected_slots": self.expected_slots,
            "cards_found": self.cards_found,
            "ok": self.ok,
            "documentation_complete": self.documentation_complete,
            "scientific_certification_claimed": False,
            "certification_allowed": False,
            "blocker_count": len(self.blockers),
            "warning_count": len(self.warnings),
            "blockers": [item.to_dict() for item in self.blockers],
            "warnings": [item.to_dict() for item in self.warnings],
        }


def _load_json(path: Path) -> dict[str, Any] | None:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return payload if isinstance(payload, dict) else None


def _normalize_eq(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def _check_references(slot_id: str, sources: Any, issues: list[Issue]) -> None:
    if not sources:
        issues.append(
            Issue(slot_id, "missing_sources", "warning", "no verified scientific sources recorded yet")
        )
        return
    if not isinstance(sources, list):
        issues.append(Issue(slot_id, "invalid_sources", "blocker", "verified_scientific_sources must be a list"))
        return
    for source in sources:
        if isinstance(source, str):
            doi = source if source.lower().startswith("10.") else ""
            if "doi.org/" in source.lower():
                doi = source.split("doi.org/", 1)[1].strip()
            if doi and not DOI_RE.match(doi):
                issues.append(Issue(slot_id, "invalid_doi", "blocker", f"invalid DOI string: {source!r}"))
            continue
        if not isinstance(source, Mapping):
            issues.append(Issue(slot_id, "invalid_sources", "blocker", "source entries must be objects or strings"))
            continue
        doi = str(source.get("doi") or "").strip()
        if doi and not DOI_RE.match(doi.removeprefix("https://doi.org/").removeprefix("http://doi.org/")):
            issues.append(Issue(slot_id, "invalid_doi", "blocker", f"invalid DOI: {doi!r}"))


def validate_science_tree(
    science_root: str | Path,
    slots: Iterable[Slot],
    *,
    implementation_index: Mapping[str, str] | None = None,
) -> CompletenessReport:
    """Validate a docs/science tree against the 511-slot catalog.

    ``implementation_index`` maps slot_id -> existing Python symbol or path.
    When provided, a card that claims a python_implementation must match it,
    and a card that claims SCIENTIFICALLY_VALIDATED must have an implementation.
    """
    slots = list(slots)
    tree = ScienceTree(science_root)
    science = tree.science if tree.science.exists() else Path(science_root)
    issues: list[Issue] = []
    warnings: list[Issue] = []
    found = 0
    equations: dict[str, list[str]] = {}
    seen_ids: set[str] = set()

    registry_path = science / REGISTRY_FILENAME
    registry_rows: dict[str, dict[str, Any]] = {}
    if registry_path.exists():
        payload = _load_json(registry_path)
        if payload is None:
            issues.append(Issue(None, "corrupt_registry", "blocker", f"cannot parse {REGISTRY_FILENAME}"))
        else:
            for row in payload.get("rows") or []:
                if isinstance(row, Mapping) and row.get("slot_id"):
                    registry_rows[str(row["slot_id"])] = dict(row)
    else:
        warnings.append(Issue(None, "missing_registry_file", "warning", f"{REGISTRY_FILENAME} is not present yet"))

    for slot in slots:
        seen_ids.add(slot.slot_id)
        paths = {
            "markdown": science / FAMILY_DIR[slot.family] / f"{card_stem(slot)}.md",
            "json": science / FAMILY_DIR[slot.family] / f"{card_stem(slot)}.json",
        }
        # Fall back to slot_id-only names if the named stem is absent.
        if not paths["json"].exists():
            alt = science / FAMILY_DIR[slot.family] / f"{slot.slot_id}.json"
            if alt.exists():
                paths["json"] = alt
        if not paths["markdown"].exists():
            alt = science / FAMILY_DIR[slot.family] / f"{slot.slot_id}.md"
            if alt.exists():
                paths["markdown"] = alt

        json_exists = paths["json"].exists()
        md_exists = paths["markdown"].exists()
        if json_exists and md_exists:
            found += 1
        else:
            missing = []
            if not md_exists:
                missing.append(str(paths["markdown"]))
            if not json_exists:
                missing.append(str(paths["json"]))
            issues.append(
                Issue(
                    slot.slot_id,
                    "missing_card",
                    "blocker",
                    "missing documentation card(s): " + ", ".join(missing),
                )
            )
            continue

        row = _load_json(paths["json"])
        if row is None:
            issues.append(Issue(slot.slot_id, "corrupt_card", "blocker", f"cannot parse {paths['json']}"))
            continue

        missing_fields = [name for name in REQUIRED_CARD_FIELDS if name not in row]
        for name in missing_fields:
            issues.append(Issue(slot.slot_id, "missing_field", "blocker", f"mandatory field missing: {name}"))
        issues.extend(
            Issue(slot.slot_id, "missing_field", "blocker", message)
            for message in validate_registry_row(row)
            if message
        )

        cert = str(row.get("certification_state") or "")
        unidentified = slot.is_unresolved or not (slot.name or "").strip()
        if unidentified and cert in BLOCKING_CERTIFICATIONS:
            issues.append(
                Issue(
                    slot.slot_id,
                    "unidentified_certified",
                    "blocker",
                    "UNRESOLVED or unidentified slots cannot be certified",
                )
            )
        if cert in BLOCKING_CERTIFICATIONS:
            if not (row.get("equation") or "").strip():
                issues.append(Issue(slot.slot_id, "certified_without_equation", "blocker", "certified card has no equation"))
            sources = row.get("verified_scientific_sources") or []
            if not sources:
                issues.append(Issue(slot.slot_id, "certified_without_sources", "blocker", "certified card has no sources"))
            if not (row.get("scientific_resolution") or "").strip():
                issues.append(
                    Issue(slot.slot_id, "certified_without_resolution", "blocker", "certified card has no scientific resolution")
                )

        _check_references(slot.slot_id, row.get("verified_scientific_sources"), issues if cert in BLOCKING_CERTIFICATIONS else warnings)

        equation = _normalize_eq(str(row.get("equation") or ""))
        if equation and equation not in {"_not yet drafted_", "none", "null"}:
            equations.setdefault(equation, []).append(slot.slot_id)

        impl = row.get("python_implementation")
        if implementation_index is not None:
            expected = implementation_index.get(slot.slot_id)
            if impl and expected and str(impl) != str(expected):
                issues.append(
                    Issue(
                        slot.slot_id,
                        "formula_code_mismatch",
                        "blocker",
                        f"python_implementation {impl!r} does not match index {expected!r}",
                    )
                )
            if cert in BLOCKING_CERTIFICATIONS and not (impl or expected):
                issues.append(
                    Issue(
                        slot.slot_id,
                        "certified_without_implementation",
                        "blocker",
                        "SCIENTIFICALLY_VALIDATED requires a recorded Python implementation path",
                    )
                )

        # Secret scan of the card files.
        for path in paths.values():
            if not path.exists():
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            if _SECRET_SHAPE.search(text):
                issues.append(Issue(slot.slot_id, "secret_leak", "blocker", f"API-key shaped token found in {path}"))

    # Unjustified duplicates: same normalised equation on different slots
    # without a documented rationale in scientific_resolution or a shared family note.
    for equation, ids in equations.items():
        if len(ids) < 2:
            continue
        justified = True
        for slot_id in ids:
            # Look at the json card if present.
            # Duplicate is justified only if scientific_resolution mentions a sibling slot or 'shared'/'identical'.
            justified = False
        # Re-check with a light justification heuristic.
        justified_ids = 0
        for slot_id in ids:
            # Search any family dir.
            found_row = None
            for family_dir in FAMILY_DIR.values():
                for candidate in (science / family_dir).glob(f"{slot_id}*.json"):
                    found_row = _load_json(candidate)
                    if found_row:
                        break
                if found_row:
                    break
            resolution = str((found_row or {}).get("scientific_resolution") or "").lower()
            if any(token in resolution for token in ("shared", "identical", "equivalent", "duplicate justified")) or any(
                other.lower() in resolution for other in ids if other != slot_id
            ):
                justified_ids += 1
        if justified_ids < 2:
            warnings.append(
                Issue(
                    ids[0],
                    "unjustified_duplicate_equation",
                    "warning",
                    f"equation reused by slots {ids} without an explicit justification",
                )
            )

    # Unexpected extra cards (not in the 511 catalog) are warnings.
    for family, directory in FAMILY_DIR.items():
        folder = science / directory
        if not folder.exists():
            continue
        for path in folder.glob("*.json"):
            stem = path.stem
            slot_id = stem.split("_", 1)[0]
            if slot_id not in seen_ids and not any(s.slot_id == stem for s in slots):
                # also accept exact slot_id file names
                if not any(s.slot_id == slot_id or card_stem(s) == stem for s in slots):
                    warnings.append(
                        Issue(slot_id, "unexpected_card", "warning", f"JSON card is not in the 511-slot catalog: {path.name}")
                    )

    consultations = science / "openrouter_consultations"
    if consultations.exists():
        for path in consultations.glob("*.json"):
            text = path.read_text(encoding="utf-8", errors="replace")
            if _SECRET_SHAPE.search(text):
                issues.append(Issue(None, "secret_leak", "blocker", f"API-key shaped token found in {path}"))

    blockers = [item for item in issues if item.severity == "blocker"]
    # Some DOI issues were appended to issues or warnings above.
    all_warnings = [item for item in issues if item.severity == "warning"] + warnings
    return CompletenessReport(
        expected_slots=len(slots),
        cards_found=found,
        blockers=blockers,
        warnings=all_warnings,
    )


def validate_from_paths(science_root: str | Path, catalog_csv: str | Path | None = None) -> CompletenessReport:
    """Validate a science tree against the official 511-slot catalog when possible.

    ``catalog_csv`` may be the official catalog JSON, the official registry CSV,
    ``docs/catalog_511_status.json``, a repository root, or a test-fixture CSV.
    When omitted, the official catalog is resolved from ``science_root``.
    """
    from futodds.scientific_lab.batching import load_official_catalog, repo_root_from

    if catalog_csv is None:
        slots = load_official_catalog(repo_root_from(science_root))
    else:
        slots = load_slots(catalog_csv)
    return validate_science_tree(science_root, slots)

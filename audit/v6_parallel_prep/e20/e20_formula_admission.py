"""Plan archive witnesses from explicit capability bindings, without running code."""
import csv
from hashlib import sha256
import io
import json
import re
from types import MappingProxyType

LIVE = "LIVE_NORMALIZED_PARQUET"
PREMATCH = "PREMATCH_CSV_DERIVED_PL10"
_HASH = re.compile(r"[a-f0-9]{64}")
_ID = re.compile(r"[A-Z]{0,4}[0-9]{1,3}")
SRC = frozenset((LIVE, PREMATCH))
SCORES = frozenset(("CAPTURED_SCORE_COHORT",))
PL10_SCORES = frozenset(("CSV_DERIVED_FT_COHORT",))
# Each family declares capabilities by source. A capability's digest denotes a
# qualified private input artifact; a matching name alone is not evidence.
FAMILIES = MappingProxyType({
    "COUNT_ARITHMETIC": (("1", "2", "8", "QR04"), MappingProxyType({
        LIVE: SCORES, PREMATCH: PL10_SCORES}), True),
    "XG_POSITIONAL_ARITHMETIC": (("9",), MappingProxyType({
        LIVE: frozenset(("PINNED_POSITIONAL_XG_PAIRS",))}), True),
    "DIXON_COLES": (("3",), MappingProxyType({
        LIVE: SCORES | {"QUALIFIED_DIXON_COLES_RHO"},
        PREMATCH: PL10_SCORES | {"QUALIFIED_DIXON_COLES_RHO"}}), False),
    "BIVARIATE_POISSON": (("4",), MappingProxyType({
        LIVE: SCORES | {"QUALIFIED_COMMON_SHOCK_RATE"},
        PREMATCH: PL10_SCORES | {"QUALIFIED_COMMON_SHOCK_RATE"}}), False),
    "NEGATIVE_BINOMIAL": (("5",), MappingProxyType({
        LIVE: SCORES | {"QUALIFIED_COUNT_DISPERSION"},
        PREMATCH: PL10_SCORES | {"QUALIFIED_COUNT_DISPERSION"}}), False),
    "ZERO_INFLATED_POISSON": (("6",), MappingProxyType({
        LIVE: SCORES | {"QUALIFIED_POISSON_ZERO_WEIGHT"},
        PREMATCH: PL10_SCORES | {"QUALIFIED_POISSON_ZERO_WEIGHT"}}), False),
    "ZERO_INFLATED_NEGATIVE_BINOMIAL": (("7",), MappingProxyType({
        LIVE: SCORES | {"QUALIFIED_COUNT_DISPERSION", "QUALIFIED_NB_ZERO_WEIGHT"},
        PREMATCH: PL10_SCORES | {"QUALIFIED_COUNT_DISPERSION", "QUALIFIED_NB_ZERO_WEIGHT"}}), False),
    "XGA_ARITHMETIC": (("10",), MappingProxyType({
        LIVE: frozenset(("QUALIFIED_XGA_PAIRS",)), PREMATCH: frozenset(("QUALIFIED_XGA_PAIRS",))}), False),
    "OBSERVED_HAZARD": (("74", "75", "77"), MappingProxyType({
        LIVE: frozenset(("ATTESTED_EVENT_OCCURRENCE_CLOCK", "ATTESTED_CENSOR_CLOCK",
                         "ATTESTED_OBSERVATION_COVERAGE", "QUALIFIED_HAZARD_PARAMETERS"))}), False),
})
BY_ID = MappingProxyType({i: name for name, (ids, _, _) in FAMILIES.items() for i in ids})
BY_SOURCE = MappingProxyType({
    s: frozenset(cap for _, needs, _ in FAMILIES.values() for cap in needs.get(s, ()))
    for s in SRC
})


def _sha(data):
    return sha256(data).hexdigest()


def _pin(value):
    return type(value) is str and bool(_HASH.fullmatch(value)) and value != "0"*64


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _read(data, expected):
    if (type(data) is not bytes or not 1 <= len(data) <= 2 * 1024 * 1024
            or not _pin(expected) or _sha(data) != expected):
        raise ValueError("catalog or registry bytes do not match external pin")
    return data.decode("utf-8")


def _ids(rows, expected):
    if len(rows) != expected or any(type(i) is not str or not _ID.fullmatch(i) for i in rows):
        raise ValueError("invalid catalog size or ID")
    if len(set(rows)) != expected:
        raise ValueError("duplicate catalog ID")
    return set(rows)


def _unique(items):
    output = {}
    for key, value in items:
        if key in output:
            raise ValueError("duplicate registry key")
        output[key] = value
    return output


def plan(catalog_raw, priority_raw, *, catalog_sha, priority_sha, source, scope_sha,
         capabilities, recipe_pins, reusable_keys=()):
    """Return one source/scope plan. All pins must be obtained independently.

    recipe_pins maps a registered runner family to separately qualified code,
    oracle, tolerance and runtime SHA-256. reusable_keys is an externally vetted
    set of prior receipt keys, not arbitrary success claims from input files.
    The planner never infers data availability or review from a digest alone.
    """
    if type(source) is not str or source not in SRC or not _pin(scope_sha):
        raise ValueError("unknown source or invalid scope pin")
    c = csv.DictReader(io.StringIO(_read(catalog_raw, catalog_sha)))
    if not c.fieldnames or c.fieldnames.count("slot_id") != 1:
        raise ValueError("catalog slot_id column required")
    ids = _ids([row["slot_id"] for row in c], 511)
    p = json.loads(_read(priority_raw, priority_sha), object_pairs_hook=_unique)
    if type(p) is not dict or p.get("schema") != "futodds-v6-independent-formula-registry-v1":
        raise ValueError("invalid E08 registry")
    priority = _ids([r["id"] for r in p["entries"]], 135)
    if not priority <= ids or not set(BY_ID) <= priority:
        raise ValueError("priority catalogue differs from known E08 family bindings")
    if type(capabilities) is not dict or not set(capabilities) <= BY_SOURCE[source]:
        raise ValueError("unknown or cross-source capability")
    for binding in capabilities.values():
        if (type(binding) is not dict or set(binding) != {"source", "scope_sha256", "input_sha256"}
                or binding["source"] != source or binding["scope_sha256"] != scope_sha
                or not _pin(binding["input_sha256"])):
            raise ValueError("capability is not bound to this source/scope")
    if (type(recipe_pins) is not dict or not set(recipe_pins) <=
            {family for family, (_, _, runnable) in FAMILIES.items() if runnable}):
        raise ValueError("invalid executable family")
    for recipe in recipe_pins.values():
        if (type(recipe) is not dict or set(recipe) !=
                {"code_sha256", "oracle_sha256", "tolerance_sha256", "runtime_sha256"}
                or not all(_pin(v) for v in recipe.values())):
            raise ValueError("recipe requires exact code, oracle, tolerance and runtime pins")
    if type(reusable_keys) not in (tuple, set, frozenset) or not all(_pin(k) for k in reusable_keys):
        raise ValueError("invalid prior receipt keys")
    prior = set(reusable_keys)
    rows = []
    for ident in sorted(ids, key=lambda x: (x not in priority, x)):
        family = BY_ID.get(ident)
        row = dict(id=ident, priority_e08=ident in priority, family=family,
                   required=[], missing=[], run_key=None)
        if family is None:
            row["state"] = "UNKNOWN_REQUIREMENTS"
        else:
            _, bindings, runnable = FAMILIES[family]
            needed = bindings.get(source)
            if needed is None:
                row["state"] = "NO_REGISTERED_ROUTE_FOR_SOURCE"
            else:
                row["required"] = sorted(needed)
                row["missing"] = sorted(needed - capabilities.keys())
                recipe = recipe_pins.get(family)
                if row["missing"]:
                    row["state"] = "INPUT_MISSING"
                elif not runnable or recipe is None:
                    row["state"] = "RUNNER_NOT_QUALIFIED"
                else:
                    key = _sha(_canonical({"schema": "futodds-family-plan-v1",
                        "id": ident, "family": family, "source": source, "scope_sha256": scope_sha,
                        "recipe": recipe, "inputs": {k: capabilities[k]["input_sha256"] for k in sorted(needed)}}))
                    row.update(state="REUSE" if key in prior else "PLAN_EXECUTION", run_key=key)
        rows.append(row)
    return {"schema": "futodds-family-plan-v1", "source": source, "scope_sha256": scope_sha,
            "catalog_sha256": catalog_sha, "priority_sha256": priority_sha,
            "implements_execution": False, "certifies": False, "rows": rows}

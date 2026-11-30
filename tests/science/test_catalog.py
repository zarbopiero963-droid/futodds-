from futodds.science.catalog import (
    UNRESOLVED_CALC_IDS,
    assert_valid_catalog,
    get_slot,
    load_and_validate,
    status_breakdown,
    validate_catalog,
)


def test_catalog_has_exactly_511_valid_slots():
    catalog = load_and_validate()
    assert len(catalog["slots"]) == 511
    assert catalog["counts"]["MATH_CALCULATION"] == 327
    assert catalog["counts"]["INDICATOR"] == 97
    assert catalog["counts"]["PROBABILISTIC_ENGINE"] == 30
    assert catalog["counts"]["SCIENTIFIC_COMPONENT"] == 57
    assert_valid_catalog(catalog)
    assert validate_catalog(catalog) == []


def test_unresolved_slots_are_exactly_the_44_unnamed_ids():
    catalog = load_and_validate()
    unresolved = [s for s in catalog["slots"] if s["status"] == "UNRESOLVED"]
    assert len(unresolved) == 44
    assert {int(s["slot_id"]) for s in unresolved} == set(UNRESOLVED_CALC_IDS)
    for slot in unresolved:
        assert slot["name"] in (None, "")
        assert slot["implementation_module"] is None
        assert slot["formula"] is None
        assert slot["training_status"] == "NOT_TRAINED"
        assert slot["validation_status"] == "NOT_VALIDATED"


def test_named_slots_total_467():
    catalog = load_and_validate()
    named = [s for s in catalog["slots"] if s["status"] != "UNRESOLVED"]
    assert len(named) == 467


def test_implementation_is_not_validation_or_training():
    catalog = load_and_validate()
    implemented = [s for s in catalog["slots"] if s["status"] == "IMPLEMENTED"]
    assert implemented  # foundation PR ships real implementations
    for slot in implemented:
        assert slot["implementation_module"]
        attr = slot["formula_attribution"].lower()
        assert "not a" in attr or "not treated as" in attr or "not certified" in attr or "unresolved" in attr
        # Must not claim vendor authorship
        assert "vendor formula" in attr or "not a futodds" in attr or "not certified" in attr
        pending = "OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION"
        if slot["training_status"] == "TRAINED" or slot["validation_status"] in {"VALIDATED", pending}:
            # Allowed only with an explicit walk-forward artifact reference.
            blob = " ".join(str(x) for x in (slot.get("outputs") or [])) + " " + str(slot.get("formula_attribution") or "")
            assert "benchmark_artifact:" in blob or "walk-forward" in blob.lower() or "walkforward" in blob.lower()
            if slot["validation_status"] in {"VALIDATED", pending}:
                assert slot["training_status"] == "TRAINED"
        else:
            assert slot["training_status"] == "NOT_TRAINED"
            assert slot["validation_status"] == "NOT_VALIDATED"


def test_core_foundations_are_implemented():
    catalog = load_and_validate()
    for slot_id in ("1", "3", "4", "5", "36", "38", "194", "199", "281", "287", "I06", "PB14"):
        slot = get_slot(catalog, slot_id)
        assert slot["status"] == "IMPLEMENTED", slot_id


def test_i71_keeps_conceptual_example_disclaimer():
    # Issue #3: P(goal within Δt)=1−exp(−∫λ) is only a conceptual hazard example, NOT the
    # acceleration indicator. Batch 3D implements the acceleration itself (λ', λ'' of a
    # kernel hazard) as LIVE_ONLY maths; the conceptual example must not be adopted as I71.
    slot = get_slot(load_and_validate(), "I71")
    assert slot["status"] == "IMPLEMENTED"
    assert slot["implementation_symbol"] == "goal_hazard_acceleration"
    assert slot["batch3_scope"] == "LIVE_ONLY"
    assert "λ''" in slot["formula"] and "1−exp" not in slot["formula"]


def test_status_breakdown_keys():
    breakdown = status_breakdown(load_and_validate())
    assert set(breakdown) <= {"CATALOGUED", "UNRESOLVED", "IMPLEMENTED"}
    assert breakdown["UNRESOLVED"] == 44
    assert sum(breakdown.values()) == 511

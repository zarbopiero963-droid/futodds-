import pytest

from futodds.warehouse.schemas import (
    FIELD_DICTIONARY_SOURCES,
    SchemaError,
    assert_record,
    empty_template,
    required_fields,
    validate_record,
)


def test_all_declared_registries_have_required_fields():
    for name in (
        "MATCH",
        "TEAM",
        "LEAGUE",
        "COUNTRY",
        "SEASON",
        "MARKET",
        "SELECTION",
        "FIELD_DICTIONARY",
        "SOURCE_LINEAGE",
        "DATA_QUALITY",
        "PARTITION_MANIFEST",
    ):
        fields = required_fields(name)
        assert fields
        template = empty_template(name)
        assert set(template) == set(fields)
        assert validate_record(name, template)


def test_field_dictionary_rejects_assumed_equivalence():
    record = {field: "x" for field in required_fields("FIELD_DICTIONARY")}
    record["source"] = "CSV"
    record["equivalence_demonstrated"] = False
    record["possible_cross_source_matches"] = []
    assert validate_record("FIELD_DICTIONARY", record) == []
    record["equivalence_demonstrated"] = True
    errors = validate_record("FIELD_DICTIONARY", record)
    assert any("cross-source" in e for e in errors)
    record["source"] = "ODDSAPI"
    assert any("source must be one of" in e for e in validate_record("FIELD_DICTIONARY", record))
    assert set(FIELD_DICTIONARY_SOURCES) == {"CSV", "PARQUET", "API_PREMIUM", "TOKEN"}


def test_partition_manifest_pipeline_and_assert():
    rec = {field: "x" for field in required_fields("PARTITION_MANIFEST")}
    rec["pipeline"] = "CSV_MASTER"
    assert_record("PARTITION_MANIFEST", rec)
    rec["pipeline"] = "CODEX"
    with pytest.raises(SchemaError):
        assert_record("PARTITION_MANIFEST", rec)

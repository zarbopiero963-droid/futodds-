from __future__ import annotations

from pathlib import Path

import pytest

from futodds.scientific_lab.batching import plan_from_csv
from futodds.scientific_lab.catalog import OpenRouterCatalog

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
SNAPSHOT = FIXTURES / "openrouter_models_snapshot.json"
CATALOG_CSV = FIXTURES / "SCIENTIFIC_TRACEABILITY.csv"


@pytest.fixture(scope="session")
def catalog() -> OpenRouterCatalog:
    return OpenRouterCatalog.from_json_path(SNAPSHOT)


@pytest.fixture(scope="session")
def batch_plan():
    return plan_from_csv(CATALOG_CSV)


@pytest.fixture(scope="session")
def routing(catalog):
    return catalog.select_routing_table()

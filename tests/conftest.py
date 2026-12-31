import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app
from app.utils import buildings

DATA_FILE = Path(__file__).parent.parent / "data" / "building_data.json"


@pytest.fixture(autouse=True)
def clean_storage(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Start every test with no buildings and write to a temporary file."""
    monkeypatch.setattr(storage, "DATA_FILE", tmp_path / "buildings.json")
    buildings.clear()
    yield
    buildings.clear()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def building_data() -> Any:
    return json.loads(DATA_FILE.read_text())


@pytest.fixture
def building_url(client: TestClient, building_data: Any) -> str:
    """Create the provided building and return its URL."""
    response = client.post("/buildings", json=building_data)
    assert response.status_code == 201
    return f"/buildings/{response.json()['id']}"


@pytest.fixture
def floor_url(building_url: str) -> str:
    return f"{building_url}/floors/0"

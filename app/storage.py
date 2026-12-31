import os
from pathlib import Path
from uuid import UUID

from pydantic import TypeAdapter

from app.models import Building

DATA_FILE = Path(os.getenv("DATA_FILE", "storage/buildings.json"))

_adapter = TypeAdapter(dict[UUID, Building])


def load_buildings() -> dict[UUID, Building]:
    if not DATA_FILE.exists():
        return {}
    return _adapter.validate_json(DATA_FILE.read_bytes())


def save_buildings(buildings: dict[UUID, Building]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = DATA_FILE.with_suffix(".tmp")
    tmp.write_bytes(_adapter.dump_json(buildings, indent=2))
    tmp.replace(DATA_FILE)

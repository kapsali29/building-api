from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class Room(BaseModel):
    id: int
    name: str
    category: str
    adjacent_rooms: list[int] = Field(default_factory=list)


class Door(BaseModel):
    id: int
    is_external: bool = False
    connects_rooms: list[int]


class Floor(BaseModel):
    level: int
    floor_name: str | None = None
    rooms: dict[int, Room] = Field(default_factory=dict)
    doors: dict[int, Door] = Field(default_factory=dict)


class Building(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    floors: list[Floor] = Field(default_factory=list)
    archived_at: datetime | None = None
    is_archived: bool = False


class BuildingCreate(BaseModel):
    name: str = Field(min_length=1)
    floors: list[Floor] = Field(default_factory=list)


class DoorCreate(BaseModel):
    room_a: int
    room_b: int


class BuildingUpdate(BaseModel):
    name: str = Field(min_length=1)

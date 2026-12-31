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


class RoomPair(BaseModel):
    room_a: int
    room_b: int


class Floor(BaseModel):
    level: int
    floor_name: str | None = None
    rooms: dict[int, Room] = Field(default_factory=dict)
    doors: dict[int, Door] = Field(default_factory=dict)

    def has_rooms(self, *room_ids: int) -> bool:
        return all(room_id in self.rooms for room_id in room_ids)

    def get_door_ids(self) -> list[int]:
        return [door_id for door_id in self.doors]

    def add_door(self, room_a: int, room_b: int) -> Door:
        door_ids = self.get_door_ids()
        door = Door(
            id=max(door_ids, default=0) + 1,
            connects_rooms=[room_a, room_b],
        )
        self.doors[door.id] = door
        return door

    def adjacent_without_door(self) -> list[RoomPair]:
        connected = {frozenset(door.connects_rooms) for door in self.doors.values()}
        return [
            RoomPair(room_a=room.id, room_b=other_id)
            for room in self.rooms.values()
            for other_id in room.adjacent_rooms
            if room.id < other_id and frozenset((room.id, other_id)) not in connected
        ]


class Building(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    floors: list[Floor] = Field(default_factory=list)
    archived_at: datetime | None = None
    is_archived: bool = False

    def get_floor_door_ids(self) -> list[int]:
        return [door_id for f in self.floors for door_id in f.get_door_ids()]


class BuildingCreate(BaseModel):
    name: str = Field(min_length=1)
    floors: list[Floor] = Field(default_factory=list)


class BuildingUpdate(BaseModel):
    name: str = Field(min_length=1)

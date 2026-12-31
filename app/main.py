from fastapi import FastAPI

from app.routers import buildings, doors, rooms

app = FastAPI(title="Building Management API")

app.include_router(buildings.router)
app.include_router(rooms.router)
app.include_router(doors.router)


@app.get("/health", tags=["Health"])
async def health() -> dict[str, str]:
    """Return current status of the service."""
    return {"status": "up"}
